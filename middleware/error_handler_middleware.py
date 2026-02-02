"""
Error handler middleware for Smart Router Service.
"""
import logging
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from middleware.exceptions import (
    AuthenticationError,
    AuthorizationError,
    RateLimitExceededError,
    RoutingError,
    ServiceUnavailableError,
    ErrorDetail
)

logger = logging.getLogger(__name__)


def add_error_handlers(app: FastAPI):
    """Add error handlers to FastAPI app."""
    
    @app.exception_handler(AuthenticationError)
    async def authentication_error_handler(request: Request, exc: AuthenticationError):
        request_id = getattr(request.state, "request_id", "unknown")
        logger.warning(f"Authentication error: {exc.message} - request_id={request_id}")
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "detail": {
                    "message": exc.message,
                    "code": "AUTHENTICATION_ERROR"
                },
                "request_id": request_id
            }
        )
    
    @app.exception_handler(AuthorizationError)
    async def authorization_error_handler(request: Request, exc: AuthorizationError):
        request_id = getattr(request.state, "request_id", "unknown")
        logger.warning(f"Authorization error: {exc.message} - request_id={request_id}")
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "detail": {
                    "message": exc.message,
                    "code": "AUTHORIZATION_ERROR"
                },
                "request_id": request_id
            }
        )
    
    @app.exception_handler(RateLimitExceededError)
    async def rate_limit_error_handler(request: Request, exc: RateLimitExceededError):
        request_id = getattr(request.state, "request_id", "unknown")
        logger.warning(f"Rate limit exceeded: {exc.message} - request_id={request_id}")
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "detail": {
                    "message": exc.message,
                    "code": "RATE_LIMIT_EXCEEDED"
                },
                "request_id": request_id
            },
            headers={"Retry-After": str(exc.retry_after)}
        )
    
    @app.exception_handler(RoutingError)
    async def routing_error_handler(request: Request, exc: RoutingError):
        request_id = getattr(request.state, "request_id", "unknown")
        logger.error(f"Routing error: {exc.message} - request_id={request_id}")
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "detail": {
                    "message": exc.message,
                    "code": "ROUTING_ERROR"
                },
                "request_id": request_id
            }
        )
    
    @app.exception_handler(ServiceUnavailableError)
    async def service_unavailable_handler(request: Request, exc: ServiceUnavailableError):
        request_id = getattr(request.state, "request_id", "unknown")
        logger.error(f"Service unavailable: {exc.message} - request_id={request_id}")
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "detail": {
                    "message": exc.message,
                    "code": "SERVICE_UNAVAILABLE"
                },
                "request_id": request_id
            }
        )
    
    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(request: Request, exc: StarletteHTTPException):
        request_id = getattr(request.state, "request_id", "unknown")
        logger.error(f"HTTP error: {exc.detail} - request_id={request_id}")
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "detail": {
                    "message": str(exc.detail),
                    "code": "HTTP_ERROR"
                },
                "request_id": request_id
            }
        )
    
    @app.exception_handler(Exception)
    async def general_exception_handler(request: Request, exc: Exception):
        request_id = getattr(request.state, "request_id", "unknown")
        logger.error(f"Unexpected error: {exc} - request_id={request_id}", exc_info=True)
        return JSONResponse(
            status_code=500,
            content={
                "detail": {
                    "message": "Internal server error",
                    "code": "INTERNAL_ERROR"
                },
                "request_id": request_id
            }
        )

