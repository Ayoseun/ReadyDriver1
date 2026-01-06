# Ollama Performance Optimization Guide

## Current Performance Issue
The first AI response takes **30+ seconds** because the model needs to load into RAM. Subsequent responses should be much faster (2-5 seconds).

## Quick Fixes

### 1. Keep Model Loaded (Recommended)
Tell Ollama to keep the model in memory permanently:

```bash
# Set model to stay loaded for 24 hours
export OLLAMA_KEEP_ALIVE=24h

# Or restart Ollama with this setting
launchctl setenv OLLAMA_KEEP_ALIVE 24h
brew services restart ollama
```

### 2. Use a Smaller/Faster Model
Switch to a lighter model for faster responses:

```bash
# Unload current model
ollama rm llama3.2

# Install smaller model (1.3GB vs 2GB)
ollama pull llama3.2:1b

# Or use an even faster model
ollama pull phi3:mini  # 2.3GB but optimized for speed
```

**Performance Comparison:**
| Model | Size | Speed | Quality |
|-------|------|-------|---------|
| llama3.2:1b | 1.3GB | ⚡⚡⚡ Fast (1-3s) | ⭐⭐ Good |
| llama3.2:3b | 2GB | ⚡⚡ Medium (2-5s) | ⭐⭐⭐ Great |
| phi3:mini | 2.3GB | ⚡⚡⚡ Fast (1-2s) | ⭐⭐⭐ Great |
| mistral | 4GB | ⚡ Slow (5-10s) | ⭐⭐⭐⭐ Excellent |

### 3. Pre-load Model at Startup
Keep a terminal running this command:

```bash
# This keeps the model warm
while true; do
  ollama run llama3.2 "hi" > /dev/null 2>&1
  sleep 300  # Every 5 minutes
done
```

Or add to your startup script:

```bash
# Add to ~/.zshrc or ~/.bash_profile
ollama run llama3.2 "hi" > /dev/null 2>&1 &
```

### 4. Increase Ollama Memory (If You Have RAM)
Edit Ollama config to allocate more memory:

```bash
# Check current settings
ollama ps

# For 8GB+ Macs, increase context size
# Add to launchd config or environment
export OLLAMA_NUM_THREADS=4
export OLLAMA_MAX_LOADED_MODELS=1
```

### 5. Use Streaming Responses (Advanced)
Modify the AI brain to stream responses word-by-word instead of waiting for complete response. This makes it *feel* faster even if total time is similar.

## Best Setup for ReadyDriver1

For a dashcam copilot, **speed is critical**. Recommended setup:

```bash
# 1. Use the fastest small model
ollama pull llama3.2:1b

# 2. Keep it loaded permanently
export OLLAMA_KEEP_ALIVE=24h
brew services restart ollama

# 3. Warm it up at boot
ollama run llama3.2:1b "hi" > /dev/null 2>&1 &
```

**Expected performance after optimization:**
- First request: 5-10 seconds (one-time model load)
- Subsequent requests: 1-3 seconds ⚡

## Testing Performance

Test your optimizations:

```bash
# Test speed
time ollama run llama3.2:1b "What is 2+2?"

# Should be under 3 seconds on second run
time ollama run llama3.2:1b "Hello"
```

## Alternative: GPU Acceleration (Raspberry Pi Won't Have This)

If running on a Mac with Apple Silicon (M1/M2/M3):
- Ollama automatically uses Metal GPU acceleration
- Should already be fast
- Check with: `ollama ps` (look for GPU usage)

## Monitor Performance

```bash
# Check what's loaded in memory
ollama ps

# Check system resources
top -pid $(pgrep ollama)

# Test end-to-end with ReadyDriver1
python tests/test_ollama.py
```

## Expected Improvements

| Optimization | First Request | Subsequent Requests |
|--------------|---------------|---------------------|
| No optimization | 30s | 5-10s |
| Keep-alive enabled | 10s | 2-5s |
| Smaller model (1b) | 5s | 1-3s ⚡ |
| Pre-warmed model | 3s | 1-2s ⚡⚡ |

---

**Bottom Line:** Use `llama3.2:1b` with `OLLAMA_KEEP_ALIVE=24h` for best real-time driving assistant performance!