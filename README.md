# TalentInsight — 高潜力人才挖掘系统

AI 驱动的企业人才管理平台，通过自然语言交互完成人才信息管理、搜索对比、社区管理等功能。

## 技术栈

| 层级 | 技术 |
|------|------|
| 后端框架 | FastAPI (Python 3.11+) |
| 数据库 | PostgreSQL 15 + SQLAlchemy 2.0 async |
| 前端框架 | Vue 2 + Vue Router + Vuex |
| CSS | Tailwind CSS |
| 认证 | JWT (python-jose) |
| 缓存/消息 | Redis 7 |
| 异步任务 | Celery + Celery Beat |
| 文件存储 | MinIO (S3 兼容) |
| 图表 | Apache ECharts 5 |
| AI 服务 | DeepSeek / Dify / NL2SQL (Phase 2+) |

## 快速启动

### 环境要求
- Python 3.11+
- Node.js 18+
- PostgreSQL 15+
- Redis 7+
- Docker & Docker Compose (推荐)

### Docker Compose 启动 (推荐)
```bash
docker-compose up -d
```

### 本地开发

#### 1. 后端
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# 复制环境变量
cp .env.example .env

# 初始化数据库 (种子数据含管理员账号)
python -m app.seed

# 启动 API 服务
uvicorn app.main:app --reload --port 8000
```

#### 2. 前端
```bash
cd frontend
npm install
npm run serve
```

#### 3. 访问
- 前端: http://localhost:8080
- API 文档: http://localhost:8000/docs
- 管理员账号: `admin` / `admin123`

## 项目结构

```
TalentInsight/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI 入口
│   │   ├── config.py            # 配置管理
│   │   ├── database.py          # 数据库连接
│   │   ├── dependencies.py      # 依赖注入
│   │   ├── routers/             # API 路由层
│   │   ├── services/            # 业务逻辑层
│   │   ├── adapters/            # 外部服务适配器
│   │   ├── models/              # SQLAlchemy 数据模型
│   │   ├── schemas/             # Pydantic Schema
│   │   ├── repositories/        # Repository 模式
│   │   ├── middleware/          # 中间件
│   │   ├── tasks/               # Celery 任务
│   │   └── utils/               # 工具函数
│   └── migrations/              # Alembic 迁移
├── frontend/
│   └── src/
│       ├── pages/               # 页面组件
│       ├── components/          # 通用组件
│       ├── services/            # API 调用层
│       ├── store/               # Vuex 状态管理
│       └── router/              # Vue Router
└── docs/                        # 项目文档
```

## 开发阶段

- [x] Phase 1 — MVP 基础能力: 项目脚手架 + 认证 + 人才 CRUD
- [ ] Phase 2 — 核心智能能力: AI 搜索 + 评分 + 标签计算
- [ ] Phase 3 — 扩展与完善: 社区管理 + 全面优化
