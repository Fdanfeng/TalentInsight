from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from typing import Optional, Any
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.services.intent_service import IntentService

router = APIRouter(prefix="/api/v1/chat", tags=["对话入口"])

intent_service = IntentService()


class ChatMessageRequest(BaseModel):
    message: str = Field(..., min_length=1)
    attached_file_ids: list[str] = []


class ChatMessageResponse(BaseModel):
    intent: str
    confidence: float
    parameters: dict[str, Any] = {}
    ai_message: str = ""


@router.post("/message", response_model=ChatMessageResponse)
async def send_message(
    request: ChatMessageRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """发送自然语言消息，AI识别意图并返回结构化响应"""
    result = await intent_service.detect_intent(request.message)
    return ChatMessageResponse(
        intent=result.get("intent", "unknown"),
        confidence=result.get("confidence", 0.0),
        parameters=result.get("parameters", {}),
        ai_message=result.get("ai_message", ""),
    )
