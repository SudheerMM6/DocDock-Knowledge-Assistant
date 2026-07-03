from __future__ import annotations

from datetime import UTC, datetime
from uuid import uuid4

from app.core.config import settings
from app.core.security import redact_pii


def new_trace_id() -> str:
    return f"trace_{uuid4().hex}"


def trace_payload(user_text: str, **attributes: object) -> dict[str, object]:
    text = user_text if settings.enable_raw_trace_text else redact_pii(user_text)
    return {
        "trace_id": new_trace_id(),
        "user_text": text,
        "raw_text_enabled": settings.enable_raw_trace_text,
        "created_at": datetime.now(UTC).isoformat(),
        **attributes,
    }
