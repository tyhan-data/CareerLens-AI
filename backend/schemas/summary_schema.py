from pydantic import BaseModel, Field
from typing import Optional


class ResumeSummary(BaseModel):

    professional_summary: str

    key_strengths: list[str] = Field(
        default_factory=list
    )

    experience_overview: Optional[list[str]] = Field(
        default_factory=list
    )

    education_overview: list[str] = Field(
        default_factory=list
    )

    technical_highlights: Optional[list[str]] = Field(
        default_factory=list,
        description= 'Manage the skill based on there category'
    )