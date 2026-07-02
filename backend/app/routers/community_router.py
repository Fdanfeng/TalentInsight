from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_admin
from app.models.user import User
from app.schemas.community import (
    CommunityCreate, CommunityUpdate, CommunityResponse,
    CommunityDetailResponse, CommunityMemberResponse,
    AddMembersRequest,
)
from app.services.community_service import CommunityService

router = APIRouter(prefix="/api/v1/communities", tags=["社区管理"])

community_service = CommunityService()


@router.get("", response_model=list[CommunityResponse])
async def list_communities(
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(get_current_admin),
):
    """社区列表"""
    return await community_service.list_communities(db)


@router.post("", response_model=CommunityResponse, status_code=201)
async def create_community(
    data: CommunityCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_admin),
):
    """创建社区"""
    return await community_service.create_community(db, current_user.id, data)


@router.get("/{community_id}", response_model=CommunityDetailResponse)
async def get_community(
    community_id: str,
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(get_current_admin),
):
    """社区详情 (含成员列表)"""
    return await community_service.get_community(db, community_id)


@router.put("/{community_id}", response_model=CommunityResponse)
async def update_community(
    community_id: str,
    data: CommunityUpdate,
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(get_current_admin),
):
    """修改社区 (含准入规则)"""
    return await community_service.update_community(db, community_id, data)


@router.delete("/{community_id}", status_code=204)
async def delete_community(
    community_id: str,
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(get_current_admin),
):
    """删除社区"""
    await community_service.delete_community(db, community_id)


@router.get("/{community_id}/members", response_model=list[CommunityMemberResponse])
async def list_members(
    community_id: str,
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(get_current_admin),
):
    """社区成员列表"""
    return await community_service.list_members(db, community_id)


@router.post("/{community_id}/members", response_model=list[CommunityMemberResponse])
async def add_members(
    community_id: str,
    data: AddMembersRequest,
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(get_current_admin),
):
    """手动添加成员"""
    return await community_service.add_members(db, community_id, data)


@router.delete("/{community_id}/members/{talent_id}", status_code=204)
async def remove_member(
    community_id: str,
    talent_id: str,
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(get_current_admin),
):
    """移除成员"""
    await community_service.remove_member(db, community_id, talent_id)


@router.post("/{community_id}/match", response_model=dict)
async def match_talents(
    community_id: str,
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(get_current_admin),
):
    """触发准入规则匹配"""
    return await community_service.match_talents(db, community_id)
