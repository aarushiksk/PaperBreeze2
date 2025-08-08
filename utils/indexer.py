# indexing/indexer.py
from vectorstore.pinecone_store import upsert_embedding
from utils.chunker import chunk_text
from utils.embedder import embed_text
import uuid


def index_text_document(doc_text: str) -> str:
    """
    Index a text document by chunking it and storing embeddings in Pinecone
    
    Args:
        doc_text: The text content to index
        
    Returns:
        Success message with chunk count
    """
    vector_list=[]
    try:
        chunks = chunk_text(doc_text)
        embeddings = embed_text(chunks)
        
        for chunk, embedding in zip(chunks, embeddings):
            vector_list.append((
                str(uuid.uuid4()),
                embedding,
                {"text": chunk})
            )
        upsert_embedding(vector_list)
        
        return f"Successfully indexed {len(chunks)} chunks in Pinecone."
        
    except Exception as e:
        print(f"Error indexing document: {e}")
        return f"Error indexing document: {str(e)}"
