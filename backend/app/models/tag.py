from sqlalchemy import Column, Float, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import relationship

from app.models.base import Base, TimestampMixin


class TagDimension(Base, TimestampMixin):
    __tablename__ = "tag_dimensions"

    name = Column(String(100), nullable=False, unique=True, index=True)
    description = Column(Text, nullable=True)
    sort_order = Column(Integer, default=0, nullable=False)

    tags = relationship(
        "Tag", back_populates="dimension",
        cascade="all, delete-orphan", order_by="Tag.sort_order",
    )

    def __repr__(self):
        return f"<TagDimension {self.name}>"


class Tag(Base, TimestampMixin):
    __tablename__ = "tags"

    dimension_id = Column(
        String(36), ForeignKey("tag_dimensions.id", ondelete="CASCADE"),
        nullable=False, index=True,
    )
    name = Column(String(100), nullable=False, index=True)
    description = Column(Text, nullable=True)
    sort_order = Column(Integer, default=0, nullable=False)

    __table_args__ = (
        UniqueConstraint("dimension_id", "name", name="uq_tag_dimension_name"),
    )

    dimension = relationship("TagDimension", back_populates="tags")
    talent_tags = relationship(
        "TalentTag", back_populates="tag",
        cascade="all, delete-orphan",
    )

    def __repr__(self):
        return f"<Tag {self.name}>"


class TalentTag(Base, TimestampMixin):
    __tablename__ = "talent_tags"

    talent_id = Column(
        String(36), ForeignKey("talents.id", ondelete="CASCADE"),
        nullable=False, index=True,
    )
    tag_id = Column(
        String(36), ForeignKey("tags.id", ondelete="CASCADE"),
        nullable=False, index=True,
    )
    source = Column(String(20), nullable=False, default="manual")  # "manual" or "auto"
    confidence = Column(Float, nullable=True)  # 0.0 - 1.0, only for auto

    __table_args__ = (
        UniqueConstraint("talent_id", "tag_id", name="uq_talent_tag"),
    )

    talent = relationship("Talent", back_populates="tags")
    tag = relationship("Tag", back_populates="talent_tags")

    def __repr__(self):
        return f"<TalentTag talent={self.talent_id} tag={self.tag_id}>"
