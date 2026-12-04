import os
import json
import logging
from typing import Any

from dotenv import load_dotenv
from pydantic import BaseModel

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq

from backend.prompts.recommendation_prompt import recommendation_prompt

from backend.schemas.recommendation_schema import (
    ResumeRecommendations,
    LLMRecommendationContent,
)

from backend.services.matching_baseline import (
    get_data,
    get_skills,
    normalize_skill,
)



# =====================================================
# CONFIGURATION
# =====================================================

load_dotenv()

logger = logging.getLogger(__name__)

AVAILABLE_MODELS = [
    "gemini-3.1-flash-lite",
    "gemini-3-flash-preview",
    "openai/gpt-oss-20b",
    "openai/gpt-oss-120b",
]


# =====================================================
# 1. STRUCTURED LLM INITIALIZATION
# =====================================================

def _create_structured_model(model_name: str):

    gemini_key = os.getenv("GEMINI_API_KEY")
    groq_key = os.getenv("GROQ_API_KEY")

    # Gemini Models
    if model_name in (
        "gemini-3.1-flash-lite",
        "gemini-3-flash-preview",
    ):

        if not gemini_key:
            return None

        llm = ChatGoogleGenerativeAI(
            model=model_name,
            google_api_key=gemini_key,
            temperature=0,
            max_output_tokens=3024,
            max_retries=0,
        )

        return llm.with_structured_output(
            LLMRecommendationContent
        )

    # Groq Models
    if model_name in (
        "openai/gpt-oss-20b",
        "openai/gpt-oss-120b",
    ):

        if not groq_key:
            return None

        llm = ChatGroq(
            model=model_name,
            api_key=groq_key,
            temperature=0,
            max_tokens=3024,
            max_retries=0,
        )

        return llm.with_structured_output(
            LLMRecommendationContent
        )

    return None


# =====================================================
# 2. BUILD AVAILABLE MODELS
# =====================================================

def build_model():

    models = []

    for model_name in AVAILABLE_MODELS:

        try:
            model = _create_structured_model(model_name)

            if model is not None:
                models.append(model)

        except Exception:
            logger.exception(
                "Model initialization failed: %s",
                model_name,
            )

    return models


# =====================================================
# 3. SEQUENTIAL MODEL FALLBACK
# =====================================================

def llm_structured_with_fallback():

    models = build_model()

    if not models:
        raise ValueError(
            "No LLM available. "
            "Check GEMINI_API_KEY and GROQ_API_KEY."
        )

    primary_model = models[0]
    fallback_models = models[1:]

    if fallback_models:
        return primary_model.with_fallbacks(
            fallback_models
        )

    return primary_model


# =====================================================
# 4. RECOMMENDATION CHAIN
# =====================================================

def recommendations_chain():

    structured_llm = llm_structured_with_fallback()

    return recommendation_prompt | structured_llm


# =====================================================
# 5. HELPER FUNCTIONS
# =====================================================

def serialize_data(data: Any) -> str:
    """
    Convert Pydantic models, dictionaries, lists,
    and other supported values into JSON strings.
    """

    if isinstance(data, BaseModel):
        data = data.model_dump(mode="json")

    return json.dumps(
        data,
        ensure_ascii=False,
        indent=2,
        default=str,
    )


def unique_skills(skills: list[str]) -> list[str]:
    """
    Remove duplicate skills using normalized names.
    Preserve original names and order.
    """

    unique = {}

    for skill in skills:
        unique.setdefault(
            normalize_skill(skill),
            skill,
        )

    return list(unique.values())


# =====================================================
# 6. MAIN HYBRID RECOMMENDATION SERVICE
# =====================================================

def build_improvement_recommendations(
    extracted_resume: Any,
    jd_requirements: Any,
    skill_gap_data: Any
) -> ResumeRecommendations:
    """
    Generate hybrid resume improvement recommendations.

    RULE-BASED:
        - Matching scores
        - Matched and missing skills
        - Missing resume information
        - Suggested skills

    LLM-BASED:
        - Strengths
        - Personalized improvements
        - Overall feedback
    """

    # ---------------------------------------------
    # STEP 1: Extract Resume and Job Data
    # ---------------------------------------------

    resume_data = get_data(extracted_resume)
    job_data = get_data(jd_requirements)

    # ---------------------------------------------
    # STEP 2: Read Previously Calculated Skill Gaps
    # ---------------------------------------------

    skill_gap = get_data(skill_gap_data)

    missing_required = skill_gap.get("missing_required", [])
    missing_preferred = skill_gap.get("missing_preferred", [])
    matched_required = skill_gap.get("matched_required", [])

    # ---------------------------------------------
    # STEP 3: Extract Skills
    # ---------------------------------------------

    resume_skills = get_skills(
        resume_data,
        "technical_skill",
        "soft_skill",
    )

    required_skills = get_skills(
        job_data,
        "required_skills",
    )

    preferred_skills = get_skills(
        job_data,
        "preferred_skills",
    )


    # ---------------------------------------------
    # STEP 5: Identify Missing Resume Information
    # ---------------------------------------------

    personal_info = resume_data.get(
        "personal_info",
        {},
    ) or {}

    missing_information = []

    if not personal_info.get("email"):
        missing_information.append(
            "Email address is not available in the resume."
        )

    if not (
        personal_info.get("linkedin")
        or personal_info.get('linkedin_url')
    ):
        missing_information.append(
            "LinkedIn profile URL is not available in the resume."
        )

    # ---------------------------------------------
    # STEP 6: Generate Suggested Skills
    # ---------------------------------------------

    suggested_skills = unique_skills(
        missing_required + missing_preferred
    )

    # ---------------------------------------------
    # STEP 7: Prepare LLM Input
    # ---------------------------------------------

    prompt_data = {
        "resume": serialize_data(resume_data),

        "job_requirements": serialize_data(job_data),

        "resume_skills": serialize_data(resume_skills),

        "required_skills": serialize_data(required_skills),

        "preferred_skills": serialize_data(preferred_skills),

        "missing_required_skills": serialize_data(
            missing_required
        ),

        "missing_preferred_skills": serialize_data(
            missing_preferred
        ),

        "matched_required_count": len(matched_required),

        "total_required_count": len(
            {
                normalize_skill(skill)
                for skill in required_skills
            }
        ),
    }

    # ---------------------------------------------
    # STEP 8: Validate Prompt Variables
    # ---------------------------------------------

    expected_variables = set(
        recommendation_prompt.input_variables
    )

    provided_variables = set(prompt_data.keys())

    missing_variables = expected_variables - provided_variables

    if missing_variables:
        raise ValueError(
            f"Missing prompt variables: {missing_variables}"
        )

    # ---------------------------------------------
    # STEP 9: Generate LLM Recommendations
    # ---------------------------------------------

    recommendation_chain = recommendations_chain()

    llm_result = recommendation_chain.invoke(
        prompt_data
    )

    # ---------------------------------------------
    # STEP 10: Validate LLM Output
    # ---------------------------------------------

    if isinstance(llm_result, dict):
        llm_result = LLMRecommendationContent.model_validate(
            llm_result
        )

    elif not isinstance(llm_result, LLMRecommendationContent):
        raise TypeError(
            "Unexpected LLM output type: "
            f"{type(llm_result).__name__}"
        )

    # ---------------------------------------------
    # STEP 11: Combine Rule-Based and LLM Results
    # ---------------------------------------------

    return ResumeRecommendations(
        strengths=llm_result.strengths,
        improvements=llm_result.improvements,
        overall_feedback=llm_result.overall_feedback,
        missing_information=missing_information,
        suggested_skills=suggested_skills,
    )
