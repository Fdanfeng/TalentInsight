from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


# ---- TagDimension ----

class TagDimensionBase(BaseModel):
    name: str = Field(..., max_length=100)
    description: Optional[str] = None
    sort_order: int = 0


class TagDimensionCreate(TagDimensionBase):
    pass


class TagDimensionUpdate(BaseModel):
    name: Optional[str] = Field(None, max_length=100)
    description: Optional[str] = None
    sort_order: Optional[int] = None


class TagDimensionResponse(TagDimensionBase):
    id: str
    created_at: datetime
    updated_at: datetime
    tag_count: int = 0

    class Config:
        from_attributes = True


# ---- Tag ----

class TagBase(BaseModel):
    name: str = Field(..., max_length=100)
    description: Optional[str] = None
    sort_order: int = 0


class TagCreate(TagBase):
    dimension_id: str


class TagUpdate(BaseModel):
    name: Optional[str] = Field(None, max_length=100)
    description: Optional[str] = None
    sort_order: Optional[int] = None


class TagResponse(TagBase):
    id: str
    dimension_id: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ---- TalentTag ----

class TalentTagAssignRequest(BaseModel):
    tag_ids: list[str] = Field(..., min_length=1)


class TalentTagResponse(BaseModel):
    id: str
    talent_id: str
    tag_id: str
    source: str
    confidence: Optional[float] = None
    created_at: datetime
    tag: Optional[TagResponse] = None

    class Config:
        from_attributes = True


# ---- Stats ----

class TagStatsItem(BaseModel):
    tag_id: str
    tag_name: str
    dimension_name: str
    talent_count: int


class TagStatsResponse(BaseModel):
    total_tags: int
    total_dimensions: int
    total_assignments: int
    tags: list[TagStatsItem]
