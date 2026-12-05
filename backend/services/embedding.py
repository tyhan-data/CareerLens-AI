
import os
import numpy as np

from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings


load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY is not configured")


# Initialize Gemini Embedding Model
embedding_model = GoogleGenerativeAIEmbeddings(
    model="models/gemini-embedding-001",
    google_api_key=API_KEY,
    task_type="SEMANTIC_SIMILARITY",
)


def generate_embeddings(
    texts: list[str]
) -> list[list[float]]:

    """
    Generate semantic embeddings using Gemini via LangChain.
    """

    cleaned_texts = [
        text.strip()
        for text in texts
        if text and text.strip()
    ]

    if not cleaned_texts:
        return []

    embeddings = embedding_model.embed_documents(
        cleaned_texts
    )

    return embeddings


def calculate_similarity(
    embedding1: list[float],
    embedding2: list[float]
) -> float:

    """
    Calculate cosine similarity between two embeddings.
    """

    vector1 = np.array(embedding1)
    vector2 = np.array(embedding2)

    denominator = (
        np.linalg.norm(vector1) *
        np.linalg.norm(vector2)
    )

    if denominator == 0:
        return 0.0

    score = np.dot(vector1, vector2) / denominator

    return float(score)
