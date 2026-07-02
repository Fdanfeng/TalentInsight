from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user, get_current_admin
from app.models.user import User
from app.schemas.talent import (
    TalentCreate,
    TalentUpdate,
    TalentListResponse,
    TalentDetailResponse,
    EducationCreate,
    EducationUpdate,
    EducationResponse,
    WorkExperienceCreate,
    WorkExperienceUpdate,
    WorkExperienceResponse,
    ProjectExperienceCreate,
    ProjectExperienceUpdate,
    ProjectExperienceResponse,
)
from app.services.talent_service import TalentService

router = APIRouter(prefix="/api/v1/talents", tags=["人才管理"])

talent_service = TalentService()


# ---- Talent CRUD ----

@router.get("", response_model=dict)
async def list_talents(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    department: Optional[str] = None,
    name: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(get_current_admin),
):
    """人才列表 (仅管理员)"""
    items, total = await talent_service.list_talents(
        db, page=page, page_size=page_size, department=department, name=name,
    )
    return {"items": items, "total": total, "page": page, "page_size": page_size}


@router.get("/{talent_id}", response_model=TalentDetailResponse)
async def get_talent(
    talent_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """人才详情"""
    # Admin sees all, users see only their own linked talent
    talent = await talent_service.get_talent(db, talent_id)
    if current_user.role != "admin" and talent.user_id != current_user.id:
        from fastapi import HTTPException
        raise HTTPException(status_code=403, detail="无权查看")
    return talent


@router.post("", response_model=TalentDetailResponse, status_code=201)
async def create_talent(
    data: TalentCreate,
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(get_current_admin),
):
    """创建人才 (仅管理员)"""
    return await talent_service.create_talent(db, data)


@router.put("/{talent_id}", response_model=TalentDetailResponse)
async def update_talent(
    talent_id: str,
    data: TalentUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """更新人才信息"""
    talent = await talent_service.get_talent(db, talent_id)
    if current_user.role != "admin" and talent.user_id != current_user.id:
        from fastapi import HTTPException
        raise HTTPException(status_code=403, detail="无权修改")
    return await talent_service.update_talent(db, talent_id, data)


@router.delete("/{talent_id}", status_code=204)
async def delete_talent(
    talent_id: str,
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(get_current_admin),
):
    """删除人才 (仅管理员)"""
    await talent_service.delete_talent(db, talent_id)


# ---- Education ----

@router.post("/{talent_id}/educations", response_model=EducationResponse, status_code=201)
async def add_education(
    talent_id: str,
    data: EducationCreate,
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(get_current_admin),
):
    return await talent_service.add_education(db, talent_id, data)


@router.put("/{talent_id}/educations/{education_id}", response_model=EducationResponse)
async def update_education(
    talent_id: str,
    education_id: str,
    data: EducationUpdate,
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(get_current_admin),
):
    return await talent_service.update_education(db, talent_id, education_id, data)


@router.delete("/{talent_id}/educations/{education_id}", status_code=204)
async def delete_education(
    talent_id: str,
    education_id: str,
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(get_current_admin),
):
    await talent_service.delete_education(db, talent_id, education_id)


# ---- Work Experience ----

@router.post("/{talent_id}/work-experiences", response_model=WorkExperienceResponse, status_code=201)
async def add_work_experience(
    talent_id: str,
    data: WorkExperienceCreate,
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(get_current_admin),
):
    return await talent_service.add_work_experience(db, talent_id, data)


@router.put("/{talent_id}/work-experiences/{work_id}", response_model=WorkExperienceResponse)
async def update_work_experience(
    talent_id: str,
    work_id: str,
    data: WorkExperienceUpdate,
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(get_current_admin),
):
    return await talent_service.update_work_experience(db, talent_id, work_id, data)


@router.delete("/{talent_id}/work-experiences/{work_id}", status_code=204)
async def delete_work_experience(
    talent_id: str,
    work_id: str,
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(get_current_admin),
):
    await talent_service.delete_work_experience(db, talent_id, work_id)


# ---- Project Experience ----

@router.post("/{talent_id}/project-experiences", response_model=ProjectExperienceResponse, status_code=201)
async def add_project_experience(
    talent_id: str,
    data: ProjectExperienceCreate,
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(get_current_admin),
):
    return await talent_service.add_project_experience(db, talent_id, data)


@router.put("/{talent_id}/project-experiences/{project_id}", response_model=ProjectExperienceResponse)
async def update_project_experience(
    talent_id: str,
    project_id: str,
    data: ProjectExperienceUpdate,
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(get_current_admin),
):
    return await talent_service.update_project_experience(db, talent_id, project_id, data)


@router.delete("/{talent_id}/project-experiences/{project_id}", status_code=204)
async def delete_project_experience(
    talent_id: str,
    project_id: str,
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(get_current_admin),
):
    await talent_service.delete_project_experience(db, talent_id, project_id)
