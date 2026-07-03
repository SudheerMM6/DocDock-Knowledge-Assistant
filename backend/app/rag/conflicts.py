from __future__ import annotations

from datetime import date, timedelta

from app.schemas import RetrievedChunk


def detect_source_conflicts(chunks: list[RetrievedChunk]) -> list[str]:
    reasons: list[str] = []
    canonical_versions: dict[str, set[str]] = {}
    superseded_versions: set[str] = {
        chunk.metadata.supersedes for chunk in chunks if chunk.metadata.supersedes
    } - {None}
    today = date.today()
    for chunk in chunks:
        metadata = chunk.metadata
        key = metadata.source_type
        canonical_versions.setdefault(key, set()).add(metadata.version)
        if not metadata.is_canonical:
            reasons.append(f"{chunk.citation} is non-canonical")
        if metadata.version in superseded_versions:
            reasons.append(f"{chunk.citation} is superseded")
        if metadata.effective_date > today.isoformat():
            reasons.append(f"{chunk.citation} is not yet effective")
        if metadata.last_reviewed_at:
            try:
                reviewed = date.fromisoformat(metadata.last_reviewed_at)
                if reviewed < today - timedelta(days=365):
                    reasons.append(f"{chunk.citation} is stale")
            except ValueError:
                reasons.append(f"{chunk.citation} has invalid review metadata")
    for source_type, versions in canonical_versions.items():
        if len(versions) > 1:
            reasons.append(f"conflicting versions for {source_type}: {', '.join(sorted(versions))}")
    return reasons
