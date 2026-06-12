# Installation Guide

This guide provides detailed instructions for installing and setting up the Voice-to-Text application with support for both Whisper and Parakeet models.

## Prerequisites

### Required Software
1. **Python 3.11 or higher**
   - Download from [python.org](https://www.python.org/downloads/)
   - Verify installation: `python --version`

2. **FFmpeg**
   - **Windows**: Download from [ffmpeg.org](https://ffmpeg.org/download.html) and add to PATH
   - **macOS**: `brew install ffmpeg`
   - **Linux**: `sudo apt-get install ffmpeg` (Ubuntu/Debian) or `sudo yum install ffmpeg` (CentOS/RHEL)
   - Verify installation: `ffmpeg -version`

### Optional (for Parakeet Model)
3. **CUDA Toolkit** (for GPU acceleration with Parakeet)
   - Download from [NVIDIA CUDA Toolkit](https://developer.nvidia.com/cuda-downloads)
   - Required for optimal Parakeet performance
   - Verify installation: `nvcc --version`

## Installation Steps

### 1. Clone or Download the Repository
```bash
cd /Users/advik/Documents/LearnCurve/VTT:STT/voice-text
```

### 2. Create Virtual Environment
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate

# macOS/Linux:
source venv/bin/activate
```

### 3. Install Dependencies

#### Option A: Install All Dependencies (Whisper + Parakeet)
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

**Note**: This will install both Whisper and Parakeet dependencies. The first installation may take 10-20 minutes as it downloads PyTorch, NeMo, and other large packages.

#### Option B: Install Only Whisper (Lighter Installation)
If you only want to use Whisper and don't need Parakeet:

```bash
pip install --upgrade pip
pip install fastapi>=0.100.0
pip install uvicorn>=0.23.0
pip install faster-whisper>=1.0.0
pip install python-multipart>=0.0.6
pip install jinja2>=3.1.2
pip install python-dotenv>=1.0.0
```

Then update `.env` to use only Whisper:
```env
ASR_MODEL_TYPE=whisper
```

### 4. Configure the Application

Create or edit the `.env` file in the project root:

```env
# Choose your default model
ASR_MODEL_TYPE=whisper  # or 'parakeet'

# Whisper Configuration
WHISPER_MODEL=small
WHISPER_DEVICE=cpu
WHISPER_COMPUTE_TYPE=int8

# Parakeet Configuration (if using Parakeet)
PARAKEET_MODEL=nvidia/parakeet-tdt-0.6b
PARAKEET_DEVICE=cuda
PARAKEET_BATCH_SIZE=1
```

### 5. First Run - Model Download

On the first run, the selected model will be automatically downloaded:

- **Whisper 'small'**: ~244 MB
- **Whisper 'medium'**: ~769 MB
- **Whisper 'large-v3'**: ~3 GB
- **Parakeet TDT 0.6B**: ~600 MB

The models are cached locally, so subsequent runs will be faster.

## Running the Application

### Windows
```cmd
start.bat
```

### macOS/Linux
```bash
# Activate virtual environment
source venv/bin/activate

# Start the server
python -m uvicorn app.main:app --host 127.0.0.1 --port 8001 --reload
```

### Access the Application
Open your browser and navigate to:
- **Web Interface**: http://localhost:8001
- **API Documentation**: http://localhost:8001/docs

## Troubleshooting

### Common Issues

#### 1. FFmpeg Not Found
**Error**: `FileNotFoundError: [Errno 2] No such file or directory: 'ffmpeg'`

**Solution**:
- Ensure FFmpeg is installed and added to your system PATH
- Windows: Add FFmpeg bin directory to PATH environment variable
- Verify: `ffmpeg -version` should work in terminal

#### 2. CUDA/GPU Issues (Parakeet)
**Error**: `RuntimeError: CUDA out of memory` or `CUDA not available`

**Solutions**:
- Ensure CUDA Toolkit is properly installed
- Check GPU availability: `python -c "import torch; print(torch.cuda.is_available())"`
- If no GPU, set `PARAKEET_DEVICE=cpu` in `.env` (slower but works)
- Reduce `PARAKEET_BATCH_SIZE` to 1 if memory issues persist

#### 3. Model Download Fails
**Error**: Connection timeout or download interrupted

**Solutions**:
- Check internet connection
- Try again - downloads will resume from where they stopped
- For Parakeet, manually download from Hugging Face if needed

#### 4. Import Errors
**Error**: `ModuleNotFoundError: No module named 'nemo'` or similar

**Solutions**:
- Ensure virtual environment is activated
- Reinstall dependencies: `pip install -r requirements.txt`
- For Parakeet issues, try: `pip install nemo_toolkit[asr] --upgrade`

#### 5. Port Already in Use
**Error**: `Address already in use`

**Solution**:
- Change port in start command: `--port 8002`
- Or kill the process using port 8001

### Performance Tips

#### For CPU Users (Whisper)
- Use `WHISPER_MODEL=small` or `base` for faster inference
- Set `WHISPER_COMPUTE_TYPE=int8` for optimal CPU performance
- Expect ~2-5x real-time processing speed

#### For GPU Users (Parakeet)
- Use `PARAKEET_DEVICE=cuda` for best performance
- Parakeet is optimized for English and works best on GPU
- Expect near real-time or faster processing

#### Memory Considerations
- **Whisper small**: ~1 GB RAM
- **Whisper medium**: ~2 GB RAM
- **Whisper large**: ~4 GB RAM
- **Parakeet**: ~2 GB GPU VRAM (CUDA) or ~3 GB RAM (CPU)

## Updating

To update the application:

```bash
# Activate virtual environment
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Pull latest changes (if using git)
git pull

# Update dependencies
pip install -r requirements.txt --upgrade
```

## Uninstallation

To completely remove the application:

```bash
# Deactivate virtual environment
deactivate

# Remove virtual environment directory
rm -rf venv  # or rmdir /s venv on Windows

# Remove model cache (optional)
# Whisper models: ~/.cache/whisper/
# Parakeet models: ~/.cache/huggingface/
```

## Support

For issues or questions:
1. Check the [README.md](README.md) for configuration options
2. Review the [API documentation](http://localhost:8001/docs) when running
3. Check application logs for detailed error messages

## System Requirements

### Minimum Requirements
- **CPU**: Dual-core processor
- **RAM**: 4 GB
- **Storage**: 5 GB free space
- **OS**: Windows 10+, macOS 10.14+, or Linux

### Recommended Requirements (for Parakeet)
- **CPU**: Quad-core processor
- **RAM**: 8 GB
- **GPU**: NVIDIA GPU with 4+ GB VRAM and CUDA support
- **Storage**: 10 GB free space
- **OS**: Windows 10+, macOS 10.14+, or Linux with CUDA drivers