"""Main Telegram bot implementation."""

import asyncio
import json
from typing import Optional
from telegram import Update, Bot
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from loguru import logger
from .config import settings
from .ollama_client import OllamaClient


class DemetraBot:
    """Main bot class handling Telegram interactions."""
    
    def __init__(self):
        self.ollama_client = OllamaClient()
        self.application = None
        self.bot = None
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Handle the /start command."""
        welcome_message = (
            "🤖 Деметра AI ботына қош келдіңіз!\n\n"
            "Мен GPT-OSS:20b модельімен жұмыс істеймін. "
            "Сіз кез келген сұрақ қоя аласыз, мен көмектесуге тырысамын! 😊\n\n"
            "Сұрағыңызды жазыңыз, мен жауап беремін!\n\n"
            "Командалар:\n"
            "/start - Бұл қарсы алу хабарламасы\n"
            "/help - Көмек ақпараты\n"
            "/status - Бот және модель күйі\n"
            "/prompt - Жүйелік нұсқаулары"
        )
        await update.message.reply_text(welcome_message)
        logger.info(f"User {update.effective_user.id} started the bot")
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Handle the /help command."""
        help_message = (
            "📚 Көмек - Деметра AI боты\n\n"
            "Мен GPT-OSS:20b модельімен жұмыс істейтін қазақ тіліндегі AI көмекшімін. 🤖\n\n"
            "Қалай пайдалану:\n"
            "• Сұрағыңызды жазыңыз\n"
            "• Мен жауап беремін\n"
            "• Кез келген тақырып бойынша сұрақ қоя аласыз\n\n"
            "Стриминг режимі:\n"
            "• '/stream' командасын қолданыңыз\n"
            "• 'толық', 'түсіндір', 'жаз' сөздерін қосыңыз\n"
            "• Ұзын жауаптар үшін жарамды\n\n"
            "Кеңестер:\n"
            "• Нақты сұрақтар қойыңыз\n"
            "• Түсіндіру, жазу, кодтауға көмектесе аламын\n"
            "• Түсінбесем, қайта сұраңыз\n\n"
            "Командалар:\n"
            "/start - Қарсы алу хабарламасы\n"
            "/help - Бұл көмек хабарламасы\n"
            "/status - Жүйе күйі\n"
            "/stream - Стриминг режимі\n"
            "/prompt - Жүйелік нұсқаулары"
        )
        await update.message.reply_text(help_message)
        logger.info(f"User {update.effective_user.id} requested help")
    
    async def status_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Handle the /status command."""
        status_message = "🔍 Checking system status...\n"
        await update.message.reply_text(status_message)
        
        # Check Ollama service
        ollama_status = await self.ollama_client.health_check()
        ollama_status_text = "✅ Online" if ollama_status else "❌ Offline"
        
        status_response = (
            f"📊 System Status\n\n"
            f"🤖 Bot Status: ✅ Online\n"
            f"🧠 Ollama Service: {ollama_status_text}\n"
            f"🔧 Model: {settings.ollama_model_name}\n"
            f"🌐 Ollama URL: {settings.ollama_base_url}\n"
            f"⏱️ Request Timeout: {settings.request_timeout}s\n"
            f"🔄 Max Retries: {settings.max_retries}\n"
            f"📡 Streaming: ✅ Enabled"
        )
        
        await update.message.reply_text(status_response)
        logger.info(f"User {update.effective_user.id} checked status - Ollama: {ollama_status}")
    
    async def stream_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Handle the /stream command."""
        help_message = (
            "📡 Streaming Mode Help\n\n"
            "Streaming mode shows responses as they're being generated in real-time!\n\n"
            "How to use:\n"
            "• Type '/stream' followed by your question\n"
            "• Or include keywords like 'stream', 'detailed', 'explain', 'write'\n"
            "• Example: '/stream explain quantum computing'\n"
            "• Example: 'write a detailed story about space'\n\n"
            "Features:\n"
            "• Real-time response generation\n"
            "• Better for long, detailed responses\n"
            "• Visual feedback during generation\n\n"
            "Try it now with any question!"
        )
        await update.message.reply_text(help_message)
        logger.info(f"User {update.effective_user.id} requested streaming help")
    
    async def prompt_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Handle the /prompt command to show current system prompt."""
        prompt_info = (
            "🤖 System Prompt Information\n\n"
            "I'm powered by GPT-OSS:20b with a carefully crafted system prompt that helps me:\n\n"
            "✨ **Personality & Behavior:**\n"
            "• Be helpful, friendly, and conversational\n"
            "• Use emojis appropriately for engagement\n"
            "• Provide clear, actionable answers\n"
            "• Show enthusiasm and curiosity\n\n"
            "🎯 **Response Style:**\n"
            "• Concise but thorough explanations\n"
            "• Break down complex topics simply\n"
            "• Use examples and step-by-step instructions\n"
            "• Ask clarifying questions when needed\n\n"
            "🛠️ **Capabilities:**\n"
            "• Coding, writing, analysis, creative tasks\n"
            "• Problem-solving and decision making\n"
            "• Explaining complex concepts simply\n"
            "• Brainstorming and idea generation\n\n"
            "This prompt helps me provide consistent, helpful responses tailored for chatbot interactions! 😊"
        )
        await update.message.reply_text(prompt_info)
        logger.info(f"User {update.effective_user.id} requested prompt information")
    
    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Handle incoming text messages."""
        user_message = update.message.text
        user_id = update.effective_user.id
        
        logger.info(f"Received message from user {user_id}: {user_message[:100]}...")
        
        # Show typing indicator
        await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")
        
        try:
            # Check if user wants streaming (look for /stream command or streaming preference)
            use_streaming = self._should_use_streaming(user_message)
            
            if use_streaming:
                await self._handle_streaming_response(update, context, user_message, user_id)
            else:
                await self._handle_normal_response(update, context, user_message, user_id)
                
        except Exception as e:
            logger.error(f"Error handling message from user {user_id}: {e}")
            await update.message.reply_text(
                "I'm sorry, I encountered an error while processing your message. Please try again."
            )
    
    def _should_use_streaming(self, message: str) -> bool:
        """Determine if streaming should be used for this message."""
        # Check for streaming commands or keywords
        streaming_indicators = [
            "/stream", "/streaming", "stream", "streaming", 
            "long response", "detailed", "explain", "write"
        ]
        
        message_lower = message.lower()
        return any(indicator in message_lower for indicator in streaming_indicators)
    
    async def _handle_streaming_response(self, update: Update, context: ContextTypes.DEFAULT_TYPE, 
                                       user_message: str, user_id: int) -> None:
        """Handle streaming response."""
        try:
            # Send initial message
            message = await update.message.reply_text("🤖 Generating response...")
            full_response = ""
            
            # Stream the response
            async for chunk in self.ollama_client.generate_response_stream(user_message):
                if chunk:
                    full_response += chunk
                    
                    # Update message with current response (limit to avoid too many edits)
                    if len(full_response) <= settings.max_message_length:
                        try:
                            await message.edit_text(f"🤖 {full_response}")
                        except Exception as e:
                            logger.warning(f"Failed to update message: {e}")
                            # Continue streaming even if edit fails
                    
                    # Small delay to make streaming visible
                    await asyncio.sleep(0.1)
            
            # Final update with complete response
            if full_response:
                if len(full_response) > settings.max_message_length:
                    full_response = full_response[:settings.max_message_length] + "..."
                await message.edit_text(full_response)
                logger.info(f"Sent streaming response to user {user_id}")
            else:
                await message.edit_text("I apologize, but I couldn't generate a response. Please try again.")
                logger.warning(f"Failed to generate streaming response for user {user_id}")
                
        except Exception as e:
            logger.error(f"Error in streaming response for user {user_id}: {e}")
            await update.message.reply_text(
                "I'm sorry, I encountered an error while streaming the response. Please try again."
            )
    
    async def _handle_normal_response(self, update: Update, context: ContextTypes.DEFAULT_TYPE, 
                                    user_message: str, user_id: int) -> None:
        """Handle normal (non-streaming) response."""
        try:
            # Generate response using Ollama
            response = await self.ollama_client.generate_response(user_message)
            
            if response:
                # Truncate response if too long
                if len(response) > settings.max_message_length:
                    response = response[:settings.max_message_length] + "..."
                
                await update.message.reply_text(response)
                logger.info(f"Sent response to user {user_id}")
            else:
                await update.message.reply_text(
                    "I apologize, but I couldn't generate a response. Please try again."
                )
                logger.warning(f"Failed to generate response for user {user_id}")
                
        except Exception as e:
            logger.error(f"Error in normal response for user {user_id}: {e}")
            await update.message.reply_text(
                "I'm sorry, I encountered an error while processing your message. Please try again."
            )
    
    async def error_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Handle errors in the bot."""
        logger.error(f"Update {update} caused error {context.error}")
    
    async def initialize(self) -> None:
        """Initialize the bot application."""
        try:
            # Create application
            self.application = Application.builder().token(settings.telegram_bot_token).build()
            self.bot = self.application.bot
            
            # Add handlers
            self.application.add_handler(CommandHandler("start", self.start_command))
            self.application.add_handler(CommandHandler("help", self.help_command))
            self.application.add_handler(CommandHandler("status", self.status_command))
            self.application.add_handler(CommandHandler("stream", self.stream_command))
            self.application.add_handler(CommandHandler("prompt", self.prompt_command))
            self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))
            
            # Add error handler
            self.application.add_error_handler(self.error_handler)
            
            logger.info("Bot initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize bot: {e}")
            raise
    
    async def start(self) -> None:
        """Start the bot."""
        if not self.application:
            await self.initialize()
        
        logger.info("Starting Demetra AI Chat Bot...")
        
        # Check Ollama service before starting
        if not await self.ollama_client.health_check():
            logger.warning("Ollama service is not available, but starting bot anyway")
        
        # Start the bot
        await self.application.initialize()
        await self.application.start()
        await self.application.updater.start_polling()
        
        logger.info("Bot started successfully and is polling for messages")
    
    async def stop(self) -> None:
        """Stop the bot."""
        if self.application:
            logger.info("Stopping bot...")
            await self.application.updater.stop()
            await self.application.stop()
            await self.application.shutdown()
            logger.info("Bot stopped")
