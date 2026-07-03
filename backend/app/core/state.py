from __future__ import annotations

import hashlib
from datetime import UTC, datetime
from uuid import uuid4

from app.schemas import (
    AgentToolCall,
    AuditEvent,
    FeedbackRecord,
    HandoffRequest,
    SourceMetadata,
    Ticket,
)


def make_id(prefix: str) -> str:
    return f"{prefix}_{uuid4().hex[:12]}"


class AppState:
    def __init__(self) -> None:
        self.documents: dict[str, dict] = {}
        self.chunks: dict[str, dict] = {}
        self.tickets: dict[str, Ticket] = {}
        self.feedback: dict[str, FeedbackRecord] = {}
        self.eval_runs: list[dict] = []
        self.traces: list[dict] = []
        self.agent_tool_calls: list[AgentToolCall] = []
        self.handoffs: dict[str, HandoffRequest] = {}
        self.audit_events: list[AuditEvent] = []
        self.search_count = 0
        self.search_success_count = 0
        self.chat_count = 0
        self.fallback_count = 0
        self.error_count = 0
        self.latencies_ms: list[float] = []
        self.estimated_cost_total = 0.0

    def reset(self) -> None:
        self.__init__()

    def add_document(self, title: str, text: str, metadata: SourceMetadata) -> tuple[str, int]:
        from app.ingestion.chunking import chunk_document
        from app.rag.embeddings import LOCAL_EMBEDDING_PROVIDER

        document_digest = hashlib.sha256(f"{title}\0{text}".encode()).hexdigest()[:12]
        document_id = f"doc_{document_digest}"
        indexed_at = datetime.now(UTC)
        self.documents[document_id] = {
            "id": document_id,
            "title": title,
            "text": text,
            "metadata": metadata,
            "indexed_at": indexed_at,
        }
        chunks = chunk_document(text)
        for draft in chunks:
            chunk_digest = hashlib.sha256(
                f"{document_id}\0{draft.index}\0{draft.text}".encode()
            ).hexdigest()[:12]
            chunk_id = f"chunk_{chunk_digest}"
            citation = f"{title}#chunk-{draft.index}"
            self.chunks[chunk_id] = {
                "id": chunk_id,
                "document_id": document_id,
                "text": draft.text,
                "citation": citation,
                "metadata": metadata,
                "chunk_index": draft.index,
                "section_heading": draft.section_heading,
                "embedding_provider": LOCAL_EMBEDDING_PROVIDER.info.provider,
                "embedding_model": LOCAL_EMBEDDING_PROVIDER.info.model,
                "embedding": LOCAL_EMBEDDING_PROVIDER.embed(draft.text),
            }
        return document_id, len(chunks)


APP_STATE = AppState()
