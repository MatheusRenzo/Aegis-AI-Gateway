"""
Aegis AI Gateway - Interaction Log Model
Stores all chat interactions for audit and analytics
"""

import uuid
from datetime import datetime
from sqlalchemy import Column, String, Text, Boolean, DateTime
from sqlalchemy.dialects.postgresql import UUID

from app.db.database import Base


class InteractionLog(Base):
    """
    Model for storing AI interaction logs.
    
    Attributes:
        id: Unique identifier (UUID)
        prompt: User's input message
        response: AI's response
        model_used: Which model generated the response ('local', 'gemini', 'blocked')
        is_blocked: Whether the request was blocked by security validation
        block_reason: Reason for blocking (if applicable)
        processing_time_ms: Time taken to process the request
        created_at: Timestamp of the interaction
    """
    
    __tablename__ = "interaction_logs"
    
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        index=True
    )
    
    prompt = Column(
        Text,
        nullable=False,
        comment="User's input message"
    )
    
    response = Column(
        Text,
        nullable=True,
        comment="AI's response (null if blocked)"
    )
    
    model_used = Column(
        String(50),
        nullable=False,
        default="gemini",
        comment="Model that generated the response: 'local', 'gemini', or 'blocked'"
    )
    
    is_blocked = Column(
        Boolean,
        default=False,
        nullable=False,
        comment="Whether the request was blocked by security"
    )
    
    block_reason = Column(
        String(255),
        nullable=True,
        comment="Reason for blocking the request"
    )
    
    processing_time_ms = Column(
        String(20),
        nullable=True,
        comment="Processing time in milliseconds"
    )
    
    created_at = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
        index=True,
        comment="Timestamp of the interaction"
    )
    
    def __repr__(self) -> str:
        return f"<InteractionLog(id={self.id}, blocked={self.is_blocked}, model={self.model_used})>"
    
    def to_dict(self) -> dict:
        """Convert model to dictionary for API responses."""
        return {
            "id": str(self.id),
            "prompt": self.prompt,
            "response": self.response,
            "model_used": self.model_used,
            "is_blocked": self.is_blocked,
            "block_reason": self.block_reason,
            "processing_time_ms": self.processing_time_ms,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }
