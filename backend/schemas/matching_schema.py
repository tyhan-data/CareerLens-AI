
from pydantic import BaseModel, Field


class MatchingResponse(BaseModel):
    matching_score: float = 0.0

    preferred_skill_score: float = 0.0

    matched_skills: list[str] = Field(default_factory=list)
    missing_skills: list[str] = Field(default_factory=list)

    total_matched: int = 0
    total_missing: int = 0
    
    
    
class SkillGapResponse(BaseModel):
    matched_required: list[str] = Field(default_factory=list)
    matched_preferred: list[str] = Field(default_factory=list)
    missing_required: list[str] = Field(default_factory=list)
    missing_preferred: list[str] = Field(default_factory=list)
