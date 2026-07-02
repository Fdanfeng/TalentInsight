from typing import Optional, Sequence

from sqlalchemy import select, func, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.notification import Notification, NotificationRecipient
from app.repositories.base import BaseRepository


class NotificationRepository(BaseRepository[Notification]):
    def __init__(self):
        super().__init__(Notification)

    async def get_with_recipients(
        self, db: AsyncSession, notification_id: str
    ) -> Optional[Notification]:
        result = await db.execute(
            select(Notification).where(Notification.id == notification_id)
        )
        return result.scalar_one_or_none()


class NotificationRecipientRepository(BaseRepository[NotificationRecipient]):
    def __init__(self):
        super().__init__(NotificationRecipient)

    async def get_by_user_paginated(
        self,
        db: AsyncSession,
        user_id: str,
        *,
        offset: int = 0,
        limit: int = 20,
        unread_only: bool = False,
    ) -> tuple[Sequence[NotificationRecipient], int]:
        conditions = [NotificationRecipient.user_id == user_id]
        if unread_only:
            conditions.append(NotificationRecipient.is_read == False)

        # Subquery for count
        count_stmt = (
            select(func.count())
            .select_from(NotificationRecipient)
            .where(*conditions)
        )
        result = await db.execute(count_stmt)
        total = result.scalar() or 0

        # Fetch with notification joined
        stmt = (
            select(NotificationRecipient)
            .where(*conditions)
            .order_by(NotificationRecipient.created_at.desc())
            .offset(offset)
            .limit(limit)
        )
        result = await db.execute(stmt)
        items = result.scalars().all()

        return items, total

    async def get_unread_count(
        self, db: AsyncSession, user_id: str
    ) -> int:
        result = await db.execute(
            select(func.count()).select_from(NotificationRecipient).where(
                NotificationRecipient.user_id == user_id,
                NotificationRecipient.is_read == False,
            )
        )
        return result.scalar() or 0

    async def mark_as_read(
        self, db: AsyncSession, user_id: str, recipient_id: str
    ) -> Optional[NotificationRecipient]:
        from datetime import datetime, timezone
        result = await db.execute(
            select(NotificationRecipient).where(
                NotificationRecipient.id == recipient_id,
                NotificationRecipient.user_id == user_id,
            )
        )
        recipient = result.scalar_one_or_none()
        if recipient and not recipient.is_read:
            recipient.is_read = True
            recipient.read_at = datetime.now(timezone.utc)
            db.add(recipient)
            await db.flush()
        return recipient

    async def mark_all_as_read(
        self, db: AsyncSession, user_id: str
    ) -> int:
        from datetime import datetime, timezone
        result = await db.execute(
            update(NotificationRecipient)
            .where(
                NotificationRecipient.user_id == user_id,
                NotificationRecipient.is_read == False,
            )
            .values(is_read=True, read_at=datetime.now(timezone.utc))
        )
        await db.flush()
        return result.rowcount

    async def bulk_create(
        self, db: AsyncSession, recipients_data: list[dict]
    ) -> list[NotificationRecipient]:
        recipients = [
            NotificationRecipient(**data) for data in recipients_data
        ]
        db.add_all(recipients)
        await db.flush()
        return recipients
