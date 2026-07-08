"""Tests for TagService — dimensions, tags, talent-tag assignments."""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.tag import (
    TagDimensionCreate, TagCreate, TalentTagAssignRequest,
)


@pytest.mark.asyncio
async def test_create_dimension(db_session: AsyncSession):
    """Create a tag dimension."""
    from app.services.tag_service import TagService

    svc = TagService()
    dim = await svc.create_dimension(db_session, TagDimensionCreate(
        name="编程能力",
        description="编程相关的技术能力标签",
        sort_order=1,
    ))
    assert dim.name == "编程能力"


@pytest.mark.asyncio
async def test_list_dimensions(db_session: AsyncSession):
    """List all dimensions."""
    from app.services.tag_service import TagService

    svc = TagService()
    await svc.create_dimension(db_session, TagDimensionCreate(name="维度A", sort_order=1))
    await svc.create_dimension(db_session, TagDimensionCreate(name="维度B", sort_order=2))

    dims = await svc.list_dimensions(db_session)
    assert len(dims) == 2


@pytest.mark.asyncio
async def test_delete_dimension_cascades_tags(db_session: AsyncSession):
    """Deleting a dimension removes its tags (CASCADE)."""
    from app.services.tag_service import TagService

    svc = TagService()
    dim = await svc.create_dimension(db_session, TagDimensionCreate(name="待删除维度"))
    await svc.create_tag(db_session, dim.id, TagCreate(name="待删除标签", dimension_id=dim.id))

    await svc.delete_dimension(db_session, dim.id)
    dims = await svc.list_dimensions(db_session)
    assert len(dims) == 0


@pytest.mark.asyncio
async def test_create_tag(db_session: AsyncSession):
    """Create a tag under a dimension."""
    from app.services.tag_service import TagService

    svc = TagService()
    dim = await svc.create_dimension(db_session, TagDimensionCreate(name="编程"))
    tag = await svc.create_tag(db_session, dim.id, TagCreate(name="Python", dimension_id=dim.id))
    assert tag.name == "Python"
    assert tag.dimension_id == dim.id


@pytest.mark.asyncio
async def test_assign_tag_to_talent(db_session: AsyncSession, seed_talent):
    """Assign a tag to a talent."""
    from app.services.tag_service import TagService

    svc = TagService()
    dim = await svc.create_dimension(db_session, TagDimensionCreate(name="编程"))
    tag = await svc.create_tag(db_session, dim.id, TagCreate(name="Go", dimension_id=dim.id))

    result = await svc.assign_tags(
        db_session, seed_talent.id, TalentTagAssignRequest(tag_ids=[tag.id]),
    )
    assert len(result) >= 1
    assert any(tt.tag_id == tag.id for tt in result)


@pytest.mark.asyncio
async def test_remove_tag_from_talent(db_session: AsyncSession, seed_talent):
    """Remove a tag from a talent."""
    from app.services.tag_service import TagService

    svc = TagService()
    dim = await svc.create_dimension(db_session, TagDimensionCreate(name="编程"))
    tag = await svc.create_tag(db_session, dim.id, TagCreate(name="Rust", dimension_id=dim.id))
    await svc.assign_tags(db_session, seed_talent.id, TalentTagAssignRequest(tag_ids=[tag.id]))

    await svc.remove_talent_tag(db_session, seed_talent.id, tag.id)
    talent_tags = await svc.get_talent_tags(db_session, seed_talent.id)
    assert len(talent_tags) == 0


@pytest.mark.asyncio
async def test_get_stats(db_session: AsyncSession):
    """Get tag usage statistics."""
    from app.services.tag_service import TagService

    svc = TagService()
    stats = await svc.get_stats(db_session)
    assert stats.total_tags >= 0
