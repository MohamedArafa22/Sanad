
from sqlalchemy.orm import Session

from app.database.models import (
    AIRecommendation,
    ApprovalRecord,
    TicketMessage,
    User
)


class ApprovalService:

    VALID_DECISIONS = {
        "approved",
        "edited",
        "cancelled"
    }

    @staticmethod
    def process_decision(
        db: Session,
        recommendation_id: int,
        decision: str,
        current_user: User,
        edited_response: str | None = None,
        comment: str | None = None
    ) -> dict:

        # Validate the employee's decision.
        if decision not in ApprovalService.VALID_DECISIONS:
            raise ValueError("Invalid approval decision.")

        if decision == "edited":
            if not edited_response or not edited_response.strip():
                raise ValueError(
                    "Edited response is required for an edited decision."
                )

        elif edited_response is not None:
            raise ValueError(
                "Edited response is only allowed for an edited decision."
            )

        try:
            # Lock the recommendation to prevent concurrent decisions.
            recommendation = (
                db.query(AIRecommendation)
                .filter(
                    AIRecommendation.id == recommendation_id
                )
                .with_for_update()
                .first()
            )

            if recommendation is None:
                raise LookupError("AI recommendation not found.")

            # A recommendation can only be reviewed once.
            if recommendation.status != "pending":
                raise ValueError(
                    "This recommendation has already been reviewed."
                )

            original_response = recommendation.draft_response

            # Determine the final response.
            if decision == "approved":
                final_response = original_response

            elif decision == "edited":
                final_response = edited_response.strip()

            else:
                final_response = None

            # Save the employee's decision.
            approval_record = ApprovalRecord(
                recommendation_id=recommendation.id,
                reviewer_user_id=current_user.id,
                decision=decision,
                original_response=original_response,
                edited_response=(
                    final_response if decision == "edited" else None
                ),
                comment=comment
            )

            db.add(approval_record)

            # Update recommendation status.
            recommendation.status = decision

            # Create a customer-visible message only
            # when the recommendation is approved or edited.
            approved_message = None

            if decision in ("approved", "edited"):
                approved_message = TicketMessage(
                    ticket_id=recommendation.ticket_id,
                    sender_type="support_agent",
                    sender_user_id=current_user.id,
                    content=final_response,
                    is_internal=False
                )

                db.add(approved_message)

            # Persist all changes in one transaction.
            db.flush()

            db.commit()

            db.refresh(recommendation)
            db.refresh(approval_record)

            if approved_message is not None:
                db.refresh(approved_message)

            return {
                "recommendation": recommendation,
                "approval_record": approval_record,
                "message": approved_message
            }

        except Exception:
            db.rollback()
            raise
