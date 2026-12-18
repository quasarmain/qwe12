from datetime import datetime
from enum import Enum
from uuid import UUID
from pydantic import BaseModel, EmailStr, Field, field_validator


class FeedbackCategory(str, Enum):
    general = "general"
    billing = "billing"
    technical = "technical"
    abuse = "abuse"


class FeedbackCreate(BaseModel):
    email: EmailStr
    subject: str = Field(min_length=3, max_length=255)
    message: str = Field(min_length=10, max_length=5000)
    category: FeedbackCategory = FeedbackCategory.general

    @field_validator("subject", "message")
    @classmethod
    def clean_text(cls, value: str) -> str:
        cleaned = "".join(ch for ch in value if ch.isprintable() or ch in "\n\t").strip()
        if not cleaned:
            raise ValueError("Поле не должно быть пустым")
        return cleaned


class FeedbackOut(BaseModel):
    id: UUID
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}
