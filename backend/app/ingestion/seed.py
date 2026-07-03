from __future__ import annotations

from pathlib import Path

from app.core.state import APP_STATE
from app.ingestion.indexing import index_document
from app.ingestion.loaders import load_text_file
from app.schemas import SourceMetadata

PROJECT_ROOT = Path(__file__).resolve().parents[3]
SUPPORT_DOCS_DIR = PROJECT_ROOT / "data" / "support_docs"


def seed_sample_documents_if_empty() -> int:
    if APP_STATE.documents:
        return 0
    if not SUPPORT_DOCS_DIR.exists():
        return 0

    metadata = SourceMetadata(
        source_owner="support-ops",
        source_type="policy",
        version="v1",
        effective_date="2026-01-01",
        is_canonical=True,
        supersedes=None,
        last_reviewed_at="2026-06-18",
    )
    count = 0
    for path in sorted(SUPPORT_DOCS_DIR.glob("*.md")):
        _title, text = load_text_file(path)
        index_document(path.name, text, metadata)
        count += 1
    return count
