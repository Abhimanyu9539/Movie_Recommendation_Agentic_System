"""Custom logger configuration using stdlib logging."""
import logging
import os
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Optional

DEFAULT_LOG_LEVEL = os.getenv("APP_LOG_LEVEL", "INFO")
DEFAULT_LOG_FILE = os.getenv("APP_LOG_FILE", "app.log")
DEFAULT_LOG_DIR = os.getenv("APP_LOG_DIR", "logs")
DEFAULT_MAX_BYTES = int(os.getenv("APP_LOG_MAX_BYTES", "1048576"))
DEFAULT_BACKUP_COUNT = int(os.getenv("APP_LOG_BACKUP_COUNT", "3"))


def _resolve_level(level: Optional[str]) -> int:
    if not level:
        level = DEFAULT_LOG_LEVEL
    return logging.getLevelName(level.upper()) if isinstance(level, str) else level


def get_logger(
    name: Optional[str] = None,
    level: Optional[str] = None,
    log_file: Optional[str] = None,
    log_dir: Optional[str] = None,
) -> logging.Logger:
    """
    Return a configured logger with console + rotating file handlers.

    Uses env defaults:
      APP_LOG_LEVEL, APP_LOG_FILE, APP_LOG_DIR, APP_LOG_MAX_BYTES, APP_LOG_BACKUP_COUNT
    """
    logger = logging.getLogger(name if name else "")

    if getattr(logger, "_custom_logger_configured", False):
        return logger

    resolved_level = _resolve_level(level)
    logger.setLevel(resolved_level)
    logger.propagate = False

    fmt = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    datefmt = "%Y-%m-%d %H:%M:%S"
    formatter = logging.Formatter(fmt=fmt, datefmt=datefmt)

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(resolved_level)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    use_log_dir = log_dir or DEFAULT_LOG_DIR
    use_log_file = log_file or DEFAULT_LOG_FILE
    log_path = Path(use_log_dir) / use_log_file
    log_path.parent.mkdir(parents=True, exist_ok=True)

    file_handler = RotatingFileHandler(
        log_path,
        maxBytes=DEFAULT_MAX_BYTES,
        backupCount=DEFAULT_BACKUP_COUNT,
        encoding="utf-8",
    )
    file_handler.setLevel(resolved_level)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    setattr(logger, "_custom_logger_configured", True)
    return logger
