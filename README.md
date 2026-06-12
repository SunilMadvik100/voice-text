# Voice-to-Text Application

A production-ready, completely offline Voice-to-Text web application using FastAPI with support for multiple ASR models (Faster-Whisper and NVIDIA Parakeet TDT 0.6B), and modern vanilla web technologies.

## Features

- **Multiple ASR Models**: Choose between Faster-Whisper or NVIDIA Parakeet TDT 0.6B
- **Completely Offline**: All processing runs 100% locally - no data leaves your machine
- **Microphone Support**: Record audio directly from your browser
- **File Upload**: Drag and drop audio files (WAV, MP3, M4A, OGG, WEBM)
- **Auto-Language Detection**: Automatically detects the spoken language (Whisper)
- **Multilingual Support**: English, Indian English, Hindi, Kannada, Tamil, Telugu, Malayalam, Marathi, Bengali (Whisper)
- **Modern UI**: Glassmorphism design with Dark Mode support and Google Material Symbols
- **Performant**: Optimized for both CPU (Whisper with INT8) and GPU (Parakeet) inference

## Requirements

- Python 3.11+
- FFmpeg (Must be installed and added to your system PATH)
- CUDA-capable GPU (optional - for Parakeet GPU acceleration on Windows/Linux with NVIDIA GPU)

**Note for Mac Users**: Macs don't have NVIDIA GPUs. Both models work perfectly on Mac CPU. See [MAC_SETUP.md](MAC_SETUP.md) for Mac-specific instructions.

## Quick Start

📖 **For detailed setup guides, see:**
- [QUICKSTART.md](QUICKSTART.md) - Quick start guide with all commands
- [MAC_SETUP.md](MAC_SETUP.md) - Mac-specific setup and GPU information
- [INSTALLATION.md](INSTALLATION.md) - Comprehensive installation guide

### Clone Repository
```bash
git clone https://github.com/DarshanCHMSR/voice-text.git
cd voice-text
```

### Installation and Execution

**Windows:**
```cmd
start.bat
```

**macOS/Linux:**
```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start the application
python -m uvicorn app.main:app --host 127.0.0.1 --port 8001 --reload
```

**Access the Application:**
- Web Interface: `http://localhost:8001`
- API Documentation: `http://localhost:8001/docs`
- Health Check: `http://localhost:8001/health`

## Testing the Application

### 1. Test File Upload
- Open browser: `http://localhost:8001`
- Drag and drop an audio file (WAV, MP3, M4A, OGG, WEBM)
- Or click to browse and select a file
- Select model (Whisper/Parakeet) or use default
- Select language (or leave as "Auto Detect")
- Click "Transcribe"
- View results with detected language, duration, and transcript

### 2. Test Microphone Recording
- Switch to "Record Audio" tab
- Click "Start Recording" (grant microphone permission)
- Speak into your microphone
- Click "Stop Recording"
- Select model and click "Transcribe"

### 3. API Testing
- Access Swagger docs: `http://localhost:8001/docs`
- Test the `/api/transcribe` endpoint directly
- Health check: `http://localhost:8001/health`

## Configuration

You can configure the application by editing the `.env` file:

### Model Selection
- `ASR_MODEL_TYPE`: Choose between 'whisper' or 'parakeet' (default: 'whisper')

### Whisper Configuration (when ASR_MODEL_TYPE=whisper)
- `WHISPER_MODEL`: Model size - 'tiny', 'base', 'small', 'medium', 'large-v3' (default: 'small')
- `WHISPER_DEVICE`: 'cpu' or 'cuda' (default: 'cpu')
- `WHISPER_COMPUTE_TYPE`: 'int8', 'float16', or 'float32' (default: 'int8')

### Parakeet Configuration (when ASR_MODEL_TYPE=parakeet)
- `PARAKEET_MODEL`: Model identifier (default: 'nvidia/parakeet-tdt-0.6b')
- `PARAKEET_DEVICE`: 'cpu' or 'cuda' (default: 'cuda', GPU recommended)
- `PARAKEET_BATCH_SIZE`: Batch size for inference (default: '1')

### Model Comparison

| Feature | Whisper | Parakeet TDT 0.6B |
|---------|---------|-------------------|
| **Languages** | 99+ languages | English (optimized) |
| **Model Size** | 244MB - 3GB | ~600MB |
| **Best Device** | CPU (INT8) or GPU | GPU (CUDA) |
| **Accuracy** | Excellent multilingual | Excellent English |
| **Speed** | Fast on CPU | Very fast on GPU |
| **Use Case** | Multilingual, CPU-friendly | English-only, GPU-optimized |

## API Usage

The transcription endpoint supports model selection:

```bash
# Use default model from .env
curl -X POST "http://localhost:8001/api/transcribe" \
  -F "file=@audio.wav"

# Override to use Whisper
curl -X POST "http://localhost:8001/api/transcribe" \
  -F "file=@audio.wav" \
  -F "model_type=whisper"

# Override to use Parakeet
curl -X POST "http://localhost:8001/api/transcribe" \
  -F "file=@audio.wav" \
  -F "model_type=parakeet"
```

## Project Structure
```
voice-to-text/
├── app/
│   ├── main.py                    # App entry point
│   ├── routes/
│   │   └── transcription.py       # API endpoints
│   ├── services/
│   │   ├── model_factory.py       # Model selection & management
│   │   ├── whisper_service.py     # Whisper model handling
│   │   └── parakeet_service.py    # Parakeet model handling
│   ├── static/
│   │   ├── css/style.css          # UI Styling
│   │   ├── js/app.js              # UI Logic
│   │   └── uploads/               # Temp directory for audio files
│   └── templates/
│       └── index.html             # Web interface
├── requirements.txt               # Dependencies
├── .env                           # Config variables
├── start.bat                      # Windows setup/start script
└── README.md                      # Documentation
```

## Troubleshooting

### Parakeet Model Issues
- Ensure CUDA is properly installed if using GPU
- First run will download the model (~600MB)
- If GPU memory is limited, try reducing `PARAKEET_BATCH_SIZE`

### Whisper Model Issues
- First run downloads the selected model
- For faster CPU inference, use 'small' or 'base' models with INT8
- For better accuracy, use 'medium' or 'large-v3' models
