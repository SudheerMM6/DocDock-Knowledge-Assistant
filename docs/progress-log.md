# Progress Log

This log records DocDock Knowledge Assistant implementation checkpoints. It contains executed
commands and observed results, not projected metrics.

## 2026-07-03 — Preflight Started

- Phase: A — make the repository safe and committable.
- Git state: repository initialized on `master`, no `HEAD`, no remotes, and all project files
  untracked.
- Existing architecture: FastAPI backend, React/Vite/TypeScript frontend, deterministic local
  retrieval and generation, PostgreSQL/pgvector support, evaluation CLI, trace APIs, Docker
  Compose, and GitHub Actions workflow.
- Existing checks: `pytest`, Ruff, frontend TypeScript/Vite build, evaluation CLI, drift CLI,
  and `scripts/verify_project.py`.
- Known failures: the verifier wording scan treats a two-letter career-document abbreviation as
  an unbounded substring and matches dependency integrity hashes and `riscv64` names in
  `frontend/package-lock.json`.
- Missing check: the frontend has no test script or test framework configured.
- Safety state: only `.env.example` is expected to be tracked; external model and observability
  credentials remain optional and blank.
- Command failure: the first combined PowerShell safety scan did not execute because nested
  quote characters made the command invalid. It made no changes and will be rerun with
  shell-safe patterns.
- Scope: keyless MVP preflight; no product feature behavior changed.
- Next: rerun safety scans, fix the verifier matcher narrowly, run baseline checks, create the
  safe initial documentation commit, and move implementation to `docdock-flagship-mvp`.

## 2026-07-03 — Preflight Check Results

- `python scripts/verify_project.py`: passed after changing the short banned-wording token to a
  standalone-token match. The verifier still scans `frontend/package-lock.json`; its classifier
  self-check confirms known integrity and `riscv64` examples remain allowed.
- System-Python `python -m pytest`: not run successfully because `C:\Python313\python.exe` does
  not have pytest installed.
- System-Python `python -m ruff check .`: not run successfully because the same interpreter
  does not have Ruff installed.
- First frontend build command: failed because it was accidentally invoked from `backend/`,
  where no `package.json` exists. This is a command-location error, not a frontend build result.
- Existing local dependencies were discovered under `.deps/` and `frontend/node_modules/`; the
  checks will be rerun from the correct locations without installing packages.

## 2026-07-03 — Phase A Baseline Checkpoint

- Phase completed: documentation and repository-safety baseline is ready to commit.
- Files changed by area: agent protocol and plan, failure/progress records, and `.gitignore`.
- Commands run:
  - `python scripts/verify_project.py` — passed.
  - Backend pytest through the bundled Python with existing `.deps/python` on `PYTHONPATH` —
    passed, 23 tests with two FastAPI lifespan deprecation warnings.
  - `.deps/python/bin/ruff.exe check backend` — passed.
  - `npm --prefix frontend run build` — passed.
  - `git diff --check` — passed, with the known limitation that all files were still untracked.
  - Shell-safe repository scan — no likely secrets; only `.env.example` exists.
- Failed/skipped details:
  - The first local-dependency rerun assumed `.deps/python/python.exe` existed; it does not.
    The successful rerun used the bundled Python plus the existing dependency directory.
  - No frontend test script exists yet.
  - No dedicated secret scanner is installed; a bounded repository scan was used.
- Data review: reserved `example.com` addresses and synthetic account/order tokens appear only
  in redaction tests and the current evaluation fixture. They are synthetic test values, not
  personal data, and will be replaced or reclassified during the clinic-corpus migration.
- Safety: no `.env` file, key, token, real healthcare record, or real contact data was found.
- Scope: Phase A/keyless MVP; no product runtime behavior changed in the baseline commit.
- Next phase: create `HEAD`, switch to `docdock-flagship-mvp`, commit the narrow verifier fix,
  then migrate the runtime corpus and product identity in tested slices.

## 2026-07-03 — Synthetic Clinic Corpus Ticket

- Goal: add the DocDock clinic source set without changing the running prototype yet.
- Files changed: seven files in `data/clinic_docs/`, one corpus manifest, and this progress entry.
- Behavior added: five canonical seed candidates and two non-canonical evaluation-only fixtures.
- Tests/checks:
  - Manifest parsed and referenced all seven files — passed.
  - Seed classification asserted five canonical and two evaluation-only files — passed.
  - Every Markdown fixture contained an explicit synthetic label — passed.
  - Email, phone, and street-address pattern scan — passed with no matches.
  - Existing backend suite — passed, 23 tests with two existing deprecation warnings.
  - `git diff --check` — passed.
- Limitations: runtime seeding still uses the old support corpus until the next ticket.
- Rollback: remove `data/clinic_docs/`; no application state or contract depends on it yet.
- Commit readiness: ready.

## 2026-07-03 — Clinic Runtime and Golden-Set Migration

- Goal: seed only canonical clinic sources, classify clinic intents, enforce risky-action fallback,
  and replace the player-support golden set.
- Files changed: ingestion seed, intent classifier, chat routing, safety/redaction helpers,
  deterministic tokenizer, API integration tests, eval JSONL, and seed demo.
- Behavior added:
  - Manifest-validated seeding loads five canonical documents and excludes two adversarial files.
  - Clinical-risk and unsupported appointment/payment actions escalate with the exact fallback.
  - Prompt-injection phrases force fallback and escalation.
  - Synthetic record tokens are redacted in tickets and traces.
- Initial failures: two redaction tests and six golden cases failed. Root causes were an unhandled
  synthetic record token, generic corpus boilerplate inflating lexical confidence, literal-only
  unsupported-action matching, and missing injection classification. Ruff also reported two
  long lines and the seed script's path-bootstrap imports.
- Final commands:
  - Backend pytest — passed, 24 tests with two existing lifespan deprecation warnings.
  - Golden drift check — passed with zero failures.
  - Ruff over `backend` and `scripts` — passed.
  - `python scripts/seed_demo.py` — passed with five documents and a keyless mini eval.
- Limitations: answer extraction remains sentence-based; deterministic chunk identifiers and
  structured agent tools are separate tickets.
- Rollback: restore the old seed path, classifier rules, and golden JSONL together.
- Commit readiness: ready.

## 2026-07-03 — Validated Local Document Upload

- Goal: provide a meaningful keyless ingestion boundary for Markdown and UTF-8 text.
- Files changed: upload API, local text extractor, ingestion integration tests, and this log.
- Behavior added: filename/path validation, one-megabyte limit, supported-extension check,
  UTF-8 and binary validation, empty-text rejection, content hashing, and duplicate rejection.
- Tests added: valid Markdown indexing plus empty, unsupported, malformed, oversized, duplicate,
  and path-bearing filename cases.
- Commands:
  - Focused ingestion tests — passed, 7 tests.
  - Full backend suite — passed, 31 tests.
  - Initial Ruff run — failed on two lines over 100 characters; both were wrapped.
  - Final Ruff rerun — passed.
- Limitations: MVP supports `.md` and `.txt`; PDF/OCR is intentionally deferred. Duplicate
  detection is process-local in no-database mode.
- Rollback: restore direct UTF-8 decoding in the endpoint and remove the focused test module.
- Commit readiness: ready.

## 2026-07-03 — Deterministic RAG Core

- Goal: make chunk and embedding behavior stable, inspectable, and citation-aware.
- Files changed by behavior: section-aware chunker, in-memory index state, local embedding
  provider, dense/BM25/rerank imports, retrieved-chunk schema, hybrid response mapping, RAG tests,
  and golden source references.
- Behavior added: deterministic document/chunk IDs, preserved section headings and chunk indexes,
  explicit local provider/model/dimension metadata, and additive retrieval response fields.
- Tests added: embedding stability, provider version, heading/index preservation, bounded overlap,
  stable seeded IDs, and exposed chunk metadata.
- Initial checks: focused tests and full 36-test suite passed; drift failed because the golden set
  still referenced pre-section chunk numbers. A moved tokenizer import also broke collection
  through the reranker on the next run.
- Final checks:
  - Full backend suite — passed, 36 tests.
  - Golden drift — passed with zero failures.
  - Ruff — passed.
  - `git diff --check` — passed.
- Limitations: database hydration uses defaults for the new additive chunk fields; complete
  persistence is deferred because the required MVP path is in-memory and keyless.
- Rollback: restore the word-window chunk list and hashing helper in `dense_retriever.py`, then
  restore the earlier golden chunk references.
- Commit readiness: ready. The ten behavior/test files are committed separately from this
  progress entry to honor the diff-size boundary.

## 2026-07-03 — Grounded Inline Citations

- Goal: make no-key answers quote relevant evidence and report only citations actually used.
- Files changed: generator, citation filter, chat response assembly, versioned answer prompt,
  backend integration/unit tests, and this log.
- Behavior added: query-overlap sentence selection, disclaimer filtering, inline citation labels,
  citation-list derivation from answer text, and DocDock-specific optional-model instructions.
- Initial failure: the focused extractive test used singular `refund` while evidence used plural
  `refunds`, producing a conservative fallback. Generator-local plural normalization fixed the
  evidence match without changing retrieval scoring.
- Final checks:
  - Full backend suite — passed, 37 tests.
  - Golden drift — passed with zero failures.
  - Ruff — passed.
- Limitations: extractive output is intentionally concise and may be less conversational than an
  external model; this is the honest keyless tradeoff.
- Rollback: restore first-sentence extraction, the v1 prompt, and unfiltered citation listing.
- Commit readiness: ready.

## 2026-07-03 — Deterministic Evaluation Gate

- Goal: make the keyless eval runner catch source, citation, content, fallback, escalation, and
  prompt-injection regressions with understandable reasons.
- Files changed: deterministic evaluator, drift thresholds, CLI exit policy, golden case
  criteria, focused eval tests, synthetic failure examples, and this log.
- Behavior added: citation-to-retrieval validation, required-phrase scoring, injection-resistance
  scoring, strict thresholds, and nonzero CLI exit when any case fails.
- Tests added: golden schema/ID validation, invented citation rejection, missing phrase failure,
  and safe injection fallback scoring.
- Commands:
  - Focused eval tests — passed, 3 tests.
  - Full backend suite — passed, 40 tests.
  - Keyless mini eval — passed with zero case failures.
  - Golden drift gate — passed with zero case failures or metric regressions.
  - Ruff — passed.
- Limitations: heuristic relevance/faithfulness remains lexical and is documented as such; no
  model judge is required or represented as authoritative.
- Rollback: remove the added deterministic metrics and restore the prior CLI exit condition.
- Commit readiness: ready.

## 2026-07-03 — Controlled Agent Tool Registry

- Goal: define the complete agent capability boundary without adding model autonomy or external
  side effects.
- Files changed: typed tool registry, tool-call schema/state, focused tests, and this log.
- Behavior added: exactly seven allowlisted tools, undefined-tool rejection, side-effect labels,
  recursive argument redaction, and in-memory audit records linked to a trace.
- Tests:
  - Exact allowlist and absence of send tools — passed.
  - Undefined external-send tool rejection — passed.
  - Email and synthetic-record redaction in tool arguments — passed.
  - Full backend suite — passed, 43 tests.
  - Ruff — passed.
- Limitations: this ticket defines and audits tools but does not yet execute the handoff workflow.
- Rollback: remove `app/agent`, its schema/state collection, and focused tests.
- Commit readiness: ready.

## 2026-07-03 — Human Handoff Workflow

- Goal: connect risky chat routing to a bounded, reviewable human handoff without external sends.
- Files changed: handoff service/API, chat integration, in-memory state/schemas, FastAPI router,
  integration tests, and this log.
- Behavior added: redacted handoff summaries, retrieved-source linkage, unsent deterministic
  drafts, audit events, all seven controlled tool records, list/filter API, and strict
  `open → reviewed → resolved` transitions.
- Compatibility: existing ticket creation and ticket APIs remain available; chat adds an optional
  `handoff_id`.
- Tests:
  - Risky question creates handoff, audit event, and all expected tool-call records — passed.
  - Invalid direct resolution returns 409; ordered review/resolution succeeds — passed.
  - Open-status filtering — passed.
  - Full backend suite — passed, 46 tests.
  - Golden drift — passed with zero failures.
  - Ruff — passed.
- Limitations: handoffs are in-memory in required keyless mode and are not sent externally.
- Rollback: remove the handoff router/service and optional chat field; ticket behavior remains.
- Commit readiness: ready.

## 2026-07-03 — Full-Stack Handoff and Evidence UI

- Goal: expose the working handoff queue and richer retrieval evidence in the existing React app.
- Files changed by UI ticket: app shell, chat console, handoff panel, API client/types, styles,
  HTML title, package metadata, lockfile identity, and zero-dependency build-smoke test.
- Behavior added: DocDock branding, clinic starter question, handoff identifiers, section and
  embedding metadata, refreshable handoff cards, unsent draft labeling, and valid review/resolve
  controls.
- Dependency decision: no dependency was added. Node's built-in test runner inspects the actual
  production bundle for required workflow labels and handoff endpoint wiring.
- Initial failure: `node --test tests/*.test.mjs` did not expand the glob on Windows. The script
  now passes the test directory to Node.
- Final checks:
  - `npm --prefix frontend run build` — passed.
  - `npm --prefix frontend test` — passed, one build-smoke test.
  - `git diff --check` — passed.
- Limitations: the build-smoke test verifies bundled workflow wiring, while backend integration
  tests remain the behavioral evidence for transitions and safety.
- Rollback: remove the handoff panel and client methods, then restore the previous app title.
- Commit readiness: ready. The ten frontend files are committed separately from this log entry.

## 2026-07-03 — Runtime Identity and Local Configuration

- Goal: remove PlayerSupport identifiers from the running DocDock API, CLI, metrics, source
  defaults, and local database configuration without changing endpoint shapes.
- Files changed: FastAPI app metadata, CLI description, Prometheus names, settings/schema
  defaults, API contract test, `.env.example`, Compose configuration, and this log.
- Behavior added: `docdock_*` metrics, DocDock local database defaults, and synthetic clinic
  source ownership.
- Commands:
  - Full backend suite — passed, 46 tests.
  - Ruff — passed.
  - `python scripts/verify_project.py` — passed.
  - `docker compose config --quiet` — not run; Docker is not installed in this environment.
    PowerShell retained the previous process exit code after the command-not-found error, so that
    value is not treated as a pass.
- Limitations: Compose syntax remains unverified by Docker until the final audit can run in an
  environment with Docker.
- Rollback: restore previous local identifiers consistently across settings, Compose, metrics,
  and their contract assertion.
- Commit readiness: ready with the Compose limitation recorded.

## 2026-07-03 — Legacy Fixture Removal

- Goal: preserve one-project scope by removing the obsolete player-support corpus after the
  manifest-driven clinic migration was stable.
- Files changed: twelve five-line legacy fixtures, split across two commits, plus this log.
- Behavior: no runtime change; the seed path already used only `data/clinic_docs/manifest.json`.
- Checks:
  - API and evaluation integration subset after the first removal — passed, 20 tests.
  - Full verifier after complete removal — passed.
- Safety: no clinic fixture or evaluation data was deleted.
- Rollback: restore the removed files from the prototype baseline commit; runtime will still
  ignore them unless the seed path is also reverted.
- Commit readiness: ready.

## 2026-07-03 — Runtime Identifier Follow-Up

- Goal: remove the four remaining legacy identifiers from executable configuration and optional
  observability hooks.
- Files changed: Alembic fallback URL, query-rewrite prompt, OpenTelemetry tracer name, optional
  Langfuse trace name, and this log.
- Checks: backend suite passed with 46 tests; Ruff passed; full verifier passed.
- No API contract, dependency, external credential, or hosted service behavior was added.
- Rollback: restore the four string values together.
- Commit readiness: ready.

## 2026-07-03 — README, Architecture, and RAG Documentation

- Goal: provide a technically reviewable, claim-bounded guide to the implemented keyless MVP.
- Files changed: README, project status plan, architecture design, RAG design, master-plan
  reconciliation, and this log.
- Documentation distinguishes implemented, optional, deferred, and unimplemented behavior; it
  includes the prominent synthetic-system disclaimer and exact fallback.
- Checks:
  - Required README section scan — passed.
  - Legacy product-term scan for this documentation slice — passed with no matches.
  - Full verifier — passed.
  - `git diff --check` — passed.
- Limitations are explicit: no hosted deployment, production auth, OCR, durable handoffs, or
  Docker verification claim.
- Rollback: restore the prior README and remove the three new design documents; runtime is
  unaffected.
- Commit readiness: ready.

## 2026-07-03 — Agent, Eval, Observability, Security, and Deployment Docs

- Goal: document operational boundaries and verification methods without implying hosted or
  clinical use.
- Files changed: five focused technical documents and this log.
- Coverage: tool allowlist, handoff states, deterministic eval methodology, trace privacy,
  metrics meaning, data/secrets rules, known limitations, local setup, and optional deployment
  prerequisites.
- Claims: Docker, hosted exporters, hosted deployment, production auth, and compliance are
  explicitly unverified or unimplemented.
- Initial check: the exact disclaimer scan failed because Markdown wrapping split the required
  sentence across two quoted lines. The README now renders the exact sentence on one line.
- Final checks: verifier passed, documentation wording scan passed, exact disclaimer scan passed,
  and diff check passed.
- Rollback: remove the five documents; no runtime behavior is affected.
- Commit readiness: ready.

## 2026-07-03 — Repository Audit and CI Gates

- Goal: enforce keyless safety and frontend checks in CI without adding a dependency.
- Files changed: standard-library repository auditor, verifier integration, CI workflow, and this
  log.
- Audit coverage: committed `.env` files, strong secret patterns, non-reserved email domains,
  phone/address patterns, fake count/compliance/uptime/testimonial claims, synthetic corpus
  labels, exact runtime fallback, exact README disclaimer, and legacy corpus absence.
- CI changes: `npm ci`, production build, Node build-smoke test, existing backend/eval gates, and
  the repository audit.
- Initial audit failures: broad phone matching classified dates/ports as phone values, generic
  secret assignment matching classified code variables as literals, and the empty local legacy
  directory was mistaken for tracked data. Rules were narrowed to structured phone forms,
  quoted secret literals, and Git-tracked legacy paths without excluding a file category.
- First staged run: backend tests and frontend build/test passed, but the auditor and wording
  verifier flagged literal corruption markers inside the auditor source itself. Those markers
  are now constructed by code point so the detection remains active without self-matching.
- Final checks: auditor passed; full verifier passed; backend suite passed with 46 tests;
  frontend build and built-bundle test passed; staged diff check passed. Workflow indentation and
  commands were reviewed, but no standalone YAML linter is configured.
- Rollback: remove the audit invocation and script; existing verifier behavior remains.
- Commit readiness: ready.

## 2026-07-03 — Clinic Query Rewrite Cleanup

- Goal: remove the last player-commerce aliases from active retrieval behavior.
- Files changed: deterministic query rewrite map, retrieval/generator unit fixtures, and this log.
- Behavior: appointment, arrival, refill, insurance, payment, and handoff terms now expand into
  clinic-document vocabulary.
- Checks: backend suite passed with 46 tests; golden drift passed with zero failures; Ruff passed;
  backend app/test legacy-term scan passed with no matches.
- Historical failure/progress entries remain unchanged as implementation audit history.
- Rollback: restore the prior synonym map and matching unit fixtures.
- Commit readiness: ready.

## 2026-07-03 — Technical Walkthrough and Status Cleanup

- Goal: replace obsolete prototype walkthroughs and status lists with DocDock-specific,
  evidence-backed material.
- Files changed: scope ADR, demo script, manual test notes, measured ablation note, TODO,
  technical walkthrough, and this log.
- The ablation document records that reranking did not improve citation accuracy over hybrid
  retrieval; it makes no superiority claim.
- The walkthrough covers architecture, RAG, evals, safety, tools/handoff, tradeoffs, and next
  improvements.
- Checks: required-document scan passed; legacy active-doc scan passed; verifier passed; repository
  audit passed; diff check passed.
- Rollback: restore the prior documents from the baseline; runtime is unaffected.
- Commit readiness: ready.

## 2026-07-03 — FastAPI Lifespan Maintenance

- Goal: remove the deprecated startup-event warning without changing startup behavior.
- Files changed: FastAPI application lifecycle, limitation list, and this log.
- Behavior preserved: optional database hydration, synthetic seeding, and prompt registration run
  once at application startup.
- Checks: full backend suite passed with 46 tests and no warnings; Ruff passed.
- Rollback: restore the startup event handler and limitation note.
- Commit readiness: ready.

## 2026-07-03 — Rendered UI Audit and Mobile Overflow Fix

- Goal: verify the local rendered app and correct responsive overflow found during QA.
- Browser path: the in-app Browser connected, but its DOM snapshot API failed because the
  runtime lacked `incrementalAriaSnapshot`. Bundled Playwright also lacked its Chromium binary,
  so the approved fallback used existing local Chrome in an isolated headless context.
- Rendered checks:
  - Page title/heading and nonblank desktop layout — passed.
  - Supported appointment question returned two inline retrieved citations — passed.
  - Injection question returned the exact fallback, no citations, and an escalated handoff —
    passed.
  - Handoff UI created an unsent draft and both review/resolve clicks reached the API — passed.
  - Console after reload — passed with no errors or warnings.
- Finding: the 390-pixel viewport had horizontal overflow from long handoff tokens and the
  operations button row. CSS now allows grid items and panels to shrink, wraps long tokens, and
  wraps mobile header/button rows.
- Checks after fix: frontend build passed; built-bundle test passed; 390-pixel viewport reported
  equal client/scroll widths with no horizontal overflow; final mobile console was clean; handoff
  status rendered as resolved.
- Rollback: remove the responsive `min-width`, wrapping, and mobile flex rules.
- Commit readiness: ready.

## 2026-07-03 - Final and Fresh-Clone Audit

- Goal: prove the finished keyless MVP from both the working tree and a fresh local clone before
  reporting it ready for review.
- Working-tree checks:
  - Backend suite - passed, 46 tests.
  - Ruff - passed.
  - Mini and golden evaluations - passed with zero case failures.
  - Golden drift gate - passed with zero regressions.
  - Frontend production build - passed.
  - Frontend built-bundle test - passed, 1 test.
  - Repository safety audit - passed across 143 tracked files and 135 scanned text files.
  - Full project verifier - passed, including compilation, seeding, golden eval, drift, ablation,
    frontend configuration, wording, and repository audit.
  - `git diff --check` - passed.
- One final-audit wrapper invocation incorrectly supplied evaluation file paths to a CLI that
  accepts the names `mini` and `golden`. All three commands rejected the invalid arguments as
  designed. They were rerun with the documented CLI contract and passed.
- Fresh-clone checks:
  - Cloned the current local branch into an isolated temporary directory.
  - Installed only the existing backend requirements into a temporary virtual environment.
  - `npm ci` installed the lockfile-defined frontend tree and reported zero vulnerabilities.
  - Backend suite - passed, 46 tests; Ruff - passed.
  - Mini eval - passed with zero failures.
  - Frontend build and built-bundle test - passed.
  - Repository audit and full project verifier - passed.
  - Fresh clone ended with a clean Git status.
- Rendered workflow checks used local API and frontend servers: supported grounded answer,
  inline citations, exact fallback, prompt-injection escalation, handoff draft, review, resolve,
  clean console, and 390-pixel no-overflow behavior all passed.
- Environment limitations:
  - Docker is not installed, so Compose configuration and container startup were not run.
  - No dedicated `gitleaks` binary or standalone YAML linter is installed; the checked-in
    standard-library safety audit and manual workflow review were used instead.
  - The in-app Browser DOM snapshot API was unavailable and bundled Playwright had no Chromium
    binary. Existing local Chrome in an isolated headless context completed rendered QA without
    installing a browser dependency.
- Scope limitations remain explicit: production authentication, durable handoff/tool storage,
  OCR, hosted deployment, and external-model comparisons are deferred.
- Safety result: no committed secret, real `.env`, token, personal contact data, healthcare data,
  fake production metric, or fake evaluation result was found by the repository audit.
- Git result: local branch only; no remote is configured and no push or deployment was attempted.
- Rollback: this checkpoint changes documentation only; revert it without affecting runtime.
- Commit readiness: ready after the final documentation-only checks.

## 2026-07-03 - Completion Revalidation

- Goal: re-audit the finished repository against the complete keyless MVP objective using the
  current worktree as authoritative evidence.
- Repository evidence:
  - Branch `docdock-flagship-mvp` contained 25 incremental commits and had a clean status.
  - No Git remote was configured; no push, deployment, account, or GitHub setting change occurred.
  - Required corpus, ingestion, RAG, chat, trace, eval, tool, handoff, UI, CI, safety-audit, and
    technical-documentation areas were present.
- Complete gate results:
  - Pytest collection found 46 tests across ingestion, RAG, API contracts, privacy/retrieval,
    evaluation, tool-registry, and handoff workflows.
  - Backend tests passed, 46 tests; Ruff passed.
  - Mini and golden evaluations passed with zero case failures.
  - Golden drift passed with zero regressions.
  - Frontend TypeScript/Vite production build passed.
  - Frontend built-bundle test passed, 1 test.
  - Full project verifier and repository safety audit passed.
  - Repository audit scanned 143 tracked files and 135 text files with zero failures.
  - `git diff --check` passed.
- Live-process evidence:
  - Uvicorn and Vite started with the documented local commands.
  - API health and frontend root returned HTTP 200.
  - A supported arrival question returned route `answered`, two citations, and both citations
    appeared inline in the answer.
  - Unsupported live-availability and prompt-injection questions returned the exact fallback.
  - The injection response used route `escalated`, returned zero citations, and created a handoff.
  - A live trace kept raw capture disabled, redacted a reserved example email and synthetic record
    token, included retrieved chunk IDs, and included support-answer, query-rewrite, and
    intent-classifier prompt versions.
  - Both local servers were shut down after the smoke test.
- Audit-wrapper notes:
  - Two PowerShell commands containing the fallback's typographic apostrophe failed to parse
    before making requests. A Python HTTP check compared the response with the runtime constant
    and passed exactly.
  - An initial Python one-liner also failed PowerShell parsing because of nested quoting; the
    corrected wrapper ran successfully. These were audit-command issues, not product failures.
- No runtime, dependency, schema, corpus, evaluation, or application configuration change was
  needed.
- Known limitations remain unchanged: Docker/Compose is unverified in this environment,
  handoffs are in-memory without optional database mode, production authorization is not
  implemented, and hosted/external providers are optional and untested.
- Rollback: remove this documentation-only revalidation entry; runtime is unaffected.
- Commit readiness: ready after documentation, safety-audit, and Git checks.

## 2026-07-03 - GitHub Actions Drift-Gate Alignment

- Goal: fix the first published GitHub Actions failure without reducing evaluation thresholds,
  deleting cases, changing runtime behavior, or rewriting history.
- Root cause: CI ran the strict drift thresholds against the first 10 golden cases through
  `--dataset mini --limit 10`. That smoke subset deterministically scores `0.9181` faithfulness,
  below the drift minimum of `0.95`. The drift implementation defaults to the complete 20-case
  golden dataset, and the README, evaluation plan, demo instructions, verifier, and prior local
  audits all use that full dataset; it scores `0.9591`.
- Files changed:
  - `.github/workflows/ci.yml`: run the drift gate against `golden` and include the repository's
    actual default branch in automatic push triggers.
  - `README.md`: add a factual project-status table and explain the mini smoke versus golden
    regression roles.
  - `docs/EVAL_PLAN.md`: record the same dataset and threshold ownership.
  - `docs/progress-log.md`: this completion report.
- Behavior added: CI now keeps the fast mini evaluation with its explicit `0.8` smoke floor and
  separately applies the unchanged strict drift thresholds to the full golden baseline.
- Commands run:
  - `python -m pytest backend` - passed, 46 tests.
  - `ruff check backend scripts` - passed.
  - `python -m app.cli eval --dataset mini --limit 10 --min-faithfulness 0.8` - passed.
  - `python -m app.cli eval --dataset golden` - passed.
  - `python -m app.cli drift-check --dataset golden` - passed with zero regressions.
  - `npm --prefix frontend run build` - passed.
  - `npm --prefix frontend test` - passed, 1 test.
  - `python scripts/verify_project.py` - passed.
  - `python scripts/audit_repository.py` - passed.
  - `git diff --check` - passed.
- Known limitation: GitHub Actions cannot confirm the corrected workflow until this local commit
  is pushed with explicit approval. The previous remote run remains failed by design.
- Rollback: restore the mini drift command and prior documentation; this would reintroduce the
  known deterministic threshold mismatch.
- Commit readiness: ready after final documentation-only safety and diff checks.

## 2026-07-03 - Cited DocDock Demo Source

- Goal: answer product-orientation questions from an explicit source without weakening grounded
  generation, citations, fallback routing, prompt-injection handling, or evaluation thresholds.
- Files changed: one synthetic About DocDock document, corpus manifest, manifest-driven seed
  ownership, query-rewrite vocabulary/version, API contract tests, README corpus summary, and
  this report.
- Behavior added: questions such as "What is DocDock Knowledge Assistant?" retrieve the
  `about_docdock.md` demo source and return inline citations. The source is labeled synthetic
  product documentation and explicitly states that it is not a clinic document or medical
  software.
- Tests added or updated: cited About DocDock API contract, six-document seed/metrics contracts,
  and explicit zero-citation assertion for unsupported fallback.
- Commands run:
  - Focused API and RAG tests - passed, 23 tests.
  - Golden evaluation - passed with zero failures and `0.9592` faithfulness.
  - Golden drift gate - passed with zero regressions and unchanged thresholds.
  - Repository safety audit - passed.
  - `git diff --check` - passed.
- Known limitation: rendered first-run guidance and debug disclosure are handled in the separate
  frontend subticket.
- Rollback: remove the about source/manifest entry, restore the previous query-rewrite version,
  and restore five-document contract expectations.
- Commit readiness: ready.

## 2026-07-03 - Product-Question Source Scoping

- Goal: prevent generic clinic passages from appearing beside the About DocDock citation for
  explicit product-orientation questions.
- Initial test result: the first expanded "What does this app do?" contract failed because
  reranking selected generic clinic sentences containing words such as "does." After the source
  text was clarified, the answer cited About DocDock but still appended an unrelated clinic
  citation; the strict source assertion correctly failed again.
- Files changed: product-orientation query classifier/version, chat search filter, About DocDock
  wording, API contract coverage, and this report.
- Behavior added: a bounded list of explicit About DocDock phrasings searches only canonical
  `demo_about` chunks. Other queries continue through the normal clinic retrieval path.
- Tests: all 18 API contract tests passed after the fix; focused Ruff and `git diff --check`
  passed.
- Known limitation: this is deterministic phrase classification for the keyless demo, not a
  general semantic product-intent model.
- Rollback: remove the product-orientation filter and restore the previous query-rewrite version.
- Commit readiness: ready.

## 2026-07-03 - Demo Clarity and Debug Disclosure

- Goal: make the first-run demo understandable to non-engineers while preserving citations,
  exact fallback behavior, evidence inspection, traceability, evaluations, and human handoff.
- Files changed: chat workspace component, shared styles, frontend bundle/disclosure tests, exact
  product-question API phrasing coverage, and this report.
- Behavior added:
  - First-run synthetic-system guidance and four clickable example questions.
  - Empty question state with a disabled submit action, clearer loading/error copy, and a more
    readable answer surface.
  - Friendly route labels and an explicit unsent human-review note.
  - A no-citation explanation for weak-evidence fallback instead of an empty citations section.
  - Trace, ticket, handoff, and confidence data inside collapsed Advanced details.
  - Retrieved Evidence retained inside a collapsed debug disclosure.
- Tests added or updated:
  - The exact "What's DocDock?" phrasing joins the cited product-question API contract.
  - The production-bundle test covers first-run copy, examples, no-citation copy, and debug labels.
  - A source-structure test verifies engineering identifiers stay inside a closed-by-default
    disclosure and evidence uses a separate debug disclosure.
- Rendered browser verification:
  - Page identity, first-run heading, four examples, empty input, disabled submit, and default
    collapsed evidence passed.
  - Clicking the About DocDock example populated the input and produced a grounded answer with
    only `about_docdock.md#chunk-2`.
  - Advanced details was hidden by default, opened on request, and exposed Confidence and Trace
    ID.
  - An unsupported tournament question produced the exact fallback, zero citation items, the
    no-citation explanation, and the friendly human-review note.
  - Default viewport reported no horizontal overflow; console error/warning checks were empty.
- Browser limitations:
  - The in-app semantic snapshot API was unavailable.
  - Screenshot capture tiled the rendered viewport; visual inspection used a single repeated tile
    plus targeted DOM state checks.
  - The requested mobile viewport override did not alter the page-reported viewport, so a distinct
    mobile screenshot is not claimed. Existing responsive CSS remains covered by TypeScript/Vite
    compilation and prior mobile QA.
- Complete checks:
  - Backend suite - passed, 47 tests.
  - Ruff - passed.
  - Mini and golden evaluations - passed with zero failures.
  - Golden drift - passed with zero regressions and `0.9592` faithfulness.
  - Frontend build - passed; frontend tests - passed, 2 tests.
  - Full verifier, repository safety audit, and `git diff --check` - passed.
- Known limitation: reopening a new response preserves the user's current native disclosure
  state; the initial/default state remains collapsed.
- Rollback: restore the prior chat component/styles/tests; source-backed answer behavior remains.
- Commit readiness: ready after final documentation-only checks.
