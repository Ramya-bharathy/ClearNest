"""Pydantic schemas: validate request bodies and shape responses."""
from typing import Literal
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class RegisterIn(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)
    building: str | None = Field(default=None, max_length=50)
    floor: str | None = Field(default=None, max_length=20)
    flat: str | None = Field(default=None, max_length=20)

    @field_validator("name")
    @classmethod
    def strip_name(cls, v): return v.strip()


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    email: str
    role: str
    building: str | None = None
    floor: str | None = None
    flat: str | None = None


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class StatusUpdateIn(BaseModel):
    status: Literal["Open", "In Progress", "Resolved"]
    note: str | None = Field(default=None, max_length=1000)
    resolution_description: str | None = Field(default=None, max_length=2000)
    actions_taken: str | None = Field(default=None, max_length=2000)


class FeedbackIn(BaseModel):
    rating: int = Field(ge=1, le=5)
    comment: str | None = Field(default=None, max_length=1000)
    issue_fixed: bool


class ReopenIn(BaseModel):
    reason: str = Field(min_length=10, max_length=1000)


class ReopenDecisionIn(BaseModel):
    approve: bool
    note: str | None = Field(default=None, max_length=1000)
class ActivateResidentIn(BaseModel):
    login_id: str = Field(min_length=5, max_length=100)
    name: str = Field(min_length=2, max_length=100)
    password: str = Field(min_length=8, max_length=72)

    @field_validator("login_id")
    @classmethod
    def normalize_login_id(cls, v):
        return v.strip().lower()

    @field_validator("name")
    @classmethod
    def strip_name(cls, v):
        return v.strip()
