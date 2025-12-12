"""
Aegis AI Gateway - Pydantic Schemas
Request/Response models for API validation
"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


# ===========================================
# REQUEST SCHEMAS
# ===========================================

class ChatRequest(BaseModel):
    """Request schema for chat endpoint."""
    
    message: str = Field(
        ...,
        min_length=1,
        max_length=4000,
        description="User's message to the AI",
        examples=["Explique o que é Python em poucas palavras"]
    )
    
    model: Optional[str] = Field(
        default="gemini",
        description="Model to use: 'gemini' or 'local'",
        examples=["gemini", "local"]
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "message": "Olá, como você pode me ajudar hoje?",
                "model": "gemini"
            }
        }


# ===========================================
# RESPONSE SCHEMAS
# ===========================================

class ChatResponse(BaseModel):
    """Response schema for successful chat."""
    
    success: bool = Field(default=True, description="Whether the request was successful")
    message: str = Field(..., description="AI's response message")
    model_used: str = Field(..., description="Model that generated the response")
    processing_time_ms: Optional[str] = Field(None, description="Processing time")
    interaction_id: Optional[str] = Field(None, description="Unique ID for this interaction")
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "message": "Python é uma linguagem de programação de alto nível...",
                "model_used": "gemini",
                "processing_time_ms": "1234",
                "interaction_id": "550e8400-e29b-41d4-a716-446655440000"
            }
        }


class BlockedResponse(BaseModel):
    """Response schema for blocked requests."""
    
    success: bool = Field(default=False, description="Always false for blocked requests")
    blocked: bool = Field(default=True, description="Indicates request was blocked")
    reason: str = Field(..., description="Reason for blocking")
    message: str = Field(
        default="Sua solicitação foi bloqueada por violar nossas políticas de segurança.",
        description="User-friendly message"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": False,
                "blocked": True,
                "reason": "Detected request for malicious code generation",
                "message": "Sua solicitação foi bloqueada por violar nossas políticas de segurança."
            }
        }


class ErrorResponse(BaseModel):
    """Response schema for errors."""
    
    success: bool = Field(default=False)
    error: str = Field(..., description="Error message")
    detail: Optional[str] = Field(None, description="Detailed error information")
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": False,
                "error": "Internal server error",
                "detail": "Failed to connect to AI service"
            }
        }


class HealthResponse(BaseModel):
    """Response schema for health check."""
    
    status: str = Field(..., description="Service status")
    app_name: str = Field(..., description="Application name")
    version: str = Field(..., description="Application version")
    database: str = Field(..., description="Database connection status")
    local_model: str = Field(..., description="Local AI model status")
    gemini: str = Field(..., description="Gemini API status")
    timestamp: datetime = Field(..., description="Current server time")
    
    class Config:
        json_schema_extra = {
            "example": {
                "status": "healthy",
                "app_name": "Aegis AI Gateway",
                "version": "1.0.0",
                "database": "connected",
                "local_model": "loaded",
                "gemini": "available",
                "timestamp": "2024-01-15T10:30:00Z"
            }
        }


class InteractionLogResponse(BaseModel):
    """Response schema for interaction log."""
    
    id: str
    prompt: str
    response: Optional[str]
    model_used: str
    is_blocked: bool
    block_reason: Optional[str]
    processing_time_ms: Optional[str]
    created_at: Optional[datetime]
    
    class Config:
        from_attributes = True
