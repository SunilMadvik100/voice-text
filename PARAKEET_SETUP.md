# Parakeet Model Setup Guide

This guide explains how to set up and use NVIDIA Parakeet models with the Voice-to-Text application.

## Important: Hugging Face Authentication Required

NVIDIA Parakeet models on Hugging Face require authentication. You need to:
1. Create a Hugging Face account
2. Accept the model license agreement
3. Generate an access token
4. Configure authentication

## Step-by-Step Setup

### 1. Create Hugging Face Account

1. Go to [huggingface.co](https://huggingface.co)
2. Click "Sign Up" and create a free account
3. Verify your email address

### 2. Accept Model License

Visit the model page and accept the license:
- **Parakeet RNNT 1.1B**: https://huggingface.co/nvidia/parakeet-rnnt-1.1b
- Click "Agree and access repository"

### 3. Generate Access Token

1. Go to [Settings > Access Tokens](https://huggingface.co/settings/tokens)
2. Click "New token"
3. Name it (e.g., "voice-text-app")
4. Select "Read" permission
5. Click "Generate token"
6. **Copy the token** (you won't see it again!)

### 4. Configure Authentication

#### Option A: Using Environment Variable (Recommended)

Add to your shell profile (`~/.bashrc`, `~/.zshrc`, or `~/.bash_profile`):

```bash
export HUGGING_FACE_HUB_TOKEN="your_token_here"
```

Then reload:
```bash
source ~/.bashrc  # or ~/.zshrc
```

#### Option B: Using huggingface-cli

```bash
# Activate your virtual environment first
source venv/bin/activate

# Login to Hugging Face
huggingface-cli login

# Paste your token when prompted
```

#### Option C: Programmatic (in code)

Create a `.env` file entry:
```env
HUGGING_FACE_HUB_TOKEN=your_token_here
```

Then the app will use it automatically.

### 5. Update Configuration

Edit `.env` file:

```env
ASR_MODEL_TYPE=parakeet
PARAKEET_MODEL=nvidia/parakeet-rnnt-1.1b
PARAKEET_DEVICE=cpu          # or 'cuda' if you have NVIDIA GPU
PARAKEET_BATCH_SIZE=1
```

### 6. Install Dependencies

```bash
# Activate virtual environment
source venv/bin/activate

# Install/update dependencies
pip install -r requirements.txt
```

### 7. Test the Setup

```bash
# Start the application
python -m uvicorn app.main:app --host 127.0.0.1 --port 8001 --reload
```

On first run, the model will be downloaded (~1.1 GB). This may take several minutes.

## Available Parakeet Models

### 1. Parakeet RNNT 1.1B (Recommended)
- **Model ID**: `nvidia/parakeet-rnnt-1.1b`
- **Size**: ~1.1 GB
- **Language**: English
- **Best for**: General English transcription
- **License**: Requires acceptance on Hugging Face

### 2. Parakeet CTC 1.1B
- **Model ID**: `nvidia/parakeet-ctc-1.1b`
- **Size**: ~1.1 GB
- **Language**: English
- **Best for**: Fast English transcription

### 3. Parakeet TDT 0.6B
- **Model ID**: `nvidia/parakeet-tdt-0.6b`
- **Size**: ~600 MB
- **Language**: English
- **Note**: May require special access or different authentication

## Troubleshooting

### Error: "Repository Not Found" or "401 Client Error"

**Cause**: Authentication issue or model access not granted

**Solutions**:
1. Verify you've accepted the model license on Hugging Face
2. Check your token is valid: `huggingface-cli whoami`
3. Re-login: `huggingface-cli login`
4. Ensure token has "Read" permission

### Error: "Invalid username or password"

**Cause**: Token not configured or expired

**Solutions**:
1. Generate a new token on Hugging Face
2. Login again: `huggingface-cli login`
3. Or set environment variable: `export HUGGING_FACE_HUB_TOKEN="your_token"`

### Error: "No module named 'faster_whisper'"

**Cause**: Dependencies not installed

**Solution**:
```bash
source venv/bin/activate
pip install -r requirements.txt
```

### Model Download is Slow

**Normal**: First download can take 5-15 minutes depending on internet speed
- Parakeet RNNT 1.1B: ~1.1 GB
- Models are cached in `~/.cache/huggingface/`
- Subsequent runs will be instant

### Out of Memory Error

**Solutions**:
1. Use smaller model: `nvidia/parakeet-tdt-0.6b` (600 MB)
2. Reduce batch size in `.env`: `PARAKEET_BATCH_SIZE=1`
3. Close other applications
4. Use Whisper instead (more memory efficient)

## Recommended Setup for Different Systems

### Mac (No NVIDIA GPU)
```env
# Use Whisper instead (better for Mac)
ASR_MODEL_TYPE=whisper
WHISPER_MODEL=small
WHISPER_DEVICE=cpu
WHISPER_COMPUTE_TYPE=int8
```

**Why?** Whisper is optimized for CPU and doesn't require authentication.

### Windows/Linux with NVIDIA GPU
```env
ASR_MODEL_TYPE=parakeet
PARAKEET_MODEL=nvidia/parakeet-rnnt-1.1b
PARAKEET_DEVICE=cuda
PARAKEET_BATCH_SIZE=1
```

### Windows/Linux without GPU
```env
# Use Whisper (faster on CPU)
ASR_MODEL_TYPE=whisper
WHISPER_MODEL=small
WHISPER_DEVICE=cpu
WHISPER_COMPUTE_TYPE=int8
```

## Verifying Authentication

Test if authentication works:

```bash
# Activate virtual environment
source venv/bin/activate

# Test Hugging Face access
python -c "from huggingface_hub import whoami; print(whoami())"
```

If successful, you'll see your username and email.

## Alternative: Use Whisper (No Authentication Required)

If you encounter persistent authentication issues, Whisper is an excellent alternative:

**Advantages**:
- No authentication required
- Multilingual support (99+ languages)
- Optimized for CPU
- Smaller models available
- Easier setup

**Setup**:
```env
ASR_MODEL_TYPE=whisper
WHISPER_MODEL=small
WHISPER_DEVICE=cpu
WHISPER_COMPUTE_TYPE=int8
```

## Security Notes

- **Never commit tokens to git**: Add `.env` to `.gitignore`
- **Keep tokens private**: Don't share in screenshots or logs
- **Rotate tokens**: Generate new tokens if compromised
- **Use read-only tokens**: Don't give write permissions unless needed

## Support

For Parakeet-specific issues:
- [NVIDIA NeMo Documentation](https://docs.nvidia.com/deeplearning/nemo/user-guide/docs/en/stable/)
- [Hugging Face Hub Documentation](https://huggingface.co/docs/hub/index)
- [Parakeet Model Card](https://huggingface.co/nvidia/parakeet-rnnt-1.1b)

For application issues:
- Check [INSTALLATION.md](INSTALLATION.md)
- Check [MAC_SETUP.md](MAC_SETUP.md) for Mac-specific help
- Review application logs for detailed error messages