"""
Repository for user tier operations.
"""
import logging
from typing import Optional
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime, date

from models.database_models import UserTierDB, UserTier

logger = logging.getLogger(__name__)


class UserTierRepository:
    """Repository for user tier database operations."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_user_tier(self, user_id: int) -> Optional[UserTierDB]:
        """Get user tier by user ID."""
        try:
            result = await self.db.execute(
                select(UserTierDB).where(UserTierDB.user_id == user_id)
            )
            return result.scalar_one_or_none()
        except Exception as e:
            logger.error(f"Failed to get user tier for user {user_id}: {e}")
            return None
    
    async def get_user_tier_by_api_key(self, api_key_id: int) -> Optional[UserTierDB]:
        """Get user tier by API key ID."""
        try:
            result = await self.db.execute(
                select(UserTierDB).where(UserTierDB.api_key_id == api_key_id)
            )
            return result.scalar_one_or_none()
        except Exception as e:
            logger.error(f"Failed to get user tier for API key {api_key_id}: {e}")
            return None
    
    async def create_user_tier(
        self,
        user_id: int,
        tier: UserTier = UserTier.FREE,
        api_key_id: Optional[int] = None,
        tenant_id: Optional[str] = None,
        daily_request_limit: Optional[int] = None
    ) -> UserTierDB:
        """Create a new user tier record."""
        try:
            # Convert UserTier enum to string value
            tier_value = tier.value if isinstance(tier, UserTier) else str(tier)

            user_tier_record = UserTierDB(
                user_id=user_id,
                api_key_id=api_key_id,
                tier=tier_value,
                tenant_id=tenant_id,
                daily_request_limit=daily_request_limit
            )
            self.db.add(user_tier_record)
            await self.db.commit()
            await self.db.refresh(user_tier_record)
            logger.info(f"Created user tier for user {user_id}: {tier_value}")
            return user_tier_record
        except Exception as e:
            await self.db.rollback()
            logger.error(f"Failed to create user tier: {e}")
            raise
    
    async def update_request_count(self, user_id: int) -> bool:
        """Update daily request count for user."""
        try:
            user_tier = await self.get_user_tier(user_id)
            if not user_tier:
                return False
            
            today = date.today()
            last_date = user_tier.last_request_date.date() if user_tier.last_request_date else None
            
            if last_date != today:
                # Reset counter for new day
                user_tier.requests_today = 1
            else:
                user_tier.requests_today += 1
            
            user_tier.last_request_date = datetime.now()
            await self.db.commit()
            return True
        except Exception as e:
            await self.db.rollback()
            logger.error(f"Failed to update request count: {e}")
            return False
    
    async def check_daily_limit(self, user_id: int) -> bool:
        """Check if user has exceeded daily limit."""
        try:
            user_tier = await self.get_user_tier(user_id)
            if not user_tier or not user_tier.daily_request_limit:
                return True  # No limit
            
            today = date.today()
            last_date = user_tier.last_request_date.date() if user_tier.last_request_date else None
            
            if last_date != today:
                return True  # New day, reset counter
            
            return user_tier.requests_today < user_tier.daily_request_limit
        except Exception as e:
            logger.error(f"Failed to check daily limit: {e}")
            return True  # Allow on error
    
    async def get_default_tier(self) -> UserTier:
        """Get default tier for anonymous users."""
        return UserTier.FREE

