"""
Repository for infrastructure database operations.
Read-only access to model-management database for service/model metadata.
"""
import logging
from typing import Optional, List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, text

logger = logging.getLogger(__name__)


class InfrastructureRepository:
    """Repository for reading from infrastructure (model-management) database."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_services_by_task_type(self, task_type: str) -> List[Dict[str, Any]]:
        """
        Get all services for a task type from model-management database.
        Returns list of service info dicts.
        """
        try:
            # Query services table joined with models
            query = text("""
                SELECT 
                    s.service_id,
                    s.name as service_name,
                    s.endpoint,
                    s.model_id,
                    s.model_version,
                    s.is_published,
                    m.name as model_name,
                    m.task->>'type' as task_type
                FROM services s
                LEFT JOIN models m ON s.model_id = m.model_id AND s.model_version = m.version
                WHERE m.task->>'type' = :task_type
                AND s.is_published = true
            """)
            
            result = await self.db.execute(query, {"task_type": task_type})
            rows = result.fetchall()
            
            services = []
            for row in rows:
                services.append({
                    "service_id": row.service_id,
                    "service_name": row.service_name,
                    "endpoint": row.endpoint,
                    "model_id": row.model_id,
                    "model_version": row.model_version,
                    "model_name": row.model_name,
                    "task_type": row.task_type
                })
            
            return services
        except Exception as e:
            logger.error(f"Failed to get services for task type {task_type}: {e}")
            return []
    
    async def get_service_by_id(self, service_id: str) -> Optional[Dict[str, Any]]:
        """Get service by service ID from model-management database."""
        try:
            query = text("""
                SELECT 
                    s.service_id,
                    s.name as service_name,
                    s.endpoint,
                    s.model_id,
                    s.model_version,
                    s.is_published,
                    m.name as model_name,
                    m.task->>'type' as task_type
                FROM services s
                LEFT JOIN models m ON s.model_id = m.model_id AND s.model_version = m.version
                WHERE s.service_id = :service_id
            """)
            
            result = await self.db.execute(query, {"service_id": service_id})
            row = result.fetchone()
            
            if not row:
                return None
            
            return {
                "service_id": row.service_id,
                "service_name": row.service_name,
                "endpoint": row.endpoint,
                "model_id": row.model_id,
                "model_version": row.model_version,
                "model_name": row.model_name,
                "task_type": row.task_type
            }
        except Exception as e:
            logger.error(f"Failed to get service {service_id}: {e}")
            return None
    
    async def get_all_task_types(self) -> List[str]:
        """Get all unique task types from published services."""
        try:
            query = text("""
                SELECT DISTINCT m.task->>'type' as task_type
                FROM services s
                JOIN models m ON s.model_id = m.model_id AND s.model_version = m.version
                WHERE s.is_published = true
            """)
            
            result = await self.db.execute(query)
            rows = result.fetchall()
            return [row.task_type for row in rows if row.task_type]
        except Exception as e:
            logger.error(f"Failed to get task types: {e}")
            return []

