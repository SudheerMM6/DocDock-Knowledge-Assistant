from functools import lru_cache

from app.core.config import settings
from app.rag.dense_retriever import tokenize
from app.schemas import RetrievedChunk


def rerank(query: str, chunks: list[RetrievedChunk]) -> list[RetrievedChunk]:
    cross_encoder = get_cross_encoder()
    if cross_encoder is not None and chunks:
        pairs = [(query, chunk.text) for chunk in chunks]
        scores = cross_encoder.predict(pairs)
        for chunk, score in zip(chunks, scores, strict=False):
            chunk.rerank_score = round(float(score), 4)
        ordered = sorted(chunks, key=lambda item: item.rerank_score, reverse=True)
        for rank, chunk in enumerate(ordered, start=1):
            chunk.final_rank = rank
        return ordered

    query_tokens = set(tokenize(query))
    scored: list[RetrievedChunk] = []
    for chunk in chunks:
        chunk_tokens = set(tokenize(chunk.text))
        overlap = len(query_tokens & chunk_tokens) / max(len(query_tokens), 1)
        chunk.rerank_score = round((overlap * 0.7) + (chunk.rrf_score * 0.3), 4)
        scored.append(chunk)
    ordered = sorted(scored, key=lambda item: item.rerank_score, reverse=True)
    for rank, chunk in enumerate(ordered, start=1):
        chunk.final_rank = rank
    return ordered


@lru_cache
def get_cross_encoder() -> object | None:
    if settings.demo_mode or settings.reranker_model == "lexical-cross-encoder-lite-v1":
        return None
    try:
        from sentence_transformers import CrossEncoder
    except Exception:
        return None
    try:
        return CrossEncoder(settings.reranker_model)
    except Exception:
        return None
