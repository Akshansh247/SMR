"""
Rate limiting middleware for Smart Router Service.
"""
import logging
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response

from middleware.exceptions import RateLimitExceededError

logger = logging.getLogger(__name__)


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Middleware for rate limiting based on API key."""
    
    def __init__(self, app, redis_client=None, default_limit: int = 1000, window_seconds: int = 60):
        super().__init__(app)
        self.redis_client = redis_client
        self.default_limit = default_limit
        self.window_seconds = window_seconds
    
    async def dispatch(self, request: Request, call_next):
        """Process request with rate limiting."""
        # Extract API key from request.state (populated by AuthProvider)
        api_key_id = getattr(request.state, 'api_key_id', None)
        
        # If no API key (unauthenticated request), skip rate limiting
        if not api_key_id:
            response = await call_next(request)
            return response
        
        # Check rate limits
        if not await self.check_rate_limit(api_key_id):
            raise RateLimitExceededError(
                message=f"Rate limit exceeded for API key {api_key_id}",
                retry_after=60
            )
        
        response = await call_next(request)
        return response
    
    async def check_rate_limit(self, api_key_id: int) -> bool:
        """Check if request is within rate limits."""
        if not self.redis_client:
            return True
        
        try:
            key = f"rate_limit:{api_key_id}"
            current = await self.redis_client.get(key)
            
            if current is None:
                # First request in window
                await self.redis_client.setex(key, self.window_seconds, 1)
                return True
            
            current_count = int(current)
            if current_count >= self.default_limit:
                logger.warning(f"Rate limit exceeded for API key {api_key_id}")
                return False
            
            # Increment counter
            await self.redis_client.incr(key)
            return True
            
        except Exception as e:
            logger.error(f"Rate limit check failed: {e}")
            # On error, allow request to proceed
            return True

