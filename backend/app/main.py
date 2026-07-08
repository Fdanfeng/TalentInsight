from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routers import (
    auth_router,
    talent_router,
    tag_router,
    notification_router,
    file_router,
    community_router,
    score_router,
    intent_router,
    search_router,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup — ensure all tables exist
    from app.database import engine
    from app.models.base import Base
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    # Shutdown


app = FastAPI(
    title=settings.APP_NAME,
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# Exception handler (must be outermost — added first)
from app.middleware.exception_middleware import ExceptionMiddleware
app.add_middleware(ExceptionMiddleware)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8080", "http://127.0.0.1:8080", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(auth_router.router)
app.include_router(talent_router.router)
app.include_router(tag_router.router)
app.include_router(notification_router.router)
app.include_router(file_router.router)
app.include_router(community_router.router)
app.include_router(score_router.router)
app.include_router(intent_router.router)
app.include_router(search_router.router)


@app.get("/health")
async def health_check():
    return {"status": "ok", "service": settings.APP_NAME}
