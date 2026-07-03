# Decision 001: Project Scope

## Context
DocDock Knowledge Assistant is one production-style local project for synthetic clinic document
workflows. It must answer from retrieved evidence, cite sources, detect when it should not answer,
escalate uncertain or risky cases, evaluate quality, and expose safe observability.

## Decision
The project focuses on keyless RAG, evaluation, controlled tools, observability, and human handoff
rather than a broad clinic-management or medical-record feature set.

The RAG stack includes query rewriting, dense retrieval, true BM25 sparse retrieval, reciprocal-rank fusion, reranking, citations, confidence scoring, and fallback behavior. This avoids the common weak pattern of embedding documents once and retrieving by vector similarity only.

The evaluation stack includes a golden set, deterministic checks, ablation comparison, and an
optional model-judge extension point. The observability stack records redacted traces, latency,
cost estimates, prompt versions, retrieval context, tool calls, and outcomes.

## References
- JobsByCulture RAG architecture guide: https://jobsbyculture.com/blog/rag-architecture-guide-2026
- Langfuse observability overview: https://langfuse.com/docs/observability/overview
- Langfuse SDK/OpenTelemetry overview: https://langfuse.com/docs/observability/sdk/overview

## Consequences
The application does not manage medical records, appointments, prescriptions, payments, or
external messages. Those exclusions keep the quality and safety loop inspectable and buildable.
