#!/usr/bin/env python3
"""Main entry point for the Demetra AI Chat Bot."""

import asyncio
import signal
import sys
from pathlib import Path

# Add src directory to Python path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.logger import setup_logging
from src.bot import DemetraBot
from loguru import logger


class BotRunner:
    """Main bot runner with graceful shutdown handling."""
    
    def __init__(self):
        self.bot = DemetraBot()
        self.shutdown_event = asyncio.Event()
    
    def signal_handler(self, signum, frame):
        """Handle shutdown signals."""
        logger.info(f"Received signal {signum}, initiating shutdown...")
        self.shutdown_event.set()
    
    async def run(self):
        """Run the bot with graceful shutdown."""
        # Setup logging
        setup_logging()
        
        # Setup signal handlers
        signal.signal(signal.SIGINT, self.signal_handler)
        signal.signal(signal.SIGTERM, self.signal_handler)
        
        try:
            # Start the bot
            await self.bot.start()
            
            # Wait for shutdown signal
            await self.shutdown_event.wait()
            
        except KeyboardInterrupt:
            logger.info("Received keyboard interrupt")
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            raise
        finally:
            # Stop the bot
            await self.bot.stop()
            logger.info("Bot shutdown complete")


async def main():
    """Main function."""
    runner = BotRunner()
    await runner.run()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nShutdown complete")
    except Exception as e:
        print(f"Fatal error: {e}")
        sys.exit(1)
