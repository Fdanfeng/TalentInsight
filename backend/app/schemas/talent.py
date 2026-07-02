from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, Field


# ---------- Sub-resource Schemas ----------

class EducationBase(BaseModel):
    school_name: str = Field(..., max_length=300)
    degree: Optional[str] = Field(None, max_length=100)
    major: Optional[str] = Field(None, max_length=300)
    gpa: Optional[str] = Field(None, max_length=20)
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    description: Optional[str] = None
    sort_order: int = 0


class EducationCreate(EducationBase):
    pass


class EducationUpdate(BaseModel):
    school_name: Optional[str] = Field(None, max_length=300)
    degree: Optional[str] = Field(None, max_length=100)
    major: Optional[str] = Field(None, max_length=300)
    gpa: Optional[str] = Field(None, max_length=20)
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    description: Optional[str] = None
    sort_order: Optional[int] = None


class EducationResponse(EducationBase):
    id: str
    talent_id: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class WorkExperienceBase(BaseModel):
    company_name: str = Field(..., max_length=300)
    position: Optional[str] = Field(None, max_length=200)
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    description: Optional[str] = None
    achievements: Optional[str] = None
    sort_order: int = 0


class WorkExperienceCreate(WorkExperienceBase):
    pass


class WorkExperienceUpdate(BaseModel):
    company_name: Optional[str] = Field(None, max_length=300)
    position: Optional[str] = Field(None, max_length=200)
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    description: Optional[str] = None
    achievements: Optional[str] = None
    sort_order: Optional[int] = None


class WorkExperienceResponse(WorkExperienceBase):
    id: str
    talent_id: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ProjectExperienceBase(BaseModel):
    project_name: str = Field(..., max_length=300)
    role: Optional[str] = Field(None, max_length=200)
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    description: Optional[str] = None
    tech_stack: Optional[str] = None
    sort_order: int = 0


class ProjectExperienceCreate(ProjectExperienceBase):
    pass


class ProjectExperienceUpdate(BaseModel):
    project_name: Optional[str] = Field(None, max_length=300)
    role: Optional[str] = Field(None, max_length=200)
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    description: Optional[str] = None
    tech_stack: Optional[str] = None
    sort_order: Optional[int] = None


class ProjectExperienceResponse(ProjectExperienceBase):
    id: str
    talent_id: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ---------- Talent Schemas ----------

class TalentBase(BaseModel):
    name: str = Field(..., max_length=100)
    employee_id: Optional[str] = Field(None, max_length=50)
    department: Optional[str] = Field(None, max_length=200)
    position: Optional[str] = Field(None, max_length=200)
    level: Optional[str] = Field(None, max_length=50)
    joined_at: Optional[date] = None
    email: Optional[str] = Field(None, max_length=255)
    phone: Optional[str] = Field(None, max_length=50)
    mbti: Optional[str] = Field(None, max_length=10)
    performance: Optional[str] = Field(None, max_length=10)
    bio: Optional[str] = None


class TalentCreate(TalentBase):
    pass


class TalentUpdate(BaseModel):
    name: Optional[str] = Field(None, max_length=100)
    employee_id: Optional[str] = Field(None, max_length=50)
    department: Optional[str] = Field(None, max_length=200)
    position: Optional[str] = Field(None, max_length=200)
    level: Optional[str] = Field(None, max_length=50)
    joined_at: Optional[date] = None
    email: Optional[str] = Field(None, max_length=255)
    phone: Optional[str] = Field(None, max_length=50)
    mbti: Optional[str] = Field(None, max_length=10)
    performance: Optional[str] = Field(None, max_length=10)
    bio: Optional[str] = None


class TalentListResponse(TalentBase):
    id: str
    user_id: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TalentDetailResponse(TalentBase):
    id: str
    user_id: Optional[str] = None
    educations: list[EducationResponse] = []
    work_experiences: list[WorkExperienceResponse] = []
    project_experiences: list[ProjectExperienceResponse] = []
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class CompletenessOverview(BaseModel):
    total_talents: int
    overall_score: float
    dimensions: list["DimensionCompleteness"]


class DimensionCompleteness(BaseModel):
    name: str
    completeness: float
    filled_count: int
    total_count: int


class TalentCompleteness(BaseModel):
    talent_id: str
    talent_name: str
    overall_score: float
    dimensions: list[DimensionCompleteness]
