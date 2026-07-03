# Decision 001: Project Scope

## Context
PlayerSupport AI Copilot is a production-style local project focused on AI support workflows. The core system must answer player support questions from source documents, cite evidence, detect when it should not answer, escalate uncertain cases, evaluate quality, and expose observability.

## Decision
The project focuses on hybrid RAG, evaluation, and observability rather than a broad CRM feature set.

The RAG stack includes query rewriting, dense retrieval, true BM25 sparse retrieval, reciprocal-rank fusion, reranking, citations, confidence scoring, and fallback behavior. This avoids the common weak pattern of embedding documents once and retrieving by vector similarity only.

The evaluation stack includes a golden set, deterministic checks, ablation comparison, and an LLM-as-judge extension point. The observability stack records traces, latency, cost, prompt versions, retrieval context, and outcomes.

## References
- JobsByCulture RAG architecture guide: https://jobsbyculture.com/blog/rag-architecture-guide-2026
- Langfuse observability overview: https://langfuse.com/docs/observability/overview
- Langfuse SDK/OpenTelemetry overview: https://langfuse.com/docs/observability/sdk/overview

## Consequences
The platform has fewer customer-service workflow features than a full helpdesk, but the AI system quality loop is much deeper. This matches the technical objective of demonstrating grounded support automation.
