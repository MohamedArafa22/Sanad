
from pydantic import BaseModel, Field, ConfigDict
from typing import Literal

from app.schemas.classification import (
    TicketCategory,
    TicketPriority,
    TicketDepartment,
    TicketLanguage,
)


class TicketCreate(BaseModel):
    subject: str = Field(
        min_length=5,
        max_length=200,
        description="Ticket subject"
    )

    description: str = Field(
        min_length=10,
        description="Customer complaint details"
    )

    customer_email: str | None = Field(
        default=None,
        max_length=254
    )

    channel: Literal[
        "email",
        "website",
        "mobile_app",
        "live_chat",
        "phone"
    ]


class TicketResponse(BaseModel):
    id: int
    subject: str
    status: str
    message: str


class TicketDetailResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    subject: str
    description: str
    customer_email: str | None
    channel: str
    status: str

    category: TicketCategory | None = None
    priority: TicketPriority | None = None
    department: TicketDepartment | None = None
    language: TicketLanguage | None = None
    confidence: float | None = Field(
        default=None,
        ge=0.0,
        le=1.0
    )


class TicketUpdate(BaseModel):
    subject: str | None = Field(
        default=None,
        min_length=5,
        max_length=200
    )

    description: str | None = Field(
        default=None,
        min_length=10
    )

    status: Literal[
        "new",
        "in_progress",
        "pending",
        "resolved",
        "closed"
    ] | None = None
