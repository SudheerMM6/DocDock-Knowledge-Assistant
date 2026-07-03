# Retrieval Ablation 001

## Goal
Compare retrieval strategies on the same golden set.

## Strategies
- Dense retrieval only
- Sparse BM25 retrieval only
- Hybrid retrieval
- Hybrid retrieval + reranking

## Metrics
- Citation accuracy
- Context precision
- Context recall
- Fallback correctness
- Escalation correctness
- Latency
- Estimated cost

## Method
Run `POST /api/eval/compare-retrievers` against the mini or golden dataset. Store the run and compare results in the dashboard.

## Expected Outcome
Hybrid retrieval should improve recall over either retrieval method alone. Reranking should improve citation accuracy and context precision with a measurable latency cost.
