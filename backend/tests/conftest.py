"""Shared configuration for application unit tests."""

import os

# Disable OpenTelemetry SDK tracing during unit tests.
os.environ["OTEL_SDK_DISABLED"] = "true"
