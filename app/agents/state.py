
from typing import TypedDict, Literal


class SanadAgentState(TypedDict, total=False):

    ticket_id: int
    ticket: dict[str, object]
    reviewer_user_id: int

    recommendation_id: int
    draft_response: str
    rationale: str
    citations: list[dict[str, object]]

    decision: Literal["approved", "edited", "cancelled"]
    edited_response: str | None
    comment: str | None

    final_response: str | None
    approval_record_id: int | None
    ticket_message_id: int | None

    workflow_status: str
    error: str | None
