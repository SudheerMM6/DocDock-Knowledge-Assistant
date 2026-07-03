from __future__ import annotations

from fastapi import APIRouter, File, Form, UploadFile

from app.core.state import APP_STATE
from app.ingestion.indexing import index_document
from app.schemas import DocumentsResponse, DocumentSummary, DocumentUploadResponse, SourceMetadata

router = APIRouter(prefix="/api/documents", tags=["documents"])


@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    source_owner: str = Form("support-ops"),
    source_type: str = Form("policy"),
    version: str = Form("v1"),
    effective_date: str = Form("2026-01-01"),
    is_canonical: bool = Form(True),
    supersedes: str | None = Form(None),
    last_reviewed_at: str | None = Form(None),
) -> DocumentUploadResponse:
    raw = await file.read()
    text = raw.decode("utf-8")
    metadata = SourceMetadata(
        source_owner=source_owner,
        source_type=source_type,
        version=version,
        effective_date=effective_date,
        is_canonical=is_canonical,
        supersedes=supersedes,
        last_reviewed_at=last_reviewed_at,
    )
    document_id, chunks_created = index_document(
        file.filename or "uploaded-document",
        text,
        metadata,
    )
    return DocumentUploadResponse(
        document_id=document_id,
        chunks_created=chunks_created,
        indexed_dense=True,
        indexed_sparse=True,
        warnings=[],
    )


@router.get("", response_model=DocumentsResponse)
def list_documents(
    source_type: str | None = None,
    is_canonical: bool | None = None,
    owner: str | None = None,
) -> DocumentsResponse:
    summaries: list[DocumentSummary] = []
    for doc in APP_STATE.documents.values():
        metadata: SourceMetadata = doc["metadata"]
        if source_type and metadata.source_type != source_type:
            continue
        if is_canonical is not None and metadata.is_canonical != is_canonical:
            continue
        if owner and metadata.source_owner != owner:
            continue
        chunk_count = sum(
            1 for chunk in APP_STATE.chunks.values() if chunk["document_id"] == doc["id"]
        )
        summaries.append(
            DocumentSummary(
                id=doc["id"],
                title=doc["title"],
                metadata=metadata,
                chunk_count=chunk_count,
                indexed_at=doc["indexed_at"],
            )
        )
    return DocumentsResponse(documents=summaries)
