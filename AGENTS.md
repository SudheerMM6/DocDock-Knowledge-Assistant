# Agent Guidelines

## Project Intent
DocDock Knowledge Assistant is one production-style local AI support platform for synthetic clinic documents. Grounded RAG, citations, evaluation, observability, controlled tools, feedback loops, and human handoff are internal modules of this project, not separate EvalForge or ClinicDesk Agent projects.

## Ground Rules
- Keep all documentation technical.
- Do not add career-marketing, self-promotion, or recruiting-oriented language.
- Use the phrase "production-style" for maturity claims.
- Preserve the exact fallback sentence everywhere: "I don’t know based on the available support documents."
- Redact user text before logging or tracing unless raw trace capture is explicitly enabled by configuration.
- Every AI-facing change needs tests, evaluation coverage, or an explicit note in `docs/failure-log.md`.
- Every chat trace must include prompt version metadata.

## Engineering Defaults
- Prefer no-key deterministic behavior first; external LLM calls are optional enhancements.
- Keep API contracts stable and document changes in `PLAN.md`.
- Treat source metadata as part of answer quality, not decoration.
- If retrieved sources are stale, non-canonical, superseded, or conflicting, reduce confidence and route to escalation.

## Coding Agent Execution
- Follow `docs/CODING_AGENT_PROTOCOL.md` before starting any implementation ticket.
- Execute one ticket at a time and stop for review after its completion report unless the user explicitly requests automatic continuation.
- Inspect before editing, keep the diff to the smallest useful implementation, and add meaningful tests in the same ticket.
- Split a ticket before coding if it would touch more than eight files or more than one architectural layer.
- Justify every new dependency and document its deployment, security, and test impact.
- Keep database migrations scoped and reversible, with fixtures, relationship/index explanations, and rollback instructions.
- Run the ticket checks and relevant phase gate; never claim an unrun command passed.
- Record unresolved failures honestly in `docs/failure-log.md`.
- Do not commit, push, deploy, or change GitHub settings without explicit user approval.
