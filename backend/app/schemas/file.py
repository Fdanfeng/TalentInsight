from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class FileResponse(BaseModel):
    id: str
    filename: str
    original_name: str
    mime_type: Optional[str] = None
    size: int
    file_type: Optional[str] = None
    talent_id: Optional[str] = None
    uploader_id: str
    created_at: datetime

    class Config:
        from_attributes = True


class FileListResponse(BaseModel):
    items: list[FileResponse]
    total: int
    page: int
    page_size: int
