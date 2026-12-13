
import logging
from functools import lru_cache

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database.dependencies import get_db
from app.database.models import Ticket, User
from app.core.dependencies import (
    require_password_changed,
    require_role
)

from app.schemas.ticket import (
    TicketCreate,
    TicketResponse,
    TicketDetailResponse,
    TicketUpdate
)

from app.schemas.message import (
    MessageCreate,
    MessageResponse
)

from app.security.pii_service import PIIService

from app.services.ticket_service import TicketService
from app.services.classification_service import ClassificationService
from app.services.llm_provider import LLMProvider
from app.services.message_service import MessageService
from app.services.ai_recommendation_service import (
    AIRecommendationService
)
from app.schemas.approval import (
    ApprovalDecisionCreate,
    ApprovalDecisionResponse
)

from app.services.approval_service import ApprovalService
from uuid import uuid4

from fastapi import Request
from langgraph.types import Command
# =========================================================
# LOGGER
# =========================================================

logger = logging.getLogger(__name__)


# =========================================================
# ROUTER
# =========================================================

router = APIRouter(
    prefix="/api/v1/tickets",
    tags=["Tickets"]
)


# =========================================================
# SERVICE INITIALIZATION
# =========================================================

pii_service = PIIService()

llm_provider = LLMProvider()

classification_service = ClassificationService(
    llm_provider
)

ticket_service = TicketService(
    pii_service=pii_service,
    classification_service=classification_service
)


@lru_cache(maxsize=1)
def get_ai_recommendation_service():
    """
    Initialize AI Recommendation Service only when needed.

    The service loads the Knowledge Base and builds the
    BM25 index. Cache the instance to avoid repeating
    initialization for every recommendation request.
    """
    return AIRecommendationService(
        llm_provider=llm_provider
    )


# =========================================================
# CREATE TICKET
# =========================================================

@router.post(
    "/",
    response_model=TicketResponse,
    status_code=201
)
def create_ticket(
    ticket: TicketCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_password_changed)
):
    new_ticket = ticket_service.create_ticket(
        db=db,
        subject=ticket.subject,
        description=ticket.description,
        customer_email=ticket.customer_email,
        channel=ticket.channel
    )

    return TicketResponse(
        id=new_ticket.id,
        subject=new_ticket.subject,
        status=new_ticket.status,
        message="Ticket received successfully"
    )


# =========================================================
# GET ALL TICKETS
# =========================================================

@router.get(
    "/",
    response_model=list[TicketResponse]
)
def get_tickets(
    search: str | None = Query(
        default=None,
        min_length=1,
        max_length=200
    ),
    status: str | None = Query(
        default=None,
        pattern="^(new|in_progress|pending|resolved|closed)$"
    ),
    channel: str | None = Query(
        default=None,
        pattern="^(email|website|mobile_app|live_chat|phone)$"
    ),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_password_changed)
):
    query = db.query(Ticket)

    if search:
        query = query.filter(
            Ticket.subject.ilike(f"%{search}%")
        )

    if status:
        query = query.filter(
            Ticket.status == status
        )

    if channel:
        query = query.filter(
            Ticket.channel == channel
        )

    tickets = (
        query
        .order_by(Ticket.id.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )

    return [
        TicketResponse(
            id=ticket.id,
            subject=ticket.subject,
            status=ticket.status,
            message="Ticket retrieved successfully"
        )
        for ticket in tickets
    ]


# =========================================================
# GET TICKET BY ID
# =========================================================

@router.get(
    "/{ticket_id}",
    response_model=TicketDetailResponse
)
def get_ticket(
    ticket_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_password_changed)
):
    ticket = (
        db.query(Ticket)
        .filter(Ticket.id == ticket_id)
        .first()
    )

    if ticket is None:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )

    return TicketDetailResponse.model_validate(ticket)


# =========================================================
# UPDATE TICKET
# =========================================================

@router.put(
    "/{ticket_id}",
    response_model=TicketDetailResponse
)
def update_ticket(
    ticket_id: int,
    ticket_data: TicketUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_password_changed)
):
    ticket = (
        db.query(Ticket)
        .filter(Ticket.id == ticket_id)
        .first()
    )

    if ticket is None:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )

    update_data = ticket_data.model_dump(
        exclude_unset=True
    )

    for field, value in update_data.items():
        setattr(ticket, field, value)

    # Re-redact and reclassify if ticket text changes.
    text_changed = (
        "subject" in update_data
        or "description" in update_data
    )

    if text_changed:
        ticket.redacted_subject = ticket_service.redact_text(
            ticket.subject
        )

        ticket.redacted_description = ticket_service.redact_text(
            ticket.description
        )

        ticket_service.apply_classification(ticket)

    try:
        db.commit()
        db.refresh(ticket)

    except Exception:
        db.rollback()
        logger.exception(
            "Failed to update ticket %s",
            ticket_id
        )
        raise HTTPException(
            status_code=500,
            detail="Failed to update ticket."
        )

    return TicketDetailResponse.model_validate(ticket)


# =========================================================
# CREATE TICKET MESSAGE
# =========================================================

@router.post(
    "/{ticket_id}/messages",
    response_model=MessageResponse,
    status_code=201
)
def create_ticket_message(
    ticket_id: int,
    message_data: MessageCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_role("admin", "support_agent")
    )
):
    try:
        return MessageService.create_message(
            db=db,
            ticket_id=ticket_id,
            message_data=message_data,
            current_user=current_user
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc)
        )


# =========================================================
# GET TICKET MESSAGES
# =========================================================

@router.get(
    "/{ticket_id}/messages",
    response_model=list[MessageResponse]
)
def get_ticket_messages(
    ticket_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_role("admin", "support_agent")
    )
):
    try:
        return MessageService.get_ticket_messages(
            db=db,
            ticket_id=ticket_id
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc)
        )


# =========================================================
# GENERATE AI RECOMMENDATION
# =========================================================

@router.post(
    "/{ticket_id}/ai-recommendations",
    status_code=201
)
def generate_ticket_recommendation(
    ticket_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_role("admin", "support_agent")
    )
):
    try:
        recommendation_service = (
            get_ai_recommendation_service()
        )

        recommendation = (
            recommendation_service.generate_recommendation(
                db=db,
                ticket_id=ticket_id
            )
        )

        return {
            "id": recommendation.id,
            "ticket_id": recommendation.ticket_id,
            "draft_response": recommendation.draft_response,
            "rationale": recommendation.rationale,
            "suggested_action": recommendation.suggested_action,
            "citations": recommendation.citations,
            "status": recommendation.status,
            "created_at": recommendation.created_at
        }

    except LookupError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc)
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc)
        )

    except Exception:
        db.rollback()

        logger.exception(
            "Failed to generate AI recommendation for ticket %s",
            ticket_id
        )

        raise HTTPException(
            status_code=500,
            detail="Failed to generate AI recommendation."
        )

# =========================================================
# PROCESS AI RECOMMENDATION APPROVAL
# =========================================================

@router.post(
    "/recommendations/{recommendation_id}/decision",
    status_code=200
)
def process_recommendation_decision(
    recommendation_id: int,
    decision_data: ApprovalDecisionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_role("admin", "support_agent")
    )
):
    try:
        result = ApprovalService.process_decision(
            db=db,
            recommendation_id=recommendation_id,
            decision=decision_data.decision,
            current_user=current_user,
            edited_response=decision_data.edited_response,
            comment=decision_data.comment
        )

        approval = result["approval_record"]
        message = result["message"]

        return {
            "message": "Recommendation decision processed successfully.",
            "recommendation_id": recommendation_id,
            "decision": approval.decision,
            "approval_record_id": approval.id,
            "ticket_message_id": (
                message.id if message is not None else None
            ),
            "response_saved_internally": message is not None,
            "created_at": approval.created_at
        }

    except LookupError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc)
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc)
        )

    except Exception:
        db.rollback()
        logger.exception(
            "Failed to process decision for recommendation %s",
            recommendation_id
        )

        raise HTTPException(
            status_code=500,
            detail="Failed to process recommendation decision."
        )


# =========================================================
# DELETE TICKET (ADMIN ONLY)
# =========================================================

@router.delete("/{ticket_id}")
def delete_ticket(
    ticket_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_role("admin")
    )
):
    ticket = (
        db.query(Ticket)
        .filter(Ticket.id == ticket_id)
        .first()
    )

    if ticket is None:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )

    try:
        db.delete(ticket)
        db.commit()

    except Exception:
        db.rollback()
        logger.exception(
            "Failed to delete ticket %s",
            ticket_id
        )

        raise HTTPException(
            status_code=500,
            detail="Failed to delete ticket."
        )

    return {
        "message": "Ticket deleted successfully",
        "ticket_id": ticket_id
    }

# =========================================================
# LANGGRAPH AGENT WORKFLOW
# =========================================================

@router.post(
    "/{ticket_id}/agent",
    status_code=202
)
def start_agent_workflow(
    ticket_id: int,
    request: Request,
    current_user: User = Depends(
        require_role("admin", "support_agent")
    )
):
    """
    Start the LangGraph workflow for a ticket.
    The workflow generates a recommendation and pauses
    for human approval.
    """

    agent_graph = request.app.state.agent_graph

    # Generate a unique ID for this workflow execution
    thread_id = str(uuid4())

    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    try:
        result = agent_graph.invoke(
            {
                "ticket_id": ticket_id
            },
            config=config
        )

        interrupts = result.get("__interrupt__", [])

        approval_request = [
            item.value
            for item in interrupts
        ]

        return {
            "thread_id": thread_id,
            "ticket_id": ticket_id,
            "workflow_status": result.get("workflow_status"),
            "status": (
                "waiting_for_approval"
                if interrupts
                else "completed"
            ),
            "recommendation_id": result.get("recommendation_id"),
            "draft_response": result.get("draft_response"),
            "rationale": result.get("rationale"),
            "citations": result.get("citations", []),
            "approval_request": approval_request
        }

    except LookupError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc)
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc)
        )

    except Exception:
        logger.exception(
            "Failed to start Agent workflow for ticket %s",
            ticket_id
        )

        raise HTTPException(
            status_code=500,
            detail="Failed to start Agent workflow."
        )


# =========================================================
# RESUME AGENT WORKFLOW WITH HUMAN DECISION
# =========================================================

@router.post(
    "/agent/{thread_id}/decision",
    status_code=200
)
def resume_agent_workflow(
    thread_id: str,
    decision_data: ApprovalDecisionCreate,
    request: Request,
    current_user: User = Depends(
        require_role("admin", "support_agent")
    )
):
    """
    Resume a paused LangGraph workflow using
    the authenticated employee's decision.
    """

    agent_graph = request.app.state.agent_graph

    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    try:
        # Verify that this workflow exists and is waiting
        snapshot = agent_graph.get_state(config)

        if not snapshot.values:
            raise HTTPException(
                status_code=404,
                detail="Agent workflow not found."
            )

        if "human_approval" not in snapshot.next:
            raise HTTPException(
                status_code=409,
                detail="Agent workflow is not waiting for approval."
            )

        # Build the resume payload
        # reviewer_user_id comes from authenticated user,
        # never from the request body.
        resume_payload = {
            "decision": decision_data.decision,
            "edited_response": decision_data.edited_response,
            "comment": decision_data.comment,
            "reviewer_user_id": current_user.id
        }

        result = agent_graph.invoke(
            Command(resume=resume_payload),
            config=config
        )

        interrupts = result.get("__interrupt__", [])

        if interrupts:
            return {
                "thread_id": thread_id,
                "status": "waiting_for_approval",
                "approval_request": [
                    item.value
                    for item in interrupts
                ]
            }

        return {
            "thread_id": thread_id,
            "status": "completed",
            "workflow_status": result.get("workflow_status"),
            "decision": result.get("decision"),
            "recommendation_id": result.get("recommendation_id"),
            "approval_record_id": result.get("approval_record_id"),
            "ticket_message_id": result.get("ticket_message_id"),
            "final_response": result.get("final_response")
        }

    except HTTPException:
        raise

    except (ValueError, LookupError) as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc)
        )

    except Exception:
        logger.exception(
            "Failed to resume Agent workflow %s",
            thread_id
        )

        raise HTTPException(
            status_code=500,
            detail="Failed to resume Agent workflow."
        )


# =========================================================
# GET AGENT WORKFLOW STATUS
# =========================================================

@router.get(
    "/agent/{thread_id}"
)
def get_agent_workflow_status(
    thread_id: str,
    request: Request,
    current_user: User = Depends(
        require_role("admin", "support_agent")
    )
):
    """
    Retrieve the saved state of a LangGraph workflow.
    """

    agent_graph = request.app.state.agent_graph

    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    try:
        snapshot = agent_graph.get_state(config)

        if not snapshot.values:
            raise HTTPException(
                status_code=404,
                detail="Agent workflow not found."
            )

        is_waiting = "human_approval" in snapshot.next

        return {
            "thread_id": thread_id,
            "status": (
                "waiting_for_approval"
                if is_waiting
                else "completed"
                if not snapshot.next
                else "in_progress"
            ),
            "workflow_status": snapshot.values.get(
                "workflow_status"
            ),
            "ticket_id": snapshot.values.get("ticket_id"),
            "recommendation_id": snapshot.values.get(
                "recommendation_id"
            ),
            "decision": snapshot.values.get("decision"),
            "final_response": snapshot.values.get(
                "final_response"
            ),
            "next_nodes": list(snapshot.next)
        }

    except HTTPException:
        raise

    except Exception:
        logger.exception(
            "Failed to retrieve Agent workflow %s",
            thread_id
        )

        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve Agent workflow."
        )
