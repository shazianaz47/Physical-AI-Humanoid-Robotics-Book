"""
Base models for the application
"""
from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, UUID, ForeignKey, ARRAY
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.sql import func
from sqlalchemy.ext.declarative import declarative_base
import uuid
from ..database import Base


class User(Base):
    """
    User model representing students and instructors
    """
    __tablename__ = "users"

    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    role = Column(String, nullable=False, default="student")  # student, instructor, admin, contentCreator
    preferences = Column(Text, nullable=True)  # JSON string for personalization settings
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    last_login_at = Column(DateTime(timezone=True), nullable=True)
    is_email_verified = Column(Boolean, default=False)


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


class UserProgress(Base):
    """
    UserProgress model for tracking content completion
    """
    __tablename__ = "user_progress"

    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    content_id = Column(PG_UUID(as_uuid=True), ForeignKey("book_content.id"), nullable=False)
    status = Column(String, nullable=False)  # not_started, in_progress, completed
    completion_percentage = Column(Integer, nullable=False)  # 0-100
    last_accessed_at = Column(DateTime(timezone=True), server_default=func.now())
    notes = Column(Text, nullable=True)
    
    # Ensure unique user-content combination
    __table_args__ = (Column('user_id', PG_UUID(as_uuid=True)), 
                     Column('content_id', PG_UUID(as_uuid=True)),
                     {'sqlite_autoincrement': True})