"""Tests for CommunityService — CRUD, members, matching."""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.community import CommunityCreate, CommunityUpdate, AddMembersRequest


@pytest.mark.asyncio
async def test_create_community(db_session: AsyncSession):
    """Create a community."""
    from app.services.community_service import CommunityService

    svc = CommunityService()
    c = await svc.create_community(db_session, "fake-user-id", CommunityCreate(
        name="产品精英",
        description="产品方向人才",
        access_rule={"logic": "AND", "conditions": []},
        match_enabled=True,
    ))
    assert c.name == "产品精英"


@pytest.mark.asyncio
async def test_list_communities(db_session: AsyncSession):
    """List all communities."""
    from app.services.community_service import CommunityService

    svc = CommunityService()
    await svc.create_community(db_session, "uid", CommunityCreate(
        name="高潜技术人才",
        access_rule={"logic": "AND", "conditions": []},
    ))
    items = await svc.list_communities(db_session)
    assert len(items) == 1
    assert items[0].name == "高潜技术人才"


@pytest.mark.asyncio
async def test_get_community_detail(db_session: AsyncSession):
    """Get community detail by id."""
    from app.services.community_service import CommunityService

    svc = CommunityService()
    c = await svc.create_community(db_session, "uid", CommunityCreate(
        name="测试社区",
        access_rule={"logic": "AND", "conditions": []},
    ))
    detail = await svc.get_community(db_session, c.id)
    assert detail.name == "测试社区"


@pytest.mark.asyncio
async def test_update_community(db_session: AsyncSession):
    """Update community info."""
    from app.services.community_service import CommunityService

    svc = CommunityService()
    c = await svc.create_community(db_session, "uid", CommunityCreate(
        name="原始名称",
        access_rule={"logic": "AND", "conditions": []},
    ))
    updated = await svc.update_community(db_session, c.id, CommunityUpdate(
        name="已更新名称",
    ))
    assert updated.name == "已更新名称"


@pytest.mark.asyncio
async def test_delete_community(db_session: AsyncSession):
    """Delete a community."""
    from app.services.community_service import CommunityService

    svc = CommunityService()
    c = await svc.create_community(db_session, "uid", CommunityCreate(
        name="待删除", access_rule={"logic": "AND", "conditions": []},
    ))
    await svc.delete_community(db_session, c.id)
    with pytest.raises(Exception):
        await svc.get_community(db_session, c.id)


@pytest.mark.asyncio
async def test_add_members(db_session: AsyncSession, seed_talent):
    """Add members to a community."""
    from app.services.community_service import CommunityService

    svc = CommunityService()
    c = await svc.create_community(db_session, "uid", CommunityCreate(
        name="社区A", access_rule={"logic": "AND", "conditions": []},
    ))
    result = await svc.add_members(db_session, c.id, AddMembersRequest(talent_ids=[seed_talent.id]))
    assert len(result) == 1
    assert result[0].talent_id == seed_talent.id


@pytest.mark.asyncio
async def test_remove_member(db_session: AsyncSession, seed_talent):
    """Remove a member from a community."""
    from app.services.community_service import CommunityService

    svc = CommunityService()
    c = await svc.create_community(db_session, "uid", CommunityCreate(
        name="社区B", access_rule={"logic": "AND", "conditions": []},
    ))
    await svc.add_members(db_session, c.id, AddMembersRequest(talent_ids=[seed_talent.id]))
    await svc.remove_member(db_session, c.id, seed_talent.id)

    members = await svc.list_members(db_session, c.id)
    assert len(members) == 0


@pytest.mark.asyncio
async def test_match_talents(db_session: AsyncSession, seed_talent):
    """Auto-match talents to community based on access rules."""
    from app.services.community_service import CommunityService

    svc = CommunityService()
    c = await svc.create_community(db_session, "uid", CommunityCreate(
        name="技术社区",
        access_rule={
            "logic": "AND",
            "conditions": [
                {"type": "department_eq", "value": "技术部"},
            ],
        },
        match_enabled=True,
    ))
    result = await svc.match_talents(db_session, c.id)
    assert result["matched_count"] == 1
    assert result["added_count"] == 1
