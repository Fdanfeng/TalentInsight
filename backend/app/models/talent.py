from sqlalchemy import Column, Date, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from app.models.base import Base, TimestampMixin


class Talent(Base, TimestampMixin):
    __tablename__ = "talents"

    user_id = Column(String, ForeignKey("users.id"), nullable=True, index=True)
    name = Column(String(100), nullable=False, index=True)
    employee_id = Column(String(50), unique=True, nullable=True)
    department = Column(String(200), nullable=True)
    position = Column(String(200), nullable=True)
    level = Column(String(50), nullable=True)
    joined_at = Column(Date, nullable=True)
    email = Column(String(255), nullable=True)
    phone = Column(String(50), nullable=True)
    mbti = Column(String(10), nullable=True)
    performance = Column(String(10), nullable=True)  # A+/A/B/C
    bio = Column(Text, nullable=True)

    # Relationships
    educations = relationship(
        "TalentEducation", back_populates="talent",
        cascade="all, delete-orphan", order_by="TalentEducation.sort_order"
    )
    work_experiences = relationship(
        "TalentWorkExperience", back_populates="talent",
        cascade="all, delete-orphan", order_by="TalentWorkExperience.sort_order"
    )
    project_experiences = relationship(
        "TalentProjectExperience", back_populates="talent",
        cascade="all, delete-orphan", order_by="TalentProjectExperience.sort_order"
    )
    tags = relationship(
        "TalentTag", back_populates="talent",
        cascade="all, delete-orphan",
    )

    def __repr__(self):
        return f"<Talent {self.name}>"


class TalentEducation(Base, TimestampMixin):
    __tablename__ = "talent_educations"

    talent_id = Column(String, ForeignKey("talents.id", ondelete="CASCADE"), nullable=False, index=True)
    school_name = Column(String(300), nullable=False)
    degree = Column(String(100), nullable=True)  # 本科/硕士/博士
    major = Column(String(300), nullable=True)
    gpa = Column(String(20), nullable=True)
    start_date = Column(Date, nullable=True)
    end_date = Column(Date, nullable=True)
    description = Column(Text, nullable=True)
    sort_order = Column(Integer, default=0, nullable=False)

    talent = relationship("Talent", back_populates="educations")

    def __repr__(self):
        return f"<TalentEducation {self.school_name}>"


class TalentWorkExperience(Base, TimestampMixin):
    __tablename__ = "talent_work_experiences"

    talent_id = Column(String, ForeignKey("talents.id", ondelete="CASCADE"), nullable=False, index=True)
    company_name = Column(String(300), nullable=False)
    position = Column(String(200), nullable=True)
    start_date = Column(Date, nullable=True)
    end_date = Column(Date, nullable=True)
    description = Column(Text, nullable=True)
    achievements = Column(Text, nullable=True)
    sort_order = Column(Integer, default=0, nullable=False)

    talent = relationship("Talent", back_populates="work_experiences")

    def __repr__(self):
        return f"<TalentWorkExperience {self.company_name}>"


class TalentProjectExperience(Base, TimestampMixin):
    __tablename__ = "talent_project_experiences"

    talent_id = Column(String, ForeignKey("talents.id", ondelete="CASCADE"), nullable=False, index=True)
    project_name = Column(String(300), nullable=False)
    role = Column(String(200), nullable=True)
    start_date = Column(Date, nullable=True)
    end_date = Column(Date, nullable=True)
    description = Column(Text, nullable=True)
    tech_stack = Column(Text, nullable=True)
    sort_order = Column(Integer, default=0, nullable=False)

    talent = relationship("Talent", back_populates="project_experiences")

    def __repr__(self):
        return f"<TalentProjectExperience {self.project_name}>"
