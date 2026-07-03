from __future__ import annotations

from app.rag.embeddings import LOCAL_EMBEDDING_PROVIDER


def embed_text(text: str) -> list[float]:
    return LOCAL_EMBEDDING_PROVIDER.embed(text)


def cosine(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b, strict=False))


def dense_scores(query: str, chunks: dict[str, dict]) -> dict[str, float]:
    q = embed_text(query)
    return {chunk_id: cosine(q, chunk["embedding"]) for chunk_id, chunk in chunks.items()}
