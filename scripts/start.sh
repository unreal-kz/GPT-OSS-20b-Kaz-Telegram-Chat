#!/bin/bash

# Demetra AI Chat Bot Start Script

set -e

echo "🚀 Starting Demetra AI Chat Bot..."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found. Please run setup.sh first."
    exit 1
fi

# Activate virtual environment
source venv/bin/activate

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "❌ .env file not found. Please run setup.sh first."
    exit 1
fi

# Check if Ollama is running
echo "🔍 Checking Ollama service..."
if ! curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo "❌ Ollama service is not running. Please start it first:"
    echo "   ollama serve"
    exit 1
fi

echo "✅ Ollama service is running"

# Check if the model is available
if ! curl -s http://localhost:11434/api/tags | grep -q "gpt-oss:20b"; then
    echo "❌ gpt-oss:20b model is not available. Please pull it first:"
    echo "   ollama pull gpt-oss:20b"
    exit 1
fi

echo "✅ gpt-oss:20b model is available"

# Start the bot
echo "🤖 Starting bot..."
python main.py
