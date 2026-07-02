from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class ScoreDimensionResponse(BaseModel):
    id: str
    name: str
    key: str
    description: Optional[str] = None
    max_score: int = 100
    sort_order: int = 0

    class Config:
        from_attributes = True


class TalentScoreItem(BaseModel):
    dimension_key: str
    dimension_name: str
    score: float
    max_score: int = 100


class TalentScoreResponse(BaseModel):
    talent_id: str
    talent_name: str
    scores: list[TalentScoreItem] = []
    overall_score: float = 0.0
    score_version: Optional[str] = None
    computed_at: Optional[datetime] = None


class TalentScoreUpdateRequest(BaseModel):
    scores: list[TalentScoreItem]
    score_version: Optional[str] = None


class RadarChartData(BaseModel):
    dimensions: list[str]
    values: list[float]
    max_value: int = 100
    talent_name: str = ""


class ScoreOverviewResponse(BaseModel):
    total_talents: int
    talents_with_scores: int
    coverage_rate: float
    avg_overall_score: float
    dimension_averages: list[TalentScoreItem]
