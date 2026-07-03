from app.schemas import RetrievedChunk


def score_confidence(chunks: list[RetrievedChunk], conflict_reasons: list[str]) -> float:
    if not chunks:
        return 0.0
    top = chunks[0]
    lexical_signal = max(chunk.bm25_score for chunk in chunks[:3])
    if lexical_signal <= 0.0:
        return 0.0
    score = max(top.dense_score, top.bm25_score, top.rerank_score)
    if len(chunks) >= 2:
        score += 0.1
    if conflict_reasons:
        score -= 0.45
    return round(max(0.0, min(score, 1.0)), 4)
