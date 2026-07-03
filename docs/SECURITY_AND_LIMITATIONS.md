# Security and Limitations

## Data Rule

Only fictional synthetic clinic documents are allowed. The repository must not contain real
patients, clinicians, prescriptions, appointments, phone numbers, email addresses, street
addresses, identifiers, or records.

Reserved `example.com` values and `DEMO-*` tokens appear only in tests that prove redaction.

## Input Controls

- Markdown/text allowlist
- One-megabyte upload limit
- Path-bearing filename rejection
- Empty, malformed UTF-8, binary-null, and duplicate-content rejection
- Bounded retrieval `top_k`
- Deterministic prompt-injection phrase classification

## Output Controls

- Answers are selected from retrieved evidence
- Citations must refer to retrieved chunks
- Weak evidence uses the exact fallback
- Clinical-risk and unsupported actions create handoffs
- External model output without a valid retrieved citation is discarded
- Undefined tools fail closed
- No external-send tool exists

## Observability Controls

Raw trace capture is disabled by default. Email, phone, account/order, and synthetic record
patterns are redacted before operational storage.

## Secrets

`.env` and `.env.*` are ignored except `.env.example`. Example credentials are local development
placeholders. CI and the required runtime use no paid API key.

## Known Limitations

- No production authentication or role authorization
- In-memory handoff/tool state in keyless mode
- Small-corpus deterministic embeddings
- Lexical heuristic evaluation
- No OCR or scanned-PDF ingestion
- No rate limiting
- No hosted deployment validation
- Compose configuration not executed during the local audit because Docker was unavailable
- FastAPI startup event emits a deprecation warning and should migrate to lifespan in a future
  maintenance ticket

This project is not a medical device, clinical decision system, record system, or compliance
claim.
