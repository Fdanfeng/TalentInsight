"""
Seed script — creates an admin user and sample talent data.
Run after initial migration:
    cd backend && python -m app.seed
"""
import asyncio
import uuid
from datetime import date

from app.database import AsyncSessionLocal
from app.models.base import Base
from app.database import engine
from app.models.user import User
from app.models.talent import (
    Talent,
    TalentEducation,
    TalentWorkExperience,
    TalentProjectExperience,
)
from app.utils.security import hash_password


async def seed():
    # Create tables (for local dev without alembic)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncSessionLocal() as db:
        # Check if admin exists
        from sqlalchemy import select
        result = await db.execute(select(User).where(User.username == "admin"))
        if result.scalar_one_or_none():
            print("Seed data already exists, skipping...")
            return

        # Create admin user
        admin = User(
            username="admin",
            email="admin@talentinsight.com",
            password_hash=hash_password("admin123"),
            display_name="系统管理员",
            role="admin",
            is_active=True,
        )
        db.add(admin)

        # Create regular user
        user = User(
            username="zhangsan",
            email="zhangsan@example.com",
            password_hash=hash_password("123456"),
            display_name="张三",
            role="user",
            is_active=True,
        )
        db.add(user)
        await db.flush()

        # Create sample talents
        talents_data = [
            {
                "name": "李耀",
                "employee_id": "EMP001",
                "department": "技术研发部",
                "position": "高级工程师",
                "level": "T8",
                "joined_at": date(2022, 5, 10),
                "email": "liyao@example.com",
                "phone": "13800001001",
                "mbti": "INTJ",
                "performance": "A+",
                "bio": "清华大学计算机科学与技术硕士，研究方向大模型应用开发与机器学习。独立开发基于DeepSeek的智能航空票务助手、基于Netty的即时通讯系统。字节跳动实习期间优化推荐排序规则，人均支付订单数增长1.25%。",
            },
            {
                "name": "周子航",
                "employee_id": "EMP002",
                "department": "产品开发部",
                "position": "高级经理",
                "level": "T9",
                "joined_at": date(2020, 3, 15),
                "email": "zhouzh@example.com",
                "phone": "13800001002",
                "mbti": "ENTJ",
                "performance": "A+",
                "bio": "10年产品管理经验，主导过3个从0到1的核心产品线。擅长战略规划和跨部门协作，在数字化转型方面有丰富经验。",
            },
            {
                "name": "林静悦",
                "employee_id": "EMP003",
                "department": "研发部",
                "position": "资深专家",
                "level": "T7",
                "joined_at": date(2021, 7, 1),
                "email": "linjy@example.com",
                "phone": "13800001003",
                "mbti": "ISFJ",
                "performance": "A",
                "bio": "浙江大学软件工程硕士，专注后端架构设计和高并发系统优化。主导过多个核心业务系统的技术升级，团队绩效稳定性表现突出。",
            },
            {
                "name": "陈思雨",
                "employee_id": "EMP004",
                "department": "用户体验部",
                "position": "产品经理",
                "level": "T6",
                "joined_at": date(2023, 1, 5),
                "email": "chensy@example.com",
                "phone": "13800001004",
                "mbti": "ENFP",
                "performance": "A+",
                "bio": "伦敦艺术大学交互设计硕士，擅长用户研究和产品体验设计。主导的App改版项目用户满意度提升40%。",
            },
            {
                "name": "赵明轩",
                "employee_id": "EMP005",
                "department": "技术研发部",
                "position": "高级工程师",
                "level": "T7",
                "joined_at": date(2021, 9, 20),
                "email": "zhaomx@example.com",
                "phone": "13800001005",
                "mbti": "ISTP",
                "performance": "A",
                "bio": "全栈开发工程师，精通React/Vue/Node.js/Python，有丰富的架构设计和技术创新经验。",
            },
        ]

        talent_list = []
        for tdata in talents_data:
            talent = Talent(**tdata)
            db.add(talent)
            await db.flush()
            talent_list.append(talent)

            # Add education for 李耀
            if tdata["name"] == "李耀":
                db.add(TalentEducation(
                    talent_id=talent.id,
                    school_name="清华大学",
                    degree="硕士",
                    major="计算机科学与技术",
                    gpa="3.52/4.0",
                    start_date=date(2021, 9, 1),
                    end_date=date(2024, 6, 30),
                    description="研究方向: 大模型应用开发; 机器学习",
                    sort_order=0,
                ))
                db.add(TalentEducation(
                    talent_id=talent.id,
                    school_name="武汉理工大学",
                    degree="本科",
                    major="软件工程",
                    gpa="4.39/5.0",
                    start_date=date(2017, 9, 1),
                    end_date=date(2021, 6, 30),
                    description="英语六级: 535",
                    sort_order=1,
                ))

            # Add work experience
            if tdata["name"] == "李耀":
                db.add(TalentWorkExperience(
                    talent_id=talent.id,
                    company_name="字节跳动",
                    position="软件开发实习生",
                    start_date=date(2025, 2, 1),
                    end_date=date(2025, 6, 30),
                    description='加入抖音商城导购业务研发团队，负责"猜你喜欢"模块的后端开发',
                    achievements="优化推荐理由排序规则，人均支付订单数增长1.25%；标签平台架构升级迁移，接口响应速度提升6.2%",
                    sort_order=0,
                ))

            # Add project experiences for 李耀
            if tdata["name"] == "李耀":
                db.add(TalentProjectExperience(
                    talent_id=talent.id,
                    project_name="基于DeepSeek的智能航空票务助手",
                    role="独立开发",
                    start_date=date(2025, 1, 1),
                    end_date=date(2025, 5, 31),
                    description="在本地部署DeepSeek大模型，使用SpringAI框架将业务系统接入DeepSeek大模型，实现支持用户以对话方式进行订票、退票、问答等操作的智能航空票务助手。",
                    tech_stack="DeepSeek, SpringAI, RAG, MCP协议, ChatMemory",
                    sort_order=0,
                ))
                db.add(TalentProjectExperience(
                    talent_id=talent.id,
                    project_name="基于Netty的即时通讯系统",
                    role="独立开发",
                    start_date=date(2024, 2, 1),
                    end_date=date(2024, 10, 31),
                    description="设计并实现了实时发送和接收消息、多端数据同步、敏感词检测等功能。",
                    tech_stack="Netty, TCP/IP, Redis, ConcurrentHashMap, DFA算法",
                    sort_order=1,
                ))

        await db.commit()
        print(f"Seed complete: created admin user + {len(talents_data)} sample talents")

        # ---- Seed Tag System ----
        from app.models.tag import TagDimension, Tag, TalentTag

        # Create dimensions
        dims_data = [
            {"name": "编程能力", "description": "编程语言和技术栈的掌握程度", "sort_order": 0},
            {"name": "业务能力", "description": "行业业务知识和分析能力", "sort_order": 1},
            {"name": "重大项目经历", "description": "参与或主导的重大项目", "sort_order": 2},
            {"name": "团队管理", "description": "团队建设和管理能力", "sort_order": 3},
            {"name": "学历背景", "description": "教育背景和学术成就", "sort_order": 4},
        ]
        dims = {}
        for ddata in dims_data:
            dim = TagDimension(**ddata)
            db.add(dim)
            dims[ddata["name"]] = dim
        await db.flush()

        # Create tags under each dimension
        tags_data = [
            ("编程能力", "JAVA", "需在过往项目中独立负责Java项目的开发与维护，具备JVM调优经验者优先"),
            ("编程能力", "C++", "需在过往项目中独立负责C++项目的开发与维护"),
            ("编程能力", "Python", "需在过往项目中独立负责Python项目的开发与维护"),
            ("编程能力", "Go", "具备Go语言项目开发经验"),
            ("业务能力", "电力市场", "能够独立完成电力市场调研和分析报告"),
            ("业务能力", "二次设备", "能够独立设计和开发二次设备相关系统"),
            ("重大项目经历", "国家级项目", "参与过国家级科研或工程项目，获得国家级奖励"),
            ("重大项目经历", "省级项目", "参与过省级项目，获得省级奖励"),
            ("重大项目经历", "公司级项目", "能够独立管理公司级项目，确保项目按计划进行"),
            ("团队管理", "团队建设", "能够组建和管理高效团队"),
            ("团队管理", "绩效管理", "能够制定和执行绩效管理制度"),
            ("团队管理", "人才培养", "能够识别和培养团队中的高潜人才"),
            ("团队管理", "冲突管理", "能够有效处理团队内部冲突"),
            ("学历背景", "985院校", "毕业于985工程院校"),
            ("学历背景", "211院校", "毕业于211工程院校"),
            ("学历背景", "海外留学", "具有海外留学经历"),
        ]
        tag_objs = {}
        for dim_name, tag_name, desc in tags_data:
            tag = Tag(dimension_id=dims[dim_name].id, name=tag_name, description=desc, sort_order=0)
            db.add(tag)
            tag_objs[tag_name] = tag
        await db.flush()

        # Assign tags to 李耀
        liyao = talent_list[0] if talent_list else None
        if liyao:
            for tag_name in ["JAVA", "Python", "国家级项目", "985院校"]:
                tt = TalentTag(talent_id=liyao.id, tag_id=tag_objs[tag_name].id, source="manual")
                db.add(tt)

        # Assign tags to 周子航
        if len(talent_list) > 1:
            zhou = talent_list[1]
            for tag_name in ["省级项目", "团队建设", "绩效管理"]:
                tt = TalentTag(talent_id=zhou.id, tag_id=tag_objs[tag_name].id, source="manual")
                db.add(tt)

        await db.commit()
        print(f"Seed tags: {len(dims)} dimensions, {len(tags_data)} tags")

        # ---- Seed Score Dimensions ----
        from app.models.score import ScoreDimension, TalentScore
        score_dims_data = [
            {"id": str(uuid.uuid4()), "name": "战略思维", "key": "strategic_thinking", "description": "能够从全局视角思考问题，制定长期战略规划", "max_score": 100, "sort_order": 0},
            {"id": str(uuid.uuid4()), "name": "领导力", "key": "leadership", "description": "能够带领团队达成目标，激励和发展团队成员", "max_score": 100, "sort_order": 1},
            {"id": str(uuid.uuid4()), "name": "创新能力", "key": "innovation", "description": "能够提出新颖的解决方案，推动技术和业务创新", "max_score": 100, "sort_order": 2},
            {"id": str(uuid.uuid4()), "name": "执行能力", "key": "execution", "description": "能够高效地将计划转化为行动，确保目标的实现", "max_score": 100, "sort_order": 3},
            {"id": str(uuid.uuid4()), "name": "学习能力", "key": "learning", "description": "能够快速学习和掌握新知识、新技能", "max_score": 100, "sort_order": 4},
            {"id": str(uuid.uuid4()), "name": "团队协作", "key": "teamwork", "description": "能够与他人高效协作，营造积极的工作氛围", "max_score": 100, "sort_order": 5},
        ]
        score_dims = {}
        for sd in score_dims_data:
            dim = ScoreDimension(**sd)
            db.add(dim)
            score_dims[sd["key"]] = dim
        await db.flush()

        # Seed scores for 李耀 (talent_list[0])
        version = "2026-06-15_v1"
        liyao_scores = {
            "strategic_thinking": 95, "leadership": 88, "innovation": 98,
            "execution": 92, "learning": 96, "teamwork": 85,
        }
        for key, val in liyao_scores.items():
            ts = TalentScore(
                talent_id=talent_list[0].id, dimension_id=score_dims[key].id,
                score=val, score_version=version,
            )
            db.add(ts)

        # Seed scores for 周子航 (talent_list[1])
        zhou_scores = {
            "strategic_thinking": 98, "leadership": 96, "innovation": 90,
            "execution": 94, "learning": 88, "teamwork": 92,
        }
        for key, val in zhou_scores.items():
            ts = TalentScore(
                talent_id=talent_list[1].id, dimension_id=score_dims[key].id,
                score=val, score_version=version,
            )
            db.add(ts)
        print(f"Seed scores: {len(score_dims_data)} dimensions, scores for 李耀+周子航")

        # ---- Seed Communities ----
        from app.models.community import Community, CommunityMember
        communities_data = [
            {
                "name": "未来技术骨干",
                "description": "聚焦AI算法、云原生、工业互联网等关键技术序列的高潜员工。",
                "access_rule": {
                    "logic": "AND",
                    "conditions": [
                        {"type": "tag_has", "value": "Python"},
                        {"type": "department_eq", "value": "技术研发部"},
                    ]
                },
                "match_enabled": True,
            },
            {
                "name": "高潜项目经理梯队",
                "description": "覆盖各事业部核心交付项目负责人，用于关键项目快速补位。",
                "access_rule": {
                    "logic": "AND",
                    "conditions": [
                        {"type": "tag_has", "value": "绩效管理"},
                    ]
                },
                "match_enabled": True,
            },
        ]
        for cdata in communities_data:
            c = Community(created_by=admin.id, **cdata)
            db.add(c)
            await db.flush()
            # Add 李耀 to first community, 周子航 to second
            if cdata["name"] == "未来技术骨干":
                db.add(CommunityMember(community_id=c.id, talent_id=talent_list[0].id, join_reason="auto_match"))
            elif cdata["name"] == "高潜项目经理梯队":
                db.add(CommunityMember(community_id=c.id, talent_id=talent_list[1].id, join_reason="auto_match"))
        print(f"Seed communities: {len(communities_data)} communities")

        await db.commit()


if __name__ == "__main__":
    asyncio.run(seed())
