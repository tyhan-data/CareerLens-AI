from datetime import datetime
from typing import Any, Optional

from sqlalchemy import (
    DateTime,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
    func,
)

from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship,
)

from backend.database.connection import Base



# 1. Resume Table


class Resume(Base):

    __tablename__ = "resumes"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
    )

    filename: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    raw_text: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    extracted_data: Mapped[dict[str, Any]] = mapped_column(
        JSON,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
        nullable=False,
    )

    # One resume can have multiple analysis reports.

    analyses: Mapped[list["AnalysisReport"]] = relationship(
        back_populates="resume",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )



# 2. Job Description Table


class JobDescription(Base):

    __tablename__ = "job_descriptions"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
    )

    title: Mapped[Optional[str]] = mapped_column(
        String(255),
        nullable=True,
    )

    raw_description: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    structured_requirements: Mapped[dict[str, Any]] = mapped_column(
        JSON,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
        nullable=False,
    )

    # One job description can have multiple analyses.

    analyses: Mapped[list["AnalysisReport"]] = relationship(
        back_populates="job_description",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )



# 3. Analysis Report Table

class AnalysisReport(Base):

    __tablename__ = "analysis_reports"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
    )

    resume_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("resumes.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    job_description_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("job_descriptions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # Generated on demand
    resume_summary: Mapped[Optional[dict[str, Any]]] = mapped_column(
        JSON,
        nullable=True,
    )

    # Generated during initial analysis
    matching_result: Mapped[dict[str, Any]] = mapped_column(
        JSON,
        nullable=False,
    )

    skill_gap: Mapped[dict[str, Any]] = mapped_column(
        JSON,
        nullable=False,
    )

    # Generated on demand
    recommendations: Mapped[Optional[dict[str, Any]]] = mapped_column(
        JSON,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
        nullable=False,
    )

    # Relationships
    resume: Mapped["Resume"] = relationship(
        back_populates="analyses",
    )

    job_description: Mapped["JobDescription"] = relationship(
        back_populates="analyses",
    )
