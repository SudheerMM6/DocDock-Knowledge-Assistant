def estimate_tokens(text: str) -> int:
    return max(1, len(text.split()))


def estimate_cost(input_tokens: int = 0, output_tokens: int = 0) -> float:
    # No-key mode has no external model cost. Keep the shape ready for provider pricing.
    return round((input_tokens + output_tokens) * 0.0, 6)
