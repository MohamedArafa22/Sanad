
from pydantic import BaseModel, ConfigDict, Field, model_validator
from datetime import datetime
from typing import Literal


class ApprovalDecisionCreate(BaseModel):

    decision: Literal["approved", "edited", "cancelled"]

    edited_response: str | None = Field(
        default=None,
        min_length=1,
        max_length=10000
    )

    comment: str | None = Field(
        default=None,
        max_length=2000
    )

    @model_validator(mode="after")
    def validate_decision(self):

        if self.decision == "edited":
            if not self.edited_response or not self.edited_response.strip():
                raise ValueError(
                    "edited_response is required when decision is edited."
                )

        elif self.edited_response is not None:
            raise ValueError(
                "edited_response is only allowed when decision is edited."
            )

        return self


class ApprovalDecisionResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int
    recommendation_id: int
    reviewer_user_id: int | None
    decision: str
    original_response: str
    edited_response: str | None
    comment: str | None
    created_at: datetime
