from backend.demo.demo_resume import sample_resume
from backend.services.summary_service import summarize_resume  


def section(title: str):
    print(f"\n{'=' * 20} {title} {'=' * 20}")


if __name__ == "__main__":
    
    preferred_model = 'gemini-3.1-flash-lite'
    
    result = summarize_resume(sample_resume, preferred_model)

    section("PROFESSIONAL SUMMARY")
    print(result.professional_summary)

    section("KEY STRENGTHS")
    for item in result.key_strengths or []:
        print(f"- {item}")

    section("EXPERIENCE OVERVIEW")
    for item in result.experience_overview or []:
        print(f"- {item}")

    section("EDUCATION OVERVIEW")
    for item in result.education_overview or []:
        print(f"- {item}")

    section("TECHNICAL HIGHLIGHTS")
    for item in result.technical_highlights or []:
        print(f"- {item}")