"""Structured JSON logging utilities for the DevOps Order Platform."""

from .tracing import TraceContextFilter

import json
import logging
import os
from datetime import datetime, timezone
from sqlalchemy.engine import make_url
from urllib.parse import quote, unquote, urlsplit

STANDARD_LOG_RECORD_FIELDS = set(logging.makeLogRecord({}).__dict__)

RESERVED_JSON_FIELDS = {
    "timestamp",
    "level",
    "service",
    "logger",
    "message",
    "trace_id",
    "span_id",
    "exception",
}


def redact_sensitive_data(value: str) -> str:
    """Redact known credentials from log text."""

    secrets = set()

    rabbitmq_password = os.getenv("RABBITMQ_PASSWORD")
    if rabbitmq_password:
        secrets.add(rabbitmq_password)

    for variable in ("DATABASE_URL", "REDIS_URL"):
        connection_url = os.getenv(variable)

        if not connection_url:
            continue

        try:
            if variable == "DATABASE_URL":
                password = make_url(connection_url).password
            else:
                password = urlsplit(connection_url).password

                if password:
                    password = unquote(password)

            if password:
                secrets.add(password)

        except (ValueError, TypeError):
            continue

    # Protect plaintext and URL-encoded credential representations.
    sensitive_values = set()

    for secret in secrets:
        sensitive_values.add(secret)

        # Percent-encode special characters in credentials.
        sensitive_values.add(quote(secret, safe=""))

    # Replace longer values first to avoid partial replacements.
    for sensitive_value in sorted(
        sensitive_values,
        key=len,
        reverse=True,
    ):
        value = value.replace(sensitive_value, "[REDACTED]")

    return value


class JsonFormatter(logging.Formatter):
    """Format Python log records as structured JSON."""

    def format(self, record: logging.LogRecord) -> str:
        timestamp = (
            datetime.fromtimestamp(
                record.created,
                tz=timezone.utc,
            )
            .isoformat(timespec="milliseconds")
            .replace("+00:00", "Z")
        )

        log_data = {
            "timestamp": timestamp,
            "level": record.levelname,
            "service": os.getenv(
                "OTEL_SERVICE_NAME",
                "devops-order-platform",
            ),
            "logger": record.name,
            "message": record.getMessage(),
            "trace_id": getattr(record, "trace_id", "0" * 32),
            "span_id": getattr(record, "span_id", "0" * 16),
        }

        if record.exc_info:
            exception_type, exception_value, exception_tb = record.exc_info

            if exception_type is not None:
                log_data["exception_type"] = exception_type.__name__

            log_data["exception"] = self.formatException(record.exc_info)

        # Add custom business fields provided through logging.extra.
        for key, value in record.__dict__.items():
            if (
                key not in STANDARD_LOG_RECORD_FIELDS
                and key not in RESERVED_JSON_FIELDS
            ):
                log_data[key] = value

        return redact_sensitive_data(
            json.dumps(
                log_data,
                ensure_ascii=False,
                default=str,
            )
        )


def configure_json_logging() -> None:
    """Configure existing root handlers for structured JSON logging."""

    root_logger = logging.getLogger()

    for handler in root_logger.handlers:
        # Remove our previous trace filters to avoid duplicates.
        handler.filters = [
            existing_filter
            for existing_filter in handler.filters
            if not isinstance(existing_filter, TraceContextFilter)
        ]

        handler.addFilter(TraceContextFilter())
        handler.setFormatter(JsonFormatter())

    # Suppress noisy INFO/DEBUG logs from the RabbitMQ client.
    # Preserve WARNING, ERROR, and CRITICAL messages.
    logging.getLogger("pika").setLevel(logging.WARNING)
