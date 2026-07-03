from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field

SearchStrategy = Literal["dense", "sparse", "hybrid", "hybrid_rerank"]
Route = Literal["answered", "fallback", "escalated"]
TicketStatus = Literal["open", "in_progress", "resolved", "closed"]
HandoffStatus = Literal["open", "reviewed", "resolved"]
Rating = Literal["up", "down"]
IssueCategory = Literal[
    "wrong_answer",
    "missing_citation",
    "bad_retrieval",
    "hallucination",
    "should_have_escalated",
    "other",
]


class SourceMetadata(BaseModel):
    source_owner: str = "democare-admin"
    source_type: str = "policy"
    version: str = "v1"
    effective_date: str = "2026-01-01"
    is_canonical: bool = True
    supersedes: str | None = None
    last_reviewed_at: str | None = None


class HealthResponse(BaseModel):
    status: str
    app_env: str
    version: str
    database: str
    vector_index: str
    sparse_index: str
    demo_mode: bool


class DocumentSummary(BaseModel):
    id: str
    title: str
    metadata: SourceMetadata
    chunk_count: int
    indexed_at: datetime


class DocumentsResponse(BaseModel):
    documents: list[DocumentSummary]


class DocumentUploadResponse(BaseModel):
    document_id: str
    chunks_created: int
    indexed_dense: bool
    indexed_sparse: bool
    warnings: list[str] = Field(default_factory=list)


class SearchRequest(BaseModel):
    query: str
    top_k: int = 5
    strategy: SearchStrategy = "hybrid_rerank"
    filters: dict[str, Any] | None = None
    include_scores: bool = True


class RetrievedChunk(BaseModel):
    chunk_id: str
    document_id: str
    text: str
    citation: str
    metadata: SourceMetadata
    chunk_index: int = 0
    section_heading: str | None = None
    embedding_provider: str = "local"
    embedding_model: str = "local-hashing-v1"
    dense_score: float = 0.0
    bm25_score: float = 0.0
    rrf_score: float = 0.0
    rerank_score: float = 0.0
    final_rank: int = 0


class SearchResponse(BaseModel):
    results: list[RetrievedChunk]
    trace_id: str


class ChatRequest(BaseModel):
    session_id: str | None = None
    user_id: str | None = None
    message: str
    top_k: int = 5
    force_no_key_mode: bool = False


class Classifications(BaseModel):
    intent: str
    toxicity: str
    urgency: str
    sentiment: str
    self_harm_or_threat: bool = False


class ChatResponse(BaseModel):
    message_id: str
    answer: str
    citations: list[str]
    confidence: float
    route: Route
    ticket_id: str | None = None
    handoff_id: str | None = None
    classifications: Classifications
    retrieved_chunks: list[RetrievedChunk]
    prompt_versions: dict[str, str]
    fallback_reason: str | None = None
    trace_id: str


class AgentToolCall(BaseModel):
    id: str
    trace_id: str
    tool_name: str
    redacted_arguments: dict[str, Any]
    outcome: str
    created_at: datetime


class HandoffRequest(BaseModel):
    id: str
    status: HandoffStatus
    summary: str
    reason: str
    intent: str
    confidence: float
    trace_id: str
    retrieved_sources: list[str]
    draft_response: str
    created_at: datetime
    updated_at: datetime


class HandoffListResponse(BaseModel):
    handoffs: list[HandoffRequest]


class HandoffUpdateRequest(BaseModel):
    status: HandoffStatus
    reviewer_note: str | None = None


class HandoffResponse(BaseModel):
    handoff: HandoffRequest


class AuditEvent(BaseModel):
    id: str
    handoff_id: str
    trace_id: str
    action: str
    created_at: datetime


class Ticket(BaseModel):
    id: str
    status: TicketStatus
    summary: str
    intent: str
    urgency: str
    confidence: float
    trace_id: str
    created_at: datetime
    updated_at: datetime


class TicketsResponse(BaseModel):
    tickets: list[Ticket]


class TicketUpdateRequest(BaseModel):
    status: TicketStatus
    assignee: str | None = None
    resolution_note: str | None = None


class TicketResponse(BaseModel):
    ticket: Ticket


class FeedbackRequest(BaseModel):
    message_id: str | None = None
    trace_id: str
    rating: Rating
    issue_category: IssueCategory
    correction: str | None = None
    expected_source_ids: list[str] | None = None


class FeedbackRecord(FeedbackRequest):
    id: str
    created_at: datetime


class FeedbackCreateResponse(BaseModel):
    feedback_id: str
    stored: bool


class FeedbackListResponse(BaseModel):
    feedback: list[FeedbackRecord]


class EvalRunRequest(BaseModel):
    dataset: Literal["golden", "mini"] = "mini"
    retriever_strategy: SearchStrategy = "hybrid_rerank"
    limit: int | None = None


class EvalRunSummary(BaseModel):
    eval_run_id: str
    dataset: str
    retriever_strategy: str
    scores: dict[str, float]
    failure_count: int
    created_at: datetime
    dashboard_url: str | None = None


class EvalRunResponse(EvalRunSummary):
    failures: list[dict[str, Any]]


class RetrieverComparisonRequest(BaseModel):
    dataset: Literal["golden", "mini"] = "mini"
    limit: int | None = None


class RetrieverComparisonRow(BaseModel):
    strategy: str
    citation_accuracy: float
    context_precision: float
    context_recall: float
    fallback_correctness: float
    escalation_correctness: float
    latency_ms: float
    estimated_cost: float


class RetrieverComparisonResponse(BaseModel):
    comparison: list[RetrieverComparisonRow]


class MetricsResponse(BaseModel):
    documents: int
    chunks: int
    retrieval_success_rate: float
    fallback_rate: float
    escalation_count: int
    eval_pass_rate: float
    p50_latency_ms: float
    p95_latency_ms: float
    estimated_cost: float
    error_rate: float


class TraceRecord(BaseModel):
    trace_id: str
    route: str | None = None
    created_at: str | None = None
    redacted_user_text: str | None = None
    raw_text_enabled: bool = False
    prompt_versions: dict[str, str] | None = None
    retrieved_chunk_ids: list[str] | None = None
    confidence: float | None = None
    estimated_input_tokens: int | None = None
    estimated_output_tokens: int | None = None
    estimated_cost: float | None = None
    result_count: int | None = None
    route_outcome: str | None = None
    error: str | None = None


class TracesResponse(BaseModel):
    traces: list[TraceRecord]
