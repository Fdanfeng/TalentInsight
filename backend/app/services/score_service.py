from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.score_repo import ScoreDimensionRepository, TalentScoreRepository
from app.repositories.talent_repo import TalentRepository
from app.schemas.score import (
    ScoreDimensionResponse, TalentScoreResponse, TalentScoreItem,
    TalentScoreUpdateRequest, RadarChartData, ScoreOverviewResponse,
)


class ScoreService:
    def __init__(self):
        self.dim_repo = ScoreDimensionRepository()
        self.score_repo = TalentScoreRepository()
        self.talent_repo = TalentRepository()

    async def get_dimensions(
        self, db: AsyncSession,
    ) -> list[ScoreDimensionResponse]:
        dims = await self.dim_repo.get_all(
            db, offset=0, limit=20,
            order_by=self.dim_repo.model.sort_order,
        )
        return [ScoreDimensionResponse.model_validate(d) for d in dims]

    async def get_talent_scores(
        self, db: AsyncSession, talent_id: str,
    ) -> TalentScoreResponse:
        talent = await self.talent_repo.get_by_id(db, talent_id)
        if not talent:
            raise HTTPException(status_code=404, detail="人才不存在")

        scores = await self.score_repo.get_latest_by_talent(db, talent_id)
        dims = await self.dim_repo.get_all(db, offset=0, limit=20)

        # Build score items (fill missing dimensions with 0)
        score_map = {s.dimension_id: float(s.score) for s in scores}
        items = []
        total = 0.0
        for d in dims:
            s = score_map.get(d.id, 0.0)
            items.append(TalentScoreItem(
                dimension_key=d.key,
                dimension_name=d.name,
                score=s,
                max_score=d.max_score,
            ))
            total += s

        overall = round(total / len(dims), 1) if dims else 0.0
        version = scores[0].score_version if scores else None
        computed = scores[0].computed_at if scores else None

        return TalentScoreResponse(
            talent_id=talent_id,
            talent_name=talent.name,
            scores=items,
            overall_score=overall,
            score_version=version,
            computed_at=computed,
        )

    async def get_radar_data(
        self, db: AsyncSession, talent_id: str,
    ) -> RadarChartData:
        data = await self.get_talent_scores(db, talent_id)
        return RadarChartData(
            dimensions=[s.dimension_name for s in data.scores],
            values=[s.score for s in data.scores],
            talent_name=data.talent_name,
        )

    async def update_scores(
        self, db: AsyncSession, talent_id: str, data: TalentScoreUpdateRequest,
    ) -> TalentScoreResponse:
        talent = await self.talent_repo.get_by_id(db, talent_id)
        if not talent:
            raise HTTPException(status_code=404, detail="人才不存在")

        version = data.score_version or datetime.now(timezone.utc).strftime("%Y-%m-%d_v1")

        for item in data.scores:
            dim = await self.dim_repo.get_by_key(db, item.dimension_key)
            if not dim:
                continue
            await self.score_repo.upsert_score(
                db, talent_id, dim.id, item.score, version,
            )

        return await self.get_talent_scores(db, talent_id)

    async def get_overview(
        self, db: AsyncSession,
    ) -> ScoreOverviewResponse:
        all_talents = await self.talent_repo.count(db)
        scored_ids = await self.score_repo.get_talent_ids_with_scores(db)
        scored_count = len(scored_ids)

        avg_by_dim = await self.score_repo.get_average_scores(db)
        dim_avgs = [
            TalentScoreItem(
                dimension_key=row[0],
                dimension_name=row[1],
                score=round(float(row[2]), 1),
            )
            for row in avg_by_dim
        ]

        # Overall average
        all_scores_sum = sum(d.score for d in dim_avgs)
        avg_overall = round(all_scores_sum / len(dim_avgs), 1) if dim_avgs else 0.0

        return ScoreOverviewResponse(
            total_talents=all_talents,
            talents_with_scores=scored_count,
            coverage_rate=round(scored_count / all_talents * 100, 1) if all_talents else 0,
            avg_overall_score=avg_overall,
            dimension_averages=dim_avgs,
        )
