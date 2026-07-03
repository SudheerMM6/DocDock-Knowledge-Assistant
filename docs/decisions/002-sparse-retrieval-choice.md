# Decision 002: Sparse Retrieval Choice

## Context
The plan needs sparse retrieval. PostgreSQL full-text search ranking is useful, but it is not automatically true BM25. Calling it BM25 would be misleading.

## Decision
Use `rank_bm25` over indexed chunks for true local BM25 in v1.

## Tradeoff
`rank_bm25` is simple, inspectable, and correct for a local corpus. It rebuilds an in-memory sparse index from persisted chunks, which is acceptable for the sample support corpus.

For larger corpora, the planned upgrade path is OpenSearch, Elasticsearch, Vespa, or another sparse retrieval service that supports production-scale indexing and scoring.

## References
- `rank_bm25`: https://github.com/dorianbrown/rank_bm25
- PostgreSQL text search ranking: https://www.postgresql.org/docs/current/textsearch-controls.html
