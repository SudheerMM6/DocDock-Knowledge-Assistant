from __future__ import annotations

import hashlib
import math
import re
from dataclasses import dataclass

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
    "fictional",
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
    "synthetic",
    "the",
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


@dataclass(frozen=True)
class EmbeddingProviderInfo:
    provider: str
    model: str
    dimension: int


class DeterministicHashEmbeddingProvider:
    info = EmbeddingProviderInfo(
        provider="local",
        model="local-hashing-v1",
        dimension=VECTOR_SIZE,
    )

    def embed(self, text: str) -> list[float]:
        vector = [0.0] * self.info.dimension
        for token in tokenize(text):
            digest = hashlib.sha256(token.encode("utf-8")).hexdigest()
            idx = int(digest[:8], 16) % self.info.dimension
            vector[idx] += 1.0
        norm = math.sqrt(sum(value * value for value in vector)) or 1.0
        return [value / norm for value in vector]


LOCAL_EMBEDDING_PROVIDER = DeterministicHashEmbeddingProvider()
