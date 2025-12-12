# Aegis AI Gateway - Translation Service
# Bidirectional translation PT ↔ EN using Google Translate (free)

from deep_translator import GoogleTranslator
from app.core.logging import logger


class TranslationService:
    """Service for translating text between Portuguese and English."""
    
    @staticmethod
    def pt_to_en(text: str) -> str:
        """Translate Portuguese text to English."""
        try:
            if not text or not text.strip():
                return text
            
            translator = GoogleTranslator(source='pt', target='en')
            translated = translator.translate(text)
            logger.info(f"[Translator] PT→EN: '{text[:50]}...' → '{translated[:50]}...'")
            return translated
        except Exception as e:
            logger.error(f"[Translator] Failed PT→EN: {e}")
            return text  # Return original on failure
    
    @staticmethod
    def en_to_pt(text: str) -> str:
        """Translate English text to Portuguese."""
        try:
            if not text or not text.strip():
                return text
            
            translator = GoogleTranslator(source='en', target='pt')
            translated = translator.translate(text)
            logger.info(f"[Translator] EN→PT: '{text[:50]}...' → '{translated[:50]}...'")
            return translated
        except Exception as e:
            logger.error(f"[Translator] Failed EN→PT: {e}")
            return text  # Return original on failure


# Singleton instance
_translator = TranslationService()


def get_translator() -> TranslationService:
    return _translator
