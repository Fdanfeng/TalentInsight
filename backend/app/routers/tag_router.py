from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user, get_current_admin
from app.models.user import User
from app.schemas.tag import (
    TagDimensionCreate,
    TagDimensionUpdate,
    TagDimensionResponse,
    TagCreate,
    TagUpdate,
    TagResponse,
    TalentTagAssignRequest,
    TalentTagResponse,
    TagStatsResponse,
)
from app.services.tag_service import TagService

router = APIRouter(prefix="/api/v1/tags", tags=["标签管理"])

tag_service = TagService()


# ---- Dimensions ----

@router.get("/dimensions", response_model=list[TagDimensionResponse])
async def list_dimensions(
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    """获取所有标签维度列表"""
    return await tag_service.list_dimensions(db)


@router.post("/dimensions", response_model=TagDimensionResponse, status_code=201)
async def create_dimension(
    data: TagDimensionCreate,
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(get_current_admin),
):
    """创建标签维度 (仅管理员)"""
    return await tag_service.create_dimension(db, data)


@router.get("/dimensions/{dim_id}", response_model=TagDimensionResponse)
async def get_dimension(
    dim_id: str,
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    """获取标签维度详情"""
    return await tag_service.get_dimension(db, dim_id)


@router.put("/dimensions/{dim_id}", response_model=TagDimensionResponse)
async def update_dimension(
    dim_id: str,
    data: TagDimensionUpdate,
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(get_current_admin),
):
    """修改标签维度 (仅管理员)"""
    return await tag_service.update_dimension(db, dim_id, data)


@router.delete("/dimensions/{dim_id}", status_code=204)
async def delete_dimension(
    dim_id: str,
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(get_current_admin),
):
    """删除标签维度及其下属所有标签 (仅管理员)"""
    await tag_service.delete_dimension(db, dim_id)


# ---- Tags ----

@router.get("/dimensions/{dim_id}/tags", response_model=list[TagResponse])
async def list_tags(
    dim_id: str,
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    """获取某维度下的标签列表"""
    return await tag_service.list_tags(db, dim_id)


@router.post("/dimensions/{dim_id}/tags", response_model=TagResponse, status_code=201)
async def create_tag(
    dim_id: str,
    data: TagCreate,
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(get_current_admin),
):
    """在维度下创建标签 (仅管理员)"""
    return await tag_service.create_tag(db, dim_id, data)


@router.put("/{tag_id}", response_model=TagResponse)
async def update_tag(
    tag_id: str,
    data: TagUpdate,
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(get_current_admin),
):
    """修改标签 (仅管理员)"""
    return await tag_service.update_tag(db, tag_id, data)


@router.delete("/{tag_id}", status_code=204)
async def delete_tag(
    tag_id: str,
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(get_current_admin),
):
    """删除标签 (仅管理员)"""
    await tag_service.delete_tag(db, tag_id)


# ---- Talent Tags ----

@router.get("/talents/{talent_id}", response_model=list[TalentTagResponse])
async def get_talent_tags(
    talent_id: str,
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    """获取某人才的标签列表"""
    return await tag_service.get_talent_tags(db, talent_id)


@router.post("/talents/{talent_id}", response_model=list[TalentTagResponse], status_code=201)
async def assign_talent_tags(
    talent_id: str,
    data: TalentTagAssignRequest,
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(get_current_admin),
):
    """为人才批量打标签 (仅管理员)"""
    return await tag_service.assign_tags(db, talent_id, data)


@router.delete("/talents/{talent_id}/tags/{tag_id}", status_code=204)
async def remove_talent_tag(
    talent_id: str,
    tag_id: str,
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(get_current_admin),
):
    """移除人才的某个标签 (仅管理员)"""
    await tag_service.remove_talent_tag(db, talent_id, tag_id)


# ---- Stats ----

@router.get("/stats", response_model=TagStatsResponse)
async def get_tag_stats(
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    """获取标签使用统计"""
    return await tag_service.get_stats(db)
