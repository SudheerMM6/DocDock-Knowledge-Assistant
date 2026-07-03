# Architecture

## Boundaries

DocDock is a modular monorepo, not a microservice system. The React frontend calls one FastAPI
application. The backend owns ingestion, retrieval, grounding, evaluation, tracing, controlled
tools, and handoff.

## Request Flow

```text
question
  -> redact for operational telemetry
  -> classify intent and injection signals
  -> rewrite query deterministically
  -> dense + BM25 retrieval
  -> reciprocal-rank fusion and optional lightweight rerank
  -> source trust and confidence checks
  -> relevant extractive evidence sentences
  -> inline citations
  -> answer OR exact fallback
  -> optional handoff and audited tool records
  -> prompt-versioned trace
```

## Storage Modes

The required mode uses process-local state so setup and CI need no service or credential.
Documents, chunks, messages, eval runs, feedback, tickets, traces, tool calls, and handoffs are
represented in memory.

Optional database mode uses SQLAlchemy/Alembic and PostgreSQL/pgvector for the prototype entities
already modeled. The newer handoff and tool records intentionally remain in-memory until their
separate migration tickets define upgrade, downgrade, indexes, fixtures, and rollback.

## Frontend

The React workspace provides:

- Chat input and route state
- Inline citations and retrieved evidence
- Retrieval scores and embedding metadata
- Metrics and eval controls
- Trace/debug views
- Human handoff review controls

It performs no retrieval, safety, or authorization decision locally.

## External Integrations

External model generation, Langfuse, and OpenTelemetry are optional adapters. Import failures,
missing credentials, or provider errors cannot remove the deterministic keyless path.

## Failure Handling

- Unsupported upload: typed 4xx response
- Weak evidence: exact fallback
- Risk or prompt injection: fallback plus handoff
- Undefined tool: fail closed
- Optional model failure or uncited output: deterministic extractive path
- Stale/non-canonical/conflicting source: reduced confidence and escalation
- Eval regression: nonzero CLI/drift result
