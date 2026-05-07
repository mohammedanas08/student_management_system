"""
app/utils/logger.py

Configures a rotating file + console logger for the entire application.
Call setup_logging() once at startup (in run.py).
Use get_logger(__name__) in every module.
"""

import logging
import os
from logging.handlers import RotatingFileHandler

# Logs directory sits at project root
_LOG_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "logs"
)
_LOG_FILE = os.path.join(_LOG_DIR, "app.log")
_LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

_configured = False


def setup_logging(level: str = "INFO") -> None:
    """
    Configure the root logger with:
    - StreamHandler  → coloured console output
    - RotatingFileHandler → logs/app.log (5 MB max, 3 backups)

    Idempotent: subsequent calls are no-ops.
    """
    global _configured
    if _configured:
        return

    os.makedirs(_LOG_DIR, exist_ok=True)

    numeric_level = getattr(logging, level.upper(), logging.INFO)
    root = logging.getLogger()
    root.setLevel(numeric_level)

    formatter = logging.Formatter(_LOG_FORMAT, datefmt=_DATE_FORMAT)

    # Console handler
    console = logging.StreamHandler()
    console.setLevel(numeric_level)
    console.setFormatter(formatter)

    # Rotating file handler (5 MB per file, keep 3 backups)
    file_handler = RotatingFileHandler(
        _LOG_FILE,
        maxBytes=5 * 1024 * 1024,
        backupCount=3,
        encoding="utf-8",
    )
    file_handler.setLevel(numeric_level)
    file_handler.setFormatter(formatter)

    root.addHandler(console)
    root.addHandler(file_handler)

    _configured = True


def get_logger(name: str) -> logging.Logger:
    """Return a named child logger."""
    return logging.getLogger(name)
