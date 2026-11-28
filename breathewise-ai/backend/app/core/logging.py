"""Structured logging with automatic secret and PII redaction."""

import logging
import re
from typing import Any

_REDACTION_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"(Bearer\s+)[A-Za-z0-9\-._~+/]+=*", re.IGNORECASE), r"\1[REDACTED]"),
    (re.compile(r"(AIza[0-9A-Za-z\-_]{20,})"), "[REDACTED_GOOGLE_KEY]"),
    (
        re.compile(
            r'((?:api[_-]?key|token|secret|password|authorization)["\']?\s*[:=]\s*["\']?)([^\s"\',}]+)',
            re.IGNORECASE,
        ),
        r"\1[REDACTED]",
    ),
)


def redact_sensitive_text(message: str) -> str:
    """Redact API keys, bearer tokens, and secrets from log strings."""
    result = message
    for pattern, replacement in _REDACTION_PATTERNS:
        result = pattern.sub(replacement, result)
    return result


class SensitiveDataFilter(logging.Filter):
    """Logging filter that scrubs secrets and bearer tokens before emission."""

    def filter(self, record: logging.LogRecord) -> bool:
        if isinstance(record.msg, str):
            record.msg = redact_sensitive_text(record.msg)
        if record.args:
            if isinstance(record.args, dict):
                record.args = {
                    k: redact_sensitive_text(str(v)) if isinstance(v, str) else v
                    for k, v in record.args.items()
                }
            elif isinstance(record.args, tuple):
                record.args = tuple(
                    redact_sensitive_text(str(a)) if isinstance(a, str) else a
                    for a in record.args
                )
        return True


def configure_logging(level: int = logging.INFO) -> None:
    """Configure application logger with redaction filter."""
    root_logger = logging.getLogger("breathewise")
    root_logger.setLevel(level)
    if not root_logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            fmt="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
            datefmt="%Y-%m-%dT%H:%M:%SZ",
        )
        handler.setFormatter(formatter)
        handler.addFilter(SensitiveDataFilter())
        root_logger.addHandler(handler)


def get_logger(name: str) -> logging.Logger:
    """Return a child logger under the breathewise namespace."""
    configure_logging()
    return logging.getLogger(f"breathewise.{name}")


def safe_log_extra(**kwargs: Any) -> dict[str, Any]:
    """Return a sanitized metadata dictionary safe for logging."""
    blocked_keys = {"api_key", "token", "secret", "password", "authorization"}
    return {
        k: ("[REDACTED]" if k.lower() in blocked_keys else v)
        for k, v in kwargs.items()
    }
