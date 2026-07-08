"""Tests for ScoreService — dimensions, scores, radar, overview."""

import uuid

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.score import TalentScoreUpdateRequest, TalentScoreItem


@pytest.fixture
async def seed_score_dimensions(db_session: AsyncSession):
    """Create the 6 standard score dimensions."""
    from app.repositories.score_repo import ScoreDimensionRepository

    repo = ScoreDimensionRepository()
    dims_spec = [
        ("战略思维", "strategic_thinking"),
        ("领导力", "leadership"),
        ("创新能力", "innovation"),
        ("执行力", "execution"),
        ("学习能力", "learning"),
        ("团队协作", "teamwork"),
    ]
    created = []
    for i, (name, key) in enumerate(dims_spec, 1):
        d = await repo.create(db_session, {
            "id": str(uuid.uuid4()),
            "name": name,
            "key": key,
            "description": f"{name}的描述",
            "max_score": 100,
            "sort_order": i,
        })
        created.append(d)
    return created


@pytest.mark.asyncio
async def test_get_dimensions(db_session: AsyncSession, seed_score_dimensions):
    """Get all score dimensions."""
    from app.services.score_service import ScoreService

    svc = ScoreService()
    dims = await svc.get_dimensions(db_session)
    assert len(dims) == 6


@pytest.mark.asyncio
async def test_update_and_get_scores(
    db_session: AsyncSession, seed_talent, seed_score_dimensions
):
    """Update talent scores and retrieve them."""
    from app.services.score_service import ScoreService

    svc = ScoreService()
    result = await svc.update_scores(db_session, seed_talent.id, TalentScoreUpdateRequest(
        scores=[
            TalentScoreItem(dimension_key="strategic_thinking", dimension_name="战略思维", score=85),
            TalentScoreItem(dimension_key="leadership", dimension_name="领导力", score=90),
            TalentScoreItem(dimension_key="innovation", dimension_name="创新能力", score=78),
            TalentScoreItem(dimension_key="execution", dimension_name="执行力", score=92),
            TalentScoreItem(dimension_key="learning", dimension_name="学习能力", score=88),
            TalentScoreItem(dimension_key="teamwork", dimension_name="团队协作", score=80),
        ],
        score_version="2024-01-01_v1",
    ))
    assert result.talent_id == seed_talent.id
    assert len(result.scores) == 6
    assert result.overall_score > 0


@pytest.mark.asyncio
async def test_get_radar_data(
    db_session: AsyncSession, seed_talent, seed_score_dimensions
):
    """Get radar chart data for a talent."""
    from app.services.score_service import ScoreService

    svc = ScoreService()
    await svc.update_scores(db_session, seed_talent.id, TalentScoreUpdateRequest(
        scores=[TalentScoreItem(dimension_key="strategic_thinking", dimension_name="战略思维", score=85)],
        score_version="v1",
    ))
    radar = await svc.get_radar_data(db_session, seed_talent.id)
    assert radar.talent_name == seed_talent.name
    assert len(radar.dimensions) == 6
    assert len(radar.values) == 6


@pytest.mark.asyncio
async def test_get_overview(
    db_session: AsyncSession, seed_talent, seed_score_dimensions
):
    """Get score overview statistics."""
    from app.services.score_service import ScoreService

    svc = ScoreService()
    await svc.update_scores(db_session, seed_talent.id, TalentScoreUpdateRequest(
        scores=[
            TalentScoreItem(dimension_key="strategic_thinking", dimension_name="战略思维", score=85),
            TalentScoreItem(dimension_key="leadership", dimension_name="领导力", score=90),
        ],
        score_version="v1",
    ))
    overview = await svc.get_overview(db_session)
    assert overview.total_talents == 1
    assert overview.talents_with_scores == 1
    assert overview.coverage_rate == 100.0


@pytest.mark.asyncio
async def test_talent_without_scores_returns_zeros(
    db_session: AsyncSession, seed_talent, seed_score_dimensions
):
    """A talent with no scores gets zeros for all dimensions."""
    from app.services.score_service import ScoreService

    svc = ScoreService()
    result = await svc.get_talent_scores(db_session, seed_talent.id)
    assert result.overall_score == 0.0
    for s in result.scores:
        assert s.score == 0.0
