from __future__ import annotations

from datetime import UTC, datetime
from uuid import uuid4

from app.schemas import FeedbackRecord, SourceMetadata, Ticket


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
        from app.ingestion.chunking import chunk_text
        from app.rag.dense_retriever import embed_text

        document_id = make_id("doc")
        indexed_at = datetime.now(UTC)
        self.documents[document_id] = {
            "id": document_id,
            "title": title,
            "text": text,
            "metadata": metadata,
            "indexed_at": indexed_at,
        }
        chunks = chunk_text(text)
        for idx, chunk in enumerate(chunks, start=1):
            chunk_id = make_id("chunk")
            citation = f"{title}#chunk-{idx}"
            self.chunks[chunk_id] = {
                "id": chunk_id,
                "document_id": document_id,
                "text": chunk,
                "citation": citation,
                "metadata": metadata,
                "embedding": embed_text(chunk),
            }
        return document_id, len(chunks)


APP_STATE = AppState()
