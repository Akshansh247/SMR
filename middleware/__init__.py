"""
Middleware package for Smart Router Service.

Contains authentication, rate limiting, error handling, and request logging middleware.
"""

from .auth_provider import AuthProvider, OptionalAuthProvider
from .rate_limit_middleware import RateLimitMiddleware
from .error_handler_middleware import add_error_handlers
from .request_logging import RequestLoggingMiddleware
from .exceptions import (
    AuthenticationError,
    AuthorizationError,
    InvalidAPIKeyError,
    ExpiredAPIKeyError,
    RateLimitExceededError,
    RoutingError,
    ServiceUnavailableError,
    ErrorDetail
)

__all__ = [
    "AuthProvider",
    "OptionalAuthProvider", 
    "RateLimitMiddleware",
    "add_error_handlers",
    "RequestLoggingMiddleware",
    "AuthenticationError",
    "AuthorizationError",
    "InvalidAPIKeyError",
    "ExpiredAPIKeyError",
    "RateLimitExceededError",
    "RoutingError",
    "ServiceUnavailableError",
    "ErrorDetail"
]

