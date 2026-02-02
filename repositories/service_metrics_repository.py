"""
Repository for service metrics operations.
"""
import logging
from typing import Optional, List
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from datetime import datetime

from models.database_models import ServiceMetricsDB

logger = logging.getLogger(__name__)


class ServiceMetricsRepository:
    """Repository for service metrics database operations."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_services_by_task_type(self, task_type: str) -> List[ServiceMetricsDB]:
        """Get all services for a task type."""
        try:
            result = await self.db.execute(
                select(ServiceMetricsDB)
                .where(ServiceMetricsDB.task_type == task_type)
                .where(ServiceMetricsDB.is_healthy == True)
            )
            return list(result.scalars().all())
        except Exception as e:
            logger.error(f"Failed to get services for task type {task_type}: {e}")
            return []
    
    async def get_service_by_id(self, service_id: str) -> Optional[ServiceMetricsDB]:
        """Get service by service ID."""
        try:
            result = await self.db.execute(
                select(ServiceMetricsDB).where(ServiceMetricsDB.service_id == service_id)
            )
            return result.scalar_one_or_none()
        except Exception as e:
            logger.error(f"Failed to get service {service_id}: {e}")
            return None
    
    async def update_request_count(
        self,
        service_id: str,
        is_free_tier: bool = False,
        latency_ms: Optional[float] = None
    ) -> bool:
        """Update request count and metrics for a service."""
        try:
            service = await self.get_service_by_id(service_id)
            if not service:
                return False
            
            # Update counts
            service.total_requests += 1
            if is_free_tier:
                service.free_tier_requests += 1
            else:
                service.paid_tier_requests += 1
            
            # Update average latency with exponential moving average
            if latency_ms is not None and service.avg_latency_ms:
                alpha = 0.1  # Smoothing factor
                service.avg_latency_ms = alpha * latency_ms + (1 - alpha) * service.avg_latency_ms
            
            await self.db.commit()
            return True
        except Exception as e:
            await self.db.rollback()
            logger.error(f"Failed to update request count for {service_id}: {e}")
            return False
    
    async def create_service_metrics(
        self,
        service_id: str,
        task_type: str,
        model_id: str,
        endpoint: str,
        avg_latency_ms: float = 100.0,
        cost_per_request: float = 0.005
    ) -> ServiceMetricsDB:
        """Create a new service metrics record."""
        try:
            metrics = ServiceMetricsDB(
                service_id=service_id,
                task_type=task_type,
                model_id=model_id,
                endpoint=endpoint,
                avg_latency_ms=avg_latency_ms,
                cost_per_request=cost_per_request
            )
            self.db.add(metrics)
            await self.db.commit()
            await self.db.refresh(metrics)
            logger.info(f"Created service metrics for {service_id}")
            return metrics
        except Exception as e:
            await self.db.rollback()
            logger.error(f"Failed to create service metrics: {e}")
            raise
    
    async def update_health_status(self, service_id: str, is_healthy: bool) -> bool:
        """Update health status for a service."""
        try:
            service = await self.get_service_by_id(service_id)
            if not service:
                return False
            
            service.is_healthy = is_healthy
            service.last_health_check = datetime.now()
            await self.db.commit()
            return True
        except Exception as e:
            await self.db.rollback()
            logger.error(f"Failed to update health status for {service_id}: {e}")
            return False
    
    async def get_all_services(self) -> List[ServiceMetricsDB]:
        """Get all services."""
        try:
            result = await self.db.execute(select(ServiceMetricsDB))
            return list(result.scalars().all())
        except Exception as e:
            logger.error(f"Failed to get all services: {e}")
            return []

