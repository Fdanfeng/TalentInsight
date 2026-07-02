from typing import Optional, Sequence

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.tag import TagDimension, Tag, TalentTag
from app.repositories.base import BaseRepository


class TagDimensionRepository(BaseRepository[TagDimension]):
    def __init__(self):
        super().__init__(TagDimension)

    async def get_all_ordered(self, db: AsyncSession) -> Sequence[TagDimension]:
        result = await db.execute(
            select(TagDimension).order_by(TagDimension.sort_order)
        )
        return result.scalars().all()

    async def get_by_name(self, db: AsyncSession, name: str) -> Optional[TagDimension]:
        result = await db.execute(
            select(TagDimension).where(TagDimension.name == name)
        )
        return result.scalar_one_or_none()

    async def get_with_tags(
        self, db: AsyncSession, dimension_id: str
    ) -> Optional[TagDimension]:
        result = await db.execute(
            select(TagDimension)
            .where(TagDimension.id == dimension_id)
            .options(selectinload(TagDimension.tags))
        )
        return result.scalar_one_or_none()


class TagRepository(BaseRepository[Tag]):
    def __init__(self):
        super().__init__(Tag)

    async def get_by_dimension(
        self, db: AsyncSession, dimension_id: str
    ) -> Sequence[Tag]:
        result = await db.execute(
            select(Tag)
            .where(Tag.dimension_id == dimension_id)
            .order_by(Tag.sort_order)
        )
        return result.scalars().all()

    async def get_by_dimension_and_name(
        self, db: AsyncSession, dimension_id: str, name: str
    ) -> Optional[Tag]:
        result = await db.execute(
            select(Tag).where(
                Tag.dimension_id == dimension_id, Tag.name == name
            )
        )
        return result.scalar_one_or_none()


class TalentTagRepository(BaseRepository[TalentTag]):
    def __init__(self):
        super().__init__(TalentTag)

    async def get_by_talent(
        self, db: AsyncSession, talent_id: str
    ) -> Sequence[TalentTag]:
        result = await db.execute(
            select(TalentTag)
            .where(TalentTag.talent_id == talent_id)
            .options(selectinload(TalentTag.tag).selectinload(Tag.dimension))
        )
        return result.scalars().all()

    async def get_by_talent_and_tag(
        self, db: AsyncSession, talent_id: str, tag_id: str
    ) -> Optional[TalentTag]:
        result = await db.execute(
            select(TalentTag).where(
                TalentTag.talent_id == talent_id, TalentTag.tag_id == tag_id,
            )
        )
        return result.scalar_one_or_none()

    async def get_talent_ids_by_tags(
        self, db: AsyncSession, tag_ids: list[str],
    ) -> list[str]:
        result = await db.execute(
            select(func.distinct(TalentTag.talent_id)).where(
                TalentTag.tag_id.in_(tag_ids)
            )
        )
        return [row[0] for row in result.all()]

    async def get_tag_usage_stats(self, db: AsyncSession):
        """Return per-tag usage count with dimension name."""
        result = await db.execute(
            select(
                Tag.id, Tag.name, TagDimension.name,
                func.count(TalentTag.id).label("cnt"),
            )
            .join(TalentTag, TalentTag.tag_id == Tag.id)
            .join(TagDimension, Tag.dimension_id == TagDimension.id)
            .group_by(Tag.id, TagDimension.name)
            .order_by(func.count(TalentTag.id).desc())
        )
        return result.all()
