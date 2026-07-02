from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.repositories.user_repo import UserRepository
from app.schemas.auth import (
    LoginRequest,
    RegisterRequest,
    LoginResponse,
    UserResponse,
    UpdateProfileRequest,
)
from app.utils.security import (
    create_access_token,
    hash_password,
    verify_password,
)


class AuthService:
    def __init__(self):
        self.user_repo = UserRepository()

    async def login(
        self, db: AsyncSession, request: LoginRequest
    ) -> LoginResponse:
        user = await self.user_repo.get_by_username(db, request.username)
        if not user or not verify_password(request.password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="用户名或密码错误",
            )
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="用户已被禁用",
            )

        token = create_access_token(data={"sub": user.id, "role": user.role})
        return LoginResponse(
            access_token=token,
            user=UserResponse.model_validate(user),
        )

    async def register(
        self, db: AsyncSession, request: RegisterRequest
    ) -> UserResponse:
        existing = await self.user_repo.get_by_username(db, request.username)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="用户名已存在",
            )
        email_existing = await self.user_repo.get_by_email(db, request.email)
        if email_existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="邮箱已被注册",
            )

        user = await self.user_repo.create(db, {
            "username": request.username,
            "email": request.email,
            "password_hash": hash_password(request.password),
            "display_name": request.display_name,
            "role": request.role,
        })
        return UserResponse.model_validate(user)

    async def get_me(self, current_user: User) -> UserResponse:
        return UserResponse.model_validate(current_user)

    async def update_me(
        self, db: AsyncSession, current_user: User, request: UpdateProfileRequest
    ) -> UserResponse:
        update_data = request.model_dump(exclude_unset=True)
        if "password" in update_data and update_data["password"]:
            update_data["password_hash"] = hash_password(update_data.pop("password"))

        user = await self.user_repo.update(db, current_user, update_data)
        return UserResponse.model_validate(user)
