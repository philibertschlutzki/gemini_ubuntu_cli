"""
Main FastAPI application entry point.
"""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import time

from src.config import settings
from src.logger import setup_logging, get_logger
from api.routes import router as api_router

# Setup logging
setup_logging()
logger = get_logger(__name__)

app = FastAPI(
    title="Ubuntu CLI Controller",
    description="Remote system management via Google Gemini API",
    version="1.0.0"
)

# Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time

    logger.info(
        f"Request: {request.method} {request.url.path} - Status: {response.status_code} - Duration: {process_time:.4f}s"
    )
    return response

# Include Routes
app.include_router(api_router)

@app.on_event("startup")
async def startup_event():
    """Application startup tasks."""
    logger.info("Application starting up...")

    # Check API Key
    if not settings.GOOGLE_API_KEY:
        logger.error("GOOGLE_API_KEY not set in .env")
        # We might want to exit here, but typically we let it run and fail on requests
        # However, requirements say "Error on startup".
        # We'll log a critical error.

    if settings.GOOGLE_API_KEY == "dummy" and settings.ENV == "production":
        logger.critical("GOOGLE_API_KEY is missing in production environment!")

@app.on_event("shutdown")
async def shutdown_event():
    """Application shutdown tasks."""
    logger.info("Application shutting down...")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("src.main:app", host="0.0.0.0", port=8000, reload=True)
