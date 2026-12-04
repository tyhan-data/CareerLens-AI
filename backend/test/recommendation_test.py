from backend.test.resume_test import resume_result
from backend.test.jd_test import result as job_result

from backend.services.recommendation_service import (
    build_improvement_recommendations
)


# =====================================================
# DISPLAY HELPER
# =====================================================

def section(title: str):
    print(f"\n{'=' * 20} {title} {'=' * 20}")


def display_list(items, prefix="-"):

    if not items:
        print("No data available.")
        return

    for item in items:
        print(f"{prefix} {item}")


# =====================================================
# MAIN TEST
# =====================================================

if __name__ == "__main__":

    print("\nStarting Resume Recommendation System Test...")

    # ---------------------------------------------
    # 1. Generate Recommendations
    # ---------------------------------------------

    result = build_improvement_recommendations(
        extracted_resume=resume_result,
        jd_requirements=job_result,
    )

    # ---------------------------------------------
    # 2. MATCHING SCORE
    # ---------------------------------------------

    section("MATCHING SCORE")

    matching = result.matching_result

    print(
        f"Required Skill Score : "
        f"{matching.matching_score}%"
    )

    print(
        f"Preferred Skill Score: "
        f"{matching.preferred_skill_score}%"
    )

    print(
        f"Total Matched Skills : "
        f"{matching.total_matched}"
    )

    print(
        f"Total Missing Skills : "
        f"{matching.total_missing}"
    )

    # ---------------------------------------------
    # 3. MATCHED SKILLS
    # ---------------------------------------------

    section("MATCHED SKILLS")

    display_list(
        matching.matched_skills,
        prefix="+",
    )

    # ---------------------------------------------
    # 4. MISSING SKILLS
    # ---------------------------------------------

    section("MISSING SKILLS")

    display_list(
        matching.missing_skills,
        prefix="-",
    )

    # ---------------------------------------------
    # 5. OVERALL FEEDBACK
    # ---------------------------------------------

    section("OVERALL FEEDBACK")

    print(result.overall_feedback)

    # ---------------------------------------------
    # 6. STRENGTHS
    # ---------------------------------------------

    section("CANDIDATE STRENGTHS")

    display_list(
        result.strengths,
        prefix="+",
    )

    # ---------------------------------------------
    # 7. IMPROVEMENTS
    # ---------------------------------------------

    section("RESUME IMPROVEMENTS")

    if not result.improvements:

        print("No improvements suggested.")

    else:

        for idx, imp in enumerate(
            result.improvements,
            start=1,
        ):

            print(
                f"\n{idx}. [{imp.priority.upper()}]"
            )

            print(
                f"   Section          : {imp.section}"
            )

            print(
                f"   Current Issue    : {imp.current_issue}"
            )

            print(
                f"   Recommendation   : {imp.recommendation}"
            )

            print(
                f"   Reason           : {imp.reason}"
            )

    # ---------------------------------------------
    # 8. MISSING INFORMATION
    # ---------------------------------------------

    section("MISSING RESUME INFORMATION")

    display_list(
        result.missing_information,
        prefix="!",
    )

    # ---------------------------------------------
    # 9. SUGGESTED SKILLS
    # ---------------------------------------------

    section("SUGGESTED SKILLS")

    display_list(
        result.suggested_skills,
        prefix="*",
    )

    # ---------------------------------------------
    # 10. FINAL STATUS
    # ---------------------------------------------

    section("TEST COMPLETED")

    print("Resume recommendation generation successful.")
