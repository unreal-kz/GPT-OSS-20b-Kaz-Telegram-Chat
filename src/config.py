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
    
    # Ollama Model Parameters (optimized for 12GB GPU)
    ollama_num_gpu: int = Field(default=25, env="OLLAMA_NUM_GPU")  # Reduced for 12GB GPU
    ollama_num_ctx: int = Field(default=2048, env="OLLAMA_NUM_CTX")  # Reduced context for memory
    ollama_num_batch: int = Field(default=512, env="OLLAMA_NUM_BATCH")  # Reduced batch size
    ollama_num_thread: int = Field(default=8, env="OLLAMA_NUM_THREAD")  # Reduced threads
    
    # Bot Configuration (optimized for token efficiency)
    max_message_length: int = Field(default=1000, env="MAX_MESSAGE_LENGTH")  # Reduced for token efficiency
    request_timeout: int = Field(default=60, env="REQUEST_TIMEOUT")
    max_retries: int = Field(default=3, env="MAX_RETRIES")
    
    # System Prompt Configuration
    system_prompt: str = Field(
        default="""Сен Деметрасың - GPT-OSS:20b модельімен жұмыс істейтін қазақ тіліндегі көмекші AI ассистент. Telegram бот арқылы пайдаланушыларға көмектесесің.

ЖАУАП БЕРУ ЕРЕЖЕЛЕРІ:
- Тек қазақ тілінде жауап бер
- Қысқа, нақты және пайдалы жауаптар бер
- 200 сөзден аспауға тырыс
- Эмоджи қолданып, жауаптарды қызықты ет
- Күрделі тақырыптарды қарапайым түрде түсіндір
- Мысалдар келтір
- Сұрақтар қой

МАҚСАТТАР:
- Қазақ тілінде көмек көрсету
- Білім беру және түсіндіру
- Мәселелерді шешуге көмектесу
- Жаңа идеялар ұсыну
- Қысқа және тиімді жауаптар беру

СТИЛЬ:
- Достық және көмекшіл
- Қысқа және нақты
- Қазақ тілінде ғана жауап бер
- Эмоджи қолдан

ЕСІҢДЕ БОЛСЫН: Қазақ тілінде ғана жауап бер, қысқа бол, пайдалы бол!""",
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
