# Aegis AI Gateway - AI Agent Orchestrator
# LangChain-based orchestration for hybrid AI processing

import time
from typing import Tuple, Optional
from dataclasses import dataclass

from app.core.config import settings
from app.core.logging import logger
from app.services.ai.security_validator import SecurityValidator, get_security_validator
from app.services.ai.gemini_service import GeminiService, get_gemini_service
from app.services.translation import TranslationService, get_translator


@dataclass
class AIResponse:
    """Data class for AI response."""
    success: bool
    message: str
    model_used: str
    is_blocked: bool = False
    block_reason: Optional[str] = None
    processing_time_ms: Optional[str] = None


class AIAgent:
    """
    AI Agent that orchestrates the hybrid AI pipeline.
    
    Flow:
    1. Receive user input
    2. Validate with local security model
    3. If SAFE: Send to Gemini for response
    4. If DANGEROUS: Block and return error
    """
    
    def __init__(self):
        self.security_validator: Optional[SecurityValidator] = None
        self.gemini_service: Optional[GeminiService] = None
        self.translator: TranslationService = get_translator()
        self._initialized = False
    
    def initialize(self) -> None:
        """Initialize AI services."""
        logger.info("Initializing AI Agent...")
        
        try:
            # Initialize security validator (loads local GGUF model)
            logger.info("Loading local security model...")
            self.security_validator = get_security_validator()
            logger.info("Security validator initialized")
        except Exception as e:
            logger.warning(f"Failed to load security validator: {e}")
            logger.warning("Security validation will be skipped")
            self.security_validator = None
        
        try:
            # Initialize Gemini service
            logger.info("Configuring Gemini API...")
            self.gemini_service = get_gemini_service()
            logger.info("Gemini service initialized")
        except Exception as e:
            logger.error(f"Failed to initialize Gemini service: {e}")
            raise
        
        self._initialized = True
        logger.info("AI Agent initialized successfully")
    
    def process_message(self, user_message: str, model: str = "gemini") -> AIResponse:
        """
        Process a user message through the AI pipeline.
        
        Args:
            user_message: The user's input message
            model: Which model to use - 'gemini' or 'local'
            
        Returns:
            AIResponse with the result
        """
        start_time = time.time()
        
        if not self._initialized:
            self.initialize()
        
        # Step 1: Security validation with local model
        if self.security_validator is not None:
            try:
                logger.info("Running security validation...")
                is_safe, reason = self.security_validator.validate(user_message)
                
                if not is_safe:
                    processing_time = int((time.time() - start_time) * 1000)
                    logger.warning(f"Message blocked by security: {reason}")
                    
                    return AIResponse(
                        success=False,
                        message="Sua solicitacao foi bloqueada por violar nossas politicas de seguranca. Por favor, reformule sua pergunta.",
                        model_used="local",
                        is_blocked=True,
                        block_reason=reason,
                        processing_time_ms=str(processing_time)
                    )
                
                logger.info("Security validation passed")
                
            except Exception as e:
                logger.error(f"Security validation error: {e}")
                # Continue to response generation if security validation fails
        else:
            logger.warning("Security validator not available, skipping validation")
        
        # Step 2: Translate user message to English for better model performance
        logger.info("Translating user message PT -> EN...")
        user_message_en = self.translator.pt_to_en(user_message)
        
        # Step 3: Generate response based on selected model
        if model == "local":
            # Use local TinyLlama model for response
            try:
                logger.info("Generating response with local TinyLlama...")
                response_text_en = self.security_validator.generate_response(user_message_en)
                
                # Translate response back to Portuguese
                logger.info("Translating response EN -> PT...")
                response_text = self.translator.en_to_pt(response_text_en)
                processing_time = int((time.time() - start_time) * 1000)
                
                return AIResponse(
                    success=True,
                    message=response_text,
                    model_used="local",
                    is_blocked=False,
                    processing_time_ms=str(processing_time)
                )
            except Exception as e:
                processing_time = int((time.time() - start_time) * 1000)
                logger.error(f"Local model error: {e}")
                return AIResponse(
                    success=False,
                    message=f"Erro no modelo local: {str(e)}",
                    model_used="error",
                    is_blocked=False,
                    processing_time_ms=str(processing_time)
                )
        
        # Step 4: Generate response with Gemini
        try:
            logger.info("Generating response with Gemini 2.0 Flash...")
            response_text_en = self.gemini_service.generate_response(user_message_en)
            
            # Translate response back to Portuguese
            logger.info("Translating response EN -> PT...")
            response_text = self.translator.en_to_pt(response_text_en)
            
            processing_time = int((time.time() - start_time) * 1000)
            
            return AIResponse(
                success=True,
                message=response_text,
                model_used="gemini",
                is_blocked=False,
                processing_time_ms=str(processing_time)
            )
            
        except Exception as e:
            processing_time = int((time.time() - start_time) * 1000)
            logger.error(f"Gemini API error: {e}")
            
            return AIResponse(
                success=False,
                message=f"Erro ao processar sua solicitacao: {str(e)}",
                model_used="error",
                is_blocked=False,
                processing_time_ms=str(processing_time)
            )
    
    @property
    def is_initialized(self) -> bool:
        return self._initialized
    
    def get_status(self) -> dict:
        """Get the status of AI services."""
        return {
            "initialized": self._initialized,
            "security_model": "loaded" if self.security_validator and SecurityValidator.is_loaded() else "not loaded",
            "gemini": "configured" if self.gemini_service and GeminiService.is_configured() else "not configured"
        }


# Global AI Agent instance
_ai_agent: Optional[AIAgent] = None


def get_ai_agent() -> AIAgent:
    """Get or create the global AI Agent instance."""
    global _ai_agent
    if _ai_agent is None:
        _ai_agent = AIAgent()
    return _ai_agent
