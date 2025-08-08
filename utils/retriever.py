from vectorstore.pinecone_store import query_embedding, get_index
from google import genai
from typing import List, Dict, Any
import os
from dotenv import load_dotenv

load_dotenv()
client = genai.Client(api_key=os.getenv('GEMINI_API_KEY'))

def embed_query(query: str) -> List[float]:
    """Get embedding for query using Gemini's embedding model"""
    try:
        embedding_response = client.models.embed_content(
            model="models/text-embedding-004",
            contents=list(query)
        )
        return embedding_response.embeddings[0].values
    except Exception as e:
        print(f"Error generating embedding: {str(e)}")
        return []

def retrieve_context(query: str, top_k: int = 3) :
    """Retrieve relevant context chunks from Pinecone."""
    
    query_embedding = embed_query(query)
    if not query_embedding:
        print("Failed to generate embedding, returning empty context")
        return {"contexts": []}
        
    print(f"Searching Pinecone for: {query}")
    
    try:
        index = get_index()
        response = index.query(
            vector=query_embedding,
            top_k=top_k,
            include_metadata=True
        )

        
        contexts = []
        for match in response.matches:
            if hasattr(match, 'metadata') and match.metadata:
                contexts.append(match.metadata.get('text', ''))
           
        
        return contexts
    
    except Exception as e:
        print(f"Error querying Pinecone: {str(e)}")
        return {"contexts": []}
        
       
    