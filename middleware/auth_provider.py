"""
Authentication provider for Smart Router Service.
Simplified version that works with POC database for user tier lookup.
"""
from fastapi import Request, Header, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional, Dict, Any, Tuple
import hashlib
import json
import logging
import os

from middleware.exceptions import AuthenticationError, InvalidAPIKeyError, ExpiredAPIKeyError

logger = logging.getLogger(__name__)

# Constants
AUTH_SERVICE_URL = os.getenv("AUTH_SERVICE_URL", "http://auth-service:8081")


def get_api_key_from_header(authorization: Optional[str] = Header(None)) -> Optional[str]:
    """Extract API key from Authorization header."""
    if not authorization:
        return None
    
    if authorization.startswith("Bearer "):
        return authorization[7:]
    elif authorization.startswith("ApiKey "):
        return authorization[7:]
    else:
        return authorization


def hash_api_key(api_key: str) -> str:
    """Hash API key using SHA256."""
    return hashlib.sha256(api_key.encode()).hexdigest()


async def AuthProvider(
    request: Request,
    authorization: Optional[str] = Header(None, alias="Authorization"),
    x_api_key: Optional[str] = Header(None, alias="X-API-Key"),
    x_user_id: Optional[str] = Header(None, alias="X-User-ID"),
    x_api_key_id: Optional[str] = Header(None, alias="X-API-Key-ID"),
) -> Dict[str, Any]:
    """
    Simplified authentication provider for Smart Router Service.

    For POC, we allow anonymous access with optional API key authentication.
    Also accepts X-User-ID and X-API-Key-ID headers for testing purposes.
    """
    auth_enabled = os.getenv("AUTH_ENABLED", "false").lower() == "true"
    allow_anonymous = os.getenv("ALLOW_ANONYMOUS_ACCESS", "true").lower() == "true"

    # Check for test headers (POC mode)
    if x_user_id or x_api_key_id:
        user_id = int(x_user_id) if x_user_id else None
        api_key_id = int(x_api_key_id) if x_api_key_id else None
        request.state.user_id = user_id
        request.state.api_key_id = api_key_id
        request.state.is_authenticated = True
        return {
            "user_id": user_id,
            "api_key_id": api_key_id,
            "is_authenticated": True
        }

    # If auth is disabled or anonymous access is allowed without API key
    if not auth_enabled or allow_anonymous:
        api_key = x_api_key or get_api_key_from_header(authorization)

        if api_key:
            # If API key is provided, use it for tracking
            key_hash = hash_api_key(api_key)
            request.state.api_key_hash = key_hash
            request.state.is_authenticated = True
            # Try to get user info from Redis cache
            redis_client = getattr(request.app.state, "redis_client", None)
            if redis_client:
                try:
                    cached = await redis_client.get(f"api_key:{key_hash}")
                    if cached:
                        cache_data = json.loads(cached)
                        request.state.user_id = cache_data.get("user_id")
                        request.state.api_key_id = cache_data.get("api_key_id")
                        return cache_data
                except Exception as e:
                    logger.warning(f"Failed to get cached API key data: {e}")

        # Anonymous access
        request.state.user_id = None
        request.state.api_key_id = None
        request.state.is_authenticated = False

        return {
            "user_id": None,
            "api_key_id": None,
            "is_authenticated": False
        }
    
    # If auth is required, validate API key
    api_key = x_api_key or get_api_key_from_header(authorization)
    
    if not api_key:
        raise AuthenticationError("Missing API key")
    
    # For full auth mode, would validate against auth-service
    # For POC, we just track the key
    key_hash = hash_api_key(api_key)
    request.state.api_key_hash = key_hash
    request.state.is_authenticated = True
    
    return {
        "api_key_hash": key_hash,
        "is_authenticated": True
    }


async def OptionalAuthProvider(
    request: Request,
    authorization: Optional[str] = Header(None, alias="Authorization"),
    x_api_key: Optional[str] = Header(None, alias="X-API-Key"),
) -> Optional[Dict[str, Any]]:
    """Optional authentication provider that doesn't raise exception if no auth provided."""
    try:
        return await AuthProvider(request, authorization, x_api_key)
    except AuthenticationError:
        return None

