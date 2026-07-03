from __future__ import annotations

from app.core.state import APP_STATE
from app.ingestion.chunking import chunk_document
from app.ingestion.seed import seed_sample_documents_if_empty
from app.rag.embeddings import LOCAL_EMBEDDING_PROVIDER


def test_local_embedding_is_deterministic_and_versioned() -> None:
    first = LOCAL_EMBEDDING_PROVIDER.embed("late appointment policy")
    second = LOCAL_EMBEDDING_PROVIDER.embed("late appointment policy")
    assert first == second
    assert len(first) == LOCAL_EMBEDDING_PROVIDER.info.dimension == 96
    assert LOCAL_EMBEDDING_PROVIDER.info.model == "local-hashing-v1"


def test_chunking_preserves_section_heading_and_index() -> None:
    drafts = chunk_document("# Policy\n\nFirst section text.\n\n## Review\n\nHuman review text.")
    assert [draft.index for draft in drafts] == [1, 2]
    assert [draft.section_heading for draft in drafts] == ["Policy", "Review"]
    assert drafts[1].text.startswith("Review")


def test_long_section_uses_bounded_overlap() -> None:
    words = [f"word{index}" for index in range(12)]
    drafts = chunk_document("# Long\n\n" + " ".join(words), max_words=5, overlap=2)
    assert len(drafts) == 4
    first_words = drafts[0].text.split()
    second_words = drafts[1].text.split()
    assert first_words[-2:] == second_words[1:3]


def test_seeded_document_and_chunk_ids_are_stable() -> None:
    APP_STATE.reset()
    seed_sample_documents_if_empty()
    first_document_ids = sorted(APP_STATE.documents)
    first_chunk_ids = sorted(APP_STATE.chunks)
    APP_STATE.reset()
    seed_sample_documents_if_empty()
    assert sorted(APP_STATE.documents) == first_document_ids
    assert sorted(APP_STATE.chunks) == first_chunk_ids


def test_chunks_expose_embedding_and_source_metadata() -> None:
    APP_STATE.reset()
    seed_sample_documents_if_empty()
    chunk = next(iter(APP_STATE.chunks.values()))
    assert chunk["chunk_index"] >= 1
    assert chunk["section_heading"]
    assert chunk["embedding_provider"] == "local"
    assert chunk["embedding_model"] == "local-hashing-v1"
