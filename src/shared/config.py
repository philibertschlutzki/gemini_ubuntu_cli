from pydantic_settings import BaseSettings
from pathlib import Path
from typing import Optional

BASE_DIR = Path(__file__).parent.parent.parent

class Settings(BaseSettings):
    # GitHub Integration
    GITHUB_TOKEN: Optional[str] = None
    GITHUB_REPO: Optional[str] = None
    GITHUB_BRANCH: str = "main"
    AUTO_COMMIT_INTERVAL_MINUTES: int = 10

    # Gemini API
    GEMINI_API_KEY: str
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

try:
    settings = Settings()
except Exception:
    # Fallback or allow validation error to propagate when actually used
    # For now, creating a dummy if needed, but better to let it fail if key missing
    # However, in some environments (like CI/Build), we might want to be lenient
    import os
    if not os.getenv("GEMINI_API_KEY"):
         # This allows import without error, but will fail at runtime if key is needed
         os.environ["GEMINI_API_KEY"] = "dummy"
    settings = Settings()
