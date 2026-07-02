from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.models.notification import Notification
from app.repositories.notification_repo import (
    NotificationRepository,
    NotificationRecipientRepository,
)
from app.schemas.notification import (
    NotificationSendRequest,
    NotificationResponse,
    NotificationListResponse,
    UnreadCountResponse,
)


class NotificationService:
    def __init__(self):
        self.notif_repo = NotificationRepository()
        self.recip_repo = NotificationRecipientRepository()

    async def send(
        self, db: AsyncSession, sender_id: str, data: NotificationSendRequest
    ) -> NotificationResponse:
        # Resolve recipients
        if data.target_scope == "all":
            result = await db.execute(select(User).where(User.is_active == True))
            users = result.scalars().all()
        elif data.target_scope == "department":
            if not data.target_department:
                raise HTTPException(
                    status_code=400,
                    detail="target_scope=department 时必须提供 target_department",
                )
            result = await db.execute(
                select(User).where(User.is_active == True)
            )
            users = result.scalars().all()
            # Filter by talent department
            dept_users = []
            for u in users:
                from app.models.talent import Talent
                t_result = await db.execute(
                    select(Talent).where(Talent.user_id == u.id)
                )
                talent = t_result.scalar_one_or_none()
                if talent and talent.department == data.target_department:
                    dept_users.append(u)
            # Also include users in matching department even without talent
            users = dept_users
        elif data.target_scope == "specific":
            if not data.specific_user_ids:
                raise HTTPException(
                    status_code=400,
                    detail="target_scope=specific 时必须提供 specific_user_ids",
                )
            result = await db.execute(
                select(User).where(
                    User.is_active == True,
                    User.id.in_(data.specific_user_ids),
                )
            )
            users = result.scalars().all()
        else:
            raise HTTPException(status_code=400, detail="无效的 target_scope")

        if not users:
            raise HTTPException(
                status_code=400, detail="没有匹配的接收人"
            )

        # Create notification
        notif = await self.notif_repo.create(db, {
            "title": data.title,
            "content": data.content,
            "sender_id": sender_id,
            "target_scope": data.target_scope,
            "target_department": data.target_department,
        })

        # Create recipients
        await self.recip_repo.bulk_create(db, [
            {"notification_id": notif.id, "user_id": u.id}
            for u in users
        ])

        return NotificationResponse(
            id=notif.id,
            title=notif.title,
            content=notif.content,
            sender_id=notif.sender_id,
            target_scope=notif.target_scope,
            target_department=notif.target_department,
            created_at=notif.created_at,
        )

    async def list_for_user(
        self,
        db: AsyncSession,
        user_id: str,
        *,
        page: int = 1,
        page_size: int = 20,
        unread_only: bool = False,
    ) -> NotificationListResponse:
        offset = (page - 1) * page_size
        recipients, total = await self.recip_repo.get_by_user_paginated(
            db, user_id, offset=offset, limit=page_size, unread_only=unread_only,
        )

        items = []
        for r in recipients:
            notif = await self.notif_repo.get_by_id(db, r.notification_id)
            if notif:
                items.append(NotificationResponse(
                    id=notif.id,
                    title=notif.title,
                    content=notif.content,
                    sender_id=notif.sender_id,
                    target_scope=notif.target_scope,
                    target_department=notif.target_department,
                    is_read=r.is_read,
                    read_at=r.read_at,
                    created_at=notif.created_at,
                ))

        return NotificationListResponse(
            items=items, total=total, page=page, page_size=page_size,
        )

    async def get_unread_count(
        self, db: AsyncSession, user_id: str
    ) -> UnreadCountResponse:
        count = await self.recip_repo.get_unread_count(db, user_id)
        return UnreadCountResponse(unread_count=count)

    async def mark_as_read(
        self, db: AsyncSession, user_id: str, recipient_id: str
    ) -> None:
        recipient = await self.recip_repo.mark_as_read(db, user_id, recipient_id)
        if not recipient:
            raise HTTPException(status_code=404, detail="通知记录不存在")

    async def mark_all_as_read(self, db: AsyncSession, user_id: str) -> int:
        return await self.recip_repo.mark_all_as_read(db, user_id)

    async def get_notification(
        self, db: AsyncSession, user_id: str, notif_id: str
    ) -> NotificationResponse:
        notif = await self.notif_repo.get_by_id(db, notif_id)
        if not notif:
            raise HTTPException(status_code=404, detail="通知不存在")

        # Find recipient row for this user
        from sqlalchemy import select
        result = await db.execute(
            select(self.recip_repo.model).where(
                self.recip_repo.model.notification_id == notif_id,
                self.recip_repo.model.user_id == user_id,
            )
        )
        recip = result.scalar_one_or_none()

        return NotificationResponse(
            id=notif.id,
            title=notif.title,
            content=notif.content,
            sender_id=notif.sender_id,
            target_scope=notif.target_scope,
            target_department=notif.target_department,
            is_read=recip.is_read if recip else False,
            read_at=recip.read_at if recip else None,
            created_at=notif.created_at,
        )
