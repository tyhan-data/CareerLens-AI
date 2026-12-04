
from typing import Any

from backend.services.matching_baseline import (
    get_skills,
    identify_skill_matches,
    normalize_skill,
)

from backend.schemas.matching_schema import (
    MatchingResponse,
    SkillGapResponse,
)


def calculate_score(matched: int, total: int) -> float:
    if total == 0:
        return 0.0

    return round((matched / total) * 100, 2)


def compute_match_score(
    resume_data: Any,
    job_data: Any,
) -> tuple[MatchingResponse, SkillGapResponse]:
    """
    Calculate matching scores and skill gaps.

    Main score = Required skill score.

    Returns:
        MatchingResponse: Matching scores and skill summary.
        SkillGapResponse: Required and preferred skill gaps.
    """

    # ======================================
    # 1. Extract Skills
    # ======================================

    resume_skills = get_skills(
        resume_data,
        "technical_skill",
        "soft_skill",
    )

    required = get_skills(
        job_data,
        "required_skills",
    )

    preferred = get_skills(
        job_data,
        "preferred_skills",
    )

    # ======================================
    # 2. Identify Skill Matches (Once)
    # ======================================

    result = identify_skill_matches(
        resume_skills,
        required,
        preferred,
    )

    # ======================================
    # 3. Calculate Scores
    # ======================================

    required_total = len({
        normalize_skill(s) for s in required
    })

    preferred_total = len({
        normalize_skill(s) for s in preferred
    })

    required_score = calculate_score(
        len(result["matched_required"]),
        required_total,
    )

    preferred_score = calculate_score(
        len(result["matched_preferred"]),
        preferred_total,
    )

    # ======================================
    # 4. Combine Matched and Missing Skills
    # ======================================

    def unique_skills(skills):
        unique = {}

        for skill in skills:
            unique.setdefault(normalize_skill(skill), skill)

        return list(unique.values())

    matched = unique_skills(
        result["matched_required"]
        + result["matched_preferred"]
    )

    missing = unique_skills(
        result["missing_required"]
        + result["missing_preferred"]
    )

    # ======================================
    # 5. Build Matching Response
    # ======================================

    match_data = MatchingResponse(
        matching_score=required_score,
        preferred_skill_score=preferred_score,
        matched_skills=matched,
        missing_skills=missing,
        total_matched=len(matched),
        total_missing=len(missing),
    )

    # ======================================
    # 6. Build Skill Gap Response
    # ======================================

    skill_gap_data = SkillGapResponse(
        matched_required=result["matched_required"],
        matched_preferred=result["matched_preferred"],
        missing_required=result["missing_required"],
        missing_preferred=result["missing_preferred"],
    )

    # ======================================
    # 7. Return Both Responses
    # ======================================

    return match_data, skill_gap_data
