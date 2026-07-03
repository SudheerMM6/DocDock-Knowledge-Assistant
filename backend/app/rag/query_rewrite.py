PROMPT_VERSION = "query_rewrite_v1"

SYNONYMS = {
    "refund": ["refund", "return", "money back"],
    "locked": ["locked", "login", "access"],
    "billing": ["billing", "payment", "charge"],
    "money back": ["refund", "money back", "guarantee"],
    "gems": ["gems", "currency", "coins"],
    "ban": ["ban", "suspension", "appeal"],
}


def rewrite_query(query: str) -> dict[str, object]:
    lower = query.lower()
    expansions: list[str] = []
    for key, values in SYNONYMS.items():
        if key in lower:
            expansions.extend(values)
    dense_query = " ".join([query, *expansions]).strip()
    keyword_query = dense_query
    return {
        "dense_query": dense_query,
        "keyword_query": keyword_query,
        "prompt_version": PROMPT_VERSION,
    }
