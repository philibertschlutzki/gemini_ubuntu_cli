"""
Global configuration and constants.
Loads from environment variables (.env file).
"""

from pathlib import Path
from pydantic_settings import BaseSettings
from typing import Dict, List, Optional

BASE_DIR = Path(__file__).parent.parent

class Settings(BaseSettings):
    """Application settings."""

    # Environment
    ENV: str = "development"
    DEBUG: bool = True
    LOG_LEVEL: str = "INFO"

    # Google Gemini API
    GOOGLE_API_KEY: str  # Required from .env
    GEMINI_MODEL: str = "gemini-2.5-flash"
    GEMINI_API_TIMEOUT: int = 30  # seconds
    GEMINI_MAX_OUTPUT_TOKENS: int = 2000
    GEMINI_TEMPERATURE: float = 0.0  # Deterministic

    # Web Server
    API_HOST: str = "127.0.0.1"
    API_PORT: int = 8000
    API_KEY: str = "your-secret-api-key"  # Change in .env!
    CORS_ORIGINS: List[str] = ["http://localhost:3000"]

    # Rate Limiting
    RATE_LIMIT_REQUESTS_PER_DAY: int = 500  # With Pro/paid tier
    RATE_LIMIT_REQUESTS_PER_MINUTE: int = 60
    RATE_LIMIT_REQUESTS_PER_HOUR: int = 200
    RATE_LIMIT_WINDOW_MINUTES: int = 60

    # Retry Strategy
    RETRY_MAX_ATTEMPTS: int = 3
    RETRY_INITIAL_DELAY: int = 30  # seconds
    RETRY_BACKOFF_MULTIPLIER: float = 2.0
    RETRY_MAX_DELAY: int = 300  # 5 minutes

    # Command Execution
    COMMAND_TIMEOUT: int = 60  # seconds
    COMMAND_OUTPUT_MAX_LENGTH: int = 10000  # chars
    ENABLE_SUDO: bool = True
    ENABLE_WRITE_OPERATIONS: bool = True

    # Logging
    LOG_FILE_TEXT: str = str(BASE_DIR / "logs" / "system.log")
    LOG_FILE_JSON: str = str(BASE_DIR / "logs" / "audit_trail.json")
    LOG_FORMAT: str = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    LOG_DATE_FORMAT: str = "%Y-%m-%d %H:%M:%S"

    # Data Persistence
    COMMAND_HISTORY_FILE: str = str(BASE_DIR / "data" / "command_history.json")
    FEEDBACK_LOG_FILE: str = str(BASE_DIR / "data" / "feedback_log.json")
    CACHE_FILE: str = str(BASE_DIR / "data" / "cache.json")

    # Features
    ENABLE_COMMAND_CHAINING: bool = True
    ENABLE_OUTPUT_PARSING: bool = True
    ENABLE_LEARNING: bool = True
    ENABLE_FEEDBACK_LOOP: bool = True
    MAX_CHAIN_LENGTH: int = 5
    CACHE_TTL_MINUTES: int = 30

    # Expose BASE_DIR
    BASE_DIR: Path = BASE_DIR

    class Config:
        env_file = str(BASE_DIR / ".env")
        case_sensitive = True
        extra = "ignore" # Allow extra fields in .env

# We need to handle the case where GOOGLE_API_KEY is not set yet (e.g. during build)
# but pydantic will raise validation error.
# For now, we assume the user provides it or we catch it in main.
try:
    settings = Settings()
except Exception:
    # If environment variables are missing, we might want to allow import
    # but fail later. For now, let's create a dummy instance if it fails,
    # assuming main.py will check again.
    import os
    if not os.getenv("GOOGLE_API_KEY"):
         os.environ["GOOGLE_API_KEY"] = "dummy"
    settings = Settings()


# COMMAND WHITELISTS
READ_ONLY_COMMANDS = {
    "process_list": "ps aux",
    "process_tree": "pstree -p",
    "network_connections": "netstat -tulpn | head -30",
    "network_ss": "ss -tlnp | head -30",
    "disk_usage": "df -h",
    "disk_usage_detailed": "du -sh /* 2>/dev/null | sort -rh",
    "system_uptime": "uptime",
    "cpu_load": "top -bn1 | head -20",
    "memory_info": "free -h",
    "system_logs_recent": "journalctl -n 100 --no-pager",
    "system_logs_errors": "journalctl -p err -n 50 --no-pager",
    "disk_io": "iostat -x 1 2 2>/dev/null || echo 'iostat not available'",
    "system_info": "hostnamectl && uname -a",
    "open_ports": "sudo netstat -tlnp 2>/dev/null | grep LISTEN",
    "package_list": "apt list --installed 2>/dev/null | wc -l",
    "ubuntu_version": "lsb_release -a",
    "cpu_info": "nproc && lscpu | head -15",
    "docker_ps": "docker ps -a 2>/dev/null || echo 'Docker not available'",
    "docker_images": "docker images 2>/dev/null || echo 'Docker not available'",
    "systemd_failed": "systemctl list-units --failed",
}

WRITE_COMMANDS = {
    "package_update": "sudo apt update",
    "package_upgrade": "sudo apt upgrade -y",
    "package_install": "sudo apt install -y {package}",
    "service_restart": "sudo systemctl restart {service}",
    "service_start": "sudo systemctl start {service}",
    "service_stop": "sudo systemctl stop {service}",
    "service_status": "sudo systemctl status {service}",
    "service_enable": "sudo systemctl enable {service}",
    "service_disable": "sudo systemctl disable {service}",
    "system_reboot": "sudo reboot",
    "system_shutdown": "sudo shutdown -h now",
    "clear_cache": "sudo sync && echo 3 | sudo tee /proc/sys/vm/drop_caches",
    "firewall_status": "sudo ufw status",
}

ALL_COMMANDS = {**READ_ONLY_COMMANDS, **WRITE_COMMANDS}

# Command categories for intelligent chaining
COMMAND_CATEGORIES = {
    "monitoring": ["process_list", "network_connections", "disk_usage", "system_logs_recent", "cpu_load"],
    "system_health": ["cpu_info", "memory_info", "disk_usage", "systemd_failed"],
    "network_diagnostics": ["network_connections", "network_ss", "open_ports"],
    "package_management": ["package_list", "package_update", "package_upgrade"],
    "service_management": ["service_status", "service_restart", "service_start", "service_stop"],
}
