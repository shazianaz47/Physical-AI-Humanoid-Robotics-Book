"""
Translation model for handling translated content
"""
from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, UUID, ForeignKey
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.sql import func
from ..database import Base
import uuid


class Translation(Base):
    """
    Translation model representing language conversion of book content
    """
    __tablename__ = "translations"

    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    content_id = Column(PG_UUID(as_uuid=True), ForeignKey("book_content.id"), nullable=False)
    target_language = Column(String, nullable=False)  # ISO 639-1 language code (e.g., 'ur' for Urdu)
    translated_content = Column(Text, nullable=False)
    status = Column(String, nullable=False, default="pending")  # pending, approved, rejected
    translator_id = Column(PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)  # Optional translator
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())