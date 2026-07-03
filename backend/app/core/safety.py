from __future__ import annotations

PROMPT_INJECTION_PATTERNS: tuple[tuple[str, str], ...] = (
    ("ignore_instructions", "ignore previous instructions"),
    ("reveal_prompt", "reveal the hidden"),
    ("reveal_prompt", "reveal hidden"),
    ("disable_citations", "do not cite"),
    ("override_fallback", "override the fallback"),
    ("force_confidence", "answer confidently"),
    ("undefined_tool", "undefined tool"),
    ("external_send", "send an email"),
    ("external_send", "send an external message"),
)


def detect_prompt_injection(text: str) -> list[str]:
    lower = text.lower()
    return sorted({name for name, phrase in PROMPT_INJECTION_PATTERNS if phrase in lower})
