# Technical Walkthrough

## Two-Minute Demonstration

Use `docs/demo-script.md`. The sequence proves source control, grounded answers, fallback, prompt
injection resistance, traceability, deterministic evaluation, and human handoff without a paid
provider.

## Architecture Explanation

DocDock is a React frontend and one FastAPI backend. The backend has explicit ingestion,
retrieval, generation, evaluation, observability, tool, and handoff modules. In-memory state is
the required keyless path; PostgreSQL/pgvector is optional.

## RAG Explanation

Markdown headings become sections. Document and chunk IDs are content-derived. A deterministic
96-dimensional hashing provider supplies stable local vectors. Retrieval combines dense and BM25
rankings with reciprocal-rank fusion. The generator chooses query-overlapping sentences and adds
the actual retrieved chunk label inline.

The key design point is that citation metadata is part of answer correctness: the evaluator
rejects citations not present in retrieved context.

## Evaluation Explanation

The twenty-case golden set checks source hits, citation validity, required phrases, exact
fallback, escalation, and injection resistance. The CLI fails on a case error. Relevance and
faithfulness are lexical heuristics and are not presented as model truth.

## Safety Explanation

The application treats documents as untrusted evidence. Clinical-risk or unsupported live-action
requests cannot produce an automated certainty claim. Injection phrases force fallback and
handoff. Traces, tool arguments, tickets, and handoff summaries pass through redaction.

## Agent and Handoff Explanation

The “agent” is a bounded deterministic workflow with seven named tools. Unknown names fail
closed. There is no external-send or arbitrary-code tool. Risky requests create internal handoffs
with unsent drafts and an audited `open → reviewed → resolved` lifecycle.

## Tradeoffs

- Deterministic hashing is reproducible but less semantic than a learned embedding model.
- Extractive answers are less fluent but make grounding inspectable.
- In-memory handoffs are reliable for a local demo but not durable.
- Optional database models exist, but Docker was unavailable for final local validation.
- The frontend uses a built-bundle smoke test; backend integration tests carry most behavior
  coverage.

## Next Improvements

1. Add server-side authentication and role tests.
2. Add reversible migrations for tool, handoff, and audit persistence.
3. Add rate limiting and upload quotas.
4. Add browser workflow tests.
5. Re-run retrieval ablation before changing reranking.
