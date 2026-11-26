"""Unit tests for structured JSON logging."""

import json
import logging

from backend.app.logging_config import JsonFormatter, redact_sensitive_data


def test_redact_rabbitmq_password(monkeypatch):
    monkeypatch.setenv("RABBITMQ_PASSWORD", "rabbit-secret")

    result = redact_sensitive_data("Password: rabbit-secret")

    assert result == "Password: [REDACTED]"


def test_redact_database_password(monkeypatch):
    monkeypatch.setenv(
        "DATABASE_URL",
        "postgresql://app:database-secret@postgres:5432/orders",
    )

    result = redact_sensitive_data("Password: database-secret")

    assert result == "Password: [REDACTED]"


def test_redact_redis_password(monkeypatch):
    monkeypatch.setenv(
        "REDIS_URL",
        "redis://:redis-secret@redis:6379/0",
    )

    result = redact_sensitive_data("Password: redis-secret")

    assert result == "Password: [REDACTED]"


def test_redact_url_encoded_password(monkeypatch):
    monkeypatch.setenv(
        "REDIS_URL",
        "redis://:secret%40password@redis:6379/0",
    )

    result = redact_sensitive_data("Plain: secret@password Encoded: secret%40password")

    assert result == "Plain: [REDACTED] Encoded: [REDACTED]"


def test_redact_invalid_redis_url(monkeypatch):
    monkeypatch.setenv("REDIS_URL", "redis://[invalid")

    result = redact_sensitive_data("Application started")

    assert result == "Application started"


def test_json_formatter_business_fields(monkeypatch):
    monkeypatch.setenv("OTEL_SERVICE_NAME", "order-platform")

    record = logging.LogRecord(
        name="test-logger",
        level=logging.INFO,
        pathname=__file__,
        lineno=1,
        msg="Order created",
        args=(),
        exc_info=None,
    )

    record.order_id = 123
    record.event_type = "order.created"

    result = json.loads(JsonFormatter().format(record))

    assert result["service"] == "order-platform"
    assert result["level"] == "INFO"
    assert result["message"] == "Order created"
    assert result["order_id"] == 123
    assert result["event_type"] == "order.created"
    assert result["trace_id"] == "0" * 32
    assert result["span_id"] == "0" * 16
