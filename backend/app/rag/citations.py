from app.schemas import RetrievedChunk


def citation_list(chunks: list[RetrievedChunk], answer: str | None = None) -> list[str]:
    seen: set[str] = set()
    citations: list[str] = []
    for chunk in chunks:
        if answer is not None and chunk.citation not in answer:
            continue
        if chunk.citation not in seen:
            seen.add(chunk.citation)
            citations.append(chunk.citation)
    return citations
