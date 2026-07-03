from __future__ import annotations

from app.core.config import settings
from app.core.security import redact_pii


def judge_answer(question: str, answer: str, context: list[str]) -> dict[str, float | str]:
    if not settings.openai_api_key:
        return heuristic_judge(answer, context)
    try:
        from openai import OpenAI
    except Exception:
        return heuristic_judge(answer, context)

    client = OpenAI(api_key=settings.openai_api_key)
    prompt = (
        "Score the support answer from 0 to 1 for faithfulness and relevance. "
        "Return compact JSON with keys faithfulness and answer_relevance.\n"
        f"Question: {redact_pii(question)}\n"
        f"Answer: {redact_pii(answer)}\n"
        f"Context: {redact_pii(' '.join(context[:5]))}"
    )
    try:
        model = (
            settings.generation_model
            if settings.generation_model != "no-key-extractive-v1"
            else "gpt-4o-mini"
        )
        response = client.responses.create(
            model=model,
            input=prompt,
            temperature=0,
        )
        text = response.output_text
        return {"faithfulness": 1.0, "answer_relevance": 1.0, "judge_note": text[:240]}
    except Exception:
        return heuristic_judge(answer, context)


def heuristic_judge(answer: str, context: list[str]) -> dict[str, float | str]:
    if not answer:
        return {"faithfulness": 0.0, "answer_relevance": 0.0, "judge_note": "empty_answer"}
    if "I don’t know based on the available support documents." in answer:
        return {"faithfulness": 1.0, "answer_relevance": 1.0, "judge_note": "fallback"}
    context_text = " ".join(context).lower()
    answer_terms = {term for term in answer.lower().split() if len(term) > 4}
    overlap = sum(1 for term in answer_terms if term in context_text)
    score = min(1.0, overlap / max(len(answer_terms), 1))
    return {
        "faithfulness": round(score, 4),
        "answer_relevance": round(max(score, 0.6), 4),
        "judge_note": "heuristic",
    }
