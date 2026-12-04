from typing import List, Optional 
from pydantic import BaseModel, Field


# Nested pydantic of personal_info
class PersonalInfo(BaseModel):
    user_name: str = None
    email: Optional[str] = None
    phone_number: Optional[int] = None
    linkedin: Optional[str] = None
    location: Optional[str] = None
    source_page: List[int] = Field(default_factory=list)


# Nested pydantic of education
class Education(BaseModel):
    Institution: Optional[str] = None
    degree: Optional[str] = None
    graduation_year: Optional[int] = None
    source_page: List[int] = Field(default_factory=list)


# Nested pydantic of experience
class Experience(BaseModel):
    position: Optional[str] = None
    company: Optional[str] = None
    duration: Optional[int] = None
    description: Optional[str] = None
    source_page: List[int] = Field(default_factory=list)


# Nested pydantic of project
class Project(BaseModel):
    name: str = None
    technologies: Optional[List[str]] = Field(default_factory=list)
    description: Optional[str] = None
    source_page: List[int] = Field(default_factory=list)


# Nested pydantic of certification
class Certification(BaseModel):
    name: Optional[str] = None
    organization: Optional[str] = None
    issue_date: Optional[int] = None
    source_page: List[int] = Field(default_factory=list)


# Building the main schema
class ResumeInfo(BaseModel):
    
    personal_info: PersonalInfo = Field(
        description=(
            "Candidate contact and identity details: full name, email address, "
            "phone number, and location."
        )
    )
    technical_skill: List[str] = Field(
        default_factory=list,
        description=(
            "List of technical skills mentioned for the candidate (e.g., programming "
            "languages, frameworks, tools, databases)."
        ),
    )
    soft_skill: Optional[List[str]] = Field(
        default_factory=list,
        description=(
            "List of interpersonal or non-technical soft skills mentioned for the "
            "candidate (e.g., communication, leadership, teamwork)."
        ),
    )
    education: List[Education] = Field(
        default_factory=list,
        description=(
            "List of educational entries for the candidate, including institution name, "
            "degree earned, and graduation/passing year."
        ),
    )
    experience: Optional[List[Experience]] = Field(
        default_factory=list,
        description=(
            "List of work or professional experience entries, including company name, "
            "role/position, duration, and a concise summary of responsibilities."
        ),
    )
    project: Optional[List[Project]] = Field(
        default_factory=list,
        description=(
            "List of notable projects built or contributed to by the candidate, "
            "including project name, technologies used, and a concise summary."
        ),
    )
    certification: Optional[List[Certification]] = Field(
        default_factory=list,
        description=(
            "List of earned certifications, including certification name, issuing "
            "organization, and issue date/year."
        ),
    )
    language: Optional[List[str]] = Field(
        default_factory=list,
        description=(
            "List of spoken or written languages the candidate knows or lists as a "
            "proficiency."
        ),
    )