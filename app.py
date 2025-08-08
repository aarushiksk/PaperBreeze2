from fastapi import FastAPI, APIRouter, HTTPException, UploadFile, File
from fastapi.routing import APIRoute
from pydantic import BaseModel
from typing import Dict, Any
import importlib
import sys
import os
import tempfile
import shutil
from google import genai
from utils.embedder import embed_text
from utils.indexer import index_text_document
from agent.state_graph import AgentState, ResearchGraph

import os
from dotenv import load_dotenv
import asyncio
import uuid

load_dotenv()

# Create FastAPI app
client = genai.Client(api_key=os.getenv('GEMINI_API_KEY'))
app = FastAPI(title="PaperBreeze API", version="1.0.0")


# Add the project root to the path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from document.pdf_parser import load_pdf_text

router = APIRouter()

class DocumentResponse(BaseModel):
    success: bool
    message: str
    text_content: str = ""
    file_size: int = 0

class ChatRequest(BaseModel):
    query: str
    metadata: Dict[str,Any]

class ChatResponse(BaseModel):
    response: str
    conversation_id: str
    metadata: Dict[str, Any]

@router.post('/document', response_model=DocumentResponse)
async def upload(file: UploadFile = File(...)):
    """
    Upload and parse PDF document, extract text and return it
    """
    
    try:

        if not file.filename.lower().endswith('.pdf'):
            raise HTTPException(status_code=400, detail="Only PDF files are supported")

        if file.size > 50 * 1024 * 1024:
            raise HTTPException(status_code=400, detail="File size too large. Maximum 50MB allowed")
        

        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as temp_file:

            shutil.copyfileobj(file.file, temp_file)
            temp_file_path = temp_file.name
        
        try:

            text_content = load_pdf_text(temp_file_path)
            
            if not text_content.strip():
                return DocumentResponse(
                    success=False,
                    message="No text content found in the PDF",
                    file_size=file.size
                )
            
            index_response=index_text_document(text_content)
            
            return DocumentResponse(
                success=True,
                message=f"Document processed successfully. Extracted {len(text_content)} characters.",
                text_content=index_response,
                file_size=file.size
            )
            
        finally:
           
            if os.path.exists(temp_file_path):
                os.unlink(temp_file_path)
                
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing document: {str(e)}")


@router.post('/chat', response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Handle chat queries using the state graph workflow
    """
    try:
        
        research_graph = ResearchGraph()
        if request:
            print("Aa rahi hu bc",request)
        print("Calling Process Request")
        
        result = await research_graph.process_query(
            query=request.query,
            metadata=request.metadata
        )
        
        print("The final response your are seeing is:",result)
        
        
        conversation_id = f"conv_{uuid.uuid4().hex[:8]}"
        final_response = result.get("response")
        if isinstance(final_response, dict):
           final_response = final_response.get("response", "[No response found]")

        return ChatResponse(
        response=final_response,
        conversation_id=result.get("conversation_id", "unknown"),
        metadata=result.get("metadata", {})
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing chat query: {str(e)}")

@router.get('/')
def root():
    return {"message": "Research Paper Assistant API is running."}

@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "message": "API is running"}

# Include the router
app.include_router(router) 