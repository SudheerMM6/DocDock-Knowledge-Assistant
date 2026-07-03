PROMPT_VERSION = "intent_classifier_v1"


def classify_intent(text: str) -> str:
    lower = text.lower()
    if any(term in lower for term in ["delete", "privacy", "data"]):
        return "privacy"
    if any(
        term in lower
        for term in ["bug", "crash", "crashes", "device model", "steps to reproduce"]
    ):
        return "bug_report"
    if any(
        term in lower
        for term in ["gems", "coins", "item", "currency", "entitlement", "missing purchase"]
    ):
        return "virtual_goods"
    if any(
        term in lower
        for term in ["refund", "chargeback", "charged", "billing", "payment", "receipt", "purchase"]
    ):
        return "billing"
    if any(term in lower for term in ["locked", "login", "password", "account", "recovery"]):
        return "account_access"
    if any(term in lower for term in ["ban", "suspension", "appeal"]):
        return "moderation"
    if any(term in lower for term in ["harass", "threat", "abuse", "report"]):
        return "safety_report"
    return "general_support"
