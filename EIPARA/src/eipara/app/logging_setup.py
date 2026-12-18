"""Application error logging configuration."""

from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path


def configure_error_logging(log_path: Path) -> logging.Logger:
    """Configure a rotating file logger without duplicating handlers."""
    log_path.parent.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("eipara")
    logger.setLevel(logging.ERROR)
    logger.propagate = False

    if not any(
        isinstance(handler, RotatingFileHandler)
        and Path(handler.baseFilename) == log_path.resolve()
        for handler in logger.handlers
    ):
        handler = RotatingFileHandler(
            log_path,
            maxBytes=1_000_000,
            backupCount=3,
            encoding="utf-8",
        )
        handler.setFormatter(
            logging.Formatter(
                "%(asctime)s %(levelname)s %(name)s: %(message)s"
            )
        )
        logger.addHandler(handler)

    return logger
