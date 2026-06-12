import os
import logging
from fastapi import FastAPI, Request, status
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from app.routes import transcription
from app.services.model_factory import get_model_factory

# Load environment variables
load_dotenv()

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Voice-to-Text API",
    description="Offline speech-to-text API using Faster-Whisper",
    version="1.0.0",
    docs_url="/docs",
    redoc_url=None,
    debug=True
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Directories
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")
TEMPLATES_DIR = os.path.join(BASE_DIR, "templates")
UPLOAD_DIR = os.path.join(STATIC_DIR, "uploads")

# Ensure required directories exist
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(os.path.join(STATIC_DIR, "css"), exist_ok=True)
os.makedirs(os.path.join(STATIC_DIR, "js"), exist_ok=True)

# Mount static files
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

# Templates
templates = Jinja2Templates(directory=TEMPLATES_DIR)

# Include routers
app.include_router(transcription.router, prefix="/api", tags=["transcription"])

@app.on_event("startup")
async def startup_event():
    """
    Initialize the configured ASR model on application startup.
    This prevents the first request from taking too long.
    """
    logger.info("Application starting up...")
    try:
        # This will load the configured model into memory
        model_factory = get_model_factory()
        # Pre-load the default model
        model_factory.get_service()
        logger.info(f"Application startup complete. Available models: {model_factory.get_available_models()}")
    except Exception as e:
        logger.error(f"Startup error: {e}")
        logger.warning("Application will continue, but model may not be available.")

@app.get("/", response_class=HTMLResponse, tags=["ui"])
async def root(request: Request):
    """
    Serve the main frontend UI.
    """
    return templates.TemplateResponse(request=request, name="index.html")

@app.get("/health", tags=["health"])
async def health_check():
    """
    Simple health check endpoint.
    """
    return {"status": "ok", "message": "Voice-to-Text service is running."}
