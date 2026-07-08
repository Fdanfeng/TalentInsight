"""Tests for TalentService — talent CRUD and sub-resources."""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.talent import (
    TalentCreate, TalentUpdate,
    EducationCreate, WorkExperienceCreate, ProjectExperienceCreate,
)


@pytest.mark.asyncio
async def test_create_talent(db_session: AsyncSession):
    """Create a new talent record."""
    from app.services.talent_service import TalentService

    svc = TalentService()
    talent = await svc.create_talent(db_session, TalentCreate(
        name="李四",
        employee_id="EMP002",
        department="产品部",
        position="产品经理",
        level="P6",
        email="lisi@test.com",
        phone="13800000002",
        mbti="ENTP",
        performance="B",
        bio="产品专家",
    ))
    assert talent is not None
    assert talent.name == "李四"

    # Verify persisted
    items, total = await svc.list_talents(db_session, page=1, page_size=10)
    assert total >= 1


@pytest.mark.asyncio
async def test_list_talents(db_session: AsyncSession, seed_talent):
    """Get paginated talent list."""
    from app.services.talent_service import TalentService

    svc = TalentService()
    items, total = await svc.list_talents(db_session, page=1, page_size=10)
    assert total == 1
    assert items[0].name == seed_talent.name


@pytest.mark.asyncio
async def test_get_talent_by_id(db_session: AsyncSession, seed_talent):
    """Get talent detail including sub-resources."""
    from app.services.talent_service import TalentService

    svc = TalentService()
    talent = await svc.get_talent(db_session, seed_talent.id)
    assert talent.name == seed_talent.name


@pytest.mark.asyncio
async def test_get_talent_not_found(db_session: AsyncSession):
    """Requesting a non-existent talent raises 404."""
    from app.services.talent_service import TalentService

    svc = TalentService()
    with pytest.raises(Exception) as exc_info:
        await svc.get_talent(db_session, "nonexistent-id")
    assert exc_info.value.status_code == 404


@pytest.mark.asyncio
async def test_update_talent(db_session: AsyncSession, seed_talent):
    """Update talent basic info."""
    from app.services.talent_service import TalentService

    svc = TalentService()
    updated = await svc.update_talent(db_session, seed_talent.id, TalentUpdate(
        name="张三（已更名）",
        department="架构部",
    ))
    assert updated.name == "张三（已更名）"


@pytest.mark.asyncio
async def test_delete_talent(db_session: AsyncSession, seed_talent):
    """Delete a talent."""
    from app.services.talent_service import TalentService

    svc = TalentService()
    await svc.delete_talent(db_session, seed_talent.id)
    with pytest.raises(Exception):
        await svc.get_talent(db_session, seed_talent.id)


@pytest.mark.asyncio
async def test_add_education(db_session: AsyncSession, seed_talent):
    """Add an education record to a talent."""
    from app.services.talent_service import TalentService

    svc = TalentService()
    edu = await svc.add_education(db_session, seed_talent.id, EducationCreate(
        school_name="清华大学",
        degree="硕士",
        major="计算机科学",
        gpa="3.8",
    ))
    assert edu.school_name == "清华大学"
    assert edu.talent_id == seed_talent.id


@pytest.mark.asyncio
async def test_add_work_experience(db_session: AsyncSession, seed_talent):
    """Add a work experience record."""
    from app.services.talent_service import TalentService

    svc = TalentService()
    work = await svc.add_work_experience(db_session, seed_talent.id, WorkExperienceCreate(
        company_name="阿里巴巴",
        position="高级Java工程师",
        description="负责核心系统开发",
    ))
    assert work.company_name == "阿里巴巴"


@pytest.mark.asyncio
async def test_add_project_experience(db_session: AsyncSession, seed_talent):
    """Add a project experience record."""
    from app.services.talent_service import TalentService

    svc = TalentService()
    proj = await svc.add_project_experience(db_session, seed_talent.id, ProjectExperienceCreate(
        project_name="高潜人才分析平台",
        role="技术负责人",
        description="从0到1搭建",
        tech_stack="Python, FastAPI, Vue",
    ))
    assert proj.project_name == "高潜人才分析平台"
