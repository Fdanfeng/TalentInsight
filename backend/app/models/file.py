from sqlalchemy import Column, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from app.models.base import Base, TimestampMixin


class File(Base, TimestampMixin):
    __tablename__ = "files"

    filename = Column(String(500), nullable=False)
    original_name = Column(String(500), nullable=False)
    mime_type = Column(String(100), nullable=True)
    size = Column(Integer, nullable=False)
    storage_path = Column(String(1000), nullable=False)
    uploader_id = Column(
        String(36), ForeignKey("users.id"), nullable=False, index=True,
    )
    talent_id = Column(
        String(36), ForeignKey("talents.id", ondelete="SET NULL"),
        nullable=True, index=True,
    )
    file_type = Column(
        String(50), nullable=True, default="other",
    )  # "resume" | "evaluation" | "other"

    uploader = relationship("User")
    talent = relationship("Talent")

    def __repr__(self):
        return f"<File {self.original_name}>"
