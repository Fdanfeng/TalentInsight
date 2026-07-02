import os
import uuid
from pathlib import Path
from typing import Optional

from fastapi import HTTPException, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.repositories.file_repo import FileRepository
from app.schemas.file import FileResponse, FileListResponse

UPLOAD_DIR = Path(__file__).resolve().parent.parent.parent / "uploads"


class FileService:
    def __init__(self):
        self.file_repo = FileRepository()

    async def upload(
        self,
        db: AsyncSession,
        uploader_id: str,
        file: UploadFile,
        talent_id: Optional[str] = None,
        file_type: Optional[str] = None,
    ) -> FileResponse:
        # Read file content
        content = await file.read()
        size = len(content)

        # Generate storage key
        ext = Path(file.filename).suffix if file.filename else ""
        storage_key = f"{uuid.uuid4().hex}{ext}"

        # Save to disk (MinIO would be used in production)
        os.makedirs(UPLOAD_DIR, exist_ok=True)
        storage_path = UPLOAD_DIR / storage_key
        with open(storage_path, "wb") as f:
            f.write(content)

        # Create file record
        file_record = await self.file_repo.create(db, {
            "filename": storage_key,
            "original_name": file.filename or "unknown",
            "mime_type": file.content_type,
            "size": size,
            "storage_path": str(storage_path),
            "uploader_id": uploader_id,
            "talent_id": talent_id,
            "file_type": file_type or "other",
        })

        return FileResponse.model_validate(file_record)

    async def list_files(
        self,
        db: AsyncSession,
        *,
        page: int = 1,
        page_size: int = 20,
        talent_id: Optional[str] = None,
    ) -> FileListResponse:
        offset = (page - 1) * page_size
        items, total = await self.file_repo.get_paginated(
            db, offset=offset, limit=page_size, talent_id=talent_id,
        )
        return FileListResponse(
            items=[FileResponse.model_validate(f) for f in items],
            total=total,
            page=page,
            page_size=page_size,
        )

    async def get_file(self, db: AsyncSession, file_id: str) -> FileResponse:
        record = await self.file_repo.get_by_id(db, file_id)
        if not record:
            raise HTTPException(status_code=404, detail="文件不存在")
        return FileResponse.model_validate(record)

    async def get_download_path(self, db: AsyncSession, file_id: str) -> tuple:
        record = await self.file_repo.get_by_id(db, file_id)
        if not record:
            raise HTTPException(status_code=404, detail="文件不存在")
        file_path = Path(record.storage_path)
        if not file_path.exists():
            raise HTTPException(status_code=404, detail="文件已被删除")
        return record, file_path

    async def delete_file(self, db: AsyncSession, file_id: str, user_id: str) -> None:
        record = await self.file_repo.get_by_id(db, file_id)
        if not record:
            raise HTTPException(status_code=404, detail="文件不存在")

        # Permission check
        if record.uploader_id != user_id:
            # Allow admins to delete (checked in router)
            raise HTTPException(status_code=403, detail="无权删除此文件")

        # Delete from disk
        file_path = Path(record.storage_path)
        if file_path.exists():
            file_path.unlink()

        await self.file_repo.delete(db, record)

    async def get_talent_files(
        self, db: AsyncSession, talent_id: str
    ) -> list[FileResponse]:
        items = await self.file_repo.get_by_talent(db, talent_id)
        return [FileResponse.model_validate(f) for f in items]
