"""
Logging configuration.
Supports both text-based logging and JSON structured logging.
"""

import logging
import sys
from pathlib import Path
from pythonjsonlogger import jsonlogger
from src.config import settings

def setup_logging():
    """Configures logging for the application."""

    # Create logs directory if it doesn't exist
    log_dir = Path(settings.LOG_FILE_TEXT).parent
    log_dir.mkdir(parents=True, exist_ok=True)

    # Root logger
    logger = logging.getLogger()
    logger.setLevel(settings.LOG_LEVEL)

    # Clear existing handlers
    if logger.hasHandlers():
        logger.handlers.clear()

    # 1. Text Logger (File)
    text_handler = logging.FileHandler(settings.LOG_FILE_TEXT)
    text_formatter = logging.Formatter(settings.LOG_FORMAT, datefmt=settings.LOG_DATE_FORMAT)
    text_handler.setFormatter(text_formatter)
    logger.addHandler(text_handler)

    # 2. JSON Logger (File - Audit Trail)
    json_handler = logging.FileHandler(settings.LOG_FILE_JSON)
    json_formatter = jsonlogger.JsonFormatter(
        '%(asctime)s %(levelname)s %(name)s %(message)s',
        datefmt=settings.LOG_DATE_FORMAT,
        rename_fields={"asctime": "timestamp", "levelname": "level", "name": "module"}
    )
    json_handler.setFormatter(json_formatter)
    logger.addHandler(json_handler)

    # 3. Console Logger (Text)
    console_handler = logging.StreamHandler(sys.stdout)
    console_formatter = logging.Formatter(settings.LOG_FORMAT, datefmt=settings.LOG_DATE_FORMAT)
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)

    logging.info("Logging initialized", extra={"event_type": "startup"})

def get_logger(name: str) -> logging.Logger:
    """Returns a logger instance with the given name."""
    return logging.getLogger(name)
