"""Request queue manager for handling concurrent Ollama requests."""

import asyncio
import time
from typing import Dict, Optional, Any
from dataclasses import dataclass
from loguru import logger
from .config import settings


@dataclass
class RequestItem:
    """Represents a queued request."""
    request_id: str
    user_id: int
    prompt: str
    context: Optional[str]
    future: asyncio.Future
    timestamp: float
    priority: int = 0  # Higher number = higher priority


class RequestQueueManager:
    """Manages concurrent requests to Ollama with queuing and rate limiting."""
    
    def __init__(self):
        self.queue = asyncio.Queue(maxsize=settings.request_queue_size)
        self.active_requests: Dict[str, RequestItem] = {}
        self.semaphore = asyncio.Semaphore(settings.max_concurrent_requests)
        self.request_counter = 0
        self.stats = {
            'total_requests': 0,
            'queued_requests': 0,
            'active_requests': 0,
            'completed_requests': 0,
            'failed_requests': 0,
            'average_wait_time': 0.0
        }
        self._worker_started = False
    
    async def _ensure_worker_started(self):
        """Ensure the worker is started when needed."""
        if not self._worker_started:
            self._worker_started = True
            asyncio.create_task(self._worker())
    
    async def _worker(self):
        """Background worker that processes queued requests."""
        while True:
            try:
                # Get request from queue
                request_item = await self.queue.get()
                
                # Process request with semaphore limiting
                async with self.semaphore:
                    await self._process_request(request_item)
                
                # Mark task as done
                self.queue.task_done()
                
            except Exception as e:
                logger.error(f"Error in request worker: {e}")
                await asyncio.sleep(1)
    
    async def _process_request(self, request_item: RequestItem):
        """Process a single request."""
        try:
            # Update stats
            self.stats['active_requests'] += 1
            self.stats['queued_requests'] -= 1
            
            # Calculate wait time
            wait_time = time.time() - request_item.timestamp
            self._update_average_wait_time(wait_time)
            
            logger.info(f"Processing request {request_item.request_id} for user {request_item.user_id} "
                       f"(waited {wait_time:.2f}s)")
            
            # Import here to avoid circular imports
            from .ollama_client import OllamaClient
            ollama_client = OllamaClient()
            
            # Generate response
            if request_item.context:
                response_stream = ollama_client.generate_response_stream(
                    request_item.prompt, request_item.context
                )
            else:
                response_stream = ollama_client.generate_response_stream(request_item.prompt)
            
            # Collect streaming response
            full_response = ""
            async for chunk in response_stream:
                if chunk:
                    full_response += chunk
            
            # Set result
            request_item.future.set_result(full_response)
            
            # Update stats
            self.stats['completed_requests'] += 1
            
        except Exception as e:
            logger.error(f"Error processing request {request_item.request_id}: {e}")
            request_item.future.set_exception(e)
            self.stats['failed_requests'] += 1
        
        finally:
            # Clean up
            self.stats['active_requests'] -= 1
            if request_item.request_id in self.active_requests:
                del self.active_requests[request_item.request_id]
    
    def _update_average_wait_time(self, wait_time: float):
        """Update the rolling average wait time."""
        total = self.stats['completed_requests'] + self.stats['failed_requests']
        if total == 0:
            self.stats['average_wait_time'] = wait_time
        else:
            # Rolling average
            self.stats['average_wait_time'] = (
                (self.stats['average_wait_time'] * (total - 1) + wait_time) / total
            )
    
    async def submit_request(self, user_id: int, prompt: str, context: Optional[str] = None, 
                           priority: int = 0) -> str:
        """
        Submit a request to the queue.
        
        Args:
            user_id: Telegram user ID
            prompt: User's prompt
            context: Optional context
            priority: Request priority (higher = more important)
            
        Returns:
            Generated response
            
        Raises:
            asyncio.TimeoutError: If request times out
            asyncio.QueueFull: If queue is full
        """
        # Ensure worker is started
        await self._ensure_worker_started()
        
        self.request_counter += 1
        request_id = f"req_{self.request_counter}_{user_id}"
        
        # Create future for result
        future = asyncio.Future()
        
        # Create request item
        request_item = RequestItem(
            request_id=request_id,
            user_id=user_id,
            prompt=prompt,
            context=context,
            future=future,
            timestamp=time.time(),
            priority=priority
        )
        
        # Add to queue
        try:
            self.queue.put_nowait(request_item)
            self.active_requests[request_id] = request_item
            self.stats['total_requests'] += 1
            self.stats['queued_requests'] += 1
            
            logger.info(f"Queued request {request_id} for user {user_id} "
                       f"(queue size: {self.queue.qsize()})")
            
        except asyncio.QueueFull:
            logger.warning(f"Queue full, rejecting request from user {user_id}")
            raise asyncio.QueueFull("Request queue is full, please try again later")
        
        # Wait for result with timeout
        try:
            result = await asyncio.wait_for(future, timeout=settings.request_timeout_seconds)
            return result
        except asyncio.TimeoutError:
            logger.warning(f"Request {request_id} timed out")
            if request_id in self.active_requests:
                del self.active_requests[request_id]
            raise asyncio.TimeoutError("Request timed out, please try again")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get current queue statistics."""
        return {
            **self.stats,
            'queue_size': self.queue.qsize(),
            'active_count': len(self.active_requests),
            'max_concurrent': settings.max_concurrent_requests,
            'queue_capacity': settings.request_queue_size
        }
    
    def get_queue_status(self) -> str:
        """Get human-readable queue status."""
        stats = self.get_stats()
        return (
            f"📊 Queue Status:\n"
            f"• Queue Size: {stats['queue_size']}/{stats['queue_capacity']}\n"
            f"• Active Requests: {stats['active_count']}/{stats['max_concurrent']}\n"
            f"• Average Wait: {stats['average_wait_time']:.1f}s\n"
            f"• Completed: {stats['completed_requests']}\n"
            f"• Failed: {stats['failed_requests']}"
        )


# Global request manager instance
request_manager = RequestQueueManager()
