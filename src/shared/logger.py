import logging
import sys
from pathlib import Path
from pythonjsonlogger import jsonlogger
from src.shared.config import settings

def setup_logging(name: str = "gemini_ubuntu_cli") -> logging.Logger:
    """Configures and returns a logger instance."""

    # Ensure log directory exists
    if not settings.LOG_DIRECTORY.exists():
        settings.LOG_DIRECTORY.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger(name)
    logger.setLevel(settings.LOG_LEVEL)

    # Clear existing handlers to avoid duplicates
    if logger.hasHandlers():
        logger.handlers.clear()

    # Console Handler (Text)
    console_handler = logging.StreamHandler(sys.stdout)
    console_formatter = logging.Formatter(
        '%(asctime)s | %(levelname)s | %(name)s | %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)

    # File Handler (JSON)
    log_file_path = settings.LOG_DIRECTORY / "system.json"
    file_handler = logging.FileHandler(str(log_file_path))
    json_formatter = jsonlogger.JsonFormatter(
        '%(asctime)s %(levelname)s %(name)s %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S',
        rename_fields={"asctime": "timestamp", "levelname": "level", "name": "module"}
    )
    file_handler.setFormatter(json_formatter)
    logger.addHandler(file_handler)

    return logger

# Default logger
logger = setup_logging()
