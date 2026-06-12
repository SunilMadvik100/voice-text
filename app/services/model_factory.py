import os
import logging
from typing import Dict, Any, Optional
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

class ModelFactory:
    """
    Factory class to manage and provide access to different ASR models.
    Supports both Whisper and Parakeet models based on configuration.
    """
    _instance = None
    _whisper_service = None
    _parakeet_service = None
    _current_model_type = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(ModelFactory, cls).__new__(cls)
        return cls._instance

    def __init__(self):
        self.model_type = os.getenv("ASR_MODEL_TYPE", "whisper").lower()
        logger.info(f"ModelFactory initialized with model type: {self.model_type}")

    def get_service(self, model_type: Optional[str] = None):
        """
        Get the appropriate ASR service based on model type.
        
        Args:
            model_type: Optional override for model type. If None, uses .env configuration.
                       Valid values: "whisper", "parakeet"
        
        Returns:
            The appropriate service instance (WhisperService or ParakeetService)
        """
        # Use provided model_type or fall back to configured default
        selected_model = (model_type or self.model_type).lower()
        
        if selected_model == "whisper":
            return self._get_whisper_service()
        elif selected_model == "parakeet":
            return self._get_parakeet_service()
        else:
            logger.warning(f"Unknown model type '{selected_model}', defaulting to Whisper")
            return self._get_whisper_service()

    def _get_whisper_service(self):
        """Lazy load and return Whisper service."""
        if self._whisper_service is None:
            try:
                from app.services.whisper_service import get_whisper_service
                self._whisper_service = get_whisper_service()
                logger.info("Whisper service loaded successfully")
            except Exception as e:
                logger.error(f"Failed to load Whisper service: {e}")
                raise RuntimeError(f"Whisper service initialization failed: {e}")
        return self._whisper_service

    def _get_parakeet_service(self):
        """Lazy load and return Parakeet service."""
        if self._parakeet_service is None:
            try:
                from app.services.parakeet_service import get_parakeet_service
                self._parakeet_service = get_parakeet_service()
                logger.info("Parakeet service loaded successfully")
            except Exception as e:
                logger.error(f"Failed to load Parakeet service: {e}")
                raise RuntimeError(f"Parakeet service initialization failed: {e}")
        return self._parakeet_service

    def transcribe_audio(
        self, 
        audio_path: str, 
        language: Optional[str] = None,
        model_type: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Transcribe audio using the specified or configured model.
        
        Args:
            audio_path: Path to the audio file
            language: Optional language code
            model_type: Optional model type override ("whisper" or "parakeet")
        
        Returns:
            Dictionary containing transcription results
        """
        service = self.get_service(model_type)
        result = service.transcribe_audio(audio_path, language=language)
        
        # Add model type to result
        result["model_type"] = model_type or self.model_type
        
        return result

    def get_available_models(self) -> list:
        """Return list of available model types."""
        available = []
        
        # Check if Whisper is available
        try:
            import faster_whisper
            available.append("whisper")
        except ImportError:
            pass
        
        # Check if Parakeet is available
        try:
            import nemo.collections.asr
            available.append("parakeet")
        except ImportError:
            pass
        
        return available


# Singleton instance
_model_factory = None

def get_model_factory() -> ModelFactory:
    """Get the singleton ModelFactory instance."""
    global _model_factory
    if _model_factory is None:
        _model_factory = ModelFactory()
    return _model_factory

# Made with Bob
