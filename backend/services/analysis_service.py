import logging

from backend.services.extraction_service import resume_text_extraction
from backend.services.job_services import job_description_extraction
from backend.services.matching_score import compute_match_score


logger = logging.getLogger(__name__)


def run_resume_analysis(
    resume_text: str,
    job_description: str,
):

    try:

        # ======================================
        # 1. Extract Resume Information
        # ======================================

        extracted_resume = resume_text_extraction(
            resume_text
        )

        # ======================================
        # 2. Extract Job Requirements
        # ======================================

        jd_requirements = job_description_extraction(
            job_description
        )

        # ======================================
        # 3. Calculate Matching Score
        # ======================================

        match_data, skill_gap_data = compute_match_score(
            resume_data=extracted_resume,
            job_data=jd_requirements,
        )

        # ======================================
        # 4. Return Initial Analysis
        # ======================================

        return {

            "extracted_resume": extracted_resume.model_dump(
                mode="json"
            ),

            "job_requirements": jd_requirements.model_dump(
                mode="json"
            ),

            "matching_result": match_data.model_dump(
                mode="json"
            ),

            "skill_gap": skill_gap_data.model_dump(
                mode="json"
            ),

        }

    except Exception:

        logger.exception("Resume analysis failed.")

        raise