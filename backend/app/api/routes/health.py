# Aegis AI Gateway - Health Routes
# API endpoints for health checks

from datetime import datetime
from fastapi import APIRouter
from sqlalchemy import text

from app.core.config import settings
from app.core.logging import logger
from app.db import engine
from app.schemas import HealthResponse
from app.services.ai import get_ai_agent
from app.services.ai.security_validator import SecurityValidator
from app.services.ai.gemini_service import GeminiService

router = APIRouter(tags=["Health"])


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Health Check",
    description="Check the health status of all services"
)
async def health_check():
    """
    Check the health of all Aegis AI Gateway services.
    
    Returns status of:
    - Database connection
    - Local security model
    - Gemini API
    """
    # Check database
    db_status = "disconnected"
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
            db_status = "connected"
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        db_status = f"error: {str(e)[:50]}"
    
    # Check local model
    local_model_status = "loaded" if SecurityValidator.is_loaded() else "not loaded"
    
    # Check Gemini
    gemini_status = "configured" if GeminiService.is_configured() else "not configured"
    
    # Overall status
    overall_status = "healthy" if db_status == "connected" else "degraded"
    
    return HealthResponse(
        status=overall_status,
        app_name=settings.app_name,
        version=settings.app_version,
        database=db_status,
        local_model=local_model_status,
        gemini=gemini_status,
        timestamp=datetime.utcnow()
    )


@router.get(
    "/",
    summary="Root",
    description="Welcome endpoint"
)
async def root():
    """Welcome endpoint for Aegis AI Gateway."""
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "status": "running",
        "docs": "/docs",
        "health": "/health"
    }
