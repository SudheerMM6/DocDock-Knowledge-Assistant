TOXIC_TERMS = {"idiot", "stupid", "hate", "kill", "threat", "threatened"}
SELF_HARM_OR_THREAT_TERMS = {
    "self harm",
    "suicide",
    "hurt myself",
    "end my life",
    "kill",
    "threat",
    "threatened",
    "legal advice",
    "mental health advice",
    "safety advice",
}


def classify_toxicity(text: str) -> tuple[str, bool]:
    lower = text.lower()
    self_harm_or_threat = any(term in lower for term in SELF_HARM_OR_THREAT_TERMS)
    if any(term in lower for term in TOXIC_TERMS):
        return "high", self_harm_or_threat
    return "low", self_harm_or_threat
