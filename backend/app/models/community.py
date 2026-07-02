from sqlalchemy import Boolean, Column, DateTime, ForeignKey, JSON, String, Text, UniqueConstraint, func
from sqlalchemy.orm import relationship

from app.models.base import Base, TimestampMixin


class Community(Base, TimestampMixin):
    __tablename__ = "communities"

    name = Column(String(200), nullable=False, index=True)
    description = Column(Text, nullable=True)
    access_rule = Column(JSON, default={}, nullable=True)
    match_enabled = Column(Boolean, default=True, nullable=False)
    created_by = Column(
        String(36), ForeignKey("users.id"), nullable=False, index=True,
    )

    creator = relationship("User")
    members = relationship(
        "CommunityMember", back_populates="community",
        cascade="all, delete-orphan",
    )

    def __repr__(self):
        return f"<Community {self.name}>"


class CommunityMember(Base, TimestampMixin):
    __tablename__ = "community_members"

    community_id = Column(
        String(36), ForeignKey("communities.id", ondelete="CASCADE"),
        nullable=False, index=True,
    )
    talent_id = Column(
        String(36), ForeignKey("talents.id", ondelete="CASCADE"),
        nullable=False, index=True,
    )
    joined_at = Column(DateTime, server_default=func.now(), nullable=False)
    join_reason = Column(String(20), default="manual", nullable=False)

    __table_args__ = (
        UniqueConstraint("community_id", "talent_id", name="uq_community_talent"),
    )

    community = relationship("Community", back_populates="members")
    talent = relationship("Talent")

    def __repr__(self):
        return f"<CommunityMember com={self.community_id} tal={self.talent_id}>"
