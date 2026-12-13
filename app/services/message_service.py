
from sqlalchemy.orm import Session

from app.database.models import Ticket, TicketMessage, User
from app.schemas.message import MessageCreate


class MessageService:

    @staticmethod
    def create_message(
        db: Session,
        ticket_id: int,
        message_data: MessageCreate,
        current_user: User
    ) -> TicketMessage:

        ticket = db.query(Ticket).filter(
            Ticket.id == ticket_id
        ).first()

        if not ticket:
            raise ValueError("Ticket not found")

        message = TicketMessage(
            ticket_id=ticket_id,
            sender_type="support_agent",
            sender_user_id=current_user.id,
            content=message_data.content,
            is_internal=True
        )

        db.add(message)
        db.commit()
        db.refresh(message)

        return message

    @staticmethod
    def get_ticket_messages(
        db: Session,
        ticket_id: int
    ) -> list[TicketMessage]:

        ticket = db.query(Ticket).filter(
            Ticket.id == ticket_id
        ).first()

        if not ticket:
            raise ValueError("Ticket not found")

        return (
            db.query(TicketMessage)
            .filter(TicketMessage.ticket_id == ticket_id)
            .order_by(TicketMessage.created_at.asc())
            .all()
        )
