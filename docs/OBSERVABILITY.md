# Observability

## Local-First Traces

Each search and chat creates a trace identifier. Chat traces include:

- Redacted user text
- Raw-capture mode flag
- Route and fallback reason
- Prompt versions
- Retrieved chunk IDs
- Source conflict reasons
- Prompt-injection signals
- Confidence
- Estimated input/output tokens and cost
- Latency and errors

HTTP responses include an `x-trace-id` header. The UI and `GET /api/traces` provide local
inspection without requiring an external service.

## Privacy Boundary

User text is redacted before logs, trace payloads, ticket summaries, handoff summaries, reviewer
notes, and tool arguments. Raw trace text is disabled by default through
`ENABLE_RAW_TRACE_TEXT=false`.

The demo corpus contains no real personal or healthcare records. Redaction tests use reserved
`example.com` addresses and explicit synthetic identifiers.

## Prompt Metadata

Every chat trace records the answer, rewrite, and classifier prompt versions. Prompt Markdown
files can be checksummed into optional database records.

## Metrics

The metrics API reports document/chunk counts, retrieval success, fallback rate, handoff count,
latest eval proxy, p50/p95 latency, estimated cost, and error rate. Prometheus-compatible names
use the `docdock_` prefix.

Cost is an estimate based on configured model pricing. Deterministic no-key mode reports zero
external-model cost; this is not a claim that hosting or compute has no cost.

## Optional Exporters

Langfuse and OpenTelemetry hooks are credential-gated. Missing packages or credentials leave the
local trace path intact. No hosted exporter was configured or verified during the MVP audit.
