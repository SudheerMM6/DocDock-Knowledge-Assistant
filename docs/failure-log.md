# Failure Log

Use this file to record technical failures, regressions, and design tradeoffs discovered during implementation.

## Entries

### 2026-06-18: Local Verification Dependencies Missing

The initial local verification environment did not have `pytest`, `fastapi`, or frontend node modules installed, and dependency installation was not available in-session. To keep moving, syntax compilation and direct service smoke tests were run with the bundled Python runtime. Full `pytest` and frontend build verification are still expected after installing project dependencies.

### 2026-06-18: Router Imports Block Dependency-Free Smoke Tests

Importing FastAPI routers for smoke tests requires the `fastapi` dependency. Metrics calculation was moved into `app.observability.metrics` so the core metrics payload and Prometheus formatting can be checked without importing the web framework.

### 2026-06-18: Duplicate Refund Escalation Mismatch

The mini eval showed duplicate refund questions were answered with high confidence instead of being escalated. Billing routing now escalates duplicate purchases, chargebacks, disputes, repeated charges, and refund exceptions.

### 2026-06-18: Account Lock Escalation Mismatch

The expanded mini eval showed account lock and recovery questions were answered instead of escalated when retrieval confidence was high. Account lockout, recovery, old-phone, inaccessible-account, and repeated-password-attempt cases now route to escalation.

Follow-up: policy explanation questions about disclosure before verification should be answered from policy rather than escalated. The account escalation rule now excludes disclosure-before-verification explanation requests.

### 2026-06-18: Search Filters Were Documented Before They Were Enforced

The endpoint contract included `filters`, but retrieval initially ignored them. Hybrid retrieval now applies filters against source metadata before dense and BM25 scoring.

### 2026-06-18: Golden Eval Intent Precedence Issues

The full golden set exposed classifier precedence issues: privacy questions were sometimes treated as account access, bug-report wording could be routed as safety, and missing-purchase virtual goods cases could be routed as billing. Intent precedence and explicit escalation rules were tightened. Crash reports that block login now escalate.

### 2026-07-03: Dedicated Secret Scanner Unavailable for P0-0

The documentation-only P0-0 protocol update could not run a dedicated secret scanner because
`gitleaks` is not installed or configured in the current environment. A bounded pattern review
of `AGENTS.md`, `PLAN.md`, `docs/CODING_AGENT_PROTOCOL.md`, and this failure log found no
secret-like values or direct contact identifiers. This fallback is not equivalent to a dedicated
scanner. Add a reviewed secret-scanning command to the repository CI before treating the
per-phase secret-scan gate as complete.

### 2026-07-03: Project Verifier Wording Scan False Positives for P0-0

`python scripts/verify_project.py` completed Python compilation, the seed demo, golden eval,
drift check, retriever ablation, and frontend configuration checks, but exited with code 1 in
the wording scan. Its unbounded two-letter career-document pattern matched integrity hashes and
`riscv64` package names inside the unchanged `frontend/package-lock.json`. The documentation changes were checked
separately with a documentation-scoped wording scan. The overall verifier remains failed; fix
the scanner in a separately reviewed ticket because P0-0 is restricted to planning documents.

### 2026-07-03: Combined PowerShell Documentation Check Parse Failure for P0-0

The first combined documentation-check command did not execute because PowerShell parsed an
encoding-detection string as unterminated. It made no file changes and produced no validation
result. The checks were rerun with an in-memory Node script and separate Git commands to avoid
the PowerShell encoding parser.

The first Node rerun also failed before validation because the terminal transcoded non-ASCII
characters inside the piped regular expression. The final rerun used ASCII-only Unicode escapes
for the encoding and fallback checks.

### 2026-07-03: Initial MVP Preflight Safety Command Parse Failure

The first combined PowerShell repository safety scan did not execute because nested quote
characters in the regular expressions produced a parser error. It made no file changes and
produced no scan result. The scan was rerun with shell-safe expressions before any repository
baseline commit.

### 2026-07-03: System Python Missing Test and Lint Modules

During MVP preflight, `python -m pytest` and `python -m ruff check .` failed because the system
interpreter at `C:\Python313\python.exe` does not contain pytest or Ruff. No installation was
performed. The repository's existing ignored `.deps` environment is used for the rerun.

### 2026-07-03: Frontend Build Invoked from Wrong Directory

The first `npm run build` preflight command was invoked from `backend/` and failed because that
directory has no `package.json`. This did not test the frontend. The command is rerun from
`frontend/`, and only that rerun is treated as frontend build evidence.
