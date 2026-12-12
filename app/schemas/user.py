
from pydantic import BaseModel, EmailStr, Field, ConfigDict
from typing import Literal


class UserCreate(BaseModel):
    full_name: str = Field(min_length=3, max_length=150)
    email: EmailStr
    password: str = Field(min_length=12)
    role: Literal["admin", "support_agent"] = "support_agent"


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    full_name: str
    email: EmailStr
    role: Literal["admin", "support_agent"]
    is_active: bool
    must_change_password: bool

class UserUpdate(BaseModel):
    full_name: str | None = Field(
        default=None,
        min_length=3,
        max_length=150
    )
    email: EmailStr | None = None
    role: Literal["admin", "support_agent"] | None = None


class UserStatusUpdate(BaseModel):
    is_active: bool
