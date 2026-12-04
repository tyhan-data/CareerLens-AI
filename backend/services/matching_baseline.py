
from typing import Any

from pydantic import BaseModel


SKILL_ALIASES = {
    "ml": "machine learning",
    "dl": "deep learning",
    "nlp": "natural language processing",
    "restful api": "rest api",
    "rest apis": "rest api",
    "sklearn": "scikit-learn",
    "k8s": "kubernetes",
}


def normalize_skill(skill: str) -> str:
    skill = " ".join(skill.lower().strip().split())
    return SKILL_ALIASES.get(skill, skill)


def get_data(data: Any) -> dict:
    if isinstance(data, BaseModel):
        return data.model_dump()

    if isinstance(data, dict):
        return data

    raise TypeError("Input must be a dictionary or Pydantic model")


def get_skills(data: Any, *keys: str) -> list[str]:
    data = get_data(data)
    skills = []

    for key in keys:
        values = data.get(key, [])

        if isinstance(values, (list, tuple)):
            skills.extend(
                s.strip()
                for s in values
                if isinstance(s, str) and s.strip()
            )

    return skills


def identify_skill_matches(
    resume_skills: list[str],
    required_skills: list[str],
    preferred_skills: list[str],
) -> dict:
    """
    Identify matched and missing skills.

    Rules:
    1. Normalize skill names.
    2. Compare resume with job skills.
    3. Separate required and preferred results.
    """

    resume_set = {
        normalize_skill(s) for s in resume_skills
    }

    def analyze(skills):
        skill_map = {
            normalize_skill(s): s
            for s in skills
            if isinstance(s, str) and s.strip()
        }

        matched = set(skill_map) & resume_set
        missing = set(skill_map) - resume_set

        return (
            [skill_map[s] for s in sorted(matched)],
            [skill_map[s] for s in sorted(missing)],
        )

    matched_required, missing_required = analyze(required_skills)
    matched_preferred, missing_preferred = analyze(preferred_skills)

    return {
        "matched_required": matched_required,
        "matched_preferred": matched_preferred,
        "missing_required": missing_required,
        "missing_preferred": missing_preferred,
    }
