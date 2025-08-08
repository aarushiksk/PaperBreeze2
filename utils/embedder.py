from google import genai
from typing import List
import os
from dotenv import load_dotenv
load_dotenv()

GEMINI_API_KEY=os.getenv('GEMINI_API_KEY')
client = genai.Client(api_key=GEMINI_API_KEY)

def chunk_list(data: List[str], chunk_size: int) -> List[List[str]]:
    """Splits a list into chunks of a specified size."""
    return [data[i:i + chunk_size] for i in range(0, len(data), chunk_size)]

def embed_text(texts: List[str]) -> List[List[float]]:
    """
    Generate embeddings for a list of texts using Google Generative AI

    Args:
        texts: List of text strings to embed

    Returns:
        List of embedding vectors (each vector is a list of floats)
    """
    try:
        if isinstance(texts, str):
            texts = [texts]

        all_embeddings = []

        for batch in chunk_list(texts, 100):
            result = client.models.embed_content(
                model="models/text-embedding-004",
                contents=batch
            )
            for embedding in result.embeddings:
                all_embeddings.append(embedding.values)

        return all_embeddings

    except Exception as e:
        print(f"Error generating embeddings: {e}")
        return [[0.0] * 768] * len(texts)
