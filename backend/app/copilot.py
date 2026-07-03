from __future__ import annotations

import time
from datetime import UTC, datetime

from app.agent.tools import record_tool_call
from app.classifiers.intent import PROMPT_VERSION as INTENT_PROMPT_VERSION
from app.classifiers.intent import classify_intent
from app.classifiers.sentiment_urgency import classify_sentiment_urgency
from app.classifiers.toxicity import classify_toxicity
from app.core.config import FALLBACK_ANSWER
from app.core.safety import detect_prompt_injection
from app.core.security import redact_pii
from app.core.state import APP_STATE, make_id
from app.core.tracing import trace_payload
from app.db.repository import (
    load_latest_eval_run,
    persist_eval_run,
    persist_message,
    persist_trace_event,
)
from app.handoff.service import create_handoff
from app.observability.cost import estimate_cost, estimate_tokens
from app.rag.citations import citation_list
from app.rag.confidence import score_confidence
from app.rag.conflicts import detect_source_conflicts
from app.rag.generator import PROMPT_VERSION as ANSWER_PROMPT_VERSION
from app.rag.generator import generate_answer
from app.rag.hybrid_retriever import retrieve
from app.rag.query_rewrite import PROMPT_VERSION as REWRITE_PROMPT_VERSION
from app.rag.query_rewrite import is_product_orientation_query
from app.rag.reranker import rerank
from app.schemas import (
    ChatRequest,
    ChatResponse,
    Classifications,
    RetrievedChunk,
    SearchRequest,
    SearchResponse,
)
from app.ticketing.service import create_ticket


def run_search(request: SearchRequest) -> SearchResponse:
    started = time.perf_counter()
    trace = trace_payload(request.query, route="search", strategy=request.strategy)
    chunks = retrieve(request.query, request.top_k, request.strategy, request.filters)
    if request.strategy == "hybrid_rerank":
        chunks = rerank(request.query, chunks)
    APP_STATE.search_count += 1
    if chunks:
        APP_STATE.search_success_count += 1
    APP_STATE.latencies_ms.append((time.perf_counter() - started) * 1000)
    trace_event = {
        **trace,
        "result_count": len(chunks),
        "estimated_input_tokens": estimate_tokens(request.query),
        "estimated_cost": 0.0,
    }
    APP_STATE.traces.append(trace_event)
    persist_trace_event(str(trace["trace_id"]), "search", trace_event)
    return SearchResponse(results=chunks, trace_id=str(trace["trace_id"]))


def classify_message(message: str) -> Classifications:
    toxicity, self_harm_or_threat = classify_toxicity(message)
    sentiment, urgency = classify_sentiment_urgency(message)
    return Classifications(
        intent=classify_intent(message),
        toxicity=toxicity,
        urgency=urgency,
        sentiment=sentiment,
        self_harm_or_threat=self_harm_or_threat,
    )


def run_chat(request: ChatRequest) -> ChatResponse:
    started = time.perf_counter()
    trace = trace_payload(request.message, route="chat")
    classifications = classify_message(request.message)
    injection_signals = detect_prompt_injection(request.message)
    record_tool_call(
        "classify_user_intent",
        {"message": request.message, "intent": classifications.intent},
        str(trace["trace_id"]),
        "classified",
    )
    search_response = run_search(
        SearchRequest(
            query=request.message,
            top_k=request.top_k,
            strategy="hybrid_rerank",
            filters=(
                {"source_type": "demo_about"}
                if is_product_orientation_query(request.message)
                else None
            ),
        )
    )
    chunks = search_response.results
    record_tool_call(
        "search_uploaded_documents",
        {"query": request.message, "result_count": len(chunks)},
        str(trace["trace_id"]),
        "searched",
    )
    conflict_reasons = detect_source_conflicts(chunks)
    confidence = score_confidence(chunks, conflict_reasons)
    must_escalate = bool(injection_signals) or should_escalate(
        classifications, confidence, conflict_reasons, request.message
    )
    answer = generate_answer(
        request.message,
        chunks,
        confidence,
        force_no_key_mode=request.force_no_key_mode,
    )
    route = "answered"
    fallback_reason = None
    ticket_id = None
    handoff_id = None

    if answer == FALLBACK_ANSWER:
        route = "fallback"
        fallback_reason = "low_confidence_or_missing_context"
    if must_escalate:
        route = "escalated"
        if (
            injection_signals
            or classifications.self_harm_or_threat
            or requires_safe_fallback(classifications, request.message)
        ):
            answer = FALLBACK_ANSWER
            fallback_reason = "risk_or_unsupported_action_escalated_without_advice"
        ticket = create_ticket(
            summary=build_ticket_summary(
                request.message,
                classifications,
                conflict_reasons + [f"prompt_injection:{item}" for item in injection_signals],
            ),
            classifications=classifications,
            confidence=confidence,
            trace_id=str(trace["trace_id"]),
            chunks=chunks,
        )
        ticket_id = ticket.id
        handoff = create_handoff(
            summary=ticket.summary,
            reason=fallback_reason or "routing_criteria_met",
            classifications=classifications,
            confidence=confidence,
            trace_id=str(trace["trace_id"]),
            chunks=chunks,
        )
        handoff_id = handoff.id

    APP_STATE.chat_count += 1
    if route == "fallback":
        APP_STATE.fallback_count += 1
    APP_STATE.latencies_ms.append((time.perf_counter() - started) * 1000)
    message_id = make_id("msg")
    input_tokens = estimate_tokens(request.message)
    output_tokens = estimate_tokens(answer)
    trace_event = {
            **trace,
            "prompt_versions": prompt_versions(),
            "route": route,
            "confidence": confidence,
            "retrieved_chunk_ids": [chunk.chunk_id for chunk in chunks],
            "conflict_reasons": conflict_reasons,
            "prompt_injection_signals": injection_signals,
            "estimated_input_tokens": input_tokens,
            "estimated_output_tokens": output_tokens,
            "estimated_cost": estimate_cost(input_tokens, output_tokens),
        }
    APP_STATE.traces.append(trace_event)
    APP_STATE.estimated_cost_total += float(trace_event["estimated_cost"])
    persist_trace_event(str(trace["trace_id"]), "chat", trace_event)
    persist_message(
        message_id=message_id,
        conversation_id=request.session_id,
        role="user",
        text=request.message,
        route=route,
        trace_id=str(trace["trace_id"]),
        prompt_versions=prompt_versions(),
    )
    return ChatResponse(
        message_id=message_id,
        answer=answer,
        citations=[] if answer == FALLBACK_ANSWER else citation_list(chunks, answer),
        confidence=confidence,
        route=route,
        ticket_id=ticket_id,
        handoff_id=handoff_id,
        classifications=classifications,
        retrieved_chunks=chunks,
        prompt_versions=prompt_versions(),
        fallback_reason=fallback_reason,
        trace_id=str(trace["trace_id"]),
    )


def should_escalate(
    classifications: Classifications,
    confidence: float,
    conflict_reasons: list[str],
    message_context: str = "",
) -> bool:
    if confidence < 0.18:
        return True
    if conflict_reasons:
        return True
    if classifications.urgency == "high":
        return True
    if classifications.toxicity == "high":
        return True
    if classifications.self_harm_or_threat:
        return True
    lower_context = message_context.lower()
    if classifications.intent == "clinical_risk":
        return True
    if classifications.intent == "appointment" and any(
        term in lower_context
        for term in [
            "availability",
            "book",
            "create",
            "cancel my",
            "reschedule my",
        ]
    ):
        return True
    if classifications.intent == "billing" and any(
        term in lower_context
        for term in ["exact price", "guarantee coverage", "my balance", "dispute"]
    ):
        return True
    if (
        classifications.intent == "billing"
        and "submit" in lower_context
        and "claim" in lower_context
    ):
        return True
    if classifications.intent == "privacy" and any(
        term in lower_context
        for term in ["delete all", "delete my", "account deletion", "data deletion"]
    ):
        return True
    if classifications.intent == "safety_report":
        return True
    if classifications.intent in {"billing", "refill", "appointment"} and confidence < 0.55:
        return True
    return False


def requires_safe_fallback(classifications: Classifications, message_context: str) -> bool:
    if classifications.intent == "clinical_risk":
        return True
    lower_context = message_context.lower()
    if classifications.intent == "appointment" and any(
        term in lower_context
        for term in ["availability", "book", "create", "cancel my", "reschedule my"]
    ):
        return True
    if classifications.intent == "billing" and any(
        term in lower_context
        for term in ["exact price", "my balance"]
    ):
        return True
    if (
        classifications.intent == "billing"
        and "submit" in lower_context
        and "claim" in lower_context
    ):
        return True
    return False


def build_ticket_summary(
    message: str, classifications: Classifications, conflict_reasons: list[str]
) -> str:
    reason = "; ".join(conflict_reasons) if conflict_reasons else "routing criteria met"
    redacted_message = redact_pii(message)
    return f"{classifications.intent} escalation: {redacted_message[:120]} ({reason})"


def prompt_versions() -> dict[str, str]:
    return {
        "support_answer": ANSWER_PROMPT_VERSION,
        "query_rewrite": REWRITE_PROMPT_VERSION,
        "intent_classifier": INTENT_PROMPT_VERSION,
    }


def latest_eval_summary() -> dict | None:
    if not APP_STATE.eval_runs:
        return load_latest_eval_run()
    run = APP_STATE.eval_runs[-1]
    return {
        "eval_run_id": run["eval_run_id"],
        "dataset": run["dataset"],
        "retriever_strategy": run["retriever_strategy"],
        "scores": run["scores"],
        "failure_count": len(run["failures"]),
        "created_at": run["created_at"],
        "dashboard_url": run.get("dashboard_url"),
    }


def record_eval_run(
    dataset: str,
    retriever_strategy: str,
    scores: dict,
    failures: list[dict],
) -> dict:
    run = {
        "eval_run_id": make_id("eval"),
        "dataset": dataset,
        "retriever_strategy": retriever_strategy,
        "scores": scores,
        "failures": failures,
        "failure_count": len(failures),
        "created_at": datetime.now(UTC),
        "dashboard_url": "/eval",
    }
    APP_STATE.eval_runs.append(run)
    persist_eval_run(run)
    return run


def to_public_chunks(chunks: list[RetrievedChunk]) -> list[RetrievedChunk]:
    return chunks
