from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class AccessRuleCondition(BaseModel):
    type: str  # "tag_has" | "tag_not_has" | "score_gte" | "score_lte" | "department_eq"
    value: str


class AccessRule(BaseModel):
    logic: str = "AND"  # "AND" | "OR"
    conditions: list[AccessRuleCondition] = []


class CommunityCreate(BaseModel):
    name: str = Field(..., max_length=200)
    description: Optional[str] = None
    access_rule: Optional[dict] = None
    match_enabled: bool = True


class CommunityUpdate(BaseModel):
    name: Optional[str] = Field(None, max_length=200)
    description: Optional[str] = None
    access_rule: Optional[dict] = None
    match_enabled: Optional[bool] = None


class CommunityMemberResponse(BaseModel):
    id: str
    talent_id: str
    talent_name: str = ""
    talent_department: Optional[str] = None
    talent_position: Optional[str] = None
    talent_performance: Optional[str] = None
    joined_at: datetime
    join_reason: str

    class Config:
        from_attributes = True


class CommunityResponse(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    access_rule: Optional[dict] = None
    match_enabled: bool
    created_by: str
    member_count: int = 0
    avg_score: float = 0.0
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class CommunityDetailResponse(CommunityResponse):
    members: list[CommunityMemberResponse] = []


class AddMembersRequest(BaseModel):
    talent_ids: list[str] = Field(..., min_length=1)
