
from backend.services.job_services import job_description_extraction
from backend.demo.demo_jd import sample_jd


# =====================================================
# 1. MAIN JOB EXTRACTION
# =====================================================

result = job_description_extraction(sample_jd)


# =====================================================
# 2. DISPLAY FUNCTION
# =====================================================

def display_job(result):

    def section(title: str):
        print(f"\n{'=' * 20} {title} {'=' * 20}")

    section("JOB TITLE")
    print(result.job_title)

    section("REQUIRED SKILLS")
    for skill in result.required_skills or []:
        print(f"- {skill}")

    section("PREFERRED SKILLS")
    for skill in result.preferred_skills or []:
        print(f"- {skill}")

    section("RESPONSIBILITIES")
    for item in result.responsibilities or []:
        print(f"- {item}")

    section("EXPERIENCE REQUIREMENT")
    print(result.experience_requirement)

    section("EDUCATION REQUIREMENT")
    print(result.education_requirement)

    section("FULL JSON")
    print(result.model_dump_json(indent=2))


# =====================================================
# 3. RUN ONLY WHEN EXECUTED DIRECTLY
# =====================================================

if __name__ == "__main__":
    display_job(result)
