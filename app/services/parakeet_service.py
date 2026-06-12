import os
import logging
import threading
from typing import Optional, Dict, Any
import torch
import librosa
import soundfile as sf
from nemo.collections.asr.models import EncDecRNNTBPEModel
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
if not logger.handlers:
    handler = logging.StreamHandler()
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    handler.setFormatter(formatter)
    logger.addHandler(handler)

class ParakeetService:
    _instance = None
    _lock = threading.Lock()
    _model = None

    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super(ParakeetService, cls).__new__(cls)
            return cls._instance

    def __init__(self):
        # Prevent re-initialization if already instantiated
        if self._model is not None:
            return

        self.model_name = os.getenv("PARAKEET_MODEL", "nvidia/parakeet-tdt-0.6b")
        self.device = os.getenv("PARAKEET_DEVICE", "cuda" if torch.cuda.is_available() else "cpu")
        self.batch_size = int(os.getenv("PARAKEET_BATCH_SIZE", "1"))
        
        logger.info(f"Initializing ParakeetService with model: {self.model_name}, device: {self.device}")
        
        try:
            with self._lock:
                if self._model is None:
                    logger.info("Loading NVIDIA Parakeet TDT 0.6B model. This may take a moment...")
                    
                    # Load the pre-trained Parakeet model from NVIDIA
                    self._model = EncDecRNNTBPEModel.from_pretrained(
                        model_name=self.model_name
                    )
                    
                    # Move model to appropriate device
                    self._model = self._model.to(self.device)
                    self._model.eval()
                    
                    # Set decoding strategy for better accuracy
                    # Note: Some models don't support all decoding options
                    try:
                        decoding_cfg = self._model.cfg.decoding
                        decoding_cfg.strategy = "greedy_batch"
                        # Only set preserve_alignments if it exists in the config
                        if hasattr(decoding_cfg, 'preserve_alignments'):
                            decoding_cfg.preserve_alignments = False
                        self._model.change_decoding_strategy(decoding_cfg)
                    except Exception as decode_err:
                        logger.warning(f"Could not update decoding strategy: {decode_err}")
                        logger.info("Using default decoding strategy")
                    
                    logger.info(f"Parakeet model loaded successfully on {self.device}.")
        except Exception as e:
            logger.error(f"Failed to load Parakeet model: {str(e)}")
            self._model = None
            raise RuntimeError(f"Model initialization failed: {str(e)}")

    def _preprocess_audio(self, audio_path: str) -> str:
        """
        Preprocess audio file to ensure it meets model requirements.
        Parakeet expects 16kHz mono audio.
        """
        try:
            # Load audio file
            audio, sr = librosa.load(audio_path, sr=None, mono=True)
            
            # Resample to 16kHz if needed
            if sr != 16000:
                logger.info(f"Resampling audio from {sr}Hz to 16000Hz")
                audio = librosa.resample(audio, orig_sr=sr, target_sr=16000)
                sr = 16000
            
            # Save preprocessed audio to temporary file
            temp_path = audio_path.replace(os.path.splitext(audio_path)[1], '_preprocessed.wav')
            sf.write(temp_path, audio, sr)
            
            return temp_path
        except Exception as e:
            logger.error(f"Audio preprocessing failed: {str(e)}")
            raise e

    def transcribe_audio(self, audio_path: str, language: Optional[str] = None) -> Dict[str, Any]:
        """
        Transcribes the given audio file using NVIDIA Parakeet TDT 0.6B.
        
        Note: Parakeet TDT 0.6B is primarily trained on English.
        Language parameter is kept for API compatibility but may not affect results.
        """
        if self._model is None:
            raise RuntimeError("Parakeet model is not initialized.")

        if not os.path.exists(audio_path):
            raise FileNotFoundError(f"Audio file not found at: {audio_path}")

        logger.info(f"Starting transcription for {audio_path}")
        
        preprocessed_path = None
        try:
            # Preprocess audio to 16kHz mono
            preprocessed_path = self._preprocess_audio(audio_path)
            
            # Get audio duration
            audio_data, sr = librosa.load(preprocessed_path, sr=16000)
            duration = len(audio_data) / sr
            
            # Transcribe using Parakeet
            # Note: EncDecRNNTModel uses 'audio' parameter, not 'paths2audio_files'
            with torch.no_grad():
                transcriptions = self._model.transcribe(
                    audio=[preprocessed_path],
                    batch_size=self.batch_size
                )
            
            # Extract transcript text
            # Transcriptions is a list of Hypothesis objects
            if transcriptions and len(transcriptions) > 0:
                # Get the first hypothesis
                hypothesis = transcriptions[0]
                # Extract text from hypothesis object
                if hasattr(hypothesis, 'text'):
                    transcript_text = hypothesis.text
                elif isinstance(hypothesis, str):
                    transcript_text = hypothesis
                else:
                    transcript_text = str(hypothesis)
            else:
                transcript_text = ""
            
            result = {
                "success": True,
                "language": language if language else "en",  # Parakeet is primarily English
                "language_probability": 1.0,  # Parakeet doesn't provide language probability
                "duration": duration,
                "transcript": transcript_text.strip() if transcript_text else ""
            }
            
            logger.info(f"Transcription completed successfully. Duration: {duration:.2f}s")
            return result
            
        except Exception as e:
            logger.error(f"Transcription failed: {str(e)}")
            raise e
        finally:
            # Cleanup preprocessed file
            if preprocessed_path and os.path.exists(preprocessed_path):
                try:
                    os.remove(preprocessed_path)
                    logger.debug(f"Cleaned up preprocessed file: {preprocessed_path}")
                except Exception as e:
                    logger.warning(f"Failed to delete preprocessed file: {e}")

# Create a singleton instance to be imported by routes
def get_parakeet_service() -> ParakeetService:
    return ParakeetService()

