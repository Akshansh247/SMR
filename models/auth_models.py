"""
SQLAlchemy models for authentication database tables.
These are read-only references to existing auth_db tables.
"""

from sqlalchemy import Column, String, Integer, DateTime, Boolean, Text, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from sqlalchemy.ext.declarative import declarative_base

# Auth database base (read-only access)
AuthBase = declarative_base()


class UserDB(AuthBase):
    """User table reference from auth_db."""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True)
    email = Column(String(255), unique=True, nullable=False)
    username = Column(String(100), nullable=True)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    is_superuser = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Relationships
    api_keys = relationship("ApiKeyDB", back_populates="user")
    
    def __repr__(self):
        return f"<UserDB(id={self.id}, email={self.email})>"


class ApiKeyDB(AuthBase):
    """API Key table reference from auth_db."""
    __tablename__ = "api_keys"
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    key_hash = Column(String(64), unique=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    is_active = Column(Boolean, default=True)
    expires_at = Column(DateTime(timezone=True), nullable=True)
    last_used_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("UserDB", back_populates="api_keys")
    
    def __repr__(self):
        return f"<ApiKeyDB(id={self.id}, name={self.name})>"

