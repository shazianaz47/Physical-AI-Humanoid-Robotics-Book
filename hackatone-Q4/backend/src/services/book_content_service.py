"""
BookContent service for managing educational content
"""
from typing import List, Optional
from sqlalchemy.orm import Session
from ..models.book_content import BookContent
from ..vector_db import vector_db
from openai import OpenAI
from ..config import settings
import uuid
import logging


class BookContentService:
    def __init__(self):
        self.openai_client = OpenAI(api_key=settings.OPENAI_API_KEY) if settings.OPENAI_API_KEY else None
        self.logger = logging.getLogger(__name__)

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
        learning_objectives: Optional[List[str]] = None
    ) -> BookContent:
        """
        Create new book content
        """
        if prerequisites is None:
            prerequisites = []
        if learning_objectives is None:
            learning_objectives = []

        db_content = BookContent(
            title=title,
            content=content,
            content_type=content_type,
            level=level,
            prerequisites=prerequisites,
            learning_objectives=learning_objectives,
            author_id=author_id,
            parent_id=parent_id,
            order=order
        )
        db.add(db_content)
        db.commit()
        db.refresh(db_content)

        # Generate and store embedding for the content
        if self.openai_client:
            self._store_content_embedding(db_content.id, content, title, content_type, level)

        return db_content

    def _store_content_embedding(self, content_id: uuid.UUID, content: str, title: str, content_type: str, level: int):
        """
        Helper method to store content embeddings in the vector database
        """
        try:
            response = self.openai_client.embeddings.create(
                input=content,
                model="text-embedding-3-small"
            )
            embedding = response.data[0].embedding

            # Store in vector database
            vector_db.store_embedding(
                content_id=str(content_id),
                content=content,
                embedding=embedding,
                metadata={
                    "title": title,
                    "type": content_type,
                    "level": level
                }
            )
        except Exception as e:
            self.logger.error(f"Error generating embedding for content {content_id}: {e}")

    def get_content_by_id(self, db: Session, content_id: uuid.UUID) -> Optional[BookContent]:
        """
        Get content by ID
        """
        return db.query(BookContent).filter(BookContent.id == content_id).first()

    def get_content_by_type(self, db: Session, content_type: str) -> List[BookContent]:
        """
        Get all content of a specific type
        """
        return db.query(BookContent).filter(BookContent.content_type == content_type).all()

    def get_all_content(self, db: Session, skip: int = 0, limit: int = 100) -> List[BookContent]:
        """
        Get all content with pagination
        """
        return db.query(BookContent).offset(skip).limit(limit).all()

    def update_content(
        self,
        db: Session,
        content_id: uuid.UUID,
        title: Optional[str] = None,
        content: Optional[str] = None,
        content_type: Optional[str] = None,
        level: Optional[int] = None,
        prerequisites: Optional[List[uuid.UUID]] = None,
        learning_objectives: Optional[List[str]] = None
    ) -> Optional[BookContent]:
        """
        Update existing content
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
        if prerequisites is not None:
            update_data["prerequisites"] = prerequisites
        if learning_objectives is not None:
            update_data["learning_objectives"] = learning_objectives

        for field, value in update_data.items():
            setattr(db_content, field, value)

        db.commit()
        db.refresh(db_content)

        # Update embedding in vector database if content changed
        if content is not None and self.openai_client:
            self._store_content_embedding(db_content.id, content, db_content.title, db_content.content_type, db_content.level)

        return db_content

    def delete_content(self, db: Session, content_id: uuid.UUID) -> bool:
        """
        Delete content by ID
        """
        db_content = self.get_content_by_id(db, content_id)
        if not db_content:
            return False

        db.delete(db_content)
        db.commit()

        # Remove from vector database
        try:
            vector_db.delete_content(str(content_id))
        except Exception as e:
            self.logger.error(f"Error deleting vector for content {content_id}: {e}")

        return True

    def search_content(self, query: str) -> List[dict]:
        """
        Search content using vector similarity
        """
        if not self.openai_client:
            return []

        try:
            # Get embedding for the query
            response = self.openai_client.embeddings.create(
                input=query,
                model="text-embedding-3-small"
            )
            query_embedding = response.data[0].embedding

            # Search in vector database
            results = vector_db.search_similar(query_embedding, limit=10)
            return results
        except Exception as e:
            self.logger.error(f"Error searching content: {e}")
            return []

    def get_content_hierarchy(self, db: Session, parent_id: Optional[uuid.UUID] = None) -> List[BookContent]:
        """
        Get content in hierarchical structure
        """
        query = db.query(BookContent).filter(BookContent.parent_id == parent_id)
        return query.order_by(BookContent.order).all()

    def get_prerequisites_for_content(self, db: Session, content_id: uuid.UUID) -> List[BookContent]:
        """
        Get prerequisites for a specific content
        """
        content = self.get_content_by_id(db, content_id)
        if not content or not content.prerequisites:
            return []

        return db.query(BookContent).filter(
            BookContent.id.in_(content.prerequisites)
        ).all()