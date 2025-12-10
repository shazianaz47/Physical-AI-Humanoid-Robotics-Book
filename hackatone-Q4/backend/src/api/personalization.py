"""
Personalization API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
import uuid
from pydantic import BaseModel, Field

from ..database import get_db
from ..services.user_personalization_service import UserPersonalizationService
from ..auth import get_current_user
from ..utils.logging import get_logger

# Create a logger for this module
logger = get_logger(__name__)

router = APIRouter()


class SetPreferenceRequest(BaseModel):
    preference_key: str
    preference_value: Any


class PreferenceResponse(BaseModel):
    preference_key: str
    preference_value: Any


@router.post("/preference")
async def set_user_preference(
    request: SetPreferenceRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Set a user preference
    """
    try:
        service = UserPersonalizationService()
        
        # In a real implementation, we would get the user ID from the current_user
        # For now, using a placeholder
        user_id = uuid.UUID(current_user.get("user_id", "12345678-1234-5678-1234-567812345678"))
        
        success = service.set_user_preference(
            db=db,
            user_id=user_id,
            preference_key=request.preference_key,
            preference_value=request.preference_value
        )
        
        if not success:
            raise HTTPException(status_code=500, detail="Failed to set preference")
        
        logger.info(f"Set preference '{request.preference_key}' for user {user_id}")
        
        return {"message": "Preference set successfully", "key": request.preference_key}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error setting user preference: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/preference/{preference_key}")
async def get_user_preference(
    preference_key: str,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Get a specific user preference
    """
    try:
        service = UserPersonalizationService()
        
        # In a real implementation, we would get the user ID from the current_user
        # For now, using a placeholder
        user_id = uuid.UUID(current_user.get("user_id", "12345678-1234-5678-1234-567812345678"))
        
        value = service.get_user_preference(
            db=db,
            user_id=user_id,
            preference_key=preference_key
        )
        
        logger.info(f"Retrieved preference '{preference_key}' for user {user_id}")
        
        return {"preference_key": preference_key, "preference_value": value}
    except Exception as e:
        logger.error(f"Error getting user preference: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/preferences")
async def get_all_user_preferences(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Get all user preferences
    """
    try:
        service = UserPersonalizationService()
        
        # In a real implementation, we would get the user ID from the current_user
        # For now, using a placeholder
        user_id = uuid.UUID(current_user.get("user_id", "12345678-1234-5678-1234-567812345678"))
        
        preferences = service.get_all_user_preferences(db, user_id)
        
        logger.info(f"Retrieved all preferences for user {user_id}")
        
        return preferences
    except Exception as e:
        logger.error(f"Error getting user preferences: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.delete("/preference/{preference_key}")
async def delete_user_preference(
    preference_key: str,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Delete a specific user preference
    """
    try:
        service = UserPersonalizationService()
        
        # In a real implementation, we would get the user ID from the current_user
        # For now, using a placeholder
        user_id = uuid.UUID(current_user.get("user_id", "12345678-1234-5678-1234-567812345678"))
        
        success = service.delete_user_preference(
            db=db,
            user_id=user_id,
            preference_key=preference_key
        )
        
        if not success:
            raise HTTPException(status_code=404, detail="Preference not found")
        
        logger.info(f"Deleted preference '{preference_key}' for user {user_id}")
        
        return {"message": "Preference deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting user preference: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/language")
async def get_user_language_preference(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Get the user's preferred language
    """
    try:
        service = UserPersonalizationService()
        
        # In a real implementation, we would get the user ID from the current_user
        # For now, using a placeholder
        user_id = uuid.UUID(current_user.get("user_id", "12345678-1234-5678-1234-567812345678"))
        
        language = service.get_user_language_preference(db, user_id)
        
        logger.info(f"Retrieved language preference for user {user_id}: {language}")
        
        return {"language": language}
    except Exception as e:
        logger.error(f"Error getting user language preference: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/language")
async def set_user_language_preference(
    language: str = Field(..., pattern=r'^[a-z]{2}$'),  # ISO 639-1 language code
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Set the user's preferred language
    """
    try:
        service = UserPersonalizationService()
        
        # In a real implementation, we would get the user ID from the current_user
        # For now, using a placeholder
        user_id = uuid.UUID(current_user.get("user_id", "12345678-1234-5678-1234-567812345678"))
        
        success = service.set_user_language_preference(
            db=db,
            user_id=user_id,
            language=language
        )
        
        if not success:
            raise HTTPException(status_code=500, detail="Failed to set language preference")
        
        logger.info(f"Set language preference for user {user_id} to {language}")
        
        return {"message": "Language preference set successfully", "language": language}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error setting user language preference: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")