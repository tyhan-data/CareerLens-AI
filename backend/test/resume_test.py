
from backend.services.extraction_service import resume_text_extraction
from backend.demo.demo_resume import sample_resume


# =====================================================
# 1. MAIN RESUME EXTRACTION
# =====================================================

resume_result = resume_text_extraction(sample_resume)


# =====================================================
# 2. DISPLAY FUNCTION
# =====================================================

def display_resume(result):

    def section(title: str):
        print(f"\n{'=' * 20} {title} {'=' * 20}")

    section("PERSONAL INFO")
    print(result.personal_info)

    section("TECHNICAL SKILLS")
    print(result.technical_skill)

    section("SOFT SKILLS")
    print(result.soft_skill)

    section("EDUCATION")
    for item in result.education or []:
        print(item)

    section("EXPERIENCE")
    for item in result.experience or []:
        print(item)

    section("PROJECTS")
    for item in result.project or []:
        print(item)

    section("CERTIFICATIONS")
    for item in result.certification or []:
        print(item)

    section("LANGUAGES")
    print(result.language)


# =====================================================
# 3. RUN ONLY WHEN EXECUTED DIRECTLY
# =====================================================

if __name__ == "__main__":
    display_resume(resume_result)
