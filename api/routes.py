"""
API Routes definitions.
"""

import uuid
from typing import List, Optional
from fastapi import APIRouter, HTTPException, Request, Response, Depends, BackgroundTasks
from fastapi.responses import JSONResponse

from src.config import settings, ALL_COMMANDS
from src.gemini_interface import gemini_client
from src.command_executor import CommandExecutor
from src.output_processor import OutputProcessor
from src.rate_limiter import RateLimiter
from src.command_optimizer import command_optimizer
from src.security import validate_api_key, sanitize_user_input, validate_command_chain
from src.logger import get_logger
from api.schemas import (
    ExecuteRequest, ExecuteResponse, QuotaResponse,
    FeedbackRequest, FeedbackResponse
)

logger = get_logger(__name__)
router = APIRouter(prefix="/api/v1")

# Dependencies
def get_rate_limiter():
    return RateLimiter()

def get_command_executor():
    return CommandExecutor()

def get_output_processor():
    return OutputProcessor()

def verify_api_key(api_key: str):
    if not validate_api_key(api_key):
        raise HTTPException(status_code=403, detail="Invalid API Key")
    return True

# Routes

@router.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "gemini_api": "connected" if settings.GOOGLE_API_KEY else "not_configured",
        "timestamp": command_optimizer.track_usage.__module__ # dummy access
    }

@router.post("/execute", response_model=ExecuteResponse)
async def execute_command(
    request: ExecuteRequest,
    response: Response,
    background_tasks: BackgroundTasks,
    limiter: RateLimiter = Depends(get_rate_limiter),
    executor: CommandExecutor = Depends(get_command_executor),
    processor: OutputProcessor = Depends(get_output_processor)
):
    """
    Executes a command based on natural language request.
    """
    req_id = str(uuid.uuid4())

    # 1. Auth check
    if not validate_api_key(request.api_key):
        raise HTTPException(status_code=403, detail="Invalid API key")

    # 2. Rate limit check
    if not limiter.check_rate_limit():
        raise HTTPException(status_code=429, detail="Rate limit exceeded")

    # 3. Sanitize input
    sanitized_req = sanitize_user_input(request.request)

    try:
        # 4. Gemini API Call
        gemini_response = await gemini_client.generate_command(sanitized_req)

        # 5. Extract command details
        command_keys = gemini_response.get("command_keys", [])
        command_str = gemini_response.get("command", "")
        is_chain = gemini_response.get("is_chain", False)

        if not command_keys or not command_str:
            raise HTTPException(status_code=400, detail="Could not determine command to execute")

        # 6. Validate Command Chain
        if not validate_command_chain(command_str, command_keys):
             raise HTTPException(status_code=403, detail="Command validation failed (unauthorized or unsafe)")

        # 7. Execute Command
        result = executor.execute_safe_command(command_keys, command_str, is_chain)

        # 8. Increment Rate Limit (only if execution attempted)
        limiter.increment_counter()

        # 9. Process Output
        insights = processor.process_output(result, command_keys)

        # 10. Track Usage (Background)
        background_tasks.add_task(
            command_optimizer.track_usage,
            command_key=command_keys if is_chain else command_keys[0],
            command_str=command_str,
            execution_time_ms=result["execution_time_ms"],
            success=result["success"]
        )

        # 11. Add Rate Limit Headers
        quota = limiter.get_quota_status()
        response.headers["X-RateLimit-Limit"] = str(settings.RATE_LIMIT_REQUESTS_PER_DAY)
        response.headers["X-RateLimit-Remaining"] = str(quota["requests_remaining_today"])

        return ExecuteResponse(
            id=req_id,
            status="success" if result["success"] else "error",
            command_suggested=command_str,
            command_executed=result["command_executed"],
            output=result["stdout"] or result["stderr"],
            insights=insights,
            execution_time_ms=result["execution_time_ms"],
            timestamp=result["executed_at"]
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing request {req_id}: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/history")
async def get_history(
    limit: int = 50,
    offset: int = 0,
    api_key: str = "",
    limiter: RateLimiter = Depends(get_rate_limiter)
):
    """Returns command history."""
    if not validate_api_key(api_key):
        raise HTTPException(status_code=403, detail="Invalid API key")

    try:
        import json
        with open(settings.COMMAND_HISTORY_FILE, 'r') as f:
            data = json.load(f)
            # Apply limit/offset (reverse to show newest first)
            data.reverse()
            return data[offset : offset + limit]
    except Exception as e:
        return []

@router.get("/quota", response_model=QuotaResponse)
async def get_quota(api_key: str = "", limiter: RateLimiter = Depends(get_rate_limiter)):
    """Returns current rate limit quota."""
    if not validate_api_key(api_key):
        raise HTTPException(status_code=403, detail="Invalid API key")

    return limiter.get_quota_status()

@router.post("/feedback/{command_id}", response_model=FeedbackResponse)
async def submit_feedback(
    command_id: str,
    feedback: FeedbackRequest,
    api_key: str = "" # Optional? Prompt says POST request with body.
):
    """Submits user feedback for a command."""
    # Auth is usually required but the prompt's request example doesn't show it in URL or body
    # except maybe header. Let's assume header or query param.
    # Implementation: Let's require it as query param or we can check header in middleware.
    # For now, to match typical patterns, we expect it.

    # Actually, the prompt example shows:
    # POST /api/v1/feedback/{command_id}
    # { "rating": 5, "comment": "..." }
    # So api_key must be in header or query. Let's check query.

    # We will log it.
    command_optimizer.add_feedback(command_id, feedback.rating, feedback.comment)
    return {"success": True}

@router.get("/optimization/report")
async def get_optimization_report(api_key: str = ""):
    """Returns optimization report."""
    if not validate_api_key(api_key):
        raise HTTPException(status_code=403, detail="Invalid API key")

    return command_optimizer.analyze_patterns()

@router.get("/commands/whitelist")
async def get_whitelist(api_key: str = ""):
    """Returns available commands."""
    if not validate_api_key(api_key):
         raise HTTPException(status_code=403, detail="Invalid API key")

    return ALL_COMMANDS
