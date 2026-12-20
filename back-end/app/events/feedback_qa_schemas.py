"""Pydantic schemas and XSS sanitization for F12-A (Event Feedback) and F12-B (Event Q&A)."""

from __future__ import annotations

import html
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator
from pydantic.alias_generators import to_camel


def sanitize_user_text(value: str) -> str:
    """Trim and HTML-escape user-supplied text to prevent stored XSS (NFR-07)."""
    cleaned = value.strip()
    return html.escape(cleaned, quote=True)


class CamelModel(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)


class FeedbackCreate(CamelModel):
    rating: int = Field(ge=1, le=5)
    comment: str | None = Field(default=None, max_length=2000)

    @field_validator("comment")
    @classmethod
    def normalize_comment(cls, value: str | None) -> str | None:
        if value is None:
            return None
        sanitized = sanitize_user_text(value)
        return sanitized if sanitized else None


class FeedbackItem(CamelModel):
    id: int
    event_id: int
    user_id: int
    rating: int
    comment: str | None
    created_at: datetime


class FeedbackListResponse(CamelModel):
    event_id: int
    total_count: int
    average_rating: float | None
    items: list[FeedbackItem]


class InquiryCreate(CamelModel):
    question: str = Field(min_length=1, max_length=2000)

    @field_validator("question")
    @classmethod
    def normalize_question(cls, value: str) -> str:
        sanitized = sanitize_user_text(value)
        if not sanitized:
            raise ValueError("Question must not be blank.")
        return sanitized


class InquiryAnswerRequest(CamelModel):
    answer: str = Field(min_length=1, max_length=2000)

    @field_validator("answer")
    @classmethod
    def normalize_answer(cls, value: str) -> str:
        sanitized = sanitize_user_text(value)
        if not sanitized:
            raise ValueError("Answer must not be blank.")
        return sanitized


class InquiryItem(CamelModel):
    id: int
    event_id: int
    asker_id: int
    question: str
    answer: str | None
    answered_by: int | None
    created_at: datetime
    answered_at: datetime | None


class InquiryListResponse(CamelModel):
    event_id: int
    total_count: int
    items: list[InquiryItem]
