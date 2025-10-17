"""Main Telegram bot implementation."""

import asyncio
import json
from typing import Optional
from telegram import Update, Bot
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from loguru import logger
from .config import settings
from .ollama_client import OllamaClient
from .request_manager import request_manager


class DemetraBot:
    """Main bot class handling Telegram interactions."""
    
    def __init__(self):
        self.ollama_client = OllamaClient()
        self.application = None
        self.bot = None
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Handle the /start command."""
        welcome_message = (
            "🤖 Welcome! I'm JARVIS, your AI assistant.\n\n"
            "I'm powered by GPT-OSS:20b and ready to help you with any questions or tasks! 😊\n\n"
            "Simply type your question and I'll respond with real-time streaming for the best experience.\n\n"
            "Available Commands:\n"
            "/start - This welcome message\n"
            "/help - Help information and usage tips\n"
            "/status - Bot and model status\n"
            "/stream - Streaming mode information\n"
            "/prompt - System prompt details"
        )
        await update.message.reply_text(welcome_message)
        logger.info(f"User {update.effective_user.id} started the bot")
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Handle the /help command."""
        help_message = (
            "📚 Help - JARVIS AI Assistant\n\n"
            "I'm JARVIS, an AI assistant powered by GPT-OSS:20b, designed to help you with any task! 🤖\n\n"
            "How to use:\n"
            "• Simply type your question or request\n"
            "• I'll respond with real-time streaming for immediate feedback\n"
            "• Ask about any topic - I'm here to help!\n\n"
            "Streaming Features:\n"
            "• All responses are streamed token-by-token for a live typing effect\n"
            "• Perfect for detailed explanations and long responses\n"
            "• Watch as I generate responses in real-time!\n\n"
            "Tips:\n"
            "• Ask specific questions for better answers\n"
            "• I can help with coding, writing, analysis, and creative tasks\n"
            "• If something isn't clear, just ask for clarification\n\n"
            "Commands:\n"
            "/start - Welcome message\n"
            "/help - This help message\n"
            "/status - System status\n"
            "/queue - Queue status and statistics\n"
            "/stream - Streaming information\n"
            "/prompt - System prompt details"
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
        
        # Get queue statistics
        queue_stats = request_manager.get_stats()
        
        status_response = (
            f"📊 System Status\n\n"
            f"🤖 Bot Status: ✅ Online\n"
            f"🧠 Ollama Service: {ollama_status_text}\n"
            f"🔧 Model: {settings.ollama_model_name}\n"
            f"🌐 Ollama URL: {settings.ollama_base_url}\n"
            f"⏱️ Request Timeout: {settings.request_timeout}s\n"
            f"🔄 Max Retries: {settings.max_retries}\n"
            f"📡 Streaming: ✅ Enabled\n\n"
            f"🚦 Concurrency Status:\n"
            f"• Active Requests: {queue_stats['active_count']}/{settings.max_concurrent_requests}\n"
            f"• Queue Size: {queue_stats['queue_size']}/{settings.request_queue_size}\n"
            f"• Avg Wait Time: {queue_stats['average_wait_time']:.1f}s\n"
            f"• Total Processed: {queue_stats['completed_requests']}\n"
            f"• Failed Requests: {queue_stats['failed_requests']}"
        )
        
        await update.message.reply_text(status_response)
        logger.info(f"User {update.effective_user.id} checked status - Ollama: {ollama_status}")
    
    async def queue_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Handle the /queue command to show current queue status."""
        queue_status = request_manager.get_queue_status()
        await update.message.reply_text(queue_status)
        logger.info(f"User {update.effective_user.id} requested queue status")
    
    async def stream_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Handle the /stream command."""
        help_message = (
            "📡 Streaming Mode Information\n\n"
            "All responses are automatically streamed for the best user experience!\n\n"
            "How it works:\n"
            "• Every message gets real-time token-by-token streaming\n"
            "• Watch as I generate responses live, like someone typing\n"
            "• Perfect for detailed explanations and long responses\n"
            "• No special commands needed - it's always on!\n\n"
            "Features:\n"
            "• Real-time response generation\n"
            "• Live typing effect with 4-token update intervals\n"
            "• Visual feedback during generation\n"
            "• Optimized for smooth user experience\n\n"
            "Just ask any question and see the magic happen! ✨"
        )
        await update.message.reply_text(help_message)
        logger.info(f"User {update.effective_user.id} requested streaming help")
    
    async def prompt_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Handle the /prompt command to show current system prompt."""
        prompt_info = (
            "🤖 JARVIS System Configuration\n\n"
            "I'm powered by GPT-OSS:20b with a JARVIS-inspired system prompt that enables me to:\n\n"
            "✨ **JARVIS Personality:**\n"
            "• Professional yet approachable, like JARVIS from Iron Man\n"
            "• Intelligent and knowledgeable assistant\n"
            "• Always respond in English regardless of input language\n"
            "• Helpful and solution-oriented approach\n\n"
            "🎯 **Response Style:**\n"
            "• Concise but comprehensive explanations\n"
            "• Clear, direct communication\n"
            "• Practical examples and actionable advice\n"
            "• Professional yet friendly tone\n\n"
            "🛠️ **Capabilities:**\n"
            "• Answer questions on any topic\n"
            "• Help with coding, writing, analysis, and creative tasks\n"
            "• Provide step-by-step problem solving\n"
            "• Offer brainstorming and idea generation\n\n"
            "This configuration ensures I provide consistent, helpful responses as your AI assistant! 😊"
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
        # Always use streaming for better user experience
        # This provides real-time token-by-token response generation
        return True
    
    async def _handle_streaming_response(self, update: Update, context: ContextTypes.DEFAULT_TYPE, 
                                       user_message: str, user_id: int) -> None:
        """Handle streaming response with token-by-token updates using request queue."""
        try:
            # Send initial message
            message = await update.message.reply_text("🤖 Generating response...")
            
            # Check queue status and inform user if needed
            stats = request_manager.get_stats()
            if stats['queue_size'] > 0:
                queue_msg = f"⏳ Queue position: {stats['queue_size'] + 1}, avg wait: {stats['average_wait_time']:.1f}s"
                await message.edit_text(f"🤖 Generating response...\n{queue_msg}")
            
            # Submit request to queue
            try:
                full_response = await request_manager.submit_request(
                    user_id=user_id,
                    prompt=user_message,
                    priority=1  # Normal priority
                )
            except asyncio.QueueFull:
                await message.edit_text(
                    "🚫 Sorry, I'm currently overloaded with requests. Please try again in a few moments."
                )
                return
            except asyncio.TimeoutError:
                await message.edit_text(
                    "⏰ Request timed out. Please try again with a shorter question."
                )
                return
            
            # Simulate streaming by updating message progressively
            if full_response:
                # Split response into chunks for streaming effect
                words = full_response.split()
                displayed_text = ""
                
                for i, word in enumerate(words):
                    displayed_text += word + " "
                    
                    # Update every few words for streaming effect
                    if i % 3 == 0 or i == len(words) - 1:
                        try:
                            if len(displayed_text) <= settings.max_message_length:
                                await message.edit_text(f"🤖 {displayed_text.strip()}")
                            await asyncio.sleep(0.1)  # Small delay for streaming effect
                        except Exception as e:
                            logger.warning(f"Failed to update message: {e}")
                
                # Final update with complete response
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
                "I'm sorry, I encountered an error while processing your request. Please try again."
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
            self.application.add_handler(CommandHandler("queue", self.queue_command))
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
