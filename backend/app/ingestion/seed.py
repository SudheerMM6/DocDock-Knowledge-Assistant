from __future__ import annotations

import json
from pathlib import Path

from app.core.state import APP_STATE
from app.ingestion.indexing import index_document
from app.ingestion.loaders import load_text_file
from app.schemas import SourceMetadata

PROJECT_ROOT = Path(__file__).resolve().parents[3]
CLINIC_DOCS_DIR = PROJECT_ROOT / "data" / "clinic_docs"
CLINIC_MANIFEST_PATH = CLINIC_DOCS_DIR / "manifest.json"


def seed_sample_documents_if_empty() -> int:
    if APP_STATE.documents:
        return 0
    if not CLINIC_MANIFEST_PATH.exists():
        return 0

    manifest = load_corpus_manifest()
    count = 0
    for entry in manifest["documents"]:
        if not entry["seed"]:
            continue
        path = CLINIC_DOCS_DIR / entry["path"]
        metadata = SourceMetadata(
            source_owner=entry.get("source_owner", "democare-admin"),
            source_type=entry["source_type"],
            version=entry["version"],
            effective_date="2026-01-01",
            is_canonical=entry["is_canonical"],
            supersedes=None,
            last_reviewed_at="2026-07-03",
        )
        _title, text = load_text_file(path)
        index_document(path.name, text, metadata)
        count += 1
    return count


def load_corpus_manifest() -> dict:
    manifest = json.loads(CLINIC_MANIFEST_PATH.read_text(encoding="utf-8"))
    documents = manifest.get("documents")
    if not isinstance(documents, list) or not documents:
        raise ValueError("clinic corpus manifest must contain documents")
    for entry in documents:
        required = {"path", "source_type", "version", "is_canonical", "seed"}
        missing = required - set(entry)
        if missing:
            raise ValueError(f"clinic corpus entry is missing: {sorted(missing)}")
        path = CLINIC_DOCS_DIR / entry["path"]
        if path.parent != CLINIC_DOCS_DIR or not path.is_file():
            raise ValueError(f"clinic corpus path is invalid: {entry['path']}")
    return manifest
