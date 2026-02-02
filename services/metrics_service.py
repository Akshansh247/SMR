"""
Metrics service for tracking and updating service performance metrics.
"""
import logging
from typing import Optional
from uuid import UUID

from models.database_models import UserTier
from repositories.service_metrics_repository import ServiceMetricsRepository
from repositories.routing_log_repository import RoutingLogRepository
from repositories.user_tier_repository import UserTierRepository

logger = logging.getLogger(__name__)


class MetricsService:
    """Service for managing performance metrics."""
    
    def __init__(
        self,
        service_metrics_repo: ServiceMetricsRepository,
        routing_log_repo: RoutingLogRepository,
        user_tier_repo: UserTierRepository
    ):
        self.service_metrics_repo = service_metrics_repo
        self.routing_log_repo = routing_log_repo
        self.user_tier_repo = user_tier_repo
    
    async def record_successful_request(
        self,
        request_id: UUID,
        service_id: str,
        user_tier: UserTier,
        inference_latency_ms: float,
        total_latency_ms: float
    ) -> None:
        """Record a successful inference request."""
        try:
            # Update service metrics
            is_free_tier = user_tier == UserTier.FREE
            await self.service_metrics_repo.update_request_count(
                service_id=service_id,
                is_free_tier=is_free_tier,
                latency_ms=inference_latency_ms
            )
            
            # Update routing log
            await self.routing_log_repo.update_routing_log(
                request_id=request_id,
                status="success",
                inference_latency_ms=inference_latency_ms,
                total_latency_ms=total_latency_ms
            )
            
            logger.info(
                f"Recorded successful request {request_id} to {service_id}, "
                f"inference: {inference_latency_ms:.2f}ms, total: {total_latency_ms:.2f}ms"
            )
            
        except Exception as e:
            logger.error(f"Failed to record successful request: {e}")
    
    async def record_failed_request(
        self,
        request_id: UUID,
        service_id: str,
        error_message: str,
        total_latency_ms: float
    ) -> None:
        """Record a failed inference request."""
        try:
            # Update routing log with failure
            await self.routing_log_repo.update_routing_log(
                request_id=request_id,
                status="failed",
                total_latency_ms=total_latency_ms,
                error_message=error_message
            )
            
            logger.warning(
                f"Recorded failed request {request_id} to {service_id}: {error_message}"
            )
            
        except Exception as e:
            logger.error(f"Failed to record failed request: {e}")
    
    async def update_user_request_count(
        self,
        user_id: Optional[int] = None
    ) -> None:
        """Update user's daily request count."""
        if user_id:
            try:
                await self.user_tier_repo.update_request_count(user_id)
            except Exception as e:
                logger.error(f"Failed to update user request count: {e}")
    
    async def get_service_stats(self, service_id: str) -> Optional[dict]:
        """Get statistics for a service."""
        try:
            service = await self.service_metrics_repo.get_service_by_id(service_id)
            if not service:
                return None
            
            return {
                "service_id": service.service_id,
                "task_type": service.task_type,
                "avg_latency_ms": service.avg_latency_ms,
                "cost_per_request": service.cost_per_request,
                "total_requests": service.total_requests,
                "free_tier_requests": service.free_tier_requests,
                "paid_tier_requests": service.paid_tier_requests,
                "success_rate": service.success_rate,
                "is_healthy": service.is_healthy
            }
        except Exception as e:
            logger.error(f"Failed to get service stats: {e}")
            return None

