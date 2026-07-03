from __future__ import annotations

from typing import Any

from app.core.config import settings


def langfuse_enabled() -> bool:
    return bool(settings.langfuse_public_key and settings.langfuse_secret_key)


def publish_trace_event(trace_id: str, event_type: str, payload: dict[str, Any]) -> None:
    if not langfuse_enabled():
        return
    try:
        from langfuse import Langfuse
    except Exception:
        return

    client = Langfuse(
        public_key=settings.langfuse_public_key,
        secret_key=settings.langfuse_secret_key,
        host=settings.langfuse_host,
    )
    trace = client.trace(id=trace_id, name=f"playersupport.{event_type}")
    trace.event(name=event_type, metadata=payload)
    client.flush()
