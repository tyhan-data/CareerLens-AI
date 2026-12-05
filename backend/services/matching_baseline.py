
from typing import Any

from pydantic import BaseModel

from backend.aliases.skill_aliases import SKILL_ALIASES
from backend.services.embedding import (
    generate_embeddings,
    calculate_similarity
)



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
    similarity_threshold: float = 0.88,
) -> dict:
    
    """
    Hybrid skill matching:
    1. Exact matching using normalized skill names.
    2. Semantic matching using Gemini embeddings.
    3. Unmatched skills are considered missing.
    """

    # ----------------------------------
    # 1. Remove duplicate resume skills
    # ----------------------------------

    resume_map = {}

    for skill in resume_skills:
        normalized = normalize_skill(skill)
        if normalized:
            resume_map.setdefault(normalized, skill)

    resume_normalized = list(resume_map.keys())

    # ----------------------------------
    # 2. Collect unique job skills
    # ----------------------------------

    all_job_skills = {}

    for skill in required_skills + preferred_skills:
        normalized = normalize_skill(skill)

        if normalized:
            all_job_skills.setdefault(normalized, skill)

    # ----------------------------------
    # 3. Exact matching first
    # ----------------------------------

    exact_matches = {
        skill for skill in all_job_skills
        if skill in resume_map
    }

    # ----------------------------------
    # 4. Find skills needing semantic match
    # ----------------------------------

    semantic_targets = [
        skill for skill in all_job_skills
        if skill not in exact_matches
    ]

    semantic_matches = set()

    if resume_normalized and semantic_targets:

        # Generate embeddings in one batch
        texts = (
            [resume_map[s] for s in resume_normalized]
            + [all_job_skills[s] for s in semantic_targets]
        )

        embeddings = generate_embeddings(texts)

        resume_count = len(resume_normalized)

        resume_embeddings = embeddings[:resume_count]
        target_embeddings = embeddings[resume_count:]

        # ----------------------------------
        # 5. Compare semantic similarity
        # ----------------------------------

        for target_skill, target_embedding in zip(
            semantic_targets,
            target_embeddings,
        ):

            best_score = 0.0

            for resume_embedding in resume_embeddings:

                score = calculate_similarity(
                    resume_embedding,
                    target_embedding,
                )

                best_score = max(best_score, score)

            if best_score >= similarity_threshold:
                semantic_matches.add(target_skill)

    # ----------------------------------
    # 6. Combine exact + semantic matches
    # ----------------------------------

    all_matched = exact_matches | semantic_matches

    def analyze(skills):

        matched = []
        missing = []
        seen = set()

        for skill in skills:
            normalized = normalize_skill(skill)

            if not normalized or normalized in seen:
                continue

            seen.add(normalized)

            if normalized in all_matched:
                matched.append(skill)
            else:
                missing.append(skill)

        return matched, missing

    matched_required, missing_required = analyze(required_skills)

    matched_preferred, missing_preferred = analyze(preferred_skills)

    return {
        "matched_required": matched_required,
        "matched_preferred": matched_preferred,
        "missing_required": missing_required,
        "missing_preferred": missing_preferred,
    } 