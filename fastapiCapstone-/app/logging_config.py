import logging


def configure_logging() -> None:
	"""Configure Python logging with INFO as default level and named loggers."""
	logging.basicConfig(
		level=logging.INFO,
		format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
	)


def get_logger(name: str) -> logging.Logger:
	"""Get a named logger with standard configuration."""
	return logging.getLogger(name)
