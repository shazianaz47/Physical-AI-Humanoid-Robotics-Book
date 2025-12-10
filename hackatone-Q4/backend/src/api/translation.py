"""
Translation API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException
from typing import List, Optional
from sqlalchemy.orm import Session
import uuid
from pydantic import BaseModel, Field

from ..database import get_db
from ..services.translation_service import TranslationService
from ..auth import get_current_user
from ..utils.logging import get_logger

# Create a logger for this module
logger = get_logger(__name__)

router = APIRouter()


class CreateTranslationRequest(BaseModel):
    content_id: uuid.UUID
    target_language: str = Field(..., pattern=r'^[a-z]{2}$')  # ISO 639-1 language code


class TranslationResponse(BaseModel):
    id: uuid.UUID
    content_id: uuid.UUID
    target_language: str
    status: str
    created_at: str


@router.post("/", response_model=TranslationResponse)
async def create_translation(
    request: CreateTranslationRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Create a new translation for book content
    """
    try:
        service = TranslationService()
        
        # In a real implementation, we would get the translator ID from the current user
        # For now, using a placeholder
        translator_id = uuid.UUID(current_user.get("user_id", "12345678-1234-5678-1234-567812345678"))
        
        translation = service.create_translation(
            db=db,
            content_id=request.content_id,
            target_language=request.target_language,
            translator_id=translator_id
        )
        
        if not translation:
            raise HTTPException(status_code=404, detail="Content not found")
        
        logger.info(f"Created translation for content {request.content_id} in language {request.target_language}")
        
        return TranslationResponse(
            id=translation.id,
            content_id=translation.content_id,
            target_language=translation.target_language,
            status=translation.status,
            created_at=translation.created_at.isoformat()
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating translation: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/{content_id}/{target_language}")
async def get_translation(
    content_id: uuid.UUID,
    target_language: str,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Get translated content for a specific content ID and language
    """
    try:
        service = TranslationService()
        
        translated_content = service.get_content_in_language(
            db=db,
            content_id=content_id,
            target_language=target_language
        )
        
        if not translated_content:
            raise HTTPException(status_code=404, detail="Translation not found")
        
        logger.info(f"Retrieved translation for content {content_id} in language {target_language}")
        
        return {"translated_content": translated_content}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving translation: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/content/{content_id}")
async def get_translations_for_content(
    content_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Get all translations for a specific content
    """
    try:
        service = TranslationService()
        
        translations = service.get_translations_for_content(db, content_id)
        
        logger.info(f"Retrieved {len(translations)} translations for content {content_id}")
        
        return [
            TranslationResponse(
                id=translation.id,
                content_id=translation.content_id,
                target_language=translation.target_language,
                status=translation.status,
                created_at=translation.created_at.isoformat()
            )
            for translation in translations
        ]
    except Exception as e:
        logger.error(f"Error retrieving translations for content {content_id}: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/language/{target_language}")
async def get_translations_by_language(
    target_language: str,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Get all translations in a specific language
    """
    try:
        service = TranslationService()
        
        translations = service.get_translations_by_language(db, target_language)
        
        logger.info(f"Retrieved {len(translations)} translations in language {target_language}")
        
        return [
            {
                "id": str(translation.id),
                "content_id": str(translation.content_id),
                "target_language": translation.target_language,
                "status": translation.status,
                "created_at": translation.created_at.isoformat()
            }
            for translation in translations
        ]
    except Exception as e:
        logger.error(f"Error retrieving translations in language {target_language}: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.delete("/{translation_id}")
async def delete_translation(
    translation_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Delete a translation
    """
    try:
        service = TranslationService()
        
        success = service.delete_translation(db, translation_id)
        
        if not success:
            raise HTTPException(status_code=404, detail="Translation not found")
        
        logger.info(f"Deleted translation {translation_id}")
        
        return {"message": "Translation deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting translation {translation_id}: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")