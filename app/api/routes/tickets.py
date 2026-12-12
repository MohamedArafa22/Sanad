
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database.dependencies import get_db
from app.database.models import Ticket, User
from app.core.dependencies import require_password_changed, require_role
from app.schemas.ticket import (
    TicketCreate,
    TicketResponse,
    TicketDetailResponse,
    TicketUpdate
)
from app.security.pii_service import PIIService
from app.services.ticket_service import TicketService
from app.services.classification_service import ClassificationService
from app.services.llm_provider import LLMProvider


router = APIRouter(
    prefix="/api/v1/tickets",
    tags=["Tickets"]
)


# Initialize services only once
pii_service = PIIService()

llm_provider = LLMProvider()
classification_service = ClassificationService(llm_provider)

ticket_service = TicketService(
    pii_service=pii_service,
    classification_service=classification_service
)


@router.post("/", response_model=TicketResponse, status_code=201)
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


@router.get("/", response_model=list[TicketResponse])
def get_tickets(
    search: str | None = Query(default=None, min_length=1, max_length=200),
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

    tickets = query.order_by(
        Ticket.id.desc()
    ).offset(skip).limit(limit).all()

    return [
        TicketResponse(
            id=ticket.id,
            subject=ticket.subject,
            status=ticket.status,
            message="Ticket retrieved successfully"
        )
        for ticket in tickets
    ]


@router.get("/{ticket_id}", response_model=TicketDetailResponse)
def get_ticket(
    ticket_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_password_changed)
):
    ticket = db.query(Ticket).filter(
        Ticket.id == ticket_id
    ).first()

    if ticket is None:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )

    return TicketDetailResponse.model_validate(ticket)


@router.put("/{ticket_id}", response_model=TicketDetailResponse)
def update_ticket(
    ticket_id: int,
    ticket_data: TicketUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_password_changed)
):
    ticket = db.query(Ticket).filter(
        Ticket.id == ticket_id
    ).first()

    if ticket is None:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )

    update_data = ticket_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(ticket, field, value)

    # Re-redact and reclassify if ticket text changes
    text_changed = (
        "subject" in update_data or
        "description" in update_data
    )

    if text_changed:
        ticket.redacted_subject = ticket_service.redact_text(
            ticket.subject
        )

        ticket.redacted_description = ticket_service.redact_text(
            ticket.description
        )

        ticket_service.apply_classification(ticket)

    db.commit()
    db.refresh(ticket)

    return TicketDetailResponse.model_validate(ticket)


@router.delete("/{ticket_id}")
def delete_ticket(
    ticket_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin"))
):
    ticket = db.query(Ticket).filter(
        Ticket.id == ticket_id
    ).first()

    if ticket is None:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )

    db.delete(ticket)
    db.commit()

    return {
        "message": "Ticket deleted successfully",
        "ticket_id": ticket_id
    }
