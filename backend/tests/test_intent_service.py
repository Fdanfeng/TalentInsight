"""Tests for IntentService — NL intent detection via DeepSeek."""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession


@pytest.mark.asyncio
async def test_detect_intent_graceful_failure(monkeypatch):
    """When the adapter fails, IntentService returns unknown gracefully."""
    from app.services.intent_service import IntentService

    svc = IntentService()

    async def mock_fail(*args, **kwargs):
        raise RuntimeError("Simulated API failure")

    monkeypatch.setattr(svc.adapter, "chat_json", mock_fail)
    result = await svc.detect_intent("任何内容")
    assert result["intent"] == "unknown"
    assert result["confidence"] == 0.0
    assert "ai_message" in result


@pytest.mark.asyncio
async def test_detect_intent_returns_structure(monkeypatch):
    """Intent detection returns the expected JSON structure."""
    from app.services.intent_service import IntentService

    svc = IntentService()

    async def mock_result(*args, **kwargs):
        return {
            "intent": "talent_view",
            "confidence": 0.95,
            "parameters": {"talent_name": "李耀"},
            "ai_message": "好的，为您展示李耀的详细信息。",
        }

    monkeypatch.setattr(svc.adapter, "chat_json", mock_result)
    result = await svc.detect_intent("查看李耀的信息")
    assert result["intent"] == "talent_view"
    assert result["confidence"] == 0.95
    assert result["ai_message"] is not None
