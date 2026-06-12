import os
import shutil
import time
import uuid
import logging
from typing import Optional
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from app.services.model_factory import get_model_factory

router = APIRouter()
logger = logging.getLogger(__name__)

# Constants
UPLOAD_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static", "uploads")
MAX_UPLOAD_SIZE = 50 * 1024 * 1024 # 50 MB
ALLOWED_EXTENSIONS = {".wav", ".mp3", ".m4a", ".ogg", ".webm"}
ALLOWED_MIME_TYPES = {
    "audio/wav", "audio/x-wav", "audio/mpeg", "audio/mp3", 
    "audio/mp4", "audio/x-m4a", "audio/ogg", "audio/webm"
}

# Ensure upload directory exists
os.makedirs(UPLOAD_DIR, exist_ok=True)

class TranscriptionResponse(BaseModel):
    success: bool
    language: str
    duration: float
    transcript: str

@router.post("/transcribe", response_model=TranscriptionResponse)
async def transcribe(
    file: UploadFile = File(...),
    language: Optional[str] = Form(None),
    model_type: Optional[str] = Form(None)
):
    """
    Upload an audio file and transcribe it to text using the configured ASR model.
    
    Args:
        file: Audio file to transcribe
        language: Optional language code (e.g., 'en', 'hi', 'ta')
        model_type: Optional model type override ('whisper' or 'parakeet').
                   If not provided, uses ASR_MODEL_TYPE from .env
    """
    logger.info(f"Received file upload request. Filename: {file.filename}, Content-Type: {file.content_type}")
    
    start_time = time.time()
    
    # 1. Validation
    if not file.filename:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No file provided")

    # Extension validation
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        logger.warning(f"Invalid file extension: {ext}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail=f"Unsupported file format. Allowed: {', '.join(ALLOWED_EXTENSIONS)}"
        )

    # Content-Type validation
    if file.content_type not in ALLOWED_MIME_TYPES and not file.content_type.startswith("audio/"):
        logger.warning(f"Invalid content type: {file.content_type}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Invalid MIME type. Only audio files are allowed."
        )

    # Convert language string from frontend if empty
    if language == "" or language == "null":
        language = None

    # Sanitize filename and create unique path
    safe_filename = f"{uuid.uuid4().hex}{ext}"
    file_path = os.path.join(UPLOAD_DIR, safe_filename)

    try:
        # 2. Save file and check size limit
        file_size = 0
        with open(file_path, "wb") as buffer:
            while chunk := await file.read(8192):
                file_size += len(chunk)
                if file_size > MAX_UPLOAD_SIZE:
                    raise HTTPException(
                        status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                        detail=f"File exceeds maximum size of {MAX_UPLOAD_SIZE // (1024*1024)}MB."
                    )
                buffer.write(chunk)
                
        logger.info(f"File saved temporarily to {file_path}. Size: {file_size / 1024 / 1024:.2f} MB")

        # 3. Process with Model Factory (supports both Whisper and Parakeet)
        model_factory = get_model_factory()
        
        # Transcribe using the selected model (from .env or user override)
        result = model_factory.transcribe_audio(
            file_path,
            language=language,
            model_type=model_type
        )

        execution_time = time.time() - start_time
        logger.info(f"Request completed in {execution_time:.2f} seconds.")

        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "success": True,
                "language": result["language"],
                "duration": result["duration"],
                "transcript": result["transcript"],
                "execution_time": execution_time
            }
        )

    except HTTPException as he:
        raise he
    except RuntimeError as re:
        logger.error(f"Runtime error during transcription: {str(re)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(re))
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal server error during transcription.")
    finally:
        # 4. Cleanup temporary file
        if os.path.exists(file_path):
            try:
                os.remove(file_path)
                logger.info(f"Cleaned up temporary file: {file_path}")
            except Exception as e:
                logger.error(f"Failed to delete temp file {file_path}: {e}")
