import os
import json
from pydantic import BaseModel
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq

from backend.prompts.summary_prompt import summary_prompt
from backend.schemas.summary_schema import ResumeSummary

# Load the environment
load_dotenv()

AVAILABLE_MODELS = [
    "gemini-3.1-flash-lite",
    "gemini-3-flash-preview",
    "openai/gpt-oss-20b",
    "openai/gpt-oss-120b"
]


def _create_structured_model(model_name: str):
    gemini_key = os.getenv("GEMINI_API_KEY")
    groq_key = os.getenv("GROQ_API_KEY")

    if model_name in ("gemini-3.1-flash-lite", "gemini-3-flash-preview") and gemini_key:
        llm = ChatGoogleGenerativeAI(
            model=model_name,
            api_key=gemini_key,
            temperature=0.7,
            max_output_tokens=2024,
            max_retries=1,
        )
        return llm.with_structured_output(ResumeSummary)

    if model_name in ("openai/gpt-oss-20b", "openai/gpt-oss-120b") and groq_key:
        llm = ChatGroq(
            model=model_name,
            api_key=groq_key,
            temperature=0.7,
            max_tokens=2024,
            max_retries=1,
        )
        return llm.with_structured_output(ResumeSummary)

    return None


# Initialize model with fallback system based on user selection
def build_model(preferred_model: str | None = None):
    
    if preferred_model:
        ordered_names = [preferred_model] + [
            name for name in AVAILABLE_MODELS if name != preferred_model
        ]
    else:
        ordered_names = AVAILABLE_MODELS

    models = []
    
    for name in ordered_names:
        structured_model = _create_structured_model(name)
        if structured_model is not None:
            models.append(structured_model)

    return models


def llm_structured_with_fallback(preferred_model: str | None = None):
    
    models = build_model(preferred_model=preferred_model)

    if not models:
        raise ValueError("No LLM found! Check the GEMINI AND GROQ API KEY.")

    primary_model = models[0]
    fallback_models = models[1:]

    if fallback_models:
        return primary_model.with_fallbacks(fallback_models)

    return primary_model


# Building an extraction chain function
def summarize_chain(preferred_model: str | None = None):
    structured_llm = llm_structured_with_fallback(preferred_model=preferred_model)
    return summary_prompt | structured_llm


# Building the extraction function

def summarize_resume(
    resume_data: str | dict | BaseModel,
    preferred_model: str | None = None,
) -> ResumeSummary:

    # 1. Convert Pydantic model to JSON string
    if isinstance(resume_data, BaseModel):
        resume_data = resume_data.model_dump_json(
            indent=2
        )

    # 2. Convert dictionary to JSON string
    elif isinstance(resume_data, dict):
        resume_data = json.dumps(
            resume_data,
            indent=2,
            ensure_ascii=False,
        )

    # 3. Validate input
    elif not isinstance(resume_data, str):
        raise TypeError(
            "resume_data must be str, dict, or Pydantic BaseModel"
        )

    if not resume_data.strip():
        raise ValueError("Resume data cannot be empty")

    # 4. Build chain
    chain = summarize_chain(
        preferred_model=preferred_model
    )

    # 5. Invoke LLM
    try:
        return chain.invoke({
            "resume_data": resume_data
        })

    except Exception as e:
        raise RuntimeError(
            f"Failed to generate resume summary: {e}"
        ) from e
