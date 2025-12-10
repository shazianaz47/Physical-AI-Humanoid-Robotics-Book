"""
Content management API endpoints for authors and instructors
"""
from fastapi import APIRouter, Depends, HTTPException
from typing import List, Optional
from sqlalchemy.orm import Session
import uuid
from pydantic import BaseModel, Field

from ..database import get_db
from ..services.content_creation_service import ContentCreationService
from ..auth import get_current_user
from ..utils.logging import get_logger

# Create a logger for this module
logger = get_logger(__name__)

router = APIRouter()


class CreateContentRequest(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    content: str = Field(..., min_length=1)
    content_type: str = Field(..., pattern=r"^(module|chapter|lesson|exercise|project|glossary)$")
    level: int = Field(..., ge=1, le=5)
    parent_id: Optional[uuid.UUID] = None
    order: int = 0
    prerequisites: Optional[List[uuid.UUID]] = []
    learning_objectives: Optional[List[str]] = []
    editors_notes: Optional[str] = None
    tags: Optional[List[str]] = []


class UpdateContentRequest(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    content: Optional[str] = Field(None, min_length=1)
    content_type: Optional[str] = Field(None, pattern=r"^(module|chapter|lesson|exercise|project|glossary)$")
    level: Optional[int] = Field(None, ge=1, le=5)
    parent_id: Optional[uuid.UUID] = None
    order: Optional[int] = None
    prerequisites: Optional[List[uuid.UUID]] = None
    learning_objectives: Optional[List[str]] = None
    status: Optional[str] = Field(None, pattern=r"^(draft|review|published)$")
    review_status: Optional[str] = Field(None, pattern=r"^(pending|approved|rejected)$")
    editors_notes: Optional[str] = None
    tags: Optional[List[str]] = None


class ContentResponse(BaseModel):
    id: uuid.UUID
    title: str
    content_type: str
    level: int
    status: str
    review_status: str
    created_at: str
    updated_at: str
    author_id: uuid.UUID
    parent_id: Optional[uuid.UUID]
    order: int
    estimated_reading_time: Optional[int]
    version: int
    published_at: Optional[str]


@router.post("/", response_model=ContentResponse)
async def create_content(
    request: CreateContentRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Create new book content as an author/instructor
    """
    try:
        service = ContentCreationService()
        
        # In a real implementation, we would get the author ID from the current user
        # For now, using a placeholder
        author_id = uuid.UUID(current_user.get("user_id", "12345678-1234-5678-1234-567812345678"))
        
        new_content = service.create_content(
            db=db,
            title=request.title,
            content=request.content,
            content_type=request.content_type,
            level=request.level,
            author_id=author_id,
            parent_id=request.parent_id,
            order=request.order,
            prerequisites=request.prerequisites,
            learning_objectives=request.learning_objectives,
            editors_notes=request.editors_notes,
            tags=request.tags
        )
        
        if not new_content:
            raise HTTPException(status_code=500, detail="Failed to create content")
        
        logger.info(f"Created content '{new_content.title}' with ID {new_content.id} by user {current_user.get('email')}")
        
        return ContentResponse(
            id=new_content.id,
            title=new_content.title,
            content_type=new_content.content_type,
            level=new_content.level,
            status=new_content.status,
            review_status=new_content.review_status,
            created_at=new_content.created_at.isoformat(),
            updated_at=new_content.updated_at.isoformat() if new_content.updated_at else new_content.created_at.isoformat(),
            author_id=new_content.author_id,
            parent_id=new_content.parent_id,
            order=new_content.order,
            estimated_reading_time=new_content.estimated_reading_time,
            version=new_content.version,
            published_at=new_content.published_at.isoformat() if new_content.published_at else None
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating content: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.put("/{content_id}", response_model=ContentResponse)
async def update_content(
    content_id: uuid.UUID,
    request: UpdateContentRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Update existing content as an author/instructor
    """
    try:
        service = ContentCreationService()
        
        updated_content = service.update_content(
            db=db,
            content_id=content_id,
            title=request.title,
            content=request.content,
            content_type=request.content_type,
            level=request.level,
            parent_id=request.parent_id,
            order=request.order,
            prerequisites=request.prerequisites,
            learning_objectives=request.learning_objectives,
            status=request.status,
            review_status=request.review_status,
            editors_notes=request.editors_notes,
            tags=request.tags
        )
        
        if not updated_content:
            raise HTTPException(status_code=404, detail="Content not found")
        
        logger.info(f"Updated content '{updated_content.title}' with ID {updated_content.id} by user {current_user.get('email')}")
        
        return ContentResponse(
            id=updated_content.id,
            title=updated_content.title,
            content_type=updated_content.content_type,
            level=updated_content.level,
            status=updated_content.status,
            review_status=updated_content.review_status,
            created_at=updated_content.created_at.isoformat(),
            updated_at=updated_content.updated_at.isoformat() if updated_content.updated_at else updated_content.created_at.isoformat(),
            author_id=updated_content.author_id,
            parent_id=updated_content.parent_id,
            order=updated_content.order,
            estimated_reading_time=updated_content.estimated_reading_time,
            version=updated_content.version,
            published_at=updated_content.published_at.isoformat() if updated_content.published_at else None
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating content {content_id}: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/{content_id}/submit-for-review")
async def submit_content_for_review(
    content_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Submit content for review
    """
    try:
        service = ContentCreationService()
        
        success = service.submit_content_for_review(db, content_id)
        
        if not success:
            raise HTTPException(status_code=400, detail="Content could not be submitted for review")
        
        logger.info(f"Content {content_id} submitted for review by user {current_user.get('email')}")
        
        return {"message": "Content submitted for review successfully"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error submitting content {content_id} for review: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/{content_id}/publish")
async def publish_content(
    content_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Publish content (requires appropriate permissions)
    """
    try:
        service = ContentCreationService()
        
        # In a real implementation, we would check if the user has publishing permissions
        # For now, allowing the action
        success = service.publish_content(db, content_id)
        
        if not success:
            raise HTTPException(status_code=400, detail="Content could not be published")
        
        logger.info(f"Content {content_id} published by user {current_user.get('email')}")
        
        return {"message": "Content published successfully"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error publishing content {content_id}: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/author/{author_id}")
async def get_content_by_author(
    author_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Get all content created by a specific author
    """
    try:
        service = ContentCreationService()
        
        contents = service.get_content_by_author(db, author_id)
        
        logger.info(f"Retrieved {len(contents)} content items for author {author_id}")
        
        return [
            ContentResponse(
                id=content.id,
                title=content.title,
                content_type=content.content_type,
                level=content.level,
                status=content.status,
                review_status=content.review_status,
                created_at=content.created_at.isoformat(),
                updated_at=content.updated_at.isoformat() if content.updated_at else content.created_at.isoformat(),
                author_id=content.author_id,
                parent_id=content.parent_id,
                order=content.order,
                estimated_reading_time=content.estimated_reading_time,
                version=content.version,
                published_at=content.published_at.isoformat() if content.published_at else None
            )
            for content in contents
        ]
    except Exception as e:
        logger.error(f"Error retrieving content for author {author_id}: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/status/{status}")
async def get_content_by_status(
    status: str,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Get all content with a specific status (draft, review, published)
    """
    try:
        service = ContentCreationService()
        
        # Validate status
        valid_statuses = ["draft", "review", "published"]
        if status not in valid_statuses:
            raise HTTPException(status_code=400, detail=f"Invalid status. Must be one of: {', '.join(valid_statuses)}")
        
        contents = service.get_content_by_status(db, status)
        
        logger.info(f"Retrieved {len(contents)} content items with status '{status}'")
        
        return [
            ContentResponse(
                id=content.id,
                title=content.title,
                content_type=content.content_type,
                level=content.level,
                status=content.status,
                review_status=content.review_status,
                created_at=content.created_at.isoformat(),
                updated_at=content.updated_at.isoformat() if content.updated_at else content.created_at.isoformat(),
                author_id=content.author_id,
                parent_id=content.parent_id,
                order=content.order,
                estimated_reading_time=content.estimated_reading_time,
                version=content.version,
                published_at=content.published_at.isoformat() if content.published_at else None
            )
            for content in contents
        ]
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving content with status '{status}': {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.put("/{content_id}/status")
async def update_content_status(
    content_id: uuid.UUID,
    status: str = Field(..., pattern=r"^(draft|review|published)$"),
    review_status: Optional[str] = Field(None, pattern=r"^(pending|approved|rejected)$"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Update the status of content (for moderators/editors)
    """
    try:
        service = ContentCreationService()
        
        # Validate status
        valid_statuses = ["draft", "review", "published"]
        if status not in valid_statuses:
            raise HTTPException(status_code=400, detail=f"Invalid status. Must be one of: {', '.join(valid_statuses)}")
        
        success = service.update_content_status(db, content_id, status, review_status)
        
        if not success:
            raise HTTPException(status_code=404, detail="Content not found")
        
        logger.info(f"Updated content {content_id} status to '{status}' by user {current_user.get('email')}")
        
        return {"message": "Content status updated successfully", "status": status, "review_status": review_status}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating content {content_id} status: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")