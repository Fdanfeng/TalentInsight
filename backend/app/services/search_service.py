import math
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.adapters.deepseek_adapter import DeepSeekAdapter
from app.repositories.talent_repo import TalentRepository
from app.repositories.tag_repo import TalentTagRepository
from app.services.score_service import ScoreService


class SearchService:
    def __init__(self):
        self.adapter = DeepSeekAdapter()
        self.talent_repo = TalentRepository()
        self.tt_repo = TalentTagRepository()
        self.score_svc = ScoreService()

    async def _get_talent_tags(self, db: AsyncSession, talent_id: str) -> list[str]:
        """Get tag names for a talent (avoids lazy-load issues)."""
        tts = await self.tt_repo.get_by_talent(db, talent_id)
        return [tt.tag.name for tt in tts if tt.tag]

    async def natural_search(
        self, db: AsyncSession, query: str,
    ) -> list[dict]:
        """Basic keyword search: extract terms and SQL LIKE match."""
        talents, _ = await self.talent_repo.get_all_paginated(
            db, offset=0, limit=50, name=query,
        )
        results = []
        for t in talents:
            tag_names = await self._get_talent_tags(db, t.id)
            results.append({
                "id": t.id, "name": t.name,
                "department": t.department, "position": t.position,
                "performance": t.performance, "level": t.level,
                "tags": tag_names,
            })
        return results

    async def compare(
        self, db: AsyncSession, talent_a_id: str, talent_b_id: str,
    ) -> dict:
        """Generate AI comparison report for two talents."""
        a = await self.talent_repo.get_by_id_with_details(db, talent_a_id)
        b = await self.talent_repo.get_by_id_with_details(db, talent_b_id)

        if not a or not b:
            return {"error": "人才不存在"}

        async def build_profile(talent, tid):
            tag_names = await self._get_talent_tags(db, tid)
            scores = []
            try:
                score_data = await self.score_svc.get_talent_scores(db, tid)
                scores = [{"dim": s.dimension_name, "score": s.score} for s in score_data.scores]
            except: pass
            return {
                "name": talent.name,
                "department": talent.department or "",
                "position": talent.position or "",
                "tags": tag_names,
                "scores": scores,
                "bio": talent.bio or "",
            }

        profile_a = await build_profile(a, talent_a_id)
        profile_b = await build_profile(b, talent_b_id)

        result = await self.adapter.analyze_compare(profile_a, profile_b)
        result["talent_a"] = {"id": a.id, "name": a.name, "profile": profile_a}
        result["talent_b"] = {"id": b.id, "name": b.name, "profile": profile_b}
        return result

    async def find_similar(
        self, db: AsyncSession, talent_id: str, limit: int = 10,
    ) -> list[dict]:
        """Find similar talents based on tag Jaccard + score cosine similarity."""
        source = await self.talent_repo.get_by_id_with_details(db, talent_id)
        if not source:
            return []

        # Get source tags and scores
        source_tts = await self.tt_repo.get_by_talent(db, talent_id)
        source_tag_ids = {tt.tag_id for tt in source_tts}
        source_scores = {}
        try:
            scores = await self.score_svc.get_talent_scores(db, talent_id)
            for s in scores.scores:
                source_scores[s.dimension_key] = s.score
        except: pass

        # Get all other talents
        all_talents, _ = await self.talent_repo.get_all_paginated(db, offset=0, limit=100)
        scored = []
        for t in all_talents:
            if t.id == talent_id:
                continue

            tts = await self.tt_repo.get_by_talent(db, t.id)
            tag_ids = {tt.tag_id for tt in tts}
            tag_names = [tt.tag.name for tt in tts if tt.tag]

            # Jaccard similarity on tags
            if source_tag_ids or tag_ids:
                tag_sim = len(source_tag_ids & tag_ids) / max(1, len(source_tag_ids | tag_ids))
            else:
                tag_sim = 0.0

            # Cosine similarity on scores
            score_sim = 0.0
            try:
                t_scores = await self.score_svc.get_talent_scores(db, t.id)
                if source_scores and t_scores.scores:
                    dot = 0.0; norm_a = 0.0; norm_b = 0.0
                    for s in t_scores.scores:
                        a_val = source_scores.get(s.dimension_key, 0)
                        b_val = s.score
                        dot += a_val * b_val
                        norm_a += a_val ** 2
                        norm_b += b_val ** 2
                    if norm_a > 0 and norm_b > 0:
                        score_sim = dot / (math.sqrt(norm_a) * math.sqrt(norm_b))
            except: pass

            combined = 0.6 * tag_sim + 0.4 * score_sim if (source_tag_ids or source_scores) else 0.0
            if combined > 0.0:
                scored.append({
                    "id": t.id, "name": t.name,
                    "department": t.department, "position": t.position,
                    "performance": t.performance,
                    "tags": tag_names,
                    "similarity": round(combined * 100, 1),
                    "tag_similarity": round(tag_sim * 100, 1),
                    "score_similarity": round(score_sim * 100, 1),
                })

        scored.sort(key=lambda x: x["similarity"], reverse=True)
        return scored[:limit]
