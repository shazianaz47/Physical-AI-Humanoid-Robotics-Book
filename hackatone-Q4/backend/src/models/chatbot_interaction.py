"""
ChatbotInteraction model for tracking user interactions with the AI assistant
"""
from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, UUID, ForeignKey
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.sql import func
from ..database import Base
import uuid


class ChatbotInteraction(Base):
    """
    ChatbotInteraction model representing AI-generated responses to user queries
    """
    __tablename__ = "chatbot_interactions"

    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)  # Nullable for anonymous users
    query = Column(Text, nullable=False)  # The question from the user
    response = Column(Text, nullable=False)  # The AI-generated response
    source_references = Column(Text, nullable=False)  # JSON array of BookContent.id that this response is based on
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    confidence_score = Column(Integer, nullable=False)  # 0-100 confidence score