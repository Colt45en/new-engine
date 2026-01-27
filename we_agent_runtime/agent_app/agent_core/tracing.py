from __future__ import annotations
import os
from contextlib import contextmanager
from typing import Dict, Iterator, Optional
from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter


def init_tracing(service_name: str = "agent_app") -> None:
    """Init a minimal, local-first tracing setup (console exporter by default)."""
    resource = Resource.create({"service.name": service_name})
    provider = TracerProvider(resource=resource)
    trace.set_tracer_provider(provider)
    provider.add_span_processor(BatchSpanProcessor(ConsoleSpanExporter()))
    endpoint: str | None = os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT")
    if endpoint:
        provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter(endpoint=endpoint)))


def get_tracer(name: str = "agent_app"):
    return trace.get_tracer(name)


@contextmanager
def span(name: str, attrs: Optional[Dict[str, object]] = None) -> Iterator[object]:
    tracer = get_tracer()
    with tracer.start_as_current_span(name) as s:
        if attrs:
            for k, v in attrs.items():
                s.set_attribute(k, v)
        yield s
