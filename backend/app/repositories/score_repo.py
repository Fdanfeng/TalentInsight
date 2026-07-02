from typing import Optional

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.models.score import ScoreDimension, TalentScore
from app.repositories.base import BaseRepository


class ScoreDimensionRepository(BaseRepository[ScoreDimension]):
    def __init__(self):
        super().__init__(ScoreDimension)

    async def get_by_key(
        self, db: AsyncSession, key: str
    ) -> Optional[ScoreDimension]:
        result = await db.execute(
            select(ScoreDimension).where(ScoreDimension.key == key)
        )
        return result.scalar_one_or_none()


class TalentScoreRepository(BaseRepository[TalentScore]):
    def __init__(self):
        super().__init__(TalentScore)

    async def get_by_talent(
        self, db: AsyncSession, talent_id: str,
    ) -> list[TalentScore]:
        result = await db.execute(
            select(TalentScore)
            .where(TalentScore.talent_id == talent_id)
            .options(joinedload(TalentScore.dimension))
            .order_by(TalentScore.score_version.desc())
        )
        return result.scalars().all()

    async def get_latest_by_talent(
        self, db: AsyncSession, talent_id: str,
    ) -> list[TalentScore]:
        """Return only the latest version scores for a talent."""
        all_scores = await self.get_by_talent(db, talent_id)
        if not all_scores:
            return []
        latest_version = all_scores[0].score_version
        return [s for s in all_scores if s.score_version == latest_version]

    async def upsert_score(
        self, db: AsyncSession, talent_id: str,
        dimension_id: str, score_value: float, version: str,
    ) -> TalentScore:
        from app.models.score import TalentScore
        from datetime import datetime, timezone
        result = await db.execute(
            select(TalentScore).where(
                TalentScore.talent_id == talent_id,
                TalentScore.dimension_id == dimension_id,
                TalentScore.score_version == version,
            )
        )
        ts = result.scalar_one_or_none()
        if ts:
            ts.score = score_value
            ts.computed_at = datetime.now(timezone.utc)
            db.add(ts)
        else:
            ts = TalentScore(
                talent_id=talent_id,
                dimension_id=dimension_id,
                score=score_value,
                score_version=version,
                computed_at=datetime.now(timezone.utc),
            )
            db.add(ts)
        await db.flush()
        return ts

    async def get_talent_ids_with_scores(
        self, db: AsyncSession,
    ) -> set[str]:
        result = await db.execute(
            select(func.distinct(TalentScore.talent_id))
        )
        return {row[0] for row in result.all()}

    async def get_average_scores(
        self, db: AsyncSession,
    ) -> list[tuple]:
        """Returns per-dimension average scores across all talents."""
        result = await db.execute(
            select(
                ScoreDimension.key, ScoreDimension.name,
                func.avg(TalentScore.score).label("avg_score"),
            )
            .join(TalentScore, TalentScore.dimension_id == ScoreDimension.id)
            .group_by(ScoreDimension.key, ScoreDimension.name, ScoreDimension.sort_order)
            .order_by(ScoreDimension.sort_order)
        )
        return result.all()
