"""
SQLAlchemy models for Smart Router POC database.

Separate database for POC-specific data:
- User tier information
- Service performance metrics
- Routing logs
"""

import enum
import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, DateTime, Text, Boolean, Enum as SQLEnum, ForeignKey, BigInteger
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func
from sqlalchemy.ext.declarative import declarative_base

# Create a separate base for POC database
POCBase = declarative_base()


class UserTier(str, enum.Enum):
    """User tier enum for routing decisions."""
    FREE = "free"
    PAID = "paid"
    TENANT_PAID = "tenant_paid"


class UserTierDB(POCBase):
    """User tier information table."""
    __tablename__ = "user_tiers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)  # References auth_db.users.id
    api_key_id = Column(Integer, nullable=True)  # References auth_db.api_keys.id
    tier = Column(String(20), nullable=False, default='free')
    tenant_id = Column(String(100), nullable=True)  # For tenant_paid users
    daily_request_limit = Column(Integer, nullable=True)
    requests_today = Column(Integer, default=0)
    last_request_date = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    def __repr__(self):
        return f"<UserTierDB(user_id={self.user_id}, tier={self.tier})>"


class ServiceMetricsDB(POCBase):
    """Service performance metrics table."""
    __tablename__ = "service_metrics"

    id = Column(Integer, primary_key=True, autoincrement=True)
    service_id = Column(String(100), nullable=False, unique=True)
    task_type = Column(String(50), nullable=False)  # asr, tts, nmt, etc.
    model_id = Column(String(100), nullable=False)
    
    # Performance metrics
    avg_latency_ms = Column(Float, default=100.0)  # Average latency in milliseconds
    cost_per_request = Column(Float, default=0.005)  # Cost in USD
    total_requests = Column(BigInteger, default=0)
    free_tier_requests = Column(BigInteger, default=0)
    paid_tier_requests = Column(BigInteger, default=0)
    
    # Health metrics
    success_rate = Column(Float, default=1.0)  # 0.0 to 1.0
    is_healthy = Column(Boolean, default=True)
    last_health_check = Column(DateTime(timezone=True), nullable=True)
    
    # Endpoint info (same as existing service endpoint)
    endpoint = Column(String(500), nullable=False)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    def __repr__(self):
        return f"<ServiceMetricsDB(service_id={self.service_id}, task_type={self.task_type})>"


class RoutingLogDB(POCBase):
    """Routing decision logs table."""
    __tablename__ = "routing_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    request_id = Column(UUID(as_uuid=True), nullable=False, unique=True)
    user_id = Column(Integer, nullable=True)
    api_key_id = Column(Integer, nullable=True)

    # Request details
    task_type = Column(String(50), nullable=False)
    user_tier = Column(String(20), nullable=False)
    tenant_id = Column(String(100), nullable=True)

    # Routing decision
    selected_service_id = Column(String(100), nullable=False)
    routing_reason = Column(Text, nullable=True)
    candidate_services = Column(JSONB, nullable=True)  # All considered services with scores

    # Performance tracking
    routing_latency_ms = Column(Float, nullable=True)  # Time to make routing decision
    inference_latency_ms = Column(Float, nullable=True)  # Actual inference time
    total_latency_ms = Column(Float, nullable=True)  # Total request time

    # Status
    status = Column(String(20), default="pending")  # pending, success, failed
    error_message = Column(Text, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    def __repr__(self):
        return f"<RoutingLogDB(request_id={self.request_id}, service_id={self.selected_service_id})>"

