# ReadyDriver1 Voice MVP

AI driving companion with voice interaction, dashcam capabilities, and conversational intelligence.

## Quick Start

### 1. Clone/Create Project
```bash
mkdir readyDriver1-mvp
cd readyDriver1-mvp
```

### 2. Setup Environment
```bash
chmod +x setup.sh
./setup.sh
```

### 3. Configure API Keys
Edit `config.yaml` and add your keys:
- Picovoice Access Key: https://console.picovoice.ai/
- Anthropic API Key: https://console.anthropic.com/

### 4. Run
```bash
source venv/bin/activate
python run.py
```

## System Requirements

- Python 3.9+
- Microphone access
- Speaker/headphones
- Internet connection (for Claude API)
- 2GB RAM minimum
- Linux/macOS/Windows (WSL2)

## Testing
```bash
# Test microphone
python tests/test_audio.py

# Test full pipeline
python tests/test_integration.py
```

## Troubleshooting

### PyAudio Installation Issues

**macOS:**
```bash
brew install portaudio
pip install pyaudio
```

**Ubuntu/Debian:**
```bash
sudo apt-get install portaudio19-dev python3-pyaudio
pip install pyaudio
```

**Windows:**
```bash
pip install pipwin
pipwin install pyaudio
```

### Microphone Not Detected
```bash
# List audio devices
python -c "import pyaudio; p=pyaudio.PyAudio(); [print(f'{i}: {p.get_device_info_by_index(i)[\"name\"]}') for i in range(p.get_device_count())]"
```

### Wake Word Not Triggering
- Speak clearly and at normal volume
- Reduce background noise
- Check microphone permissions
- Try different wake words in config

## API Usage & Costs

### Picovoice (Wake Word)
- Free tier: 3 devices
- Cost: $0.10/device/month after free tier

### Anthropic (Claude)
- Pay-as-you-go
- ~$0.003 per conversation turn
- Expected monthly cost: $5-15 for normal use

### Whisper (Speech Recognition)
- Runs locally
- Free, no API required

## Performance

- Wake word latency: ~200ms
- Speech recognition: 1-2s (depends on speech length)
- Claude API response: 1-3s
- Total interaction time: 3-6s

## Roadmap

- [x] Voice interaction
- [ ] Display integration (OLED)
- [ ] Video recording (dashcam)
- [ ] GPS integration
- [ ] Mobile app
- [ ] Context awareness