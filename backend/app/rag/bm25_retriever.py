from __future__ import annotations

from app.rag.dense_retriever import tokenize

try:
    from rank_bm25 import BM25Okapi
except Exception:  # pragma: no cover - fallback keeps no-install mode usable
    BM25Okapi = None


def bm25_scores(query: str, chunks: dict[str, dict]) -> dict[str, float]:
    chunk_ids = list(chunks)
    corpus = [tokenize(chunks[chunk_id]["text"]) for chunk_id in chunk_ids]
    query_tokens = tokenize(query)
    if not chunk_ids or not query_tokens:
        return {}
    if BM25Okapi is not None:
        model = BM25Okapi(corpus)
        raw_scores = model.get_scores(query_tokens)
        max_score = max(raw_scores) if len(raw_scores) else 0.0
        return {
            chunk_id: float(score / max_score) if max_score else 0.0
            for chunk_id, score in zip(chunk_ids, raw_scores, strict=False)
        }
    return _fallback_scores(query_tokens, chunk_ids, corpus)


def _fallback_scores(
    query_tokens: list[str],
    chunk_ids: list[str],
    corpus: list[list[str]],
) -> dict[str, float]:
    scores: dict[str, float] = {}
    query_set = set(query_tokens)
    for chunk_id, tokens in zip(chunk_ids, corpus, strict=False):
        token_set = set(tokens)
        scores[chunk_id] = len(query_set & token_set) / max(len(query_set), 1)
    return scores
