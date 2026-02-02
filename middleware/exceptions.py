"""
Custom exception classes for Smart Router Service.
"""
from fastapi import HTTPException
from pydantic import BaseModel
from typing import Optional


class AuthenticationError(HTTPException):
    """Exception raised for authentication errors."""
    
    def __init__(self, message: str = "Not authenticated", status_code: int = 401):
        self.message = message
        super().__init__(status_code=status_code, detail=message)


class AuthorizationError(HTTPException):
    """Exception raised for authorization errors."""
    
    def __init__(self, message: str = "Not authorized", status_code: int = 403):
        self.message = message
        super().__init__(status_code=status_code, detail=message)


class InvalidAPIKeyError(AuthenticationError):
    """Exception raised for invalid API key."""
    
    def __init__(self, message: str = "Invalid API key"):
        super().__init__(message=message, status_code=401)


class ExpiredAPIKeyError(AuthenticationError):
    """Exception raised for expired API key."""
    
    def __init__(self, message: str = "API key has expired"):
        super().__init__(message=message, status_code=401)


class RateLimitExceededError(HTTPException):
    """Exception raised when rate limit is exceeded."""
    
    def __init__(self, message: str = "Rate limit exceeded", retry_after: int = 60):
        self.message = message
        self.retry_after = retry_after
        super().__init__(
            status_code=429, 
            detail=message, 
            headers={"Retry-After": str(retry_after)}
        )


class RoutingError(HTTPException):
    """Exception raised when routing fails."""
    
    def __init__(self, message: str = "Routing failed", status_code: int = 500):
        self.message = message
        super().__init__(status_code=status_code, detail=message)


class ServiceUnavailableError(HTTPException):
    """Exception raised when a service is unavailable."""
    
    def __init__(self, message: str = "Service unavailable", service_name: str = "unknown"):
        self.message = message
        self.service_name = service_name
        super().__init__(status_code=503, detail=message)


class NoAvailableServiceError(RoutingError):
    """Exception raised when no service is available for the task."""
    
    def __init__(self, task_type: str):
        super().__init__(
            message=f"No available service for task type: {task_type}",
            status_code=503
        )


class ErrorDetail(BaseModel):
    """Error detail model for consistent error responses."""
    message: str
    code: Optional[str] = None


class ErrorResponse(BaseModel):
    """Error response model for consistent error responses."""
    detail: ErrorDetail
    status_code: int

