
from langchain_core.prompts import ChatPromptTemplate


recommendation_prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """
You are an expert resume analysis and career recommendation system.

Analyze the resume against the job requirements and provide concise,
personalized, evidence-based recommendations.

RULES:
1. Use only information supported by the resume. Never invent skills,
   experience, projects, or qualifications.
2. Identify strengths from actual resume evidence.
3. Generate exactly 3 distinct improvements:
   - High: 1 most critical improvement.
   - Medium: 1 important improvement.
   - Low: 1 minor but useful improvement.
4. Prioritize required-skill gaps over preferred-skill gaps.
5. For missing skills, recommend learning them; suggest adding them
   to the resume only when actual experience supports it.
6. Each improvement must include section, current_issue,
   recommendation, reason, and priority.
7. Keep recommendations specific, actionable, concise, and non-repetitive.
8. Do not invent issues just to fill recommendations.
9. Return output matching the Pydantic schema.
10. Do not generate missing_information or suggested_skills;
    these are handled by rule-based logic.

Return exactly one High, one Medium, and one Low recommendation.
"""
        ),
        (
            "human",
            """
Analyze the following information:

RESUME:
{resume}

JOB REQUIREMENTS:
{job_requirements}

RESUME SKILLS:
{resume_skills}

REQUIRED SKILLS:
{required_skills}

PREFERRED SKILLS:
{preferred_skills}

MISSING REQUIRED SKILLS:
{missing_required_skills}

MISSING PREFERRED SKILLS:
{missing_preferred_skills}

MATCHED REQUIRED: {matched_required_count}
TOTAL REQUIRED: {total_required_count}

Return evidence-based strengths, exactly 3 prioritized improvements,
and overall feedback.
"""
        ),
    ]
)
