from sqlalchemy import Column, DateTime, ForeignKey, Integer, Numeric, String, Text, UniqueConstraint
from sqlalchemy.orm import relationship
from uuid import uuid4

from app.models.base import Base, TimestampMixin


class ScoreDimension(Base):
    __tablename__ = "score_dimensions"

    id = Column(String(36), primary_key=True)
    name = Column(String(100), nullable=False)         # 战略思维
    key = Column(String(50), unique=True, nullable=False)  # strategic_thinking
    description = Column(Text, nullable=True)
    max_score = Column(Integer, default=100, nullable=False)
    sort_order = Column(Integer, default=0, nullable=False)

    scores = relationship(
        "TalentScore", back_populates="dimension",
        cascade="all, delete-orphan",
    )

    def __repr__(self):
        return f"<ScoreDimension {self.key}>"


class TalentScore(Base):
    __tablename__ = "talent_scores"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid4()))
    talent_id = Column(
        String(36), ForeignKey("talents.id", ondelete="CASCADE"),
        nullable=False, index=True,
    )
    dimension_id = Column(
        String(36), ForeignKey("score_dimensions.id", ondelete="CASCADE"),
        nullable=False, index=True,
    )
    score = Column(Numeric(5, 2), nullable=False)
    score_version = Column(String(50), nullable=True, default="v1")
    computed_at = Column(DateTime, nullable=True)

    __table_args__ = (
        UniqueConstraint(
            "talent_id", "dimension_id", "score_version",
            name="uq_talent_dim_version",
        ),
    )

    dimension = relationship("ScoreDimension", back_populates="scores")
    talent = relationship("Talent")

    def __repr__(self):
        return f"<TalentScore tal={self.talent_id} dim={self.dimension_id} {self.score}>"
