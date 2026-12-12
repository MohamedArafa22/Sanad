
from unittest.mock import MagicMock

import pytest

from app.schemas.classification import (
    TicketClassification,
    TicketCategory,
    TicketPriority,
    TicketDepartment,
    TicketLanguage,
)
from app.services.classification_service import ClassificationService


@pytest.mark.parametrize(
    "category, expected_department",
    [
        (TicketCategory.BILLING, TicketDepartment.FINANCE),
        (
            TicketCategory.TECHNICAL_SUPPORT,
            TicketDepartment.TECHNICAL_SUPPORT,
        ),
        (TicketCategory.SHIPPING, TicketDepartment.LOGISTICS),
        (
            TicketCategory.RETURNS_REFUNDS,
            TicketDepartment.RETURNS,
        ),
        (
            TicketCategory.ACCOUNT_SECURITY,
            TicketDepartment.SECURITY,
        ),
    ],
)
def test_department_mapping(category, expected_department):

    llm_provider = MagicMock()

    service = ClassificationService.__new__(ClassificationService)

    service.structured_llm = MagicMock()

    service.structured_llm.invoke.return_value = TicketClassification(
        category=category,
        priority=TicketPriority.MEDIUM,
        department=TicketDepartment.FINANCE,
        language=TicketLanguage.ENGLISH,
        confidence=0.95,
        reasoning="Test classification",
    )

    result = service.classify_ticket(
        redacted_subject="Test subject",
        redacted_description="Test description",
    )

    assert result.department == expected_department

    service.structured_llm.invoke.assert_called_once()


def test_classification_uses_redacted_ticket_data():

    service = ClassificationService.__new__(ClassificationService)

    service.structured_llm = MagicMock()

    service.structured_llm.invoke.return_value = TicketClassification(
        category=TicketCategory.SHIPPING,
        priority=TicketPriority.MEDIUM,
        department=TicketDepartment.LOGISTICS,
        language=TicketLanguage.ENGLISH,
        confidence=0.95,
        reasoning="Delayed delivery",
    )

    result = service.classify_ticket(
        redacted_subject="Delayed order",
        redacted_description="My order has not arrived.",
    )

    messages = service.structured_llm.invoke.call_args.args[0]

    human_message = messages[1].content

    assert "Delayed order" in human_message
    assert "My order has not arrived." in human_message

    assert result.category == TicketCategory.SHIPPING
    assert result.department == TicketDepartment.LOGISTICS
