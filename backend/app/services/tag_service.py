from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.tag_repo import (
    TagDimensionRepository,
    TagRepository,
    TalentTagRepository,
)
from app.repositories.talent_repo import TalentRepository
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
    TagStatsItem,
)


class TagService:
    def __init__(self):
        self.dim_repo = TagDimensionRepository()
        self.tag_repo = TagRepository()
        self.tt_repo = TalentTagRepository()
        self.talent_repo = TalentRepository()

    # ---- Dimensions ----

    async def list_dimensions(self, db: AsyncSession) -> list[TagDimensionResponse]:
        dims = await self.dim_repo.get_all_ordered(db)
        result = []
        for d in dims:
            tags = await self.tag_repo.get_by_dimension(db, d.id)
            resp = TagDimensionResponse(
                id=d.id,
                name=d.name,
                description=d.description,
                sort_order=d.sort_order,
                created_at=d.created_at,
                updated_at=d.updated_at,
                tag_count=len(tags),
            )
            result.append(resp)
        return result

    async def get_dimension(
        self, db: AsyncSession, dim_id: str
    ) -> TagDimensionResponse:
        dim = await self.dim_repo.get_by_id(db, dim_id)
        if not dim:
            raise HTTPException(status_code=404, detail="标签维度不存在")
        tags = await self.tag_repo.get_by_dimension(db, dim.id)
        return TagDimensionResponse(
            id=dim.id,
            name=dim.name,
            description=dim.description,
            sort_order=dim.sort_order,
            created_at=dim.created_at,
            updated_at=dim.updated_at,
            tag_count=len(tags),
        )

    async def create_dimension(
        self, db: AsyncSession, data: TagDimensionCreate
    ) -> TagDimensionResponse:
        existing = await self.dim_repo.get_by_name(db, data.name)
        if existing:
            raise HTTPException(status_code=409, detail="维度名称已存在")
        dim = await self.dim_repo.create(db, data.model_dump())
        return TagDimensionResponse(
            id=dim.id, name=dim.name, description=dim.description,
            sort_order=dim.sort_order,
            created_at=dim.created_at, updated_at=dim.updated_at,
            tag_count=0,
        )

    async def update_dimension(
        self, db: AsyncSession, dim_id: str, data: TagDimensionUpdate
    ) -> TagDimensionResponse:
        dim = await self.dim_repo.get_by_id(db, dim_id)
        if not dim:
            raise HTTPException(status_code=404, detail="标签维度不存在")
        dim = await self.dim_repo.update(db, dim, data.model_dump(exclude_unset=True))
        tags = await self.tag_repo.get_by_dimension(db, dim.id)
        return TagDimensionResponse(
            id=dim.id, name=dim.name, description=dim.description,
            sort_order=dim.sort_order,
            created_at=dim.created_at, updated_at=dim.updated_at,
            tag_count=len(tags),
        )

    async def delete_dimension(self, db: AsyncSession, dim_id: str) -> None:
        dim = await self.dim_repo.get_by_id(db, dim_id)
        if not dim:
            raise HTTPException(status_code=404, detail="标签维度不存在")
        await self.dim_repo.delete(db, dim)

    # ---- Tags ----

    async def list_tags(
        self, db: AsyncSession, dimension_id: str
    ) -> list[TagResponse]:
        await self._ensure_dimension(db, dimension_id)
        tags = await self.tag_repo.get_by_dimension(db, dimension_id)
        return [TagResponse.model_validate(t) for t in tags]

    async def create_tag(
        self, db: AsyncSession, dimension_id: str, data: TagCreate
    ) -> TagResponse:
        await self._ensure_dimension(db, dimension_id)
        existing = await self.tag_repo.get_by_dimension_and_name(
            db, dimension_id, data.name
        )
        if existing:
            raise HTTPException(status_code=409, detail="该维度下标签名已存在")
        tag = await self.tag_repo.create(db, {
            "dimension_id": dimension_id,
            "name": data.name,
            "description": data.description,
            "sort_order": data.sort_order,
        })
        return TagResponse.model_validate(tag)

    async def update_tag(
        self, db: AsyncSession, tag_id: str, data: TagUpdate
    ) -> TagResponse:
        tag = await self.tag_repo.get_by_id(db, tag_id)
        if not tag:
            raise HTTPException(status_code=404, detail="标签不存在")
        tag = await self.tag_repo.update(db, tag, data.model_dump(exclude_unset=True))
        return TagResponse.model_validate(tag)

    async def delete_tag(self, db: AsyncSession, tag_id: str) -> None:
        tag = await self.tag_repo.get_by_id(db, tag_id)
        if not tag:
            raise HTTPException(status_code=404, detail="标签不存在")
        await self.tag_repo.delete(db, tag)

    # ---- Talent Tags ----

    async def get_talent_tags(
        self, db: AsyncSession, talent_id: str
    ) -> list[TalentTagResponse]:
        await self._ensure_talent(db, talent_id)
        tts = await self.tt_repo.get_by_talent(db, talent_id)
        return [
            TalentTagResponse(
                id=tt.id, talent_id=tt.talent_id, tag_id=tt.tag_id,
                source=tt.source, confidence=tt.confidence,
                created_at=tt.created_at,
                tag=TagResponse.model_validate(tt.tag) if tt.tag else None,
            )
            for tt in tts
        ]

    async def assign_tags(
        self, db: AsyncSession, talent_id: str, data: TalentTagAssignRequest
    ) -> list[TalentTagResponse]:
        await self._ensure_talent(db, talent_id)
        assigned = []
        for tag_id in data.tag_ids:
            existing = await self.tt_repo.get_by_talent_and_tag(db, talent_id, tag_id)
            if not existing:
                tag = await self.tag_repo.get_by_id(db, tag_id)
                if not tag:
                    continue  # skip invalid tag_ids
                tt = await self.tt_repo.create(db, {
                    "talent_id": talent_id,
                    "tag_id": tag_id,
                    "source": "manual",
                })
                assigned.append(tt)
        # Return full list after assignment
        return await self.get_talent_tags(db, talent_id)

    async def remove_talent_tag(
        self, db: AsyncSession, talent_id: str, tag_id: str
    ) -> None:
        tt = await self.tt_repo.get_by_talent_and_tag(db, talent_id, tag_id)
        if not tt:
            raise HTTPException(status_code=404, detail="该人才未标记此标签")
        await self.tt_repo.delete(db, tt)

    # ---- Stats ----

    async def get_stats(self, db: AsyncSession) -> TagStatsResponse:
        stats_rows = await self.tt_repo.get_tag_usage_stats(db)
        dims = await self.dim_repo.get_all_ordered(db)
        total_assignments = sum(row[3] for row in stats_rows)

        tag_items = [
            TagStatsItem(
                tag_id=row[0],
                tag_name=row[1],
                dimension_name=row[2],
                talent_count=row[3],
            )
            for row in stats_rows
        ]
        all_tags = await self.tag_repo.get_all(db, offset=0, limit=10000)
        return TagStatsResponse(
            total_tags=len(all_tags),
            total_dimensions=len(dims),
            total_assignments=total_assignments,
            tags=tag_items,
        )

    # ---- Helpers ----

    async def _ensure_dimension(self, db: AsyncSession, dim_id: str):
        dim = await self.dim_repo.get_by_id(db, dim_id)
        if not dim:
            raise HTTPException(status_code=404, detail="标签维度不存在")
        return dim

    async def _ensure_talent(self, db: AsyncSession, talent_id: str):
        talent = await self.talent_repo.get_by_id(db, talent_id)
        if not talent:
            raise HTTPException(status_code=404, detail="人才不存在")
        return talent
