"""
UserPersonalization model for handling user preferences and personalization settings
"""
from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, UUID, ForeignKey
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.sql import func
from ..database import Base
import uuid


class UserPersonalization(Base):
    """
    UserPersonalization model representing user preferences and personalization settings
    """
    __tablename__ = "user_personalization"

    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    preference_key = Column(String, nullable=False)  # e.g., "preferred_language", "difficulty_level", "theme"
    preference_value = Column(Text, nullable=False)  # JSON string for complex values
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())