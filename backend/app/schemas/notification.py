from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


# ---- Send ----

class NotificationSendRequest(BaseModel):
    title: str = Field(..., max_length=200)
    content: str = Field(..., min_length=1)
    target_scope: str = Field(default="all", pattern="^(all|department|specific)$")
    target_department: Optional[str] = Field(None, max_length=200)
    specific_user_ids: Optional[list[str]] = None


# ---- Response ----

class NotificationRecipientResponse(BaseModel):
    id: str
    user_id: str
    is_read: bool
    read_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class NotificationResponse(BaseModel):
    id: str
    title: str
    content: str
    sender_id: str
    target_scope: str
    target_department: Optional[str] = None
    is_read: bool = False
    read_at: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True


class NotificationListResponse(BaseModel):
    items: list[NotificationResponse]
    total: int
    page: int
    page_size: int


class UnreadCountResponse(BaseModel):
    unread_count: int
