"""
Aegis AI Gateway - Logging Configuration
Enterprise-grade logging with Loguru
"""

import sys
from loguru import logger

from app.core.config import settings


def setup_logging() -> None:
    """Configure application logging."""
    
    # Remove default handler
    logger.remove()
    
    # Console handler with colors
    log_format = (
        "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
        "<level>{level: <8}</level> | "
        "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
        "<level>{message}</level>"
    )
    
    logger.add(
        sys.stdout,
        format=log_format,
        level="DEBUG" if settings.debug else "INFO",
        colorize=True,
    )
    
    # File handler for production
    if not settings.debug:
        logger.add(
            "logs/aegis_{time:YYYY-MM-DD}.log",
            format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} | {message}",
            level="INFO",
            rotation="1 day",
            retention="30 days",
            compression="zip",
        )
    
    logger.info(f"🛡️ {settings.app_name} v{settings.app_version} - Logging initialized")


# Export logger
__all__ = ["logger", "setup_logging"]
