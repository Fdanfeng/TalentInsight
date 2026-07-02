from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user, get_current_admin
from app.models.user import User
from app.schemas.notification import (
    NotificationSendRequest,
    NotificationResponse,
    NotificationListResponse,
    UnreadCountResponse,
)
from app.services.notification_service import NotificationService

router = APIRouter(prefix="/api/v1/notifications", tags=["通知管理"])

notification_service = NotificationService()


@router.post("", response_model=NotificationResponse, status_code=201)
async def send_notification(
    data: NotificationSendRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_admin),
):
    """发送通知 (仅管理员)"""
    return await notification_service.send(db, current_user.id, data)


@router.get("", response_model=NotificationListResponse)
async def list_notifications(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    unread_only: bool = Query(False),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取当前用户的通知列表"""
    return await notification_service.list_for_user(
        db, current_user.id,
        page=page, page_size=page_size, unread_only=unread_only,
    )


@router.get("/unread-count", response_model=UnreadCountResponse)
async def unread_count(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取当前用户未读通知数"""
    return await notification_service.get_unread_count(db, current_user.id)


@router.get("/{notif_id}", response_model=NotificationResponse)
async def get_notification(
    notif_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取通知详情"""
    return await notification_service.get_notification(db, current_user.id, notif_id)


@router.put("/{notif_id}/read", status_code=200)
async def mark_as_read(
    notif_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """标记通知为已读"""
    await notification_service.mark_as_read(db, current_user.id, notif_id)
    return {"success": True}


@router.put("/read-all", status_code=200)
async def mark_all_read(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """标记所有通知为已读"""
    count = await notification_service.mark_all_as_read(db, current_user.id)
    return {"success": True, "count": count}
