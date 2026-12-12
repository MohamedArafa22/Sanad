
import logging

from sqlalchemy.orm import Session

from app.database.models import Ticket
from app.security.pii_service import PIIService
from app.services.classification_service import ClassificationService


logger = logging.getLogger(__name__)


class TicketService:

    def __init__(
        self,
        pii_service: PIIService,
        classification_service: ClassificationService
    ):
        self.pii_service = pii_service
        self.classification_service = classification_service

    def redact_text(self, text: str) -> str:
        result = self.pii_service.detect_and_redact(text)
        return result["redacted_text"]

    def classify_ticket(
        self,
        redacted_subject: str,
        redacted_description: str
    ):
        try:
            return self.classification_service.classify_ticket(
                redacted_subject=redacted_subject,
                redacted_description=redacted_description
            )

        except Exception:
            # Do not log ticket content or personal information.
            logger.warning(
                "Ticket classification failed. "
                "The ticket will be saved without classification."
            )
            return None

    def apply_classification(self, ticket: Ticket) -> None:

        result = self.classify_ticket(
            redacted_subject=ticket.redacted_subject or "",
            redacted_description=ticket.redacted_description or ""
        )

        if result is None:
            ticket.category = None
            ticket.priority = None
            ticket.department = None
            ticket.language = None
            ticket.confidence = None
            return

        ticket.category = result.category.value
        ticket.priority = result.priority.value
        ticket.department = result.department.value
        ticket.language = result.language.value
        ticket.confidence = result.confidence

    def create_ticket(
        self,
        db: Session,
        subject: str,
        description: str,
        customer_email: str | None,
        channel: str
    ) -> Ticket:

        # Step 1: Detect and redact PII.
        redacted_subject = self.redact_text(subject)
        redacted_description = self.redact_text(description)

        # Step 2: Create the ticket.
        new_ticket = Ticket(
            subject=subject,
            description=description,
            redacted_subject=redacted_subject,
            redacted_description=redacted_description,
            customer_email=customer_email,
            channel=channel
        )

        # Step 3: Classify only redacted content.
        self.apply_classification(new_ticket)

        # Step 4: Save ticket and classification together.
        db.add(new_ticket)
        db.commit()
        db.refresh(new_ticket)

        return new_ticket
