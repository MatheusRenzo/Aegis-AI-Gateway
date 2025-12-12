# Aegis AI Gateway - Chat Routes
# API endpoints for chat functionality

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.core.logging import logger
from app.db import get_db
from app.models import InteractionLog
from app.schemas import ChatRequest, ChatResponse, BlockedResponse, ErrorResponse
from app.services.ai import get_ai_agent

router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post(
    "",
    response_model=ChatResponse,
    responses={
        200: {"model": ChatResponse, "description": "Successful response"},
        403: {"model": BlockedResponse, "description": "Request blocked by security"},
        500: {"model": ErrorResponse, "description": "Internal server error"}
    },
    summary="Send a message to Aegis AI",
    description="Send a message to the AI and receive a response. Messages are first validated for security before being processed."
)
async def chat(
    request: ChatRequest,
    db: Session = Depends(get_db)
):
    """
    Process a chat message through the Aegis AI Gateway.
    
    Flow:
    1. Validate message with local security model
    2. If safe, generate response with Gemini
    3. Log interaction to database
    4. Return response
    """
    try:
        print("\n" + "="*50, flush=True)
        print("📨 [API] RECEBENDO REQUEST!!!!", flush=True)
        print("="*50 + "\n", flush=True)
        
        logger.info(f"Received chat request: {request.message[:50]}...")
        
        # Get AI agent and process message
        agent = get_ai_agent()
        result = agent.process_message(request.message, request.model or "gemini")
        
        # Log interaction to database
        try:
            log_entry = InteractionLog(
                prompt=request.message,
                response=result.message if result.success else None,
                model_used=result.model_used,
                is_blocked=result.is_blocked,
                block_reason=result.block_reason,
                processing_time_ms=result.processing_time_ms
            )
            db.add(log_entry)
            db.commit()
            db.refresh(log_entry)
            interaction_id = str(log_entry.id)
            logger.info(f"Logged interaction: {interaction_id}")
        except Exception as e:
            logger.error(f"Failed to log interaction: {e}")
            db.rollback()
            interaction_id = None
        
        # Handle blocked requests
        if result.is_blocked:
            return JSONResponse(
                status_code=403,
                content=BlockedResponse(
                    success=False,
                    blocked=True,
                    reason=result.block_reason or "Security policy violation",
                    message=result.message
                ).model_dump()
            )
        
        # Return successful response
        return ChatResponse(
            success=True,
            message=result.message,
            model_used=result.model_used,
            processing_time_ms=result.processing_time_ms,
            interaction_id=interaction_id
        )
        
    except Exception as e:
        logger.error(f"Chat endpoint error: {e}")
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
