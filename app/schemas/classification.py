
from enum import Enum

from pydantic import BaseModel, Field


class TicketCategory(str, Enum):
    BILLING = "billing"
    TECHNICAL_SUPPORT = "technical_support"
    SHIPPING = "shipping"
    RETURNS_REFUNDS = "returns_refunds"
    ACCOUNT_SECURITY = "account_security"


class TicketPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class TicketDepartment(str, Enum):
    FINANCE = "finance"
    TECHNICAL_SUPPORT = "technical_support"
    LOGISTICS = "logistics"
    RETURNS = "returns"
    SECURITY = "security"


class TicketLanguage(str, Enum):
    ENGLISH = "en"
    ARABIC = "ar"


class TicketClassification(BaseModel):
    category: TicketCategory
    priority: TicketPriority
    department: TicketDepartment
    language: TicketLanguage

    confidence: float = Field(
        ge=0.0,
        le=1.0,
        description="Model confidence score between 0 and 1"
    )

    reasoning: str = Field(
        min_length=1,
        description="Short explanation for the classification"
    )
