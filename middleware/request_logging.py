"""
Request logging middleware for Smart Router Service.
"""
import logging
import time
import uuid
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware

logger = logging.getLogger(__name__)


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Middleware for logging requests and responses."""
    
    async def dispatch(self, request: Request, call_next):
        """Log request and response details."""
        # Generate request ID if not present
        request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
        request.state.request_id = request_id
        
        # Start timer
        start_time = time.time()
        
        # Log incoming request
        logger.info(
            "Request started - method=%s path=%s request_id=%s",
            request.method,
            request.url.path,
            request_id
        )
        
        # Process request
        try:
            response = await call_next(request)
            
            # Calculate processing time
            process_time = (time.time() - start_time) * 1000
            
            # Log response
            logger.info(
                "Request completed - method=%s path=%s status=%d duration_ms=%.2f request_id=%s",
                request.method,
                request.url.path,
                response.status_code,
                process_time,
                request_id
            )
            
            # Add headers to response
            response.headers["X-Request-ID"] = request_id
            response.headers["X-Process-Time-Ms"] = f"{process_time:.2f}"
            
            return response
            
        except Exception as e:
            # Calculate processing time
            process_time = (time.time() - start_time) * 1000
            
            # Log error
            logger.error(
                "Request failed - method=%s path=%s duration_ms=%.2f request_id=%s error=%s",
                request.method,
                request.url.path,
                process_time,
                request_id,
                str(e)
            )
            raise

