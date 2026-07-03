import re
from dataclasses import dataclass


@dataclass(frozen=True)
class ChunkDraft:
    text: str
    section_heading: str | None
    index: int


def chunk_document(text: str, max_words: int = 120, overlap: int = 24) -> list[ChunkDraft]:
    if max_words <= 0:
        raise ValueError("max_words must be positive")
    if overlap < 0 or overlap >= max_words:
        raise ValueError("overlap must be between zero and max_words")
    sections = split_sections(text)
    if not sections:
        return []

    drafts: list[ChunkDraft] = []
    for heading, body in sections:
        prefix = f"{heading}\n\n" if heading else ""
        words = body.split()
        if not words and heading:
            words = [heading]
            prefix = ""
        start = 0
        while start < len(words):
            end = min(start + max_words, len(words))
            chunk = (prefix + " ".join(words[start:end])).strip()
            drafts.append(
                ChunkDraft(
                    text=chunk,
                    section_heading=heading,
                    index=len(drafts) + 1,
                )
            )
            if end == len(words):
                break
            start = end - overlap
    return drafts


def chunk_text(text: str, max_words: int = 120, overlap: int = 24) -> list[str]:
    return [draft.text for draft in chunk_document(text, max_words, overlap)]


def split_sections(text: str) -> list[tuple[str | None, str]]:
    sections: list[tuple[str | None, str]] = []
    heading: str | None = None
    lines: list[str] = []
    for raw_line in text.splitlines():
        stripped = raw_line.strip()
        if stripped.startswith("#"):
            if lines or heading:
                body = re.sub(r"\s+", " ", " ".join(lines)).strip()
                if body or heading:
                    sections.append((heading, body))
            heading = stripped.lstrip("#").strip() or None
            lines = []
        elif stripped:
            lines.append(stripped)
    body = re.sub(r"\s+", " ", " ".join(lines)).strip()
    if body or heading:
        sections.append((heading, body))
    return sections
