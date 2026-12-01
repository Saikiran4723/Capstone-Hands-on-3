import logging
from datetime import datetime, timezone

import structlog


def redact_sensitive_fields(logger, name, event_dict):
	"""Redact sensitive field values before JSON rendering."""
	sensitive_fields = {"password", "token", "api_key", "authorization", "secret"}
	
	for key in list(event_dict.keys()):
		if key.lower() in sensitive_fields:
			event_dict[key] = "***"
	
	return event_dict


def configure_logging() -> None:
	"""Configure structlog to integrate with Python logging and output JSON."""
	structlog.configure(
		processors=[
			structlog.contextvars.merge_contextvars,
			structlog.processors.add_log_level,
			structlog.processors.TimeStamper(fmt="iso"),
			redact_sensitive_fields,
			structlog.processors.JSONRenderer(),
		],
		context_class=dict,
		logger_factory=structlog.PrintLoggerFactory(),
		cache_logger_on_first_use=True,
	)
	
	# Configure standard Python logging to avoid duplicate handlers
	logging.basicConfig(
		level=logging.INFO,
		handlers=[logging.StreamHandler()],
		format="%(message)s",  # structlog handles formatting
	)


def get_logger(name: str = __name__) -> structlog.BoundLogger:
	"""Get a structlog logger."""
	return structlog.get_logger(name)


