# Retrieval Ablation 001

## Goal

Compare dense, sparse, hybrid, and hybrid-plus-rerank strategies on the same twenty-case
synthetic clinic golden set.

## Method

```powershell
cd backend
python -m app.cli compare-retrievers --dataset golden
```

The deterministic corpus, embedding provider, and query rewriting are held constant. The command
reports citation accuracy, context precision/recall, fallback correctness, escalation
correctness, latency, and external-model cost estimate.

## Observed Local Result

The final 2026-07-03 verifier run produced citation accuracy of `0.35` for dense and `0.45` for sparse,
hybrid, and hybrid-plus-rerank. Context recall followed the same ordering. The lexical reranker
did not improve citation accuracy over hybrid retrieval on this corpus.

Latency values are intentionally omitted because the local sample is small and environment
dependent. No external model cost was incurred in keyless mode.

## Decision

Keep hybrid-plus-rerank available for inspection, but make no quality-superiority claim. Further
tuning is stretch work and must be justified by a new measured ablation.
