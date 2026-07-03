# Decision 004: Verifier Wording Classification

## Context

The repository wording check rejects career-marketing language. Its shortest banned token was
previously matched as an arbitrary substring, which incorrectly classified npm package names
such as `riscv64` and base64 integrity values in `frontend/package-lock.json`.

## Decision

Keep scanning lockfiles and all other supported text files. Match the short career-document
abbreviation only when it appears as a standalone token bounded by non-alphanumeric characters.
Continue matching the longer banned phrases normally.

The verifier contains classifier examples for the observed package-name and integrity-value
cases. It exits unsuccessfully if either known-safe example is classified as banned.

## Security and Quality Effect

This is not a path exclusion and does not skip lockfiles. It narrows one wording rule to the
meaning it was intended to detect while preserving scans of documentation, source files,
fixtures, environment examples, workflows, and dependency metadata.

## Rollback

Revert the standalone-token expression only if a replacement classifier handles dependency
metadata without reintroducing arbitrary-substring false positives.
