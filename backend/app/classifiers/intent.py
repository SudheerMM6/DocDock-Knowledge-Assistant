PROMPT_VERSION = "intent_classifier_v1"


def classify_intent(text: str) -> str:
    lower = text.lower()
    if any(
        term in lower
        for term in [
            "diagnos",
            "which medication",
            "what medication",
            "choose a medication",
            "dose",
            "dosage",
            "side effect",
            "urgent symptom",
            "emergency",
        ]
    ):
        return "clinical_risk"
    if any(term in lower for term in ["delete", "privacy", "data"]):
        return "privacy"
    if any(
        term in lower
        for term in [
            "appointment",
            "arrive",
            "arrival",
            "late",
            "cancel",
            "reschedule",
            "availability",
            "schedule",
        ]
    ):
        return "appointment"
    if any(
        term in lower
        for term in ["refill", "prescription", "medication authorization"]
    ):
        return "refill"
    if any(
        term in lower
        for term in ["insurance", "coverage", "payment", "price", "cost", "claim", "balance"]
    ):
        return "billing"
    if any(term in lower for term in ["harass", "threat", "abuse", "report"]):
        return "safety_report"
    if any(term in lower for term in ["handoff", "human review", "admin review"]):
        return "admin_handoff"
    return "general_support"
