from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user, get_current_admin
from app.models.user import User
from app.schemas.score import (
    ScoreDimensionResponse, TalentScoreResponse, TalentScoreUpdateRequest,
    RadarChartData, ScoreOverviewResponse,
)
from app.services.score_service import ScoreService

router = APIRouter(prefix="/api/v1/scores", tags=["评分管理"])

score_service = ScoreService()


@router.get("/dimensions", response_model=list[ScoreDimensionResponse])
async def list_dimensions(
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    """评分维度列表"""
    return await score_service.get_dimensions(db)


@router.get("/overview", response_model=ScoreOverviewResponse)
async def get_overview(
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(get_current_admin),
):
    """评分概览统计"""
    return await score_service.get_overview(db)


@router.get("/talents/{talent_id}", response_model=TalentScoreResponse)
async def get_talent_scores(
    talent_id: str,
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    """人才评分详情"""
    return await score_service.get_talent_scores(db, talent_id)


@router.get("/talents/{talent_id}/radar", response_model=RadarChartData)
async def get_radar_data(
    talent_id: str,
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    """人才雷达图数据"""
    return await score_service.get_radar_data(db, talent_id)


@router.post("/talents/{talent_id}", response_model=TalentScoreResponse, status_code=201)
async def update_talent_scores(
    talent_id: str,
    data: TalentScoreUpdateRequest,
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(get_current_admin),
):
    """录入/更新人才评分 (仅管理员)"""
    return await score_service.update_scores(db, talent_id, data)
