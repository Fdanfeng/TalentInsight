from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_admin
from app.models.user import User
from app.services.search_service import SearchService

router = APIRouter(prefix="/api/v1/search", tags=["人才搜索"])

search_service = SearchService()


class NaturalSearchRequest(BaseModel):
    query: str = Field(..., min_length=1)


class CompareRequest(BaseModel):
    talent_a_id: str
    talent_b_id: str


@router.post("/natural")
async def natural_search(
    request: NaturalSearchRequest,
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(get_current_admin),
):
    """自然语言人才搜索"""
    results = await search_service.natural_search(db, request.query)
    return {"total": len(results), "items": results}


@router.post("/compare")
async def compare_talents(
    request: CompareRequest,
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(get_current_admin),
):
    """人才对比 (AI分析)"""
    return await search_service.compare(db, request.talent_a_id, request.talent_b_id)


@router.post("/similar/{talent_id}")
async def similar_talents(
    talent_id: str,
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(get_current_admin),
):
    """相似人才推荐"""
    results = await search_service.find_similar(db, talent_id)
    return {"total": len(results), "items": results}
