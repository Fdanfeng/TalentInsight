from typing import Optional, Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.talent import (
    Talent,
    TalentEducation,
    TalentWorkExperience,
    TalentProjectExperience,
)
from app.repositories.base import BaseRepository


class TalentRepository(BaseRepository[Talent]):
    def __init__(self):
        super().__init__(Talent)

    async def get_by_id_with_details(self, db: AsyncSession, id: str) -> Optional[Talent]:
        stmt = (
            select(Talent)
            .where(Talent.id == id)
            .options(
                selectinload(Talent.educations),
                selectinload(Talent.work_experiences),
                selectinload(Talent.project_experiences),
            )
        )
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_all_paginated(
        self,
        db: AsyncSession,
        *,
        offset: int = 0,
        limit: int = 50,
        department: Optional[str] = None,
        name: Optional[str] = None,
    ) -> tuple[Sequence[Talent], int]:
        stmt = select(Talent)
        count_stmt = select(Talent)

        if department:
            stmt = stmt.where(Talent.department == department)
            count_stmt = count_stmt.where(Talent.department == department)
        if name:
            stmt = stmt.where(Talent.name.ilike(f"%{name}%"))
            count_stmt = count_stmt.where(Talent.name.ilike(f"%{name}%"))

        # Count
        from sqlalchemy import func
        count_result = await db.execute(
            select(func.count()).select_from(count_stmt.subquery())
        )
        total = count_result.scalar() or 0

        # Fetch
        stmt = stmt.order_by(Talent.created_at.desc()).offset(offset).limit(limit)
        result = await db.execute(stmt)
        items = result.scalars().all()

        return items, total

    async def get_by_user_id(self, db: AsyncSession, user_id: str) -> Optional[Talent]:
        result = await db.execute(
            select(Talent).where(Talent.user_id == user_id).options(
                selectinload(Talent.educations),
                selectinload(Talent.work_experiences),
                selectinload(Talent.project_experiences),
            )
        )
        return result.scalar_one_or_none()


class TalentEducationRepository(BaseRepository[TalentEducation]):
    def __init__(self):
        super().__init__(TalentEducation)

    async def get_by_talent_id(
        self, db: AsyncSession, talent_id: str
    ) -> Sequence[TalentEducation]:
        result = await db.execute(
            select(TalentEducation)
            .where(TalentEducation.talent_id == talent_id)
            .order_by(TalentEducation.sort_order)
        )
        return result.scalars().all()


class TalentWorkExperienceRepository(BaseRepository[TalentWorkExperience]):
    def __init__(self):
        super().__init__(TalentWorkExperience)

    async def get_by_talent_id(
        self, db: AsyncSession, talent_id: str
    ) -> Sequence[TalentWorkExperience]:
        result = await db.execute(
            select(TalentWorkExperience)
            .where(TalentWorkExperience.talent_id == talent_id)
            .order_by(TalentWorkExperience.sort_order)
        )
        return result.scalars().all()


class TalentProjectExperienceRepository(BaseRepository[TalentProjectExperience]):
    def __init__(self):
        super().__init__(TalentProjectExperience)

    async def get_by_talent_id(
        self, db: AsyncSession, talent_id: str
    ) -> Sequence[TalentProjectExperience]:
        result = await db.execute(
            select(TalentProjectExperience)
            .where(TalentProjectExperience.talent_id == talent_id)
            .order_by(TalentProjectExperience.sort_order)
        )
        return result.scalars().all()
