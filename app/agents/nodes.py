
from functools import lru_cache

from langgraph.types import interrupt

from app.database.connection import SessionLocal
from app.database.models import Ticket, User

from app.services.llm_provider import LLMProvider
from app.services.ai_recommendation_service import AIRecommendationService
from app.services.approval_service import ApprovalService

from app.agents.state import SanadAgentState


@lru_cache(maxsize=1)
def get_ai_recommendation_service():
    """
    Return a cached AI Recommendation Service instance.
    """

    return AIRecommendationService(
        llm_provider=LLMProvider()
    )


def load_ticket(state: SanadAgentState) -> dict:
    """
    Load ticket data from PostgreSQL.
    """

    db = SessionLocal()

    try:
        ticket = (
            db.query(Ticket)
            .filter(Ticket.id == state["ticket_id"])
            .first()
        )

        if ticket is None:
            raise LookupError("Ticket not found.")

        ticket_data = {
            "id": ticket.id,
            "subject": ticket.subject,
            "description": ticket.description,
            "redacted_subject": ticket.redacted_subject,
            "redacted_description": ticket.redacted_description,
            "category": ticket.category,
            "priority": ticket.priority,
            "department": ticket.department,
            "language": ticket.language,
            "status": ticket.status,
        }

        return {
            "ticket": ticket_data,
            "workflow_status": "ticket_loaded",
            "error": None,
        }

    finally:
        db.close()


def generate_recommendation(state: SanadAgentState) -> dict:
    """
    Generate and persist an AI recommendation using the existing RAG pipeline.
    """

    db = SessionLocal()

    try:
        service = get_ai_recommendation_service()

        recommendation = service.generate_recommendation(
            db=db,
            ticket_id=state["ticket_id"],
        )

        return {
            "recommendation_id": recommendation.id,
            "draft_response": recommendation.draft_response,
            "rationale": recommendation.rationale,
            "citations": recommendation.citations or [],
            "workflow_status": "recommendation_generated",
            "error": None,
        }

    finally:
        db.close()


def human_approval(state: SanadAgentState) -> dict:
    """
    Pause the workflow and wait for a human decision.
    """

    approval_payload = interrupt({
        "type": "human_approval",
        "ticket_id": state["ticket_id"],
        "recommendation_id": state["recommendation_id"],
        "draft_response": state["draft_response"],
        "rationale": state["rationale"],
        "citations": state["citations"],
        "available_decisions": [
            "approved",
            "edited",
            "cancelled"
        ]
    })

    if not isinstance(approval_payload, dict):
        raise ValueError("Invalid approval payload.")

    decision = approval_payload.get("decision")

    if decision not in {"approved", "edited", "cancelled"}:
        raise ValueError("Invalid human approval decision.")

    edited_response = approval_payload.get("edited_response")
    comment = approval_payload.get("comment")

    reviewer_user_id = approval_payload.get("reviewer_user_id")

    if (
        not isinstance(reviewer_user_id, int)
        or isinstance(reviewer_user_id, bool)
    ):
        raise ValueError("Valid reviewer user ID is required.")

    if decision == "edited":

        if (
            not isinstance(edited_response, str)
            or not edited_response.strip()
        ):
            raise ValueError(
                "Edited response is required for an edited decision."
            )

        edited_response = edited_response.strip()

    elif edited_response is not None:
        raise ValueError(
            "Edited response is only allowed for an edited decision."
        )

    if comment is not None and not isinstance(comment, str):
        raise ValueError("Comment must be a string.")

    return {
        "decision": decision,
        "edited_response": edited_response,
        "comment": comment,
        "reviewer_user_id": reviewer_user_id,
        "workflow_status": "decision_received",
        "error": None,
    }


def process_decision(state: SanadAgentState) -> dict:
    """
    Process the human decision using the existing ApprovalService.
    """

    db = SessionLocal()

    try:
        reviewer_user_id = state.get("reviewer_user_id")

        if reviewer_user_id is None:
            raise ValueError("Reviewer user ID is required.")

        current_user = (
            db.query(User)
            .filter(User.id == reviewer_user_id)
            .first()
        )

        if current_user is None:
            raise LookupError("Reviewer user not found.")

        if not current_user.is_active:
            raise PermissionError("Reviewer account is inactive.")

        if current_user.role not in {"admin", "support_agent"}:
            raise PermissionError(
                "User is not authorized to review recommendations."
            )

        result = ApprovalService.process_decision(
            db=db,
            recommendation_id=state["recommendation_id"],
            decision=state["decision"],
            current_user=current_user,
            edited_response=state.get("edited_response"),
            comment=state.get("comment"),
        )

        approval_record = result["approval_record"]
        message = result["message"]

        if state["decision"] == "approved":
            final_response = state["draft_response"]

        elif state["decision"] == "edited":
            final_response = state["edited_response"]

        else:
            final_response = None

        return {
            "final_response": final_response,
            "approval_record_id": approval_record.id,
            "ticket_message_id": message.id if message else None,
            "workflow_status": "decision_processed",
            "error": None,
        }

    finally:
        db.close()
