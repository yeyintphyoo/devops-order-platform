"""Shared OpenTelemetry tracing configuration and context propagation."""

import logging
import os

from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.propagate import extract, inject
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor


def configure_tracing(service_name: str) -> None:
    """Configure OpenTelemetry for the current process."""

    resource = Resource.create(
        {
            "service.name": service_name,
        }
    )

    provider = TracerProvider(resource=resource)

    exporter = OTLPSpanExporter(
        endpoint=os.getenv(
            "OTEL_EXPORTER_OTLP_TRACES_ENDPOINT",
            "http://otel-collector:4318/v1/traces",
        )
    )

    provider.add_span_processor(BatchSpanProcessor(exporter))

    trace.set_tracer_provider(provider)


def inject_trace_context() -> dict[str, str]:
    """Capture the current W3C trace context."""

    carrier: dict[str, str] = {}
    inject(carrier)

    return carrier


def extract_trace_context(carrier: dict[str, str]):
    """Restore W3C trace context."""

    return extract(carrier)


class TraceContextFilter(logging.Filter):
    """Add OpenTelemetry trace and span IDs to Python log records."""

    def filter(self, record: logging.LogRecord) -> bool:
        span_context = trace.get_current_span().get_span_context()

        if span_context.is_valid:
            record.trace_id = format(span_context.trace_id, "032x")
            record.span_id = format(span_context.span_id, "016x")
        else:
            record.trace_id = "0" * 32
            record.span_id = "0" * 16

        return True


def configure_trace_logging() -> None:
    """Add trace and span IDs to application log records."""

    root_logger = logging.getLogger()

    log_format = (
        "%(asctime)s %(levelname)s %(name)s "
        "trace_id=%(trace_id)s "
        "span_id=%(span_id)s "
        "%(message)s"
    )

    formatter = logging.Formatter(log_format)

    for handler in root_logger.handlers:
        handler.addFilter(TraceContextFilter())
        handler.setFormatter(formatter)
