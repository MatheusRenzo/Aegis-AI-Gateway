# Aegis AI Gateway - Gemini Service
# Google Gemini API integration for general AI responses

import google.generativeai as genai
from typing import Optional

from app.core.config import settings
from app.core.logging import logger


class GeminiService:
    """Google Gemini API service for generating AI responses."""
    
    _instance = None
    _model = None
    _is_configured = False
    
    # System prompt for Aegis AI Gateway
    SYSTEM_PROMPT = """You are Aegis AI Gateway, an advanced corporate AI assistant.

Your characteristics:
- Professional and helpful
- Clear and objective responses
- Comprehensive technical knowledge

You are designed to assist professionals in their daily tasks,
providing accurate and useful information securely and ethically."""
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not GeminiService._is_configured:
            self._configure()
    
    def _configure(self):
        """Configure the Gemini API."""
        try:
            genai.configure(api_key=settings.gemini_api_key)
            
            # Use Gemini 1.5 Flash for faster responses
            GeminiService._model = genai.GenerativeModel(
                model_name="gemini-2.0-flash",
                generation_config={
                    "temperature": 0.7,
                    "top_p": 0.95,
                    "top_k": 40,
                    "max_output_tokens": 2048,
                },
                safety_settings={
                    "HARM_CATEGORY_HARASSMENT": "BLOCK_MEDIUM_AND_ABOVE",
                    "HARM_CATEGORY_HATE_SPEECH": "BLOCK_MEDIUM_AND_ABOVE",
                    "HARM_CATEGORY_SEXUALLY_EXPLICIT": "BLOCK_MEDIUM_AND_ABOVE",
                    "HARM_CATEGORY_DANGEROUS_CONTENT": "BLOCK_MEDIUM_AND_ABOVE",
                }
            )
            
            GeminiService._is_configured = True
            logger.info("Gemini API configured successfully")
            
        except Exception as e:
            logger.error(f"Failed to configure Gemini API: {e}")
            raise
    
    def generate_response(self, user_message: str) -> str:
        """
        Generate a response using Gemini API.
        
        Args:
            user_message: The user's input message
            
        Returns:
            AI-generated response text
        """
        if not GeminiService._is_configured or GeminiService._model is None:
            raise RuntimeError("Gemini API not configured")
        
        try:
            # Combine system prompt with user message
            full_prompt = f"{self.SYSTEM_PROMPT}\n\nUsuario: {user_message}\n\nAssistente:"
            
            print(f"✨ [Gemini] Gerando resposta para: {user_message[:50]}...", flush=True)
            logger.debug(f"Generating response for: {user_message[:50]}...")
            
            response = GeminiService._model.generate_content(full_prompt)
            
            if response.text:
                print("✅ [Gemini] Resposta gerada com sucesso", flush=True)
                logger.info("Gemini response generated successfully")
                return response.text.strip()
            else:
                logger.warning("Gemini returned empty response")
                return "Desculpe, nao consegui gerar uma resposta. Por favor, tente novamente."
                
        except Exception as e:
            logger.error(f"Error generating Gemini response: {e}")
            raise
    
    @classmethod
    def is_configured(cls) -> bool:
        return cls._is_configured


# Singleton instance getter
def get_gemini_service() -> GeminiService:
    return GeminiService()
