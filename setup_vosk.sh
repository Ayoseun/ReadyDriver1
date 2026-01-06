#!/bin/bash
# Setup script to download Vosk speech recognition model

echo "================================================"
echo "🎤 Downloading Vosk Speech Recognition Model"
echo "================================================"
echo ""

# Create models directory
mkdir -p models
cd models

# Download small English model (40MB - good balance of size/accuracy)
MODEL_URL="https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip"
MODEL_ZIP="vosk-model-small-en-us-0.15.zip"

echo "📦 Downloading model (40MB)..."
curl -L -o $MODEL_ZIP $MODEL_URL

if [ $? -eq 0 ]; then
    echo "✅ Download complete!"
    echo ""
    echo "📂 Extracting model..."
    unzip -q $MODEL_ZIP
    rm $MODEL_ZIP
    echo "✅ Model ready!"
    echo ""
    echo "================================================"
    echo "✅ Setup complete!"
    echo "================================================"
    echo ""
    echo "Model location: ./models/vosk-model-small-en-us-0.15"
    echo ""
    echo "You can now run: python3 run.py"
else
    echo "❌ Download failed!"
    echo ""
    echo "Please download manually:"
    echo "1. Visit: https://alphacephei.com/vosk/models"
    echo "2. Download: vosk-model-small-en-us-0.15.zip"
    echo "3. Extract to: ./models/"
    exit 1
fi