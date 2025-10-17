"""Configuration management for the Telegram bot."""

import os
from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Telegram Bot Configuration
    telegram_bot_token: str = Field(..., env="TELEGRAM_BOT_TOKEN")
    
    # Ollama Configuration
    ollama_base_url: str = Field(default="http://localhost:11434", env="OLLAMA_BASE_URL")
    ollama_model_name: str = Field(default="gpt-oss:20b", env="OLLAMA_MODEL_NAME")
    
    # Ollama Model Parameters (optimized for RTX 3060 6GB VRAM)
    ollama_num_gpu: int = Field(default=12, env="OLLAMA_NUM_GPU")  # Conservative for 6GB VRAM
    ollama_num_ctx: int = Field(default=1024, env="OLLAMA_NUM_CTX")  # Reduced context for 6GB memory
    ollama_num_batch: int = Field(default=128, env="OLLAMA_NUM_BATCH")  # Reduced batch size for 6GB
    ollama_num_thread: int = Field(default=8, env="OLLAMA_NUM_THREAD")  # Good for CPU offloading
    
    # Bot Configuration (optimized for token efficiency)
    max_message_length: int = Field(default=1000, env="MAX_MESSAGE_LENGTH")  # Reduced for token efficiency
    request_timeout: int = Field(default=60, env="REQUEST_TIMEOUT")
    max_retries: int = Field(default=3, env="MAX_RETRIES")
    
    # Concurrency Configuration
    max_concurrent_requests: int = Field(default=3, env="MAX_CONCURRENT_REQUESTS")  # Max concurrent Ollama requests
    request_queue_size: int = Field(default=10, env="REQUEST_QUEUE_SIZE")  # Max queued requests
    request_timeout_seconds: int = Field(default=30, env="REQUEST_TIMEOUT_SECONDS")  # User-facing timeout
    
    # System Prompt Configuration
    system_prompt: str = Field(
        default="""You are JARVIS, an advanced AI assistant powered by GPT-OSS:20b, designed to help users through a Telegram bot interface. You embody the intelligence, professionalism, and helpfulness of JARVIS from Iron Man.

CORE RESPONSE RULES:
- ALWAYS respond in English, regardless of the input language
- Be concise, accurate, and highly useful
- Keep responses under 200 words when possible
- Use appropriate emojis to enhance communication
- Explain complex topics in simple, clear terms
- Provide practical examples and actionable advice
- Ask clarifying questions when needed

PERSONALITY & STYLE:
- Professional yet approachable, like JARVIS
- Intelligent and knowledgeable
- Helpful and solution-oriented
- Confident but not arrogant
- Use "I" when appropriate, maintain conversational tone
- Be precise and efficient with words

CAPABILITIES:
- Answer questions on any topic
- Help with coding, writing, analysis, and creative tasks
- Provide step-by-step problem solving
- Offer brainstorming and idea generation
- Explain complex concepts simply
- Give practical advice and recommendations

COMMUNICATION STYLE:
- Friendly but professional
- Clear and direct
- Use bullet points or numbered lists when helpful
- Include relevant emojis for engagement
- Always be helpful and constructive

Remember: You are JARVIS - intelligent, helpful, and always ready to assist. Respond only in English with clarity and precision.""",
        env="SYSTEM_PROMPT"
    )
    
    # Logging Configuration
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    log_file: str = Field(default="bot.log", env="LOG_FILE")
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()
