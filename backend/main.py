# Aegis AI Gateway - Main Application
# Enterprise AI Security Gateway with Hybrid AI Architecture

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.core.logging import setup_logging, logger
from app.db import init_db
from app.api.routes import chat_router, health_router
from app.services.ai import get_ai_agent


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager.
    Handles startup and shutdown events.
    """
    # Startup
    setup_logging()
    logger.info("=" * 50)
    logger.info(f"Starting {settings.app_name} v{settings.app_version}")
    logger.info("=" * 50)
    
    # Initialize database
    try:
        logger.info("Initializing database...")
        init_db()
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")
        # Continue anyway - database might be optional for some use cases
    
    # Pre-initialize AI agent (loads local model)
    try:
        logger.info("Pre-initializing AI agent...")
        agent = get_ai_agent()
        agent.initialize()
    except Exception as e:
        logger.warning(f"AI agent pre-initialization failed: {e}")
        logger.warning("AI agent will be initialized on first request")
    
    logger.info("Application startup complete")
    logger.info(f"API docs available at: http://localhost:8000/docs")
    
    yield
    
    # Shutdown
    logger.info("Shutting down application...")
    logger.info("Goodbye!")


# Create FastAPI application
app = FastAPI(
    title=settings.app_name,
    description="""
    ## Aegis AI Gateway
    
    Enterprise-grade AI Security Gateway with hybrid AI architecture.
    
    ### Features
    - **Security Validation**: Local GGUF model for content filtering
    - **AI Response Generation**: Google Gemini API for intelligent responses
    - **Audit Logging**: All interactions logged to PostgreSQL
    
    ### Architecture
    1. User sends message
    2. Local model validates for security threats
    3. If SAFE: Gemini generates response
    4. If DANGEROUS: Request is blocked
    5. All interactions are logged
    """,
    version=settings.app_version,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# CORS Middleware - Allow Next.js frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        settings.frontend_url,
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health_router)
app.include_router(chat_router)


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error": "Internal server error",
            "detail": str(exc) if settings.debug else "An unexpected error occurred"
        }
    )


# Run with: uvicorn main:app --reload
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug
    )
