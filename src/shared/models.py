from __future__ import annotations
from typing import List, Optional, Dict, Any, Union
from enum import Enum
from pydantic import BaseModel, Field
from datetime import datetime

class LogLevel(str, Enum):
    DEBUG = "DEBUG"
    INFO = "INFO"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"

class SuccessMode(str, Enum):
    ITERATE_ENDLESS = "iterate_endless"
    PARTIAL = "partial"
    ALL = "all"

class ObjectiveStatus(str, Enum):
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    PAUSED = "PAUSED"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"

class ObjectiveConfig(BaseModel):
    max_iterations: int = 15
    max_tokens: int = 100000
    tolerance: str = "5%"
    command_timeout: int = 300
    log_level: LogLevel = LogLevel.INFO
    verbose: bool = True
    success_mode: SuccessMode = SuccessMode.ITERATE_ENDLESS
    evaluate_alternatives: bool = False
    validate_only: bool = False
    pause_on_iteration: Optional[int] = None
    pause_after_error: bool = True
    max_retries: int = 3

class ObjectiveSpec(BaseModel):
    id: Optional[str] = None # Usually derived from filename or run ID
    title: str
    primary_goal: str
    success_criteria: List[str]
    configuration: ObjectiveConfig
    execution_strategy: Optional[str] = None
    dependencies: List[str] = Field(default_factory=list)
    tags: List[str] = Field(default_factory=list)

    # Metadata
    original_file_path: Optional[str] = None

class ExecutionResult(BaseModel):
    command: str
    exit_code: int
    stdout: str
    stderr: str
    duration_ms: float
    retry_attempt: int = 0
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    error_message: Optional[str] = None

class ActionPlan(BaseModel):
    objective_id: str
    iteration: int
    thoughts: str
    commands: List[str]
    estimated_success_probability: float
    validity: str = "OK"

class SystemSnapshot(BaseModel):
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    data: Dict[str, Any] # Flexible dict for system metrics/state

class ExecutionStatus(BaseModel):
    objective_id: str
    start_time: datetime = Field(default_factory=datetime.utcnow)
    last_update: datetime = Field(default_factory=datetime.utcnow)
    current_iteration: int = 0
    status: ObjectiveStatus = ObjectiveStatus.PENDING
    progress: float = 0.0
    active_objective_title: Optional[str] = None
    success_criteria_status: Dict[str, bool] = Field(default_factory=dict)
    errors: List[str] = Field(default_factory=list)

class Learnings(BaseModel):
    successful_patterns: List[Dict[str, Any]] = Field(default_factory=list)
    failed_approaches: List[Dict[str, Any]] = Field(default_factory=list)
    objective_history: List[Dict[str, Any]] = Field(default_factory=list)
