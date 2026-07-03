from __future__ import annotations

from app.core.state import APP_STATE
from app.rag.bm25_retriever import bm25_scores
from app.rag.dense_retriever import dense_scores
from app.rag.query_rewrite import rewrite_query
from app.schemas import RetrievedChunk, SearchStrategy


def reciprocal_rank_fusion(ranked_lists: list[list[str]], k: int = 60) -> dict[str, float]:
    scores: dict[str, float] = {}
    for ranked in ranked_lists:
        for rank, chunk_id in enumerate(ranked, start=1):
            scores[chunk_id] = scores.get(chunk_id, 0.0) + 1.0 / (k + rank)
    return scores


def retrieve(
    query: str,
    top_k: int,
    strategy: SearchStrategy,
    filters: dict[str, object] | None = None,
) -> list[RetrievedChunk]:
    rewritten = rewrite_query(query)
    candidate_chunks = apply_filters(APP_STATE.chunks, filters)
    dense = dense_scores(str(rewritten["dense_query"]), candidate_chunks)
    sparse = bm25_scores(str(rewritten["keyword_query"]), candidate_chunks)

    dense_ranked = [
        cid for cid, _ in sorted(dense.items(), key=lambda item: item[1], reverse=True)
    ]
    sparse_ranked = [
        cid for cid, _ in sorted(sparse.items(), key=lambda item: item[1], reverse=True)
    ]
    rrf = reciprocal_rank_fusion([dense_ranked, sparse_ranked])

    if strategy == "dense":
        ordered = dense_ranked
    elif strategy == "sparse":
        ordered = sparse_ranked
    else:
        ordered = [cid for cid, _ in sorted(rrf.items(), key=lambda item: item[1], reverse=True)]

    results = []
    for rank, chunk_id in enumerate(ordered[: max(top_k, 0)], start=1):
        chunk = candidate_chunks[chunk_id]
        results.append(
            RetrievedChunk(
                chunk_id=chunk_id,
                document_id=chunk["document_id"],
                text=chunk["text"],
                citation=chunk["citation"],
                metadata=chunk["metadata"],
                chunk_index=chunk.get("chunk_index", 0),
                section_heading=chunk.get("section_heading"),
                embedding_provider=chunk.get("embedding_provider", "local"),
                embedding_model=chunk.get("embedding_model", "local-hashing-v1"),
                dense_score=round(float(dense.get(chunk_id, 0.0)), 4),
                bm25_score=round(float(sparse.get(chunk_id, 0.0)), 4),
                rrf_score=round(float(rrf.get(chunk_id, 0.0)), 4),
                rerank_score=0.0,
                final_rank=rank,
            )
        )
    return results


def apply_filters(chunks: dict[str, dict], filters: dict[str, object] | None) -> dict[str, dict]:
    if not filters:
        return chunks
    filtered: dict[str, dict] = {}
    for chunk_id, chunk in chunks.items():
        metadata = chunk["metadata"]
        include = True
        for key, value in filters.items():
            if not hasattr(metadata, key):
                include = False
                break
            if getattr(metadata, key) != value:
                include = False
                break
        if include:
            filtered[chunk_id] = chunk
    return filtered
