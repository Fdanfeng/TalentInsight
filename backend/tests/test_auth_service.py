"""Tests for AuthService — login, register, profile."""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.auth import LoginRequest, RegisterRequest


@pytest.mark.asyncio
async def test_login_success(db_session: AsyncSession):
    """Login with correct credentials returns a token."""
    from app.services.auth_service import AuthService
    from app.repositories.user_repo import UserRepository
    from app.utils.security import hash_password

    repo = UserRepository()
    await repo.create(db_session, {
        "username": "testuser",
        "email": "test@test.com",
        "password_hash": hash_password("password123"),
        "display_name": "Test User",
        "role": "user",
    })
    await db_session.flush()

    svc = AuthService()
    result = await svc.login(db_session, LoginRequest(username="testuser", password="password123"))
    assert result.access_token is not None
    assert result.user.username == "testuser"


@pytest.mark.asyncio
async def test_login_wrong_password(db_session: AsyncSession):
    """Login with wrong password raises 401."""
    from app.services.auth_service import AuthService
    from app.repositories.user_repo import UserRepository
    from app.utils.security import hash_password

    repo = UserRepository()
    await repo.create(db_session, {
        "username": "testuser",
        "email": "test@test.com",
        "password_hash": hash_password("password123"),
        "display_name": "Test User",
        "role": "user",
    })
    await db_session.flush()

    svc = AuthService()
    with pytest.raises(Exception) as exc_info:
        await svc.login(db_session, LoginRequest(username="testuser", password="wrong"))
    assert exc_info.value.status_code == 401


@pytest.mark.asyncio
async def test_register_duplicate_username(db_session: AsyncSession, seed_admin_user: str):
    """Registering a duplicate username raises 409."""
    from app.services.auth_service import AuthService
    from app.repositories.user_repo import UserRepository
    from app.utils.security import hash_password

    # First create a user directly
    repo = UserRepository()
    await repo.create(db_session, {
        "username": "unique_user",
        "email": "unique@test.com",
        "password_hash": hash_password("pass123"),
        "display_name": "Unique",
        "role": "user",
    })
    await db_session.flush()

    svc = AuthService()
    # Try to register with same username
    with pytest.raises(Exception) as exc_info:
        await svc.register(
            db_session,
            RegisterRequest(
                username="unique_user",
                email="another@test.com",
                password="pass123",
                display_name="Dup",
                role="user",
            ),
        )
    assert exc_info.value.status_code == 409


@pytest.mark.asyncio
async def test_register_success(db_session: AsyncSession, seed_admin_user: str):
    """Register a new user successfully."""
    from app.services.auth_service import AuthService

    svc = AuthService()
    result = await svc.register(
        db_session,
        RegisterRequest(
            username="new_user",
            email="new@test.com",
            password="pass123",
            display_name="New User",
            role="user",
        ),
    )
    assert result.username == "new_user"


@pytest.mark.asyncio
async def test_get_me(db_session: AsyncSession, seed_admin_user: str):
    """get_me returns the current user without password_hash."""
    from app.services.auth_service import AuthService
    from app.repositories.user_repo import UserRepository

    repo = UserRepository()
    user = await repo.get_by_id(db_session, seed_admin_user)

    svc = AuthService()
    result = await svc.get_me(user)
    assert result.username == "admin"
    assert not hasattr(result, "password_hash")
