import pytest

from app.services.ai_service import AIService


def test_empty_message_is_rejected() -> None:
    """Empty messages should be rejected."""

    service = object.__new__(AIService)

    with pytest.raises(ValueError):
        service.ask("")