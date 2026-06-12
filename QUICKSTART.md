# Quick Start Guide

Get up and running with the Voice-to-Text application in minutes!

## Prerequisites
- Python 3.11+ installed
- FFmpeg installed and in PATH
- Git (for cloning)

## Installation Commands

### Step 1: Clone Repository
```bash
git clone https://github.com/DarshanCHMSR/voice-text.git
cd voice-text
```

### Step 2: Setup and Run

#### On macOS/Linux:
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

#### On Windows:
```cmd
# Quick start with batch file
start.bat

# OR manually:
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8001 --reload
```

### Step 3: Access the Application
Open your browser and navigate to: **http://localhost:8001**

## Testing the Application

### 1. Web Interface Test
1. Open: `http://localhost:8001`
2. You'll see a modern UI with two tabs: "Upload Audio" and "Record Audio"

### 2. File Upload Test
1. Drag and drop an audio file (WAV, MP3, M4A, OGG, WEBM)
2. Or click "Browse Files" to select a file
3. Select ASR Model:
   - **Whisper**: Multilingual, CPU-friendly
   - **Parakeet TDT 0.6B**: English-only, GPU-optimized
   - Or leave as "Use Default" to use `.env` configuration
4. Select language (or leave as "Auto Detect")
5. Click "Transcribe"
6. View results with detected language, duration, and transcript

### 3. Microphone Recording Test
1. Switch to "Record Audio" tab
2. Click "Start Recording" (grant microphone permission when prompted)
3. Speak into your microphone
4. Click "Stop Recording"
5. Select model and click "Transcribe" to convert speech to text

### 4. API Testing
- **Swagger Documentation**: `http://localhost:8001/docs`
- **Health Check**: `http://localhost:8001/health`
- **Test API Endpoint**:
  ```bash
  # Using default model
  curl -X POST "http://localhost:8001/api/transcribe" \
    -F "file=@audio.wav"
  
  # Using Whisper
  curl -X POST "http://localhost:8001/api/transcribe" \
    -F "file=@audio.wav" \
    -F "model_type=whisper"
  
  # Using Parakeet
  curl -X POST "http://localhost:8001/api/transcribe" \
    -F "file=@audio.wav" \
    -F "model_type=parakeet"
  ```

## Configuration

Edit `.env` file to set default model:

```env
# Choose default model
ASR_MODEL_TYPE=whisper  # or 'parakeet'

# Whisper settings
WHISPER_MODEL=small
WHISPER_DEVICE=cpu
WHISPER_COMPUTE_TYPE=int8

# Parakeet settings (for GPU)
PARAKEET_MODEL=nvidia/parakeet-tdt-0.6b
PARAKEET_DEVICE=cuda
PARAKEET_BATCH_SIZE=1
```

## Key Features to Test

✅ **Auto-language detection**: Upload audio in different languages (Whisper)  
✅ **File size limit**: Max 50MB enforced  
✅ **Supported formats**: WAV, MP3, M4A, OGG, WEBM  
✅ **Copy/Download**: Use buttons to copy or download transcripts  
✅ **Dark mode**: Modern glassmorphism UI  
✅ **Real-time recording**: Timer shows recording duration  
✅ **Model selection**: Choose between Whisper and Parakeet  

## Troubleshooting

### FFmpeg Not Found
```bash
# macOS
brew install ffmpeg

# Ubuntu/Debian
sudo apt-get install ffmpeg

# Windows
# Download from ffmpeg.org and add to PATH
```

### Port Already in Use
```bash
# Use a different port
python -m uvicorn app.main:app --host 127.0.0.1 --port 8002 --reload
```

### Dependencies Installation Issues
```bash
# Upgrade pip first
pip install --upgrade pip

# Then retry
pip install -r requirements.txt
```

## Next Steps

- Read [README.md](README.md) for detailed features and configuration
- Check [INSTALLATION.md](INSTALLATION.md) for comprehensive setup guide
- Explore API at `http://localhost:8001/docs`

## Support

For detailed troubleshooting and advanced configuration, see:
- [INSTALLATION.md](INSTALLATION.md) - Complete installation guide
- [README.md](README.md) - Full documentation