#!/usr/bin/env python3
"""Simple test script to verify the bot setup."""

import sys
import asyncio
from pathlib import Path

# Add src directory to Python path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.config import settings
from src.ollama_client import OllamaClient
from loguru import logger


async def test_ollama_connection():
    """Test connection to Ollama service."""
    print("🔍 Testing Ollama connection...")
    
    client = OllamaClient()
    is_healthy = await client.health_check()
    
    if is_healthy:
        print("✅ Ollama service is running")
        return True
    else:
        print("❌ Ollama service is not available")
        return False


async def test_model_availability():
    """Test if the model is available."""
    print("🧠 Testing model availability...")
    
    try:
        import aiohttp
        async with aiohttp.ClientSession() as session:
            async with session.get(f"{settings.ollama_base_url}/api/tags") as response:
                if response.status == 200:
                    data = await response.json()
                    models = [model['name'] for model in data.get('models', [])]
                    
                    if settings.ollama_model_name in models:
                        print(f"✅ Model {settings.ollama_model_name} is available")
                        return True
                    else:
                        print(f"❌ Model {settings.ollama_model_name} not found")
                        print(f"Available models: {', '.join(models)}")
                        return False
                else:
                    print(f"❌ Failed to get model list: {response.status}")
                    return False
    except Exception as e:
        print(f"❌ Error checking models: {e}")
        return False


async def test_bot_configuration():
    """Test bot configuration."""
    print("⚙️ Testing bot configuration...")
    
    try:
        # Check if bot token is set
        if not settings.telegram_bot_token or settings.telegram_bot_token == "your_telegram_bot_token_here":
            print("❌ Telegram bot token not configured")
            return False
        
        print("✅ Bot configuration looks good")
        return True
    except Exception as e:
        print(f"❌ Configuration error: {e}")
        return False


async def test_generation():
    """Test model generation."""
    print("🤖 Testing model generation...")
    
    try:
        client = OllamaClient()
        response = await client.generate_response("Hello, how are you?")
        
        if response and len(response) > 0:
            print("✅ Model generation working")
            print(f"Sample response: {response[:100]}...")
            return True
        else:
            print("❌ Model generation failed")
            return False
    except Exception as e:
        print(f"❌ Generation error: {e}")
        return False


async def main():
    """Run all tests."""
    print("🧪 Running Demetra AI Chat Bot Setup Tests\n")
    
    tests = [
        ("Bot Configuration", test_bot_configuration),
        ("Ollama Connection", test_ollama_connection),
        ("Model Availability", test_model_availability),
        ("Model Generation", test_generation),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\n--- {test_name} ---")
        try:
            result = await test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ Test failed with error: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "="*50)
    print("📊 Test Summary")
    print("="*50)
    
    passed = 0
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\nPassed: {passed}/{len(results)}")
    
    if passed == len(results):
        print("\n🎉 All tests passed! Your bot is ready to run.")
        print("Run: python main.py")
    else:
        print("\n⚠️ Some tests failed. Please check the issues above.")
        print("Make sure:")
        print("1. Ollama is running: ollama serve")
        print("2. Model is pulled: ollama pull gpt-oss:20b")
        print("3. Bot token is configured in .env file")


if __name__ == "__main__":
    asyncio.run(main())
