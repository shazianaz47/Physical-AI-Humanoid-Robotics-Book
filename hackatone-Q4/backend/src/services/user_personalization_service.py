"""
UserPersonalization service for handling user preferences and personalization
"""
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from ..models.user_personalization import UserPersonalization
from ..models.user import User
import uuid
import json


class UserPersonalizationService:
    def __init__(self):
        pass  # No external dependencies needed for this service

    def set_user_preference(
        self,
        db: Session,
        user_id: uuid.UUID,
        preference_key: str,
        preference_value: Any
    ) -> bool:
        """
        Set a user preference, creating it if it doesn't exist or updating if it does
        """
        # Try to find existing preference
        existing_pref = (
            db.query(UserPersonalization)
            .filter(UserPersonalization.user_id == user_id)
            .filter(UserPersonalization.preference_key == preference_key)
            .first()
        )

        if existing_pref:
            # Update existing preference
            existing_pref.preference_value = json.dumps(preference_value)
        else:
            # Create new preference
            new_pref = UserPersonalization(
                user_id=user_id,
                preference_key=preference_key,
                preference_value=json.dumps(preference_value)
            )
            db.add(new_pref)

        db.commit()
        return True

    def get_user_preference(
        self,
        db: Session,
        user_id: uuid.UUID,
        preference_key: str,
        default_value: Any = None
    ) -> Any:
        """
        Get a user preference, returning default if not found
        """
        pref = (
            db.query(UserPersonalization)
            .filter(UserPersonalization.user_id == user_id)
            .filter(UserPersonalization.preference_key == preference_key)
            .first()
        )

        if pref:
            try:
                return json.loads(pref.preference_value)
            except (json.JSONDecodeError, TypeError):
                # If JSON parsing fails, return the raw value
                return pref.preference_value
        else:
            return default_value

    def get_all_user_preferences(
        self,
        db: Session,
        user_id: uuid.UUID
    ) -> Dict[str, Any]:
        """
        Get all preferences for a user
        """
        preferences = (
            db.query(UserPersonalization)
            .filter(UserPersonalization.user_id == user_id)
            .all()
        )

        result = {}
        for pref in preferences:
            try:
                result[pref.preference_key] = json.loads(pref.preference_value)
            except (json.JSONDecodeError, TypeError):
                result[pref.preference_key] = pref.preference_value

        return result

    def delete_user_preference(
        self,
        db: Session,
        user_id: uuid.UUID,
        preference_key: str
    ) -> bool:
        """
        Delete a specific user preference
        """
        pref = (
            db.query(UserPersonalization)
            .filter(UserPersonalization.user_id == user_id)
            .filter(UserPersonalization.preference_key == preference_key)
            .first()
        )

        if not pref:
            return False

        db.delete(pref)
        db.commit()
        return True

    def get_users_with_preference(
        self,
        db: Session,
        preference_key: str,
        preference_value: Any = None
    ) -> List[uuid.UUID]:
        """
        Get all users who have a specific preference (optionally with a specific value)
        """
        query = db.query(UserPersonalization).filter(
            UserPersonalization.preference_key == preference_key
        )

        if preference_value is not None:
            try:
                pref_str = json.dumps(preference_value)
            except (TypeError, ValueError):
                pref_str = str(preference_value)
            query = query.filter(UserPersonalization.preference_value.contains(pref_str))

        return [pref.user_id for pref in query.all()]

    def get_user_language_preference(
        self,
        db: Session,
        user_id: uuid.UUID
    ) -> str:
        """
        Get the user's preferred language, defaulting to English
        """
        return self.get_user_preference(db, user_id, "preferred_language", "en")

    def get_user_difficulty_preference(
        self,
        db: Session,
        user_id: uuid.UUID
    ) -> str:
        """
        Get the user's preferred difficulty level, defaulting to 'intermediate'
        """
        return self.get_user_preference(db, user_id, "difficulty_level", "intermediate")

    def set_user_language_preference(
        self,
        db: Session,
        user_id: uuid.UUID,
        language: str
    ) -> bool:
        """
        Set the user's preferred language
        """
        return self.set_user_preference(db, user_id, "preferred_language", language)

    def set_user_difficulty_preference(
        self,
        db: Session,
        user_id: uuid.UUID,
        difficulty: str
    ) -> bool:
        """
        Set the user's preferred difficulty level
        """
        return self.set_user_preference(db, user_id, "difficulty_level", difficulty)