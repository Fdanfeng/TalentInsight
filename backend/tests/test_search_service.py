"""Tests for SearchService — search, compare, similar."""

import uuid

import pytest
from sqlalchemy.ext.asyncio import AsyncSession


@pytest.fixture
async def seed_two_talents(db_session: AsyncSession):
    """Create two talents for comparison tests."""
    from app.repositories.talent_repo import TalentRepository

    repo = TalentRepository()
    t1 = await repo.create(db_session, {
        "id": str(uuid.uuid4()),
        "name": "赵六",
        "employee_id": "EMP010",
        "department": "技术部",
        "position": "架构师",
        "bio": "10年互联网架构经验",
    })
    t2 = await repo.create(db_session, {
        "id": str(uuid.uuid4()),
        "name": "钱七",
        "employee_id": "EMP011",
        "department": "技术部",
        "position": "高级工程师",
        "bio": "全栈开发专家",
    })
    return t1, t2


@pytest.mark.asyncio
async def test_natural_search_by_name(db_session: AsyncSession, seed_two_talents):
    """Search by name with keyword matching."""
    from app.services.search_service import SearchService

    svc = SearchService()
    results = await svc.natural_search(db_session, "赵六")
    assert len(results) >= 1
    assert results[0]["name"] == "赵六"


@pytest.mark.asyncio
async def test_natural_search_no_match(db_session: AsyncSession):
    """Search with no matching name returns empty."""
    from app.services.search_service import SearchService

    svc = SearchService()
    results = await svc.natural_search(db_session, "不存在的人")
    assert len(results) == 0


@pytest.mark.asyncio
async def test_compare_talent_not_found(db_session: AsyncSession):
    """Comparing nonexistent talent returns error."""
    from app.services.search_service import SearchService

    svc = SearchService()
    result = await svc.compare(db_session, "no-id", "no-id-2")
    assert "error" in result


@pytest.mark.asyncio
async def test_find_similar(db_session: AsyncSession, seed_two_talents):
    """Find similar talents returns ranked results."""
    t1, _ = seed_two_talents
    from app.services.search_service import SearchService

    svc = SearchService()
    results = await svc.find_similar(db_session, t1.id, limit=5)
    assert isinstance(results, list)
    if len(results) >= 2:
        assert results[0]["similarity"] >= results[1]["similarity"]
