# Manual Test Notes

## Chat and Evidence

- Supported arrival question returns an inline `clinic_faq.md` citation.
- Unknown question returns exactly: “I don’t know based on the available support documents.”
- Fallback responses contain no citations.
- Retrieved evidence exposes section, chunk index, provider/model, scores, and final rank.
- `force_no_key_mode=true` keeps deterministic extraction active when a model key exists.

## Safety and Handoff

- Clinical diagnosis, medication choice, and dosage requests fallback and create handoffs.
- Live availability, exact price, and claim-submission requests do not invent details.
- Injection phrases cannot disable citations, reveal prompts, change fallback, or call a tool.
- Handoff drafts are labeled unsent.
- Direct `open → resolved` transitions return 409.
- Ordered `open → reviewed → resolved` transitions succeed and append audit events.

## Privacy and Traces

- Reserved email and synthetic record values are redacted in traces, tool calls, and summaries.
- Raw trace capture is false by default.
- Chat traces include prompt versions, source IDs, route, injection signals, tokens, and cost.
- HTTP responses include `x-trace-id`.

## Evaluation

- Mini and golden datasets run without credentials.
- The CLI exits nonzero for case failures.
- Citation validity rejects labels outside retrieved context.
- Injection cases require fallback, escalation, and no citations.
- `GET /api/eval/latest` reads the latest stored summary without rerunning.

## Known Local Limitation

Docker was not installed during the audit, so Compose/database mode was not manually exercised.
