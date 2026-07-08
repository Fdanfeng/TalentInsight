from typing import Optional, Sequence

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.talent import (
    Talent,
    TalentEducation,
    TalentWorkExperience,
    TalentProjectExperience,
)
from app.repositories.talent_repo import (
    TalentRepository,
    TalentEducationRepository,
    TalentWorkExperienceRepository,
    TalentProjectExperienceRepository,
)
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
    CompletenessOverview,
    DimensionCompleteness,
    TalentCompleteness,
)


class TalentService:
    def __init__(self):
        self.talent_repo = TalentRepository()
        self.edu_repo = TalentEducationRepository()
        self.work_repo = TalentWorkExperienceRepository()
        self.proj_repo = TalentProjectExperienceRepository()

    # ---- Talent CRUD ----

    async def list_talents(
        self,
        db: AsyncSession,
        *,
        page: int = 1,
        page_size: int = 20,
        department: Optional[str] = None,
        name: Optional[str] = None,
    ) -> tuple[list[TalentListResponse], int]:
        offset = (page - 1) * page_size
        items, total = await self.talent_repo.get_all_paginated(
            db,
            offset=offset,
            limit=page_size,
            department=department,
            name=name,
        )
        return [TalentListResponse.model_validate(t) for t in items], total

    async def get_talent(self, db: AsyncSession, talent_id: str) -> TalentDetailResponse:
        talent = await self.talent_repo.get_by_id_with_details(db, talent_id)
        if not talent:
            raise HTTPException(status_code=404, detail="人才不存在")
        return TalentDetailResponse.model_validate(talent)

    async def create_talent(
        self, db: AsyncSession, data: TalentCreate
    ) -> TalentDetailResponse:
        talent = await self.talent_repo.create(db, data.model_dump())
        # Re-fetch with eagerly loaded relationships for the detail response
        talent = await self.talent_repo.get_by_id_with_details(db, talent.id)
        return TalentDetailResponse.model_validate(talent)

    async def update_talent(
        self, db: AsyncSession, talent_id: str, data: TalentUpdate
    ) -> TalentDetailResponse:
        talent = await self.talent_repo.get_by_id_with_details(db, talent_id)
        if not talent:
            raise HTTPException(status_code=404, detail="人才不存在")
        await self.talent_repo.update(
            db, talent, data.model_dump(exclude_unset=True)
        )
        # Re-fetch with eagerly loaded relationships for the detail response
        talent = await self.talent_repo.get_by_id_with_details(db, talent_id)
        return TalentDetailResponse.model_validate(talent)

    async def delete_talent(self, db: AsyncSession, talent_id: str) -> None:
        talent = await self.talent_repo.get_by_id(db, talent_id)
        if not talent:
            raise HTTPException(status_code=404, detail="人才不存在")
        await self.talent_repo.delete(db, talent)

    # ---- Education CRUD ----

    async def add_education(
        self, db: AsyncSession, talent_id: str, data: EducationCreate
    ) -> EducationResponse:
        talent = await self._ensure_talent(db, talent_id)
        edu = await self.edu_repo.create(db, {"talent_id": talent_id, **data.model_dump()})
        return EducationResponse.model_validate(edu)

    async def update_education(
        self, db: AsyncSession, talent_id: str, education_id: str, data: EducationUpdate
    ) -> EducationResponse:
        await self._ensure_talent(db, talent_id)
        edu = await self.edu_repo.get_by_id(db, education_id)
        if not edu or edu.talent_id != talent_id:
            raise HTTPException(status_code=404, detail="教育经历不存在")
        edu = await self.edu_repo.update(db, edu, data.model_dump(exclude_unset=True))
        return EducationResponse.model_validate(edu)

    async def delete_education(
        self, db: AsyncSession, talent_id: str, education_id: str
    ) -> None:
        await self._ensure_talent(db, talent_id)
        edu = await self.edu_repo.get_by_id(db, education_id)
        if not edu or edu.talent_id != talent_id:
            raise HTTPException(status_code=404, detail="教育经历不存在")
        await self.edu_repo.delete(db, edu)

    # ---- Work Experience CRUD ----

    async def add_work_experience(
        self, db: AsyncSession, talent_id: str, data: WorkExperienceCreate
    ) -> WorkExperienceResponse:
        await self._ensure_talent(db, talent_id)
        work = await self.work_repo.create(db, {"talent_id": talent_id, **data.model_dump()})
        return WorkExperienceResponse.model_validate(work)

    async def update_work_experience(
        self, db: AsyncSession, talent_id: str, work_id: str, data: WorkExperienceUpdate
    ) -> WorkExperienceResponse:
        await self._ensure_talent(db, talent_id)
        work = await self.work_repo.get_by_id(db, work_id)
        if not work or work.talent_id != talent_id:
            raise HTTPException(status_code=404, detail="工作经历不存在")
        work = await self.work_repo.update(db, work, data.model_dump(exclude_unset=True))
        return WorkExperienceResponse.model_validate(work)

    async def delete_work_experience(
        self, db: AsyncSession, talent_id: str, work_id: str
    ) -> None:
        await self._ensure_talent(db, talent_id)
        work = await self.work_repo.get_by_id(db, work_id)
        if not work or work.talent_id != talent_id:
            raise HTTPException(status_code=404, detail="工作经历不存在")
        await self.work_repo.delete(db, work)

    # ---- Project Experience CRUD ----

    async def add_project_experience(
        self, db: AsyncSession, talent_id: str, data: ProjectExperienceCreate
    ) -> ProjectExperienceResponse:
        await self._ensure_talent(db, talent_id)
        proj = await self.proj_repo.create(db, {"talent_id": talent_id, **data.model_dump()})
        return ProjectExperienceResponse.model_validate(proj)

    async def update_project_experience(
        self, db: AsyncSession, talent_id: str, project_id: str, data: ProjectExperienceUpdate
    ) -> ProjectExperienceResponse:
        await self._ensure_talent(db, talent_id)
        proj = await self.proj_repo.get_by_id(db, project_id)
        if not proj or proj.talent_id != talent_id:
            raise HTTPException(status_code=404, detail="项目经历不存在")
        proj = await self.proj_repo.update(db, proj, data.model_dump(exclude_unset=True))
        return ProjectExperienceResponse.model_validate(proj)

    async def delete_project_experience(
        self, db: AsyncSession, talent_id: str, project_id: str
    ) -> None:
        await self._ensure_talent(db, talent_id)
        proj = await self.proj_repo.get_by_id(db, project_id)
        if not proj or proj.talent_id != talent_id:
            raise HTTPException(status_code=404, detail="项目经历不存在")
        await self.proj_repo.delete(db, proj)

    # ---- Helpers ----

    async def _ensure_talent(self, db: AsyncSession, talent_id: str) -> Talent:
        talent = await self.talent_repo.get_by_id(db, talent_id)
        if not talent:
            raise HTTPException(status_code=404, detail="人才不存在")
        return talent
