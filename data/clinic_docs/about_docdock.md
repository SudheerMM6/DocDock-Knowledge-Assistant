# About DocDock Knowledge Assistant

> This is synthetic product documentation for the DocDock portfolio demo. It describes the
> demonstration application itself, not a real clinic, medical service, or patient workflow.

## What DocDock does

DocDock Knowledge Assistant is a local-first demonstration that loads synthetic clinic
documents, retrieves relevant passages, and produces document-grounded answers with inline
citations. What this DocDock app does is make those grounded answers, supporting passages, and
safety decisions inspectable in one local interface. The app also exposes deterministic
evaluations, redacted traces, controlled internal tools, and a human review queue for uncertain
or risky requests.

## When evidence is missing

If an answer is not supported strongly enough by the available documents, DocDock returns a safe
fallback instead of inventing information. Risky, conflicting, or unsupported requests can also
create an internal human review item; no message is sent externally.

## Demo boundaries

DocDock uses synthetic data only. It is a portfolio/demo system, not hosted clinic software, not
medical advice, and not suitable for real patient decision-making.
