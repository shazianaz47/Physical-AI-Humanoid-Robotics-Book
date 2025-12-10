"""
Translation service for handling content translation
"""
from typing import List, Optional
from sqlalchemy.orm import Session
from googletrans import Translator  # Using googletrans as a placeholder; in production, consider using a paid service
from ..models.translation import Translation
from ..models.book_content import BookContent
from ..models.user import User
import uuid


class TranslationService:
    def __init__(self):
        # In a real implementation, we'd use a proper translation service (e.g., Google Cloud Translation API)
        # For this demo, we'll use googletrans which is a free but unofficial library
        self.translator = Translator()

    def create_translation(
        self,
        db: Session,
        content_id: uuid.UUID,
        target_language: str,
        translator_id: Optional[uuid.UUID] = None
    ) -> Optional[Translation]:
        """
        Create a new translation for book content
        """
        # Get the original content
        content = db.query(BookContent).filter(BookContent.id == content_id).first()
        if not content:
            return None

        try:
            # Translate the content title
            translated_title = self.translator.translate(
                content.title, 
                dest=target_language
            ).text

            # Translate the content body
            translated_body = self.translator.translate(
                content.content, 
                dest=target_language
            ).text

            # Combine title and content (in a real implementation, you might want to translate them separately)
            full_translated_content = f"# {translated_title}\n\n{translated_body}"

            # Create the translation record
            db_translation = Translation(
                content_id=content_id,
                target_language=target_language,
                translated_content=full_translated_content,
                status="approved",  # In a real implementation, translations might go through a review process
                translator_id=translator_id
            )

            db.add(db_translation)
            db.commit()
            db.refresh(db_translation)

            return db_translation
        except Exception as e:
            print(f"Error translating content: {e}")
            return None

    def get_translation_by_id(self, db: Session, translation_id: uuid.UUID) -> Optional[Translation]:
        """
        Get a specific translation by its ID
        """
        return db.query(Translation).filter(Translation.id == translation_id).first()

    def get_translations_for_content(self, db: Session, content_id: uuid.UUID) -> List[Translation]:
        """
        Get all translations for a specific content
        """
        return db.query(Translation).filter(Translation.content_id == content_id).all()

    def get_translations_by_language(self, db: Session, target_language: str) -> List[Translation]:
        """
        Get all translations in a specific language
        """
        return db.query(Translation).filter(Translation.target_language == target_language).all()

    def update_translation_status(self, db: Session, translation_id: uuid.UUID, status: str) -> bool:
        """
        Update the status of a translation (e.g., approve/reject)
        """
        translation = db.query(Translation).filter(Translation.id == translation_id).first()
        if not translation:
            return False

        valid_statuses = ["pending", "approved", "rejected"]
        if status not in valid_statuses:
            return False

        translation.status = status
        db.commit()
        return True

    def get_content_in_language(self, db: Session, content_id: uuid.UUID, target_language: str) -> Optional[str]:
        """
        Get translated content for a specific content ID and language
        """
        translation = (
            db.query(Translation)
            .filter(Translation.content_id == content_id)
            .filter(Translation.target_language == target_language)
            .filter(Translation.status == "approved")
            .first()
        )
        
        return translation.translated_content if translation else None

    def delete_translation(self, db: Session, translation_id: uuid.UUID) -> bool:
        """
        Delete a translation
        """
        translation = db.query(Translation).filter(Translation.id == translation_id).first()
        if not translation:
            return False

        db.delete(translation)
        db.commit()
        return True