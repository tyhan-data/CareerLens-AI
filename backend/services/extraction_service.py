import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq

from backend.schemas.resume_schema import ResumeInfo
from backend.prompts.resume_extraction_prompt import resume_prompt



# load the environment
load_dotenv()


# Initialize model with fallback system
def build_model():
    models = []
    
    gemini_key = os.getenv('GEMINI_API_KEY')
    if gemini_key:
        gemini_llm = ChatGoogleGenerativeAI(
            model = 'gemini-3.1-flash-lite',
            api_key = gemini_key,
            temperature = 0,
            max_output_tokens = 3024,
            max_retries = 1
        )
        models.append(gemini_llm.with_structured_output(ResumeInfo))
        
    gemini_key = os.getenv('GEMINI_API_KEY')
    if gemini_key:
        gemini_llm = ChatGoogleGenerativeAI(
            model = 'gemini-3-flash-preview',
            api_key = gemini_key,
            temperature = 0,
            max_output_tokens = 5024,
            max_retries = 1
        )
        models.append(gemini_llm.with_structured_output(ResumeInfo))
        
    groq_key = os.getenv('GROQ_API_KEY')
    if groq_key:
        groq_llm = ChatGroq(
            model = 'openai/gpt-oss-20b',
            api_key = groq_key,
            temperature = 0,
            max_tokens = 5024,
            max_retries = 1
        )
        models.append(groq_llm.with_structured_output(ResumeInfo))
        
    return models
        
        
def llm_structured_with_fallback():
    models = build_model()
    
    if not models:
        raise ValueError("No LLM found! Check the GEMINI AND GROQ API KEY.")
    
    primary_model = models[0]
    fallback_models = models[1:]
    
    if fallback_models:
        return primary_model.with_fallbacks(fallback_models)
    
    return primary_model



# Building a extraction chain function
def extraction_chain():
    structured_llm = llm_structured_with_fallback()
    return resume_prompt | structured_llm



# Building the extraction fuction
def resume_text_extraction(resume_text: str) -> ResumeInfo:
    if not resume_text or not resume_text.split():
        raise ValueError('Document can not be empty.')
    
    chain = extraction_chain()
    
    try:
        return chain.invoke({'resume_text':resume_text})
    except Exception as e:
        raise RuntimeError(f"Failed to process. error: {e}") from e
    
    

