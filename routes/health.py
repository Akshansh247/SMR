"""
Health check routes for Smart Router Service.
"""
import logging
from fastapi import APIRouter, Request
from sqlalchemy import text
from models.response_models import HealthResponse

logger = logging.getLogger(__name__)

health_router = APIRouter(tags=["Health"])


@health_router.get("/health", response_model=HealthResponse)
async def health_check(request: Request):
    """Health check endpoint."""
    redis_status = "unknown"
    postgres_status = "unknown"
    infra_db_status = "unknown"
    
    # Check Redis
    redis_client = getattr(request.app.state, "redis_client", None)
    if redis_client:
        try:
            await redis_client.ping()
            redis_status = "healthy"
        except Exception as e:
            logger.error(f"Redis health check failed: {e}")
            redis_status = "unhealthy"
    else:
        redis_status = "not_configured"
    
    # Check PostgreSQL (smart-router-db)
    db_pool = getattr(request.app.state, "db_pool", None)
    if db_pool:
        try:
            async with db_pool() as session:
                await session.execute(text("SELECT 1"))
            postgres_status = "healthy"
        except Exception as e:
            logger.error(f"PostgreSQL health check failed: {e}")
            postgres_status = "unhealthy"
    else:
        postgres_status = "not_configured"

    # Check Infrastructure DB (model-management)
    infra_db_pool = getattr(request.app.state, "infra_db_pool", None)
    if infra_db_pool:
        try:
            async with infra_db_pool() as session:
                await session.execute(text("SELECT 1"))
            infra_db_status = "healthy"
        except Exception as e:
            logger.error(f"Infrastructure DB health check failed: {e}")
            infra_db_status = "unhealthy"
    else:
        infra_db_status = "not_configured"
    
    # Determine overall status
    all_healthy = all(
        status in ["healthy", "not_configured"]
        for status in [redis_status, postgres_status, infra_db_status]
    )
    
    return HealthResponse(
        status="healthy" if all_healthy else "degraded",
        service="smart-router-service",
        version="1.0.0",
        redis=redis_status,
        postgres=postgres_status,
        infrastructureDb=infra_db_status
    )


@health_router.get("/ready")
async def readiness_check(request: Request):
    """Readiness check endpoint."""
    # Check if all required connections are ready
    redis_client = getattr(request.app.state, "redis_client", None)
    db_pool = getattr(request.app.state, "db_pool", None)
    
    is_ready = True
    details = {}
    
    if redis_client:
        try:
            await redis_client.ping()
            details["redis"] = "ready"
        except Exception:
            is_ready = False
            details["redis"] = "not_ready"
    
    if db_pool:
        try:
            async with db_pool() as session:
                await session.execute(text("SELECT 1"))
            details["postgres"] = "ready"
        except Exception:
            is_ready = False
            details["postgres"] = "not_ready"
    
    if is_ready:
        return {"status": "ready", "details": details}
    else:
        return {"status": "not_ready", "details": details}


@health_router.get("/live")
async def liveness_check():
    """Liveness check endpoint."""
    return {"status": "alive"}

