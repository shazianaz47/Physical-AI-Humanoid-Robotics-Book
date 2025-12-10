"""
BookContent model representing educational material
"""
from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, UUID, ForeignKey, ARRAY
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.sql import func
from ..database import Base
import uuid


class BookContent(Base):
    """
    BookContent model representing educational material
    """
    __tablename__ = "book_content"

    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String, nullable=False)
    content = Column(Text, nullable=False)  # Markdown/MDX formatted content
    content_type = Column(String, nullable=False)  # module, chapter, lesson, exercise, project, glossary
    level = Column(Integer, nullable=False)  # 1-5 difficulty level
    prerequisites = Column(ARRAY(PG_UUID(as_uuid=True)), nullable=True)  # Array of BookContent.id
    learning_objectives = Column(ARRAY(String), nullable=True)  # Array of learning objective strings
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    author_id = Column(PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    parent_id = Column(PG_UUID(as_uuid=True), ForeignKey("book_content.id"), nullable=True)  # For hierarchy
    order = Column(Integer, nullable=False)  # For ordering within parent
    # Authoring-specific fields
    status = Column(String, nullable=False, default="draft")  # draft, review, published
    review_status = Column(String, default="pending")  # pending, approved, rejected
    editors_notes = Column(Text, nullable=True)  # Private notes for editors/authors
    estimated_reading_time = Column(Integer, nullable=True)  # Estimated reading time in minutes
    tags = Column(ARRAY(String), nullable=True)  # Array of tags for categorization
    version = Column(Integer, nullable=False, default=1)  # Content version for change tracking
    published_at = Column(DateTime(timezone=True), nullable=True)  # When content was published