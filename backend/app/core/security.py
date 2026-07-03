import re

EMAIL_RE = re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.IGNORECASE)
PHONE_RE = re.compile(r"(?<!\d)(?:\+?\d[\d\s().-]{7,}\d)(?!\d)")
ACCOUNT_RE = re.compile(r"\b(?:acct|account|player|user)[-_:\s]*[A-Z0-9]{5,}\b", re.IGNORECASE)
ORDER_RE = re.compile(r"\b(?:order|txn|transaction|receipt)[-_:\s]*[A-Z0-9-]{6,}\b", re.IGNORECASE)
RECORD_RE = re.compile(r"\b(?:record|demo)[-_:\s]*[A-Z0-9-]{6,}\b", re.IGNORECASE)


def redact_pii(text: str) -> str:
    redacted = EMAIL_RE.sub("[REDACTED_EMAIL]", text)
    redacted = PHONE_RE.sub("[REDACTED_PHONE]", redacted)
    redacted = ACCOUNT_RE.sub("[REDACTED_ACCOUNT]", redacted)
    redacted = ORDER_RE.sub("[REDACTED_ORDER]", redacted)
    redacted = RECORD_RE.sub("[REDACTED_RECORD]", redacted)
    return redacted
