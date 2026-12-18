import pytest
from pydantic import ValidationError
from app.schemas import FeedbackCreate


def test_valid_feedback():
    item = FeedbackCreate(
        email="person@example.com",
        subject="Нужна помощь",
        message="Не получается открыть страницу настроек.",
        category="technical",
    )
    assert item.category.value == "technical"


def test_rejects_short_message():
    with pytest.raises(ValidationError):
        FeedbackCreate(
            email="person@example.com",
            subject="Вопрос",
            message="коротко",
        )
