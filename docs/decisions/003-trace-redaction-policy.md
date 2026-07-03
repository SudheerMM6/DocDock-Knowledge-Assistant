# Decision 003: Trace Redaction Policy

## Context
Support queries can contain email addresses, account IDs, phone numbers, order IDs, and other sensitive text. Observability must not become a shadow data leak.

## Decision
Logs and traces store redacted user text by default. Raw user text is not sent to Langfuse, OpenTelemetry, or structured logs unless `ENABLE_RAW_TRACE_TEXT=true`.

## Rules
- Redact before logging.
- Redact before tracing.
- Store raw text only in the application data path needed to serve the support workflow.
- Add tests for common PII patterns.
- Include the redaction mode in trace metadata.

## Consequences
Debugging traces are slightly less convenient, but default privacy is safer and more realistic for support workflows.
