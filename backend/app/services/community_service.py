from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.community_repo import CommunityRepository, CommunityMemberRepository
from app.repositories.talent_repo import TalentRepository
from app.repositories.tag_repo import TalentTagRepository
from app.schemas.community import (
    CommunityCreate, CommunityUpdate, CommunityResponse,
    CommunityDetailResponse, CommunityMemberResponse,
    AddMembersRequest,
)


class CommunityService:
    def __init__(self):
        self.comm_repo = CommunityRepository()
        self.member_repo = CommunityMemberRepository()
        self.talent_repo = TalentRepository()
        self.tt_repo = TalentTagRepository()

    # ---- Community CRUD ----

    async def list_communities(
        self, db: AsyncSession,
    ) -> list[CommunityResponse]:
        comms = await self.comm_repo.get_all_ordered(db)
        result = []
        for c in comms:
            count = await self.member_repo.get_member_count(db, c.id)
            result.append(self._to_response(c, count))
        return result

    async def get_community(
        self, db: AsyncSession, community_id: str,
    ) -> CommunityDetailResponse:
        c = await self.comm_repo.get_with_members(db, community_id)
        if not c:
            raise HTTPException(status_code=404, detail="社区不存在")
        members = [
            CommunityMemberResponse(
                id=m.id, talent_id=m.talent_id,
                talent_name=m.talent.name if m.talent else "",
                talent_department=m.talent.department if m.talent else None,
                talent_position=m.talent.position if m.talent else None,
                talent_performance=m.talent.performance if m.talent else None,
                joined_at=m.joined_at, join_reason=m.join_reason,
            )
            for m in c.members
        ]
        return CommunityDetailResponse(
            id=c.id, name=c.name, description=c.description,
            access_rule=c.access_rule, match_enabled=c.match_enabled,
            created_by=c.created_by,
            member_count=len(members), avg_score=0.0,
            created_at=c.created_at, updated_at=c.updated_at,
            members=members,
        )

    async def create_community(
        self, db: AsyncSession, user_id: str, data: CommunityCreate,
    ) -> CommunityResponse:
        c = await self.comm_repo.create(db, {
            "name": data.name,
            "description": data.description,
            "access_rule": data.access_rule or {},
            "match_enabled": data.match_enabled,
            "created_by": user_id,
        })
        return self._to_response(c, 0)

    async def update_community(
        self, db: AsyncSession, community_id: str, data: CommunityUpdate,
    ) -> CommunityResponse:
        c = await self.comm_repo.get_by_id(db, community_id)
        if not c:
            raise HTTPException(status_code=404, detail="社区不存在")
        c = await self.comm_repo.update(
            db, c, data.model_dump(exclude_unset=True),
        )
        count = await self.member_repo.get_member_count(db, c.id)
        return self._to_response(c, count)

    async def delete_community(
        self, db: AsyncSession, community_id: str,
    ) -> None:
        c = await self.comm_repo.get_by_id(db, community_id)
        if not c:
            raise HTTPException(status_code=404, detail="社区不存在")
        await self.comm_repo.delete(db, c)

    # ---- Members ----

    async def list_members(
        self, db: AsyncSession, community_id: str,
    ) -> list[CommunityMemberResponse]:
        await self._ensure_community(db, community_id)
        members = await self.member_repo.get_by_community(db, community_id)
        return [
            CommunityMemberResponse(
                id=m.id, talent_id=m.talent_id,
                talent_name=m.talent.name if m.talent else "",
                talent_department=m.talent.department if m.talent else None,
                talent_position=m.talent.position if m.talent else None,
                talent_performance=m.talent.performance if m.talent else None,
                joined_at=m.joined_at, join_reason=m.join_reason,
            )
            for m in members
        ]

    async def add_members(
        self, db: AsyncSession, community_id: str, data: AddMembersRequest,
    ) -> list[CommunityMemberResponse]:
        await self._ensure_community(db, community_id)
        await self.member_repo.bulk_add(db, community_id, data.talent_ids, "manual")
        return await self.list_members(db, community_id)

    async def remove_member(
        self, db: AsyncSession, community_id: str, talent_id: str,
    ) -> None:
        m = await self.member_repo.get_by_community_and_talent(
            db, community_id, talent_id,
        )
        if not m:
            raise HTTPException(status_code=404, detail="该成员不在社区中")
        await self.member_repo.delete(db, m)

    # ---- Match ----

    async def match_talents(
        self, db: AsyncSession, community_id: str,
    ) -> dict:
        c = await self.comm_repo.get_by_id(db, community_id)
        if not c:
            raise HTTPException(status_code=404, detail="社区不存在")

        rule = c.access_rule or {}
        conditions = rule.get("conditions", [])
        logic = rule.get("logic", "AND")

        if not conditions:
            raise HTTPException(status_code=400, detail="社区未设置准入规则")

        # Get all talents
        all_talents = await self.talent_repo.get_all(db, offset=0, limit=10000)
        matched = []

        for talent in all_talents:
            results = []
            for cond in conditions:
                results.append(await self._check_condition(db, talent, cond))

            if logic == "AND":
                passed = all(results)
            else:  # OR
                passed = any(results)

            if passed:
                matched.append(talent.id)

        # Auto-add matched talents
        added = await self.member_repo.bulk_add(db, community_id, matched, "auto_match")
        await db.flush()
        return {
            "matched_count": len(matched),
            "added_count": len(added),
            "already_members": len(matched) - len(added),
            "talent_ids": matched,
        }

    async def _check_condition(self, db, talent, cond: dict) -> bool:
        ctype = cond.get("type", "")
        value = cond.get("value", "")

        if ctype in ("tag_has", "tag_not_has"):
            # Use the tag repo to get tag names (avoids lazy load)
            from app.repositories.tag_repo import TagRepository
            tag_repo = TagRepository()
            tts = await self.tt_repo.get_by_talent(db, talent.id)
            tag_ids = [tt.tag_id for tt in tts]
            tag_names = []
            for tid in tag_ids:
                tag = await tag_repo.get_by_id(db, tid)
                if tag:
                    tag_names.append(tag.name)
            result = value in tag_names
            return result if ctype == "tag_has" else not result

        elif ctype == "department_eq":
            return talent.department == value

        elif ctype == "performance_eq":
            return talent.performance == value

        return False

    # ---- Helpers ----

    def _to_response(self, c, member_count: int) -> CommunityResponse:
        return CommunityResponse(
            id=c.id, name=c.name, description=c.description,
            access_rule=c.access_rule, match_enabled=c.match_enabled,
            created_by=c.created_by,
            member_count=member_count, avg_score=0.0,
            created_at=c.created_at, updated_at=c.updated_at,
        )

    async def _ensure_community(self, db, community_id):
        c = await self.comm_repo.get_by_id(db, community_id)
        if not c:
            raise HTTPException(status_code=404, detail="社区不存在")
        return c
