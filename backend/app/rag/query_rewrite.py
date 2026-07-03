PROMPT_VERSION = "query_rewrite_v3"

SYNONYMS = {
    "docdock": ["knowledge assistant", "local-first", "synthetic clinic documents"],
    "this app": ["docdock", "knowledge assistant", "synthetic clinic documents"],
    "appointment": ["appointment", "schedule", "visit"],
    "arrive": ["arrival", "check-in", "late"],
    "refill": ["refill", "renewal", "prescription"],
    "insurance": ["insurance", "coverage", "plan"],
    "payment": ["payment", "balance", "cost"],
    "human review": ["handoff", "review", "administrator"],
}


def is_product_orientation_query(query: str) -> bool:
    normalized = " ".join(query.lower().split())
    return any(
        phrase in normalized
        for phrase in (
            "what is docdock",
            "what's docdock",
            "what does docdock do",
            "what does this app do",
            "about docdock",
        )
    )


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
