"""Shared test fixtures for TalentInsight backend tests.

Uses an in-memory SQLite database for isolated, fast test runs.
"""

import asyncio
import uuid
from typing import AsyncGenerator

import pytest
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker

from app.main import app
from app.models.base import Base
from app.dependencies import get_db

# In-memory SQLite for test isolation
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

test_engine = create_async_engine(TEST_DATABASE_URL, echo=False)
TestSessionLocal = async_sessionmaker(test_engine, class_=AsyncSession, expire_on_commit=False)


@pytest.fixture(autouse=True)
async def setup_db() -> AsyncGenerator[None, None]:
    """Create all tables before each test, drop after."""
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    """Provide a fresh database session for a single test."""
    async with TestSessionLocal() as session:
        yield session
        await session.rollback()


@pytest.fixture
def override_get_db(db_session: AsyncSession):
    """Override the get_db dependency with the test session."""

    async def _override():
        yield db_session

    app.dependency_overrides[get_db] = _override
    yield
    app.dependency_overrides.clear()


@pytest.fixture
async def client(override_get_db) -> AsyncGenerator[AsyncClient, None]:
    """Async HTTP test client pointing at the FastAPI app."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


# ── Helper factories ──────────────────────────────────────────────


@pytest.fixture
def admin_token() -> str:
    """Return a hard-coded admin JWT for authorized requests.

    The token payload is: {"sub": "admin-id", "role": "admin"}
    """
    from app.utils.security import create_access_token
    return create_access_token(data={"sub": "00000000-0000-0000-0000-000000000001", "role": "admin"})


@pytest.fixture
def user_token() -> str:
    """Return a hard-coded user JWT for non-admin requests."""
    from app.utils.security import create_access_token
    return create_access_token(data={"sub": "00000000-0000-0000-0000-000000000002", "role": "user"})


@pytest.fixture
async def seed_admin_user(db_session: AsyncSession) -> str:
    """Insert an admin user and return its id."""
    from app.models.user import User
    from app.utils.security import hash_password
    uid = str(uuid.uuid4())
    user = User(
        id=uid,
        username="admin",
        email="admin@test.com",
        password_hash=hash_password("admin123"),
        display_name="Admin",
        role="admin",
        is_active=True,
    )
    db_session.add(user)
    await db_session.flush()
    return uid


@pytest.fixture
async def seed_talent(db_session: AsyncSession, seed_admin_user: str):
    """Insert a sample talent and return it."""
    from app.models.talent import Talent
    tid = str(uuid.uuid4())
    talent = Talent(
        id=tid,
        user_id=seed_admin_user,
        name="张三",
        employee_id="EMP001",
        department="技术部",
        position="高级工程师",
        level="P7",
        email="zhangsan@test.com",
        phone="13800000001",
        mbti="INTJ",
        performance="A",
        bio="一个优秀的工程师",
    )
    db_session.add(talent)
    await db_session.flush()
    return talent
