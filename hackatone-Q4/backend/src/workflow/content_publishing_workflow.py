"""
Content publishing workflow for the Physical AI & Humanoid Robotics book
"""
from typing import Dict, List, Optional, Callable
from enum import Enum
from dataclasses import dataclass
from datetime import datetime
import uuid
from sqlalchemy.orm import Session

from ..models.book_content import BookContent
from ..models.user import User
from ..validation.content_validation import validate_all_content, is_content_valid


class WorkflowStatus(Enum):
    DRAFT = "draft"
    SUBMITTED_FOR_REVIEW = "submitted_for_review"
    IN_REVIEW = "in_review"
    NEEDS_REVISION = "needs_revision"
    APPROVED = "approved"
    PUBLISHED = "published"
    REJECTED = "rejected"


class ReviewStatus(Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


@dataclass
class WorkflowStep:
    name: str
    action: Callable
    required: bool = True
    description: str = ""


class ContentPublishingWorkflow:
    def __init__(self):
        self.steps = [
            WorkflowStep(
                name="validation",
                action=self._validate_content,
                description="Validate technical accuracy and structure"
            ),
            WorkflowStep(
                name="review_assignment",
                action=self._assign_reviewer,
                description="Assign content to appropriate reviewer"
            ),
            WorkflowStep(
                name="editorial_review",
                action=self._editorial_review,
                description="Review content for quality and consistency"
            ),
            WorkflowStep(
                name="technical_review",
                action=self._technical_review,
                description="Review technical accuracy and robotics examples"
            ),
            WorkflowStep(
                name="final_approval",
                action=self._final_approval,
                description="Final approval before publishing"
            ),
            WorkflowStep(
                name="publish",
                action=self._publish,
                description="Publish approved content"
            )
        ]

    def start_workflow(self, db: Session, content_id: uuid.UUID, submitter_id: uuid.UUID) -> bool:
        """
        Start the publishing workflow for a content item
        """
        content = db.query(BookContent).filter(BookContent.id == content_id).first()
        if not content:
            return False

        # Update content status to submitted for review
        content.status = WorkflowStatus.SUBMITTED_FOR_REVIEW.value
        content.updated_at = datetime.now()
        db.commit()

        # Log the workflow start
        self._log_workflow_event(content_id, "Workflow started", submitter_id)

        # Begin the workflow process
        return self._process_next_step(db, content_id, submitter_id)

    def _validate_content(self, db: Session, content_id: uuid.UUID) -> Dict[str, any]:
        """
        Validate the content for technical accuracy and proper structure
        """
        content = db.query(BookContent).filter(BookContent.id == content_id).first()
        if not content:
            return {"success": False, "message": "Content not found"}

        # Run all validations
        validation_issues = validate_all_content(content)

        # Separate issues by severity
        errors = [issue for issue in validation_issues if issue[0] == "error"]
        warnings = [issue for issue in validation_issues if issue[0] == "warning"]
        infos = [issue for issue in validation_issues if issue[0] == "info"]

        # Update content metadata based on validation
        if errors:
            content.status = WorkflowStatus.NEEDS_REVISION.value
        else:
            content.status = WorkflowStatus.IN_REVIEW.value

        # Add validation notes to editors_notes field
        if validation_issues:
            validation_notes = content.editors_notes or ""
            validation_notes += f"\n\nWorkflow Validation ({datetime.now()}):\n"
            validation_notes += f"- Errors: {len(errors)}\n"
            validation_notes += f"- Warnings: {len(warnings)}\n"
            validation_notes += f"- Info: {len(infos)}\n"
            content.editors_notes = validation_notes

        db.commit()

        return {
            "success": len(errors) == 0,
            "errors": errors,
            "warnings": warnings,
            "infos": infos
        }

    def _assign_reviewer(self, db: Session, content_id: uuid.UUID) -> Dict[str, any]:
        """
        Assign a suitable reviewer based on content type and expertise
        """
        content = db.query(BookContent).filter(BookContent.id == content_id).first()
        if not content:
            return {"success": False, "message": "Content not found"}

        # In a real implementation, this would assign based on expertise
        # For now, we'll just record that assignment happened
        content.editors_notes = (content.editors_notes or "") + f"\n\nReviewer assigned: system (based on content_type: {content.content_type})"

        db.commit()
        return {
            "success": True,
            "message": "Reviewer assigned"
        }

    def _editorial_review(self, db: Session, content_id: uuid.UUID) -> Dict[str, any]:
        """
        Perform editorial review of content
        """
        content = db.query(BookContent).filter(BookContent.id == content_id).first()
        if not content:
            return {"success": False, "message": "Content not found"}

        # In a real implementation, this would be done by an editor
        # For now, we'll simulate the review process

        # Update review status
        content.review_status = ReviewStatus.PENDING.value

        # Check if content meets editorial standards
        issues = []
        if len(content.title) < 5:
            issues.append(("warning", "Title might be too short"))
        if len(content.content) < 100:
            issues.append(("error", "Content is too brief"))

        db.commit()

        return {
            "success": len([i for i in issues if i[0] == "error"]) == 0,
            "issues": issues
        }

    def _technical_review(self, db: Session, content_id: uuid.UUID) -> Dict[str, any]:
        """
        Perform technical review of content, particularly for robotics examples
        """
        content = db.query(BookContent).filter(BookContent.id == content_id).first()
        if not content:
            return {"success": False, "message": "Content not found"}

        # Perform technical validation
        validation_results = self._validate_content(db, content_id)

        # Update review status based on validation
        if validation_results["success"]:
            content.review_status = ReviewStatus.APPROVED.value
        else:
            content.review_status = ReviewStatus.REJECTED.value
            content.status = WorkflowStatus.NEEDS_REVISION.value

        db.commit()

        return validation_results

    def _final_approval(self, db: Session, content_id: uuid.UUID) -> Dict[str, any]:
        """
        Perform final approval check before publishing
        """
        content = db.query(BookContent).filter(BookContent.id == content_id).first()
        if not content:
            return {"success": False, "message": "Content not found"}

        # Final check: has the content been approved by both editorial and technical reviews
        if content.review_status == ReviewStatus.APPROVED.value:
            content.status = WorkflowStatus.APPROVED.value
            db.commit()
            return {"success": True, "message": "Content approved for publishing"}
        else:
            content.status = WorkflowStatus.NEEDS_REVISION.value
            db.commit()
            return {"success": False, "message": "Content needs revision before approval"}

    def _publish(self, db: Session, content_id: uuid.UUID) -> Dict[str, any]:
        """
        Publish the content to make it available to students
        """
        content = db.query(BookContent).filter(BookContent.id == content_id).first()
        if not content:
            return {"success": False, "message": "Content not found"}

        # Check if content is approved
        if content.status != WorkflowStatus.APPROVED.value:
            return {"success": False, "message": "Content not approved for publishing"}

        # Publish the content
        content.status = WorkflowStatus.PUBLISHED.value
        content.published_at = datetime.now()
        content.version = content.version + 1  # Increment version on publish

        db.commit()

        # Log the publishing event
        self._log_workflow_event(content_id, "Content published", "system")

        return {
            "success": True,
            "message": "Content published successfully",
            "published_at": content.published_at.isoformat()
        }

    def _process_next_step(self, db: Session, content_id: uuid.UUID, actor_id: uuid.UUID) -> bool:
        """
        Process the next step in the workflow
        """
        content = db.query(BookContent).filter(BookContent.id == content_id).first()
        if not content:
            return False

        # Based on current status, determine the next action
        if content.status == WorkflowStatus.DRAFT.value:
            return self._transition_to_review(db, content_id, actor_id)
        elif content.status == WorkflowStatus.SUBMITTED_FOR_REVIEW.value:
            return self._perform_validation_and_review(db, content_id, actor_id)
        elif content.status in [WorkflowStatus.IN_REVIEW.value, WorkflowStatus.NEEDS_REVISION.value]:
            # This would be handled by the review process
            return True
        elif content.status == WorkflowStatus.APPROVED.value:
            return self._publish(db, content_id)["success"]
        else:
            return False

    def _transition_to_review(self, db: Session, content_id: uuid.UUID, actor_id: uuid.UUID) -> bool:
        """
        Transition content from draft to review status
        """
        content = db.query(BookContent).filter(BookContent.id == content_id).first()
        if not content:
            return False

        # Update status
        content.status = WorkflowStatus.SUBMITTED_FOR_REVIEW.value
        content.updated_at = datetime.now()

        db.commit()

        # Log the event
        self._log_workflow_event(content_id, "Submitted for review", actor_id)

        # Perform validation step
        return self._validate_content(db, content_id)["success"]

    def _perform_validation_and_review(self, db: Session, content_id: uuid.UUID, actor_id: uuid.UUID) -> bool:
        """
        Perform the validation and review steps
        """
        # Run all validation steps
        try:
            # Assign reviewer
            self._assign_reviewer(db, content_id)

            # Perform editorial review
            editorial_result = self._editorial_review(db, content_id)

            # Perform technical review
            technical_result = self._technical_review(db, content_id)

            # Perform final approval
            approval_result = self._final_approval(db, content_id)

            return (editorial_result["success"] and 
                    technical_result["success"] and 
                    approval_result["success"])
        except Exception as e:
            print(f"Error in validation and review process: {e}")
            return False

    def _log_workflow_event(self, content_id: uuid.UUID, event: str, actor_id: uuid.UUID):
        """
        Log a workflow event (in a real implementation, this would go to a workflow log database)
        """
        print(f"Workflow Event: Content {content_id}, Event: {event}, Actor: {actor_id}, Time: {datetime.now()}")


# Global instance
workflow = ContentPublishingWorkflow()


def submit_content_for_review(db: Session, content_id: uuid.UUID, submitter_id: uuid.UUID) -> bool:
    """
    Submit content for the publishing workflow
    """
    return workflow.start_workflow(db, content_id, submitter_id)


def approve_content(db: Session, content_id: uuid.UUID, approver_id: uuid.UUID) -> bool:
    """
    Approve content (to be called by reviewers after reviewing)
    """
    content = db.query(BookContent).filter(BookContent.id == content_id).first()
    if not content:
        return False

    content.review_status = ReviewStatus.APPROVED.value
    content.status = WorkflowStatus.APPROVED.value
    db.commit()

    return True


def reject_content(db: Session, content_id: uuid.UUID, reviewer_id: uuid.UUID, reason: str = "") -> bool:
    """
    Reject content (to be called by reviewers if content doesn't meet standards)
    """
    content = db.query(BookContent).filter(BookContent.id == content_id).first()
    if not content:
        return False

    content.review_status = ReviewStatus.REJECTED.value
    content.status = WorkflowStatus.NEEDS_REVISION.value
    editors_notes = content.editors_notes or ""
    content.editors_notes = f"{editors_notes}\n\nReview rejected ({datetime.now()}): {reason}"
    
    db.commit()

    return True