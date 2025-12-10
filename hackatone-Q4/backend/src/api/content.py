"""
Content API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List, Optional
from sqlalchemy.orm import Session
import uuid
from pydantic import BaseModel, Field

from ..database import get_db
from ..models.book_content import BookContent
from ..services.book_content_service import BookContentService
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


class UpdateContentRequest(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    content: Optional[str] = Field(None, min_length=1)
    content_type: Optional[str] = Field(None, pattern=r"^(module|chapter|lesson|exercise|project|glossary)$")
    level: Optional[int] = Field(None, ge=1, le=5)
    prerequisites: Optional[List[uuid.UUID]] = None
    learning_objectives: Optional[List[str]] = None


@router.get("/", response_model=List[BookContent])
async def get_all_content(
    content_type: Optional[str] = Query(None, description="Filter by content type (module, chapter, lesson, etc.)"),
    level: Optional[int] = Query(None, ge=1, le=5, description="Filter by difficulty level (1-5)"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, le=1000),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Get all book content with optional filters
    """
    try:
        service = BookContentService()

        # Prepare query with filters for better performance
        query = db.query(BookContent)

        if content_type:
            # Validate content_type
            valid_types = ["module", "chapter", "lesson", "exercise", "project", "glossary"]
            if content_type not in valid_types:
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid content_type. Must be one of: {', '.join(valid_types)}"
                )
            query = query.filter(BookContent.content_type == content_type)
        else:
            # Use pagination for large results
            query = query.offset(skip).limit(limit)

        # Apply level filter if specified
        if level is not None:
            query = query.filter(BookContent.level == level)

        # Execute query
        results = query.all()

        logger.info(f"Retrieved {len(results)} content items for user {current_user.get('email')}")
        return results
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving content: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/{content_id}", response_model=BookContent)
async def get_content_by_id(
    content_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Get specific content by ID
    """
    try:
        service = BookContentService()
        content = service.get_content_by_id(db, content_id)
        
        if not content:
            logger.warning(f"Content with ID {content_id} not found for user {current_user.get('email')}")
            raise HTTPException(status_code=404, detail="Content not found")
        
        logger.info(f"Retrieved content {content_id} for user {current_user.get('email')}")
        return content
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving content {content_id}: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/", response_model=BookContent)
async def create_content(
    request: CreateContentRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Create new book content
    """
    try:
        service = BookContentService()
        
        # In a real implementation, we would get the author ID from the current user
        # For now, using a placeholder
        # In a real system, this would be: author_id = current_user.id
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
            learning_objectives=request.learning_objectives
        )
        
        logger.info(f"Created new content {new_content.id} by user {current_user.get('email')}")
        return new_content
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating content: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.put("/{content_id}", response_model=BookContent)
async def update_content(
    content_id: uuid.UUID,
    request: UpdateContentRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Update existing content
    """
    try:
        service = BookContentService()
        
        updated_content = service.update_content(
            db=db,
            content_id=content_id,
            title=request.title,
            content=request.content,
            content_type=request.content_type,
            level=request.level,
            prerequisites=request.prerequisites,
            learning_objectives=request.learning_objectives
        )
        
        if not updated_content:
            logger.warning(f"Content with ID {content_id} not found for update by user {current_user.get('email')}")
            raise HTTPException(status_code=404, detail="Content not found")
        
        logger.info(f"Updated content {content_id} by user {current_user.get('email')}")
        return updated_content
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating content {content_id}: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.delete("/{content_id}")
async def delete_content(
    content_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Delete content by ID
    """
    try:
        service = BookContentService()
        
        success = service.delete_content(db, content_id)
        
        if not success:
            logger.warning(f"Content with ID {content_id} not found for deletion by user {current_user.get('email')}")
            raise HTTPException(status_code=404, detail="Content not found")
        
        logger.info(f"Deleted content {content_id} by user {current_user.get('email')}")
        return {"message": "Content deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting content {content_id}: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/search")
async def search_content(
    q: str = Query(..., min_length=1, max_length=500, description="Search query"),
    current_user: dict = Depends(get_current_user)
):
    """
    Search content using vector similarity
    """
    try:
        service = BookContentService()
        results = service.search_content(q)
        logger.info(f"Searched content with query '{q}', found {len(results)} results for user {current_user.get('email')}")
        return results
    except Exception as e:
        logger.error(f"Error searching content: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/{content_id}/prerequisites")
async def get_prerequisites(
    content_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Get prerequisites for a specific content
    """
    try:
        service = BookContentService()
        prerequisites = service.get_prerequisites_for_content(db, content_id)
        logger.info(f"Retrieved {len(prerequisites)} prerequisites for content {content_id} for user {current_user.get('email')}")
        return prerequisites
    except Exception as e:
        logger.error(f"Error getting prerequisites for content {content_id}: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/hierarchy/{parent_id}")
async def get_content_hierarchy(
    parent_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Get content in hierarchical structure
    """
    try:
        service = BookContentService()
        hierarchy = service.get_content_hierarchy(db, parent_id)
        logger.info(f"Retrieved {len(hierarchy)} hierarchical items for parent {parent_id} for user {current_user.get('email')}")
        return hierarchy
    except Exception as e:
        logger.error(f"Error getting content hierarchy for parent {parent_id}: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")