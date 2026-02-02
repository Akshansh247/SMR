"""
Repository for routing log operations.
"""
import logging
from typing import Optional, List, Dict, Any
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update

from models.database_models import RoutingLogDB, UserTier

logger = logging.getLogger(__name__)


class RoutingLogRepository:
    """Repository for routing log database operations."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def create_routing_log(
        self,
        request_id: UUID,
        task_type: str,
        user_tier: UserTier,
        selected_service_id: str,
        routing_reason: str,
        user_id: Optional[int] = None,
        api_key_id: Optional[int] = None,
        tenant_id: Optional[str] = None,
        candidate_services: Optional[List[Dict[str, Any]]] = None,
        routing_latency_ms: Optional[float] = None
    ) -> RoutingLogDB:
        """Create a new routing log entry."""
        try:
            # Convert UserTier enum to string value
            tier_value = user_tier.value if isinstance(user_tier, UserTier) else str(user_tier)

            log = RoutingLogDB(
                request_id=request_id,
                user_id=user_id,
                api_key_id=api_key_id,
                task_type=task_type,
                user_tier=tier_value,
                tenant_id=tenant_id,
                selected_service_id=selected_service_id,
                routing_reason=routing_reason,
                candidate_services=candidate_services,
                routing_latency_ms=routing_latency_ms,
                status="pending"
            )
            self.db.add(log)
            await self.db.commit()
            await self.db.refresh(log)
            logger.info(f"Created routing log for request {request_id}")
            return log
        except Exception as e:
            await self.db.rollback()
            logger.error(f"Failed to create routing log: {e}")
            raise
    
    async def update_routing_log(
        self,
        request_id: UUID,
        status: str,
        inference_latency_ms: Optional[float] = None,
        total_latency_ms: Optional[float] = None,
        error_message: Optional[str] = None
    ) -> bool:
        """Update routing log with completion status."""
        try:
            result = await self.db.execute(
                select(RoutingLogDB).where(RoutingLogDB.request_id == request_id)
            )
            log = result.scalar_one_or_none()
            
            if not log:
                logger.warning(f"Routing log not found for request {request_id}")
                return False
            
            log.status = status
            if inference_latency_ms is not None:
                log.inference_latency_ms = inference_latency_ms
            if total_latency_ms is not None:
                log.total_latency_ms = total_latency_ms
            if error_message is not None:
                log.error_message = error_message
            
            await self.db.commit()
            return True
        except Exception as e:
            await self.db.rollback()
            logger.error(f"Failed to update routing log: {e}")
            return False
    
    async def get_routing_log(self, request_id: UUID) -> Optional[RoutingLogDB]:
        """Get routing log by request ID."""
        try:
            result = await self.db.execute(
                select(RoutingLogDB).where(RoutingLogDB.request_id == request_id)
            )
            return result.scalar_one_or_none()
        except Exception as e:
            logger.error(f"Failed to get routing log: {e}")
            return None
    
    async def get_recent_logs(
        self,
        limit: int = 100,
        user_id: Optional[int] = None,
        task_type: Optional[str] = None
    ) -> List[RoutingLogDB]:
        """Get recent routing logs with optional filters."""
        try:
            query = select(RoutingLogDB).order_by(RoutingLogDB.created_at.desc())
            
            if user_id is not None:
                query = query.where(RoutingLogDB.user_id == user_id)
            if task_type is not None:
                query = query.where(RoutingLogDB.task_type == task_type)
            
            query = query.limit(limit)
            result = await self.db.execute(query)
            return list(result.scalars().all())
        except Exception as e:
            logger.error(f"Failed to get recent logs: {e}")
            return []

