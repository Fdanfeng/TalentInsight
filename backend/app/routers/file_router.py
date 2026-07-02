from typing import Optional

from fastapi import APIRouter, Depends, File, Form, Query, UploadFile
from fastapi.responses import FileResponse as FastAPIFileResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.file import FileResponse, FileListResponse
from app.services.file_service import FileService

router = APIRouter(prefix="/api/v1/files", tags=["文件管理"])

file_service = FileService()


@router.post("/upload", response_model=FileResponse, status_code=201)
async def upload_file(
    file: UploadFile = File(...),
    talent_id: Optional[str] = Form(None),
    file_type: Optional[str] = Form(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """上传文件 (管理员/普通用户均可)"""
    return await file_service.upload(
        db, current_user.id, file, talent_id=talent_id, file_type=file_type,
    )


@router.get("", response_model=FileListResponse)
async def list_files(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    talent_id: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    """文件列表"""
    return await file_service.list_files(
        db, page=page, page_size=page_size, talent_id=talent_id,
    )


@router.get("/talents/{talent_id}", response_model=list[FileResponse])
async def talent_files(
    talent_id: str,
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    """获取某人才的关联文件"""
    return await file_service.get_talent_files(db, talent_id)


@router.get("/{file_id}/download")
async def download_file(
    file_id: str,
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    """下载文件"""
    record, file_path = await file_service.get_download_path(db, file_id)
    return FastAPIFileResponse(
        path=str(file_path),
        filename=record.original_name,
        media_type=record.mime_type or "application/octet-stream",
    )


@router.delete("/{file_id}", status_code=204)
async def delete_file(
    file_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """删除文件"""
    await file_service.delete_file(db, file_id, current_user.id)
