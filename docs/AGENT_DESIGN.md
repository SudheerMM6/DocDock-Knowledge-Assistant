# Controlled Agent and Handoff Design

## Design Goal

DocDock uses a deterministic workflow, not an autonomous model loop. Tool names, effects, and
audit behavior are fixed in code. No endpoint accepts an arbitrary tool name for execution.

## Allowlist

The only registered tools are:

- `search_uploaded_documents`
- `classify_user_intent`
- `create_handoff_request`
- `summarize_conversation_for_admin`
- `retrieve_document_sources`
- `create_admin_review_item`
- `log_agent_decision`

There is no external-send, code-execution, database-mutation, appointment-change, prescription,
claim, or payment tool.

## Workflow

```text
classify request
  -> record classification tool call
  -> retrieve documents
  -> record search tool call
  -> evaluate trust, confidence, risk, and injection signals
  -> answer with citations
     OR exact fallback + handoff
```

Handoff creation records internal tool calls for request creation, redacted summarization, source
collection, review-item creation, and final decision logging.

## Handoff State

Allowed transitions:

```text
open -> reviewed -> resolved
```

Direct `open -> resolved`, backward transitions, and transitions after resolution fail with a
conflict response. Every successful transition creates an audit event.

Draft responses are internal and explicitly labeled unsent. The system contains no delivery
mechanism and does not represent a draft as human approval.

## Privacy

Tool arguments, handoff summaries, reviewer notes, and audit details pass through the same
redaction boundary used by traces. Tool audit records link to trace IDs, not raw identities.

## Testing

Integration tests verify:

- The registry contains exactly seven tools
- An undefined send tool fails closed
- Tool arguments are redacted
- A risky request creates a handoff and all expected audit records
- Invalid transitions fail
- Ordered transitions succeed
- No external action exists
