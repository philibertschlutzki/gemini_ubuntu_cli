from pydantic_settings import BaseSettings
from pathlib import Path
from typing import Optional
import os

BASE_DIR = Path(__file__).parent.parent.parent

class Settings(BaseSettings):
    # GitHub Integration
    GITHUB_TOKEN: Optional[str] = None
    GITHUB_REPO: Optional[str] = None
    GITHUB_BRANCH: str = "main"
    AUTO_COMMIT_INTERVAL_MINUTES: int = 10

    # Gemini API
    GEMINI_API_KEY: Optional[str] = None # Optional so it doesn't crash on import if missing
    GEMINI_MODEL: str = "gemini-2.5-flash"
    GEMINI_COST_LIMIT_USD: float = 100.0
    GEMINI_MAX_TOKENS_PER_REQUEST: int = 100000

    # System
    MEMORY_LIMIT_GB: int = 40
    LOG_DIRECTORY: Path = Path("./logs")
    SNAPSHOT_DIRECTORY: Path = Path("./snapshots")
    RUNS_DIRECTORY: Path = Path("./runs")

    # Execution
    SYSTEM_USER: str = "ubuntu"
    SUDO_ENABLED: bool = True
    ROOT_ENABLED: bool = True

    # App Settings
    LOG_LEVEL: str = "INFO"

    # Internal
    BASE_DIR: Path = BASE_DIR

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"

def load_config() -> Settings:
    return Settings()

settings = load_config()
