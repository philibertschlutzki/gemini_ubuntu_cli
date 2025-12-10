"""
Pydantic schemas for API requests and responses.
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any, Union

class ExecuteRequest(BaseModel):
    request: str = Field(..., description="Natural language request")
    api_key: str = Field(..., description="API key for authentication")

class ExecuteResponse(BaseModel):
    id: str
    status: str
    command_suggested: str
    command_executed: str
    output: str
    insights: Union[str, Dict[str, Any], None] = None
    execution_time_ms: int
    timestamp: str

class QuotaResponse(BaseModel):
    allowed: bool
    requests_remaining_today: int
    requests_remaining_hour: int
    requests_remaining_minute: int
    reset_at_utc: str

class FeedbackRequest(BaseModel):
    rating: int = Field(..., ge=1, le=5)
    comment: Optional[str] = None

class FeedbackResponse(BaseModel):
    success: bool

class HistoryResponse(BaseModel):
    timestamp: str
    command_key: Union[str, List[str]]
    command: str
    execution_time_ms: int
    success: bool
    # We might add more fields
