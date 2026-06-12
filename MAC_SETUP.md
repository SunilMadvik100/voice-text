# Mac Setup Guide for Voice-to-Text Application

This guide is specifically for Mac users setting up the Voice-to-Text application with both Whisper and Parakeet models.

## Mac GPU Support - Important Information

### NVIDIA GPU on Mac
**Note**: Modern Macs (M1, M2, M3 chips) do **NOT** have NVIDIA GPUs. They use Apple Silicon (ARM-based) processors with integrated GPUs.

- **Intel Macs**: Most Intel Macs also don't have NVIDIA GPUs (they use AMD or Intel integrated graphics)
- **CUDA Support**: CUDA is NVIDIA-specific and **not available on Mac**

### Parakeet on Mac

**Good News**: Parakeet TDT 0.6B works perfectly fine on Mac CPU! 

While Parakeet is optimized for NVIDIA GPUs, it will automatically fall back to CPU mode on Mac systems. Performance will be slower than GPU but still functional.

## Recommended Configuration for Mac

### Option 1: Use Whisper (Recommended for Mac)
Whisper is highly optimized for CPU and works excellently on Mac:

```env
ASR_MODEL_TYPE=whisper
WHISPER_MODEL=small          # or 'base' for faster, 'medium' for better accuracy
WHISPER_DEVICE=cpu
WHISPER_COMPUTE_TYPE=int8
```

**Performance**: 2-5x real-time on modern Macs

### Option 2: Use Parakeet on CPU
Parakeet will work on Mac CPU but will be slower:

```env
ASR_MODEL_TYPE=parakeet
PARAKEET_MODEL=nvidia/parakeet-tdt-0.6b
PARAKEET_DEVICE=cpu          # Must use 'cpu' on Mac
PARAKEET_BATCH_SIZE=1
```

**Performance**: 5-10x slower than GPU, but still functional for English transcription

## Installation Steps for Mac

### 1. Install Prerequisites

#### Install Homebrew (if not already installed)
```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

#### Install Python 3.11+
```bash
brew install python@3.11
```

#### Install FFmpeg
```bash
brew install ffmpeg
```

Verify installations:
```bash
python3 --version  # Should show 3.11 or higher
ffmpeg -version    # Should show FFmpeg version
```

### 2. Clone and Setup

```bash
# Clone repository
git clone https://github.com/DarshanCHMSR/voice-text.git
cd voice-text

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Upgrade pip
pip install --upgrade pip

# Install dependencies
pip install -r requirements.txt
```

**Note**: First installation may take 10-20 minutes as it downloads PyTorch and other large packages.

### 3. Configure for Mac

Edit `.env` file:

```env
# For Mac, use Whisper (recommended)
ASR_MODEL_TYPE=whisper
WHISPER_MODEL=small
WHISPER_DEVICE=cpu
WHISPER_COMPUTE_TYPE=int8

# OR use Parakeet on CPU (slower but works)
# ASR_MODEL_TYPE=parakeet
# PARAKEET_MODEL=nvidia/parakeet-tdt-0.6b
# PARAKEET_DEVICE=cpu
# PARAKEET_BATCH_SIZE=1
```

### 4. Run the Application

```bash
# Make sure virtual environment is activated
source venv/bin/activate

# Start the server
python -m uvicorn app.main:app --host 127.0.0.1 --port 8001 --reload
```

### 5. Access the Application

Open your browser: **http://localhost:8001**

## Mac-Specific Performance Tips

### For Best Performance on Mac

1. **Use Whisper with 'small' or 'base' model**
   - Fastest on Mac CPU
   - Excellent accuracy
   - Supports 99+ languages

2. **Close other applications**
   - Free up CPU resources
   - Improves transcription speed

3. **Use shorter audio files**
   - Break long recordings into smaller chunks
   - Faster processing and better memory usage

### Apple Silicon (M1/M2/M3) Optimization

Apple Silicon Macs have excellent CPU performance. For optimal results:

```env
ASR_MODEL_TYPE=whisper
WHISPER_MODEL=small          # or 'medium' for M2/M3 Pro/Max
WHISPER_DEVICE=cpu
WHISPER_COMPUTE_TYPE=int8
```

**Expected Performance on Apple Silicon**:
- M1/M2: ~2-3x real-time with 'small' model
- M2 Pro/Max: ~3-5x real-time with 'medium' model
- M3 Pro/Max: ~4-6x real-time with 'medium' model

## Checking Your Mac's GPU

To check what GPU your Mac has:

```bash
# Check system information
system_profiler SPDisplaysDataType
```

**Common Results**:
- **Apple M1/M2/M3**: Integrated Apple GPU (not NVIDIA)
- **Intel Iris/UHD**: Intel integrated graphics (not NVIDIA)
- **AMD Radeon**: AMD GPU (not NVIDIA)

**Conclusion**: If you don't see "NVIDIA" in the output, you must use `PARAKEET_DEVICE=cpu` or stick with Whisper.

## Model Comparison on Mac

| Feature | Whisper (CPU) | Parakeet (CPU) |
|---------|---------------|----------------|
| **Speed on Mac** | Fast (2-5x RT) | Slower (0.1-0.5x RT) |
| **Languages** | 99+ languages | English only |
| **Accuracy** | Excellent | Excellent (English) |
| **Memory Usage** | 1-2 GB | 2-3 GB |
| **Recommendation** | ✅ **Recommended** | ⚠️ Use only for English |

**RT = Real-time** (1x RT means 1 minute of audio takes 1 minute to process)

## Troubleshooting Mac Issues

### Issue: "No module named 'torch'"
```bash
pip install torch torchaudio --upgrade
```

### Issue: "FFmpeg not found"
```bash
brew install ffmpeg
# Restart terminal after installation
```

### Issue: "Permission denied"
```bash
# Make sure you're in the virtual environment
source venv/bin/activate

# If still issues, try:
chmod +x venv/bin/activate
```

### Issue: Slow Performance with Parakeet
**Solution**: Switch to Whisper for better Mac performance:
```env
ASR_MODEL_TYPE=whisper
WHISPER_MODEL=small
```

### Issue: "Address already in use"
```bash
# Use a different port
python -m uvicorn app.main:app --host 127.0.0.1 --port 8002 --reload
```

## Recommended Setup for Mac Users

**Best Configuration**:
```env
ASR_MODEL_TYPE=whisper
WHISPER_MODEL=small
WHISPER_DEVICE=cpu
WHISPER_COMPUTE_TYPE=int8
```

This provides:
- ✅ Fast performance on Mac
- ✅ Multilingual support
- ✅ Low memory usage
- ✅ Excellent accuracy
- ✅ No GPU required

## Summary

- **Mac does NOT have NVIDIA GPUs** (uses Apple Silicon or AMD/Intel graphics)
- **Parakeet works on Mac CPU** but is slower than on NVIDIA GPU
- **Whisper is recommended for Mac** - optimized for CPU, fast, and multilingual
- **Both models work perfectly** - choose based on your needs:
  - **Whisper**: Best for Mac, multilingual, fast
  - **Parakeet**: English-only, slower on CPU but still functional

For most Mac users, **Whisper is the better choice** due to superior CPU optimization and multilingual support.