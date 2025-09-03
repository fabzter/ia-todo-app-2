"""
Structured logging configuration for containerized deployment.
Implements OPS-1 requirement for JSON logging to stdout.
"""

import json
import logging
import sys
from datetime import datetime
from typing import Any, Dict


class JSONFormatter(logging.Formatter):
    """Custom JSON formatter for structured logging."""

    def format(self, record: logging.LogRecord) -> str:
        """Format log record as JSON."""
        log_entry: Dict[str, Any] = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
        }

        # Add exception info if present
        if record.exc_info:
            log_entry["exception"] = self.formatException(record.exc_info)

        # Add extra fields if present
        if hasattr(record, "extra_fields"):
            log_entry.update(record.extra_fields)

        # Add request ID if present (for tracing)
        if hasattr(record, "request_id"):
            log_entry["request_id"] = record.request_id

        return json.dumps(log_entry, ensure_ascii=False)


def setup_logging(level: str = "INFO") -> None:
    """
    Configure structured logging for the application.

    Args:
        level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
    """
    # Remove all existing handlers
    root_logger = logging.getLogger()
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)

    # Create console handler with JSON formatter
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(JSONFormatter())

    # Configure root logger
    root_logger.setLevel(getattr(logging, level.upper()))
    root_logger.addHandler(console_handler)

    # Set specific logger levels
    logging.getLogger("uvicorn").setLevel(logging.INFO)
    logging.getLogger("uvicorn.access").setLevel(logging.INFO)
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)

    # Log startup message
    logger = logging.getLogger(__name__)
    logger.info(
        "Structured logging initialized",
        extra={
            "extra_fields": {
                "component": "logging",
                "action": "initialize",
                "level": level,
            }
        },
    )


def get_logger(name: str) -> logging.Logger:
    """
    Get a logger instance with the given name.

    Args:
        name: Logger name (typically __name__)

    Returns:
        Configured logger instance
    """
    return logging.getLogger(name)


def log_request(
    logger: logging.Logger,
    method: str,
    path: str,
    status_code: int,
    duration_ms: float,
    request_id: str = None,
) -> None:
    """
    Log HTTP request information.

    Args:
        logger: Logger instance
        method: HTTP method
        path: Request path
        status_code: HTTP status code
        duration_ms: Request duration in milliseconds
        request_id: Optional request ID for tracing
    """
    extra_fields = {
        "component": "web",
        "action": "request",
        "http_method": method,
        "http_path": path,
        "http_status": status_code,
        "duration_ms": duration_ms,
    }

    extra = {"extra_fields": extra_fields}
    if request_id:
        extra["request_id"] = request_id

    if status_code >= 500:
        logger.error(f"{method} {path} - {status_code}", extra=extra)
    elif status_code >= 400:
        logger.warning(f"{method} {path} - {status_code}", extra=extra)
    else:
        logger.info(f"{method} {path} - {status_code}", extra=extra)


def log_database_operation(
    logger: logging.Logger,
    operation: str,
    table: str,
    duration_ms: float = None,
    record_count: int = None,
) -> None:
    """
    Log database operation information.

    Args:
        logger: Logger instance
        operation: Database operation (SELECT, INSERT, UPDATE, DELETE)
        table: Table name
        duration_ms: Optional operation duration
        record_count: Optional number of records affected
    """
    extra_fields = {
        "component": "database",
        "action": "operation",
        "db_operation": operation,
        "db_table": table,
    }

    if duration_ms is not None:
        extra_fields["duration_ms"] = duration_ms
    if record_count is not None:
        extra_fields["record_count"] = record_count

    logger.info(
        f"Database {operation} on {table}", extra={"extra_fields": extra_fields}
    )


def log_authentication_event(
    logger: logging.Logger,
    event: str,
    user_id: int = None,
    ip_address: str = None,
    success: bool = True,
) -> None:
    """
    Log authentication-related events.

    Args:
        logger: Logger instance
        event: Event type (login, logout, setup, password_reset)
        user_id: Optional user ID
        ip_address: Optional IP address
        success: Whether the event was successful
    """
    extra_fields = {"component": "auth", "action": event, "success": success}

    if user_id is not None:
        extra_fields["user_id"] = user_id
    if ip_address:
        extra_fields["ip_address"] = ip_address

    level = logging.INFO if success else logging.WARNING
    message = f"Authentication {event} {'succeeded' if success else 'failed'}"

    logger.log(level, message, extra={"extra_fields": extra_fields})
