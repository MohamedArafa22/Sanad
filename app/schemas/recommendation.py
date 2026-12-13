
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class AIRecommendationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    ticket_id: int
    draft_response: str
    rationale: str | None
    suggested_action: str | None
    citations: list | None
    status: str
    created_at: datetime
    updated_at: datetime | None
