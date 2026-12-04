import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq

from backend.prompts.job_extraction_prompt import job_description_prompt
from backend.schemas.job_schema import JobRequirements

load_dotenv()


def build_models():
    models = []

    gemini_key = os.getenv("GEMINI_API_KEY")
    if gemini_key:
        gemini_llm = ChatGoogleGenerativeAI(
            model="gemini-3.1-flash-lite",
            api_key=gemini_key,
            temperature=0,
            max_output_tokens=5048,
            max_retries=1,
        )
        models.append(gemini_llm.with_structured_output(JobRequirements))

    groq_key = os.getenv("GROQ_API_KEY")
    if groq_key:
        groq_llm = ChatGroq(
            model="openai/gpt-oss-20b",
            api_key=groq_key,
            temperature=0,
            max_tokens=5048,
            max_retries=1,
        )
        models.append(groq_llm.with_structured_output(JobRequirements))

    return models


def get_structured_llm_with_fallbacks():
    models = build_models()

    if not models:
        raise RuntimeError("No LLM models configured! Check GEMINI_API_KEY or GROQ_API_KEY.")

    primary_model = models[0]
    fallback_models = models[1:]

    if fallback_models:
        return primary_model.with_fallbacks(fallback_models)

    return primary_model


def get_job_extraction_chain():
    structured_llm = get_structured_llm_with_fallbacks()
    return job_description_prompt | structured_llm


def job_description_extraction(job_description: str):
    if not job_description or not job_description.strip():
        raise ValueError("Job description can't be empty.")

    chain = get_job_extraction_chain()

    try:
        return chain.invoke({"job_description": job_description})
    except Exception as e:
        raise RuntimeError(f"Job extraction failed. Error: {e}") from e


