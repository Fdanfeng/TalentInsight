from typing import Optional, Sequence

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.community import Community, CommunityMember
from app.repositories.base import BaseRepository


class CommunityRepository(BaseRepository[Community]):
    def __init__(self):
        super().__init__(Community)

    async def get_all_ordered(
        self, db: AsyncSession
    ) -> Sequence[Community]:
        result = await db.execute(
            select(Community).order_by(Community.created_at.desc())
        )
        return result.scalars().all()

    async def get_with_members(
        self, db: AsyncSession, community_id: str
    ) -> Optional[Community]:
        result = await db.execute(
            select(Community)
            .where(Community.id == community_id)
            .options(selectinload(Community.members).selectinload(CommunityMember.talent))
        )
        return result.scalar_one_or_none()


class CommunityMemberRepository(BaseRepository[CommunityMember]):
    def __init__(self):
        super().__init__(CommunityMember)

    async def get_by_community(
        self, db: AsyncSession, community_id: str
    ) -> Sequence[CommunityMember]:
        result = await db.execute(
            select(CommunityMember)
            .where(CommunityMember.community_id == community_id)
            .options(selectinload(CommunityMember.talent))
            .order_by(CommunityMember.joined_at.desc())
        )
        return result.scalars().all()

    async def get_by_community_and_talent(
        self, db: AsyncSession, community_id: str, talent_id: str
    ) -> Optional[CommunityMember]:
        result = await db.execute(
            select(CommunityMember).where(
                CommunityMember.community_id == community_id,
                CommunityMember.talent_id == talent_id,
            )
        )
        return result.scalar_one_or_none()

    async def get_member_count(
        self, db: AsyncSession, community_id: str
    ) -> int:
        result = await db.execute(
            select(func.count()).select_from(CommunityMember).where(
                CommunityMember.community_id == community_id
            )
        )
        return result.scalar() or 0

    async def bulk_add(
        self, db: AsyncSession, community_id: str,
        talent_ids: list[str], join_reason: str = "manual",
    ) -> list[CommunityMember]:
        members = []
        for tid in talent_ids:
            existing = await self.get_by_community_and_talent(db, community_id, tid)
            if not existing:
                m = CommunityMember(
                    community_id=community_id, talent_id=tid,
                    join_reason=join_reason,
                )
                db.add(m)
                members.append(m)
        await db.flush()
        return members
