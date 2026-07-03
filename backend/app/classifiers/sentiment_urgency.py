def classify_sentiment_urgency(text: str) -> tuple[str, str]:
    lower = text.lower()
    urgency = "normal"
    if any(term in lower for term in ["urgent", "locked out", "cannot login", "charged twice"]):
        urgency = "high"
    sentiment = (
        "negative"
        if any(term in lower for term in ["angry", "upset", "frustrated"])
        else "neutral"
    )
    return sentiment, urgency
