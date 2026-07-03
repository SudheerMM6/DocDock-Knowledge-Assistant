from collections.abc import Iterator
from contextlib import contextmanager

from app.core.tracing import trace_payload

try:
    from opentelemetry import trace
except Exception:  # pragma: no cover - optional dependency
    trace = None


@contextmanager
def span(name: str, **attributes: object) -> Iterator[None]:
    if trace is None:
        yield
        return
    tracer = trace.get_tracer("docdock-knowledge-assistant")
    with tracer.start_as_current_span(name) as active_span:
        for key, value in attributes.items():
            active_span.set_attribute(key, str(value))
        yield

__all__ = ["span", "trace_payload"]
