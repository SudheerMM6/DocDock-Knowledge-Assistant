# RAG Design

## Corpus Control

`data/clinic_docs/manifest.json` is the source list. Canonical seed documents and adversarial
fixtures are separated through the `seed` and `is_canonical` fields. Every included document is
synthetic and identifies DemoCare Clinic as fictional.

## Ingestion

The upload boundary accepts `.md` and `.txt` files up to one million bytes. It rejects path-like
filenames, unsupported types, empty content, invalid UTF-8, binary nulls, oversized input, and
duplicate normalized content.

## Chunking

Markdown headings define sections. Long sections use a 120-word window and 24-word overlap.
Every chunk includes:

- Deterministic chunk ID
- Deterministic parent document ID
- Chunk index
- Section heading
- Citation label
- Source trust metadata
- Embedding provider/model metadata

## Embeddings and Retrieval

The required provider hashes normalized tokens into a stable 96-dimensional vector and normalizes
it. It has no learned semantic representation; its value is deterministic reproducibility.

Retrieval strategies:

- Dense cosine ranking over local vectors
- BM25 sparse ranking
- Reciprocal-rank fused hybrid ranking
- Optional lexical or CrossEncoder reranking

Query rewriting is deterministic in no-key mode. The API returns dense, BM25, fusion, rerank, and
final-rank fields for inspection.

## Grounding

The generator:

1. Rejects missing/low-confidence evidence.
2. Selects query-overlapping sentences from the top retrieved chunks.
3. Ignores synthetic disclaimers as answer content.
4. Adds the actual chunk citation inline.
5. Builds the response citation list only from citations rendered in the answer.

Fallback responses contain no citation.

## Source Trust

Metadata includes owner, type, version, effective date, canonical status, supersession, and review
date. Non-canonical, stale, future-effective, superseded, or conflicting sources reduce
confidence and route to handoff.

## Evaluation

The golden set tests retrieval source hits, citation validity, required phrases, exact fallback,
escalation, injection resistance, and lexical relevance/faithfulness. Model judging is optional
and not required for CI.
