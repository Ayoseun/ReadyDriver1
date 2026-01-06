#!/bin/bash

echo "🚀 Setting up ReadyDriver1 Voice MVP..."

# Check Python version
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Python version: $python_version"

# Create virtual environment
echo "📦 Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Upgrade pip
echo "⬆️  Upgrading pip..."
pip install --upgrade pip

# Install system dependencies (attempt, may need sudo)
echo "🔧 Installing system dependencies..."
if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    echo "Detected Linux. You may need to run:"
    echo "sudo apt-get install portaudio19-dev python3-pyaudio"
elif [[ "$OSTYPE" == "darwin"* ]]; then
    echo "Detected macOS. Installing portaudio..."
    brew install portaudio 2>/dev/null || echo "Please install Homebrew first"
fi

# Install Python packages
echo "📚 Installing Python packages..."
pip install -r requirements.txt

# Create directory structure
echo "📁 Creating directory structure..."
mkdir -p src/audio
mkdir -p src/intelligence
mkdir -p src/context
mkdir -p src/utils
mkdir -p tests

# Create __init__.py files
touch src/__init__.py
touch src/audio/__init__.py
touch src/intelligence/__init__.py
touch src/context/__init__.py
touch src/utils/__init__.py
touch tests/__init__.py

# Check if config.yaml has API keys
echo "🔑 Checking configuration..."
if grep -q "YOUR_PICOVOICE_ACCESS_KEY" config.yaml; then
    echo ""
    echo "⚠️  WARNING: You need to add your API keys to config.yaml"
    echo ""
    echo "1. Get Picovoice key: https://console.picovoice.ai/"
    echo "2. Get Anthropic key: https://console.anthropic.com/"
    echo "3. Edit config.yaml and replace YOUR_*_KEY with actual keys"
    echo ""
fi

echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Activate environment: source venv/bin/activate"
echo "2. Add API keys to config.yaml"
echo "3. Run: python run.py"