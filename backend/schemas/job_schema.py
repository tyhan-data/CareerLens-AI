from pydantic import BaseModel, Field
from typing import Optional


class JobRequirements(BaseModel):

    job_title: Optional[str] = None

    required_skills: list[str] = Field(
        default_factory=list
    )

    preferred_skills: list[str] = Field(
        default_factory=list
    )

    responsibilities: list[str] = Field(
        default_factory=list
    )

    experience_requirement: Optional[str] = None

    education_requirement: Optional[str] = None