from typing import Optional, Sequence

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.file import File
from app.repositories.base import BaseRepository


class FileRepository(BaseRepository[File]):
    def __init__(self):
        super().__init__(File)

    async def get_paginated(
        self,
        db: AsyncSession,
        *,
        offset: int = 0,
        limit: int = 20,
        talent_id: Optional[str] = None,
    ) -> tuple[Sequence[File], int]:
        conditions = []
        if talent_id:
            conditions.append(File.talent_id == talent_id)

        count_stmt = select(func.count()).select_from(File)
        if conditions:
            count_stmt = count_stmt.where(*conditions)
        result = await db.execute(count_stmt)
        total = result.scalar() or 0

        stmt = (
            select(File)
            .where(*conditions)
            .order_by(File.created_at.desc())
            .offset(offset)
            .limit(limit)
        )
        result = await db.execute(stmt)
        items = result.scalars().all()
        return items, total

    async def get_by_talent(
        self, db: AsyncSession, talent_id: str
    ) -> Sequence[File]:
        result = await db.execute(
            select(File)
            .where(File.talent_id == talent_id)
            .order_by(File.created_at.desc())
        )
        return result.scalars().all()
