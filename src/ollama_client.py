"""Ollama API client for interacting with the local GPT-OSS:20b model."""

import asyncio
import aiohttp
import json
from typing import Optional, Dict, Any
from loguru import logger
from .config import settings


class OllamaClient:
    """Client for interacting with Ollama API."""
    
    def __init__(self):
        self.base_url = settings.ollama_base_url
        self.model_name = settings.ollama_model_name
        self.timeout = aiohttp.ClientTimeout(total=settings.request_timeout)
        self.stream_timeout = aiohttp.ClientTimeout(total=300)  # 5 minutes for streaming
    
    async def generate_response(self, prompt: str, context: Optional[str] = None) -> Optional[str]:
        """
        Generate a response from the Ollama model (non-streaming).
        
        Args:
            prompt: The user's question or prompt
            context: Optional context to include in the prompt
            
        Returns:
            Generated response or None if failed
        """
        # Prepare the full prompt with system prompt and context
        full_prompt = f"{settings.system_prompt}\n\nUser: {prompt}"
        if context:
            full_prompt = f"{settings.system_prompt}\n\nContext: {context}\n\nUser: {prompt}"
        
        payload = {
            "model": self.model_name,
            "prompt": full_prompt,
            "stream": False,
            "options": {
                "temperature": 0.7,
                "top_p": 0.9,
                "num_ctx": settings.ollama_num_ctx,
                "num_batch": settings.ollama_num_batch,
                "num_thread": settings.ollama_num_thread
            }
        }
        
        for attempt in range(settings.max_retries):
            try:
                async with aiohttp.ClientSession(timeout=self.timeout) as session:
                    async with session.post(
                        f"{self.base_url}/api/generate",
                        json=payload,
                        headers={"Content-Type": "application/json"}
                    ) as response:
                        
                        if response.status == 200:
                            result = await response.json()
                            response_text = result.get("response", "").strip()
                            
                            if response_text:
                                logger.info(f"Successfully generated response for prompt: {prompt[:50]}...")
                                return response_text
                            else:
                                logger.warning("Empty response from Ollama")
                                return "I apologize, but I couldn't generate a response. Please try again."
                        
                        else:
                            error_text = await response.text()
                            logger.error(f"Ollama API error {response.status}: {error_text}")
                            
            except asyncio.TimeoutError:
                logger.error(f"Timeout error on attempt {attempt + 1}")
            except aiohttp.ClientError as e:
                logger.error(f"Client error on attempt {attempt + 1}: {e}")
            except Exception as e:
                logger.error(f"Unexpected error on attempt {attempt + 1}: {e}")
            
            if attempt < settings.max_retries - 1:
                wait_time = 2 ** attempt  # Exponential backoff
                logger.info(f"Retrying in {wait_time} seconds...")
                await asyncio.sleep(wait_time)
        
        logger.error(f"Failed to generate response after {settings.max_retries} attempts")
        return "I'm sorry, I'm experiencing technical difficulties. Please try again later."
    
    async def generate_response_stream(self, prompt: str, context: Optional[str] = None):
        """
        Generate a streaming response from the Ollama model.
        
        Args:
            prompt: The user's question or prompt
            context: Optional context to include in the prompt
            
        Yields:
            Chunks of the generated response
        """
        # Prepare the full prompt with system prompt and context
        full_prompt = f"{settings.system_prompt}\n\nUser: {prompt}"
        if context:
            full_prompt = f"{settings.system_prompt}\n\nContext: {context}\n\nUser: {prompt}"
        
        payload = {
            "model": self.model_name,
            "prompt": full_prompt,
            "stream": True,
            "options": {
                "temperature": 0.7,
                "top_p": 0.9,
                "num_ctx": settings.ollama_num_ctx,
                "num_batch": settings.ollama_num_batch,
                "num_thread": settings.ollama_num_thread
            }
        }
        
        for attempt in range(settings.max_retries):
            try:
                async with aiohttp.ClientSession(timeout=self.stream_timeout) as session:
                    async with session.post(
                        f"{self.base_url}/api/generate",
                        json=payload,
                        headers={"Content-Type": "application/json"}
                    ) as response:
                        
                        if response.status == 200:
                            async for line in response.content:
                                if line:
                                    try:
                                        data = json.loads(line.decode('utf-8'))
                                        if 'response' in data:
                                            chunk = data['response']
                                            if chunk:
                                                yield chunk
                                        
                                        # Check if response is complete
                                        if data.get('done', False):
                                            logger.info(f"Streaming completed for prompt: {prompt[:50]}...")
                                            break
                                    except json.JSONDecodeError:
                                        continue
                            return
                        
                        else:
                            error_text = await response.text()
                            logger.error(f"Ollama API error {response.status}: {error_text}")
                            
            except asyncio.TimeoutError:
                logger.error(f"Timeout error on attempt {attempt + 1}")
            except aiohttp.ClientError as e:
                logger.error(f"Client error on attempt {attempt + 1}: {e}")
            except Exception as e:
                logger.error(f"Unexpected error on attempt {attempt + 1}: {e}")
            
            if attempt < settings.max_retries - 1:
                wait_time = 2 ** attempt  # Exponential backoff
                logger.info(f"Retrying in {wait_time} seconds...")
                await asyncio.sleep(wait_time)
        
        logger.error(f"Failed to generate streaming response after {settings.max_retries} attempts")
        yield "I'm sorry, I'm experiencing technical difficulties. Please try again later."
    
    async def health_check(self) -> bool:
        """
        Check if Ollama service is available.
        
        Returns:
            True if service is available, False otherwise
        """
        try:
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=5)) as session:
                async with session.get(f"{self.base_url}/api/tags") as response:
                    return response.status == 200
        except Exception as e:
            logger.error(f"Health check failed: {e}")
            return False
