"""
Content Creation service for instructors/authors to create and manage book content
"""
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from ..models.book_content import BookContent
from ..models.user import User
from ..vector_db import vector_db
from ..utils.embedding_generator import generate_embeddings_for_content
from openai import OpenAI
from ..config import settings
import uuid
import re


class ContentCreationService:
    def __init__(self):
        self.openai_client = OpenAI(api_key=settings.OPENAI_API_KEY) if settings.OPENAI_API_KEY else None

    def create_content(
        self,
        db: Session,
        title: str,
        content: str,
        content_type: str,
        level: int,
        author_id: uuid.UUID,
        parent_id: Optional[uuid.UUID] = None,
        order: int = 0,
        prerequisites: Optional[List[uuid.UUID]] = None,
        learning_objectives: Optional[List[str]] = None,
        editors_notes: Optional[str] = None,
        tags: Optional[List[str]] = None
    ) -> Optional[BookContent]:
        """
        Create new book content with authoring-specific fields
        """
        if prerequisites is None:
            prerequisites = []
        if learning_objectives is None:
            learning_objectives = []
        if tags is None:
            tags = []

        # Estimate reading time based on word count (average 200 words per minute)
        word_count = len(content.split())
        estimated_reading_time = max(1, word_count // 200)

        db_content = BookContent(
            title=title,
            content=content,
            content_type=content_type,
            level=level,
            prerequisites=prerequisites,
            learning_objectives=learning_objectives,
            author_id=author_id,
            parent_id=parent_id,
            order=order,
            # Authoring-specific fields
            status="draft",  # New content starts as draft
            review_status="pending",
            editors_notes=editors_notes,
            estimated_reading_time=estimated_reading_time,
            tags=tags,
            version=1
        )
        
        db.add(db_content)
        db.commit()
        db.refresh(db_content)

        # Generate and store embedding for the content if OpenAI is configured
        if self.openai_client:
            try:
                generate_embeddings_for_content(db, db_content)
            except Exception as e:
                # Log the error but don't fail the content creation
                print(f"Error generating embedding: {e}")

        return db_content

    def update_content(
        self,
        db: Session,
        content_id: uuid.UUID,
        title: Optional[str] = None,
        content: Optional[str] = None,
        content_type: Optional[str] = None,
        level: Optional[int] = None,
        parent_id: Optional[uuid.UUID] = None,
        order: Optional[int] = None,
        prerequisites: Optional[List[uuid.UUID]] = None,
        learning_objectives: Optional[List[str]] = None,
        status: Optional[str] = None,
        review_status: Optional[str] = None,
        editors_notes: Optional[str] = None,
        tags: Optional[List[str]] = None
    ) -> Optional[BookContent]:
        """
        Update existing content with authoring-specific fields
        """
        db_content = self.get_content_by_id(db, content_id)
        if not db_content:
            return None

        update_data = {}
        if title is not None:
            update_data["title"] = title
        if content is not None:
            update_data["content"] = content
        if content_type is not None:
            update_data["content_type"] = content_type
        if level is not None:
            update_data["level"] = level
        if parent_id is not None:
            update_data["parent_id"] = parent_id
        if order is not None:
            update_data["order"] = order
        if prerequisites is not None:
            update_data["prerequisites"] = prerequisites
        if learning_objectives is not None:
            update_data["learning_objectives"] = learning_objectives
        if status is not None:
            update_data["status"] = status
        if review_status is not None:
            update_data["review_status"] = review_status
        if editors_notes is not None:
            update_data["editors_notes"] = editors_notes
        if tags is not None:
            update_data["tags"] = tags

        # If content is being updated, we might need to update the reading time estimate
        if content is not None:
            word_count = len(content.split())
            update_data["estimated_reading_time"] = max(1, word_count // 200)
            # Increment version
            update_data["version"] = db_content.version + 1

        for field, value in update_data.items():
            setattr(db_content, field, value)

        db.commit()
        db.refresh(db_content)

        # Update embedding in vector database if content changed
        if content is not None and self.openai_client:
            try:
                generate_embeddings_for_content(db, db_content)
            except Exception as e:
                # Log the error but don't fail the content update
                print(f"Error updating embedding: {e}")

        return db_content

    def get_content_by_id(self, db: Session, content_id: uuid.UUID) -> Optional[BookContent]:
        """
        Get content by ID
        """
        return db.query(BookContent).filter(BookContent.id == content_id).first()

    def get_content_by_author(self, db: Session, author_id: uuid.UUID) -> List[BookContent]:
        """
        Get all content created by a specific author
        """
        return db.query(BookContent).filter(BookContent.author_id == author_id).all()

    def get_content_by_status(self, db: Session, status: str) -> List[BookContent]:
        """
        Get all content with a specific status (draft, review, published)
        """
        return db.query(BookContent).filter(BookContent.status == status).all()

    def get_content_by_type_and_level(self, db: Session, content_type: str, level: int) -> List[BookContent]:
        """
        Get content by type and difficulty level
        """
        return (
            db.query(BookContent)
            .filter(BookContent.content_type == content_type)
            .filter(BookContent.level == level)
            .all()
        )

    def submit_content_for_review(self, db: Session, content_id: uuid.UUID) -> bool:
        """
        Submit content for review (change status from draft to review)
        """
        content = self.get_content_by_id(db, content_id)
        if not content or content.status != "draft":
            return False

        content.status = "review"
        content.review_status = "pending"
        db.commit()
        return True

    def publish_content(self, db: Session, content_id: uuid.UUID, publisher_id: Optional[uuid.UUID] = None) -> bool:
        """
        Publish content (change status to published)
        """
        content = self.get_content_by_id(db, content_id)
        if not content or content.status != "review" or content.review_status != "approved":
            return False

        content.status = "published"
        content.published_at = func.now()
        content.version = content.version + 1  # Increment version on publish
        db.commit()
        return True

    def search_content_by_tags(self, db: Session, tags: List[str]) -> List[BookContent]:
        """
        Search content by tags
        """
        # Use PostgreSQL's array overlap operator to find content with any of the specified tags
        return db.query(BookContent).filter(
            or_(*[BookContent.tags.any(tag) for tag in tags])
        ).all()

    def update_content_status(self, db: Session, content_id: uuid.UUID, status: str, review_status: Optional[str] = None) -> bool:
        """
        Update the status of content (e.g., draft, review, published)
        """
        content = self.get_content_by_id(db, content_id)
        if not content:
            return False

        valid_statuses = ["draft", "review", "published"]
        if status not in valid_statuses:
            return False

        content.status = status
        
        if review_status:
            content.review_status = review_status
        
        # If publishing for the first time, set published_at
        if status == "published" and content.published_at is None:
            content.published_at = func.now()
        
        content.version = content.version + 1  # Increment version when status changes
        db.commit()
        return True

    def get_hierarchical_content(self, db: Session, root_id: Optional[uuid.UUID] = None) -> List[BookContent]:
        """
        Get content in hierarchical structure starting from a root node
        """
        query = db.query(BookContent)
        if root_id:
            query = query.filter(BookContent.parent_id == root_id)
        else:
            query = query.filter(BookContent.parent_id.is_(None))  # Top-level content only
            
        return query.order_by(BookContent.order).all()

    def validate_content(self, content: str) -> List[str]:
        """
        Validate content for technical accuracy and proper formatting
        Returns a list of issues found
        """
        issues = []
        
        # Check for proper headings structure
        if not re.search(r'^#+\s', content, re.MULTILINE):
            issues.append("Content should include at least one heading")
        
        # Check for proper code blocks
        code_blocks = re.findall(r'```.*?```', content, re.DOTALL)
        for block in code_blocks:
            # In a real implementation, you might validate the syntax of code examples
            pass
        
        # Check for proper links and references
        links = re.findall(r'\[(.*?)\]\((.*?)\)', content)
        for link_text, link_url in links:
            if not link_text.strip():
                issues.append(f"Link with empty text found: {link_url}")
        
        return issues