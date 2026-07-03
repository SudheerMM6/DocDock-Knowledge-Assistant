from __future__ import annotations

import hashlib
import math
import re

VECTOR_SIZE = 96
STOPWORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "but",
    "by",
    "can",
    "clinic",
    "democare",
    "do",
    "document",
    "documents",
    "for",
    "from",
    "how",
    "i",
    "if",
    "in",
    "is",
    "it",
    "me",
    "my",
    "of",
    "on",
    "or",
    "real",
    "the",
    "synthetic",
    "fictional",
    "to",
    "what",
    "when",
    "where",
    "who",
    "why",
    "with",
    "you",
}


def tokenize(text: str) -> list[str]:
    return [token for token in re.findall(r"[a-z0-9']+", text.lower()) if token not in STOPWORDS]


def embed_text(text: str) -> list[float]:
    vector = [0.0] * VECTOR_SIZE
    for token in tokenize(text):
        digest = hashlib.sha256(token.encode("utf-8")).hexdigest()
        idx = int(digest[:8], 16) % VECTOR_SIZE
        vector[idx] += 1.0
    norm = math.sqrt(sum(v * v for v in vector)) or 1.0
    return [v / norm for v in vector]


def cosine(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b, strict=False))


def dense_scores(query: str, chunks: dict[str, dict]) -> dict[str, float]:
    q = embed_text(query)
    return {chunk_id: cosine(q, chunk["embedding"]) for chunk_id, chunk in chunks.items()}
