#!/bin/bash

# Demetra AI Chat Bot Setup Script

set -e

echo "🤖 Setting up Demetra AI Chat Bot..."

# Check if Python 3.11+ is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3.11+ is required but not installed."
    exit 1
fi

PYTHON_VERSION=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
REQUIRED_VERSION="3.11"

if [ "$(printf '%s\n' "$REQUIRED_VERSION" "$PYTHON_VERSION" | sort -V | head -n1)" != "$REQUIRED_VERSION" ]; then
    echo "❌ Python 3.11+ is required. Current version: $PYTHON_VERSION"
    exit 1
fi

echo "✅ Python version: $PYTHON_VERSION"

# Create virtual environment
echo "📦 Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Create logs directory
mkdir -p logs

# Copy environment file if it doesn't exist
if [ ! -f .env ]; then
    echo "📋 Creating .env file from template..."
    cp config.env.example .env
    echo "⚠️  Please edit .env file and add your Telegram bot token!"
fi

# Check if Ollama is running
echo "🔍 Checking Ollama service..."
if curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo "✅ Ollama service is running"
else
    echo "⚠️  Ollama service is not running. Please start it before running the bot."
    echo "   You can start it with: ollama serve"
fi

# Check if the model is available
echo "🧠 Checking if gpt-oss:20b model is available..."
if curl -s http://localhost:11434/api/tags | grep -q "gpt-oss:20b"; then
    echo "✅ gpt-oss:20b model is available"
else
    echo "⚠️  gpt-oss:20b model is not available. Please pull it with:"
    echo "   ollama pull gpt-oss:20b"
fi

echo ""
echo "🎉 Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit .env file and add your Telegram bot token"
echo "2. Make sure Ollama is running: ollama serve"
echo "3. Pull the model: ollama pull gpt-oss:20b"
echo "4. Run the bot: python main.py"
echo ""
echo "For Docker deployment:"
echo "1. Edit .env file with your bot token"
echo "2. Run: docker-compose up -d"
