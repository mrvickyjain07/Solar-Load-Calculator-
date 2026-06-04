"""Structured logging utility for Solar Load Calculator."""

import logging
import sys
from typing import Optional


def get_logger(name: str, level: Optional[str] = None) -> logging.Logger:
    """
    Return a configured logger instance.

    Args:
        name: Logger name (typically __name__ of calling module).
        level: Optional log level override (DEBUG/INFO/WARNING/ERROR).

    Returns:
        Configured Logger instance.
    """
    logger = logging.getLogger(name)

    if logger.handlers:
        # Already configured — return as-is
        return logger

    # Determine level
    try:
        from src.utils.config import get_settings
        log_level = level or get_settings().log_level
    except Exception:
        log_level = level or "INFO"

    logger.setLevel(getattr(logging, log_level.upper(), logging.INFO))

    # Console handler
    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(logger.level)

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    logger.propagate = False

    return logger
