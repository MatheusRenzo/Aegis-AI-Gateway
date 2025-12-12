"""
Aegis AI Gateway - Core Configuration
Enterprise-grade settings management using Pydantic
"""

from functools import lru_cache
from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )
    
    # Application
    app_name: str = "Aegis AI Gateway"
    app_version: str = "1.0.0"
    debug: bool = False
    
    # Database
    database_url: str
    
    # AI Services
    gemini_api_key: str
    model_path: str
    
    # CORS
    frontend_url: str = "http://localhost:3000"
    
    @property
    def database_url_sync(self) -> str:
        """Return sync database URL."""
        return self.database_url


@lru_cache()
def get_settings() -> Settings:
    """
    Cached settings instance.
    Uses lru_cache to avoid reloading .env on every request.
    """
    return Settings()


# Export settings instance
settings = get_settings()
