# Coding Agent Execution Protocol

## Scope

This protocol governs coding-agent execution of the DocDock Knowledge Assistant plan.
DocDock is one project. Evaluation, observability, controlled tools, and human handoff are
internal modules; they must not be split into separate EvalForge or ClinicDesk Agent projects.

The coding agent must execute the plan ticket by ticket. Do not implement multiple tickets in
one pass unless the user explicitly instructs it to do so.

## Ticket Execution Loop

For every ticket:

1. Inspect the existing repository before editing.
2. Restate the ticket goal in three to five bullets.
3. Identify the exact files likely to change.
4. Make the smallest implementation that satisfies the ticket.
5. Add or update tests in the same ticket.
6. Run the test command listed for the ticket.
7. Run related lint, type, and build checks when relevant.
8. Produce a ticket completion report before moving on.

Do not claim that a test or check passed unless its command was actually run and returned a
successful result.

## Ticket Completion Report

Every report must include:

- Files changed
- Behavior added
- Tests added or updated
- Commands run
- Pass/fail result for each command
- Known limitations
- Rollback note
- Whether the ticket is ready to commit

After completing each ticket, stop and wait for review before continuing to the next ticket
unless the user explicitly says to continue automatically. A ticket completion report is not
permission to commit, push, deploy, or change GitHub settings.

## Diff-Size Rule

If a ticket requires changes across more than eight files or more than one architectural layer,
split it into smaller, independently testable subtickets before coding. Document the split and
the dependency order in `PLAN.md`. Do not conceal an oversized change behind generated files,
formatting, or a single broad commit.

## Dependency Rule

Do not add a dependency without documenting:

- Why it is needed
- Why the standard library and existing dependencies are insufficient
- Whether it affects local or hosted deployment
- Whether it changes the security or supply-chain risk
- How the dependency and its failure modes will be tested

Dependency installation and lockfile changes belong to the ticket that justifies them. Optional
hosted integrations must retain a no-key local and CI path.

## Schema Rule

Every database migration must include:

- A forward upgrade path
- A working downgrade path
- A test fixture exercising the new schema
- An explanation of relationships, constraints, and indexes
- A rollback instruction for operators

Keep migrations scoped to one schema concern. Do not combine core content, evaluation, agent
workflow, and operational metrics tables in one migration.

## Mocking Policy

Mock external LLMs, embedding APIs, Supabase, Langfuse, and hosted services in deterministic
tests.

Do not mock internal retrieval, chunking, citation validation, fallback routing, authorization
checks, or handoff state transitions unless the test is specifically a unit test for a narrower
component. Every major workflow must have at least one integration-style test that crosses the
real internal components involved in that workflow.

Mock output must not be presented as a real metric, evaluation result, user outcome, or
production observation.

## Meaningful-Output Rule

Do not create placeholder dashboards, fake metrics, fake evaluation results, fake production
claims, or mock-only tests that do not verify meaningful behavior. Use the term
"production-style" for maturity claims and state limitations explicitly.

Preserve the exact fallback sentence everywhere:
"I don’t know based on the available support documents."

## Security Rule

Treat AI-generated code as untrusted until reviewed. Before a ticket is considered complete:

- Review the diff for unsafe assumptions and unintended scope.
- Run authorization tests for protected behavior.
- Run the configured secret scan, or record that the scanner is unavailable.
- Run practical dependency or vulnerability checks when dependencies changed.
- Confirm logs and traces redact user text unless raw trace capture is explicitly enabled.
- Confirm every chat trace includes prompt version metadata.
- Confirm no real healthcare or personal data entered fixtures, screenshots, logs, or docs.

Do not hide an unavailable security tool behind a passing substitute. Record the limitation in
`docs/failure-log.md`.

## Per-Phase Gate

At the end of every phase, run:

- Backend tests
- Frontend tests
- Backend lint and frontend typecheck where available
- Mock evaluation smoke test where applicable
- Secret scan
- Backend/frontend build checks

Use the repository's declared commands. If a required command is unavailable or not yet
configured, mark the gate as failed or incomplete and record the reason in
`docs/failure-log.md`; do not report it as passing.

The expected command set is:

```powershell
cd backend
pytest
ruff check .
python -m app.cli eval --dataset mini --limit 10 --min-faithfulness 0.8

cd ../frontend
npm run test -- --run
npm run build

cd ..
python scripts/verify_project.py
git diff --check
git status --short
```

Run the configured secret scanner separately. If no scanner is configured, run a bounded
secret-pattern review as a temporary check and record that it is not equivalent to a dedicated
scanner.

## Failure Records

Record failed commands, regressions, missing tools, and unresolved design limitations in
`docs/failure-log.md`. Each entry must state the date, ticket or phase, command, observed
failure, impact, and next action. Never delete or rewrite a failure merely to make a gate appear
green.

## Commit Boundary

A ticket is ready to commit only when its scoped acceptance criteria and required checks pass,
the completion report is accurate, and the diff has been reviewed. Do not commit or push
without explicit user approval.
