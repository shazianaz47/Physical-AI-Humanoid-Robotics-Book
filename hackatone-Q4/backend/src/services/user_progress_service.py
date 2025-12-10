"""
UserProgress service that connects personalization features to progress tracking
"""
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from ..models.user_progress import UserProgress
from ..models.user_personalization import UserPersonalization
from ..models.user import User
from ..models.book_content import BookContent
import uuid


class UserProgressService:
    def __init__(self):
        pass

    def get_user_progress(self, db: Session, user_id: uuid.UUID, content_id: uuid.UUID) -> Optional[UserProgress]:
        """
        Get the progress of a user for a specific content
        """
        return (
            db.query(UserProgress)
            .filter(UserProgress.user_id == user_id)
            .filter(UserProgress.content_id == content_id)
            .first()
        )

    def get_all_user_progress(self, db: Session, user_id: uuid.UUID) -> List[UserProgress]:
        """
        Get all progress records for a user
        """
        return (
            db.query(UserProgress)
            .filter(UserProgress.user_id == user_id)
            .all()
        )

    def get_content_progress(self, db: Session, content_id: uuid.UUID) -> List[UserProgress]:
        """
        Get progress for a content across all users
        """
        return (
            db.query(UserProgress)
            .filter(UserProgress.content_id == content_id)
            .all()
        )

    def update_user_progress(
        self,
        db: Session,
        user_id: uuid.UUID,
        content_id: uuid.UUID,
        status: str,
        completion_percentage: int,
        notes: Optional[str] = None
    ) -> Optional[UserProgress]:
        """
        Update or create the progress of a user for a specific content
        """
        # Validate status
        valid_statuses = ["not_started", "in_progress", "completed"]
        if status not in valid_statuses:
            return None

        # Validate completion percentage
        if completion_percentage < 0 or completion_percentage > 100:
            return None

        # Try to find existing progress record
        progress = (
            db.query(UserProgress)
            .filter(UserProgress.user_id == user_id)
            .filter(UserProgress.content_id == content_id)
            .first()
        )

        if progress:
            # Update existing record
            progress.status = status
            progress.completion_percentage = completion_percentage
            if notes is not None:
                progress.notes = notes
        else:
            # Create new record
            progress = UserProgress(
                user_id=user_id,
                content_id=content_id,
                status=status,
                completion_percentage=completion_percentage,
                notes=notes
            )
            db.add(progress)

        db.commit()
        return progress

    def mark_content_completed(
        self,
        db: Session,
        user_id: uuid.UUID,
        content_id: uuid.UUID,
        notes: Optional[str] = None
    ) -> Optional[UserProgress]:
        """
        Mark a content as completed for a user
        """
        return self.update_user_progress(
            db=db,
            user_id=user_id,
            content_id=content_id,
            status="completed",
            completion_percentage=100,
            notes=notes
        )

    def get_user_course_progress(self, db: Session, user_id: uuid.UUID) -> Dict[str, Any]:
        """
        Get overall progress of a user across all content
        """
        all_progress = self.get_all_user_progress(db, user_id)
        
        if not all_progress:
            return {
                "total_contents": 0,
                "completed_contents": 0,
                "in_progress_contents": 0,
                "not_started_contents": 0,
                "overall_completion_percentage": 0
            }

        total_contents = len(all_progress)
        completed_contents = sum(1 for p in all_progress if p.status == "completed")
        in_progress_contents = sum(1 for p in all_progress if p.status == "in_progress")
        not_started_contents = sum(1 for p in all_progress if p.status == "not_started")

        # Calculate overall completion percentage
        total_percentage = sum(p.completion_percentage for p in all_progress)
        overall_completion_percentage = total_percentage // total_contents if total_contents > 0 else 0

        return {
            "total_contents": total_contents,
            "completed_contents": completed_contents,
            "in_progress_contents": in_progress_contents,
            "not_started_contents": not_started_contents,
            "overall_completion_percentage": overall_completion_percentage
        }

    def get_personalized_recommendations(self, db: Session, user_id: uuid.UUID) -> List[uuid.UUID]:
        """
        Get personalized content recommendations based on user's progress and preferences
        """
        # First, get user's preferences to determine what content might be most relevant
        user_prefs = (
            db.query(UserPersonalization)
            .filter(UserPersonalization.user_id == user_id)
            .all()
        )
        
        # Process user preferences to understand user's interests
        difficulty_level = "intermediate"  # default
        for pref in user_prefs:
            if pref.preference_key == "difficulty_level":
                try:
                    difficulty_level = int(pref.preference_value)
                except (ValueError, TypeError):
                    difficulty_level = pref.preference_value
        
        # Get user's current progress
        user_progress = self.get_all_user_progress(db, user_id)
        completed_content_ids = {p.content_id for p in user_progress if p.status == "completed"}
        
        # Find content that is of the right difficulty level and not yet completed
        # In a real implementation, we would join with book_content to filter by level
        all_content = db.query(BookContent).all()
        
        # Filter for content that matches user's level and hasn't been completed
        recommended_content_ids = []
        for content in all_content:
            if content.id not in completed_content_ids:
                # In a real implementation, we would use the difficulty_level preference
                # to filter content by level, but for now we'll just recommend any incomplete content
                recommended_content_ids.append(content.id)
        
        # Limit to top 5 recommendations
        return recommended_content_ids[:5]

    def get_prerequisites_progress(self, db: Session, user_id: uuid.UUID, content_id: uuid.UUID) -> Dict[str, Any]:
        """
        Check progress on prerequisites for a specific content
        """
        # Get the content to check its prerequisites
        content = db.query(BookContent).filter(BookContent.id == content_id).first()
        if not content or not content.prerequisites:
            return {"prerequisites": [], "completed": []}

        # Get progress for all prerequisite content
        prereq_progress = (
            db.query(UserProgress)
            .filter(UserProgress.user_id == user_id)
            .filter(UserProgress.content_id.in_(content.prerequisites))
            .all()
        )

        prereq_ids = set(content.prerequisites)
        completed_prereqs = [
            prog.content_id for prog in prereq_progress
            if prog.status == "completed"
        ]

        return {
            "prerequisites": list(prereq_ids),
            "completed": completed_prereqs,
            "progress_percentage": len(completed_prereqs) / len(prereq_ids) * 100 if prereq_ids else 0
        }