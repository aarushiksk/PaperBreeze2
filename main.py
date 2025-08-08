import streamlit as st
import requests
import time
import sys
import os
from typing import Dict, Any
from google import genai
from dotenv import load_dotenv

# Load environment and Google Gemini client
load_dotenv()
client = genai.Client(api_key=os.getenv('GEMINI_API_KEY'))

# Local module imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.chunker import chunk_text
from utils.embedder import embed_text
from vectorstore.pinecone_store import get_index, upsert_embedding, query_embedding

# Page config
st.set_page_config(
    page_title="PaperBreeze - Research Paper Assistant",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Session states
for key, default in {
    "document_uploaded": False,
    "document_text": "",
    "chunks": [],
    "chat_history": [],
    "pinecone_ready": False,
}.items():
    if key not in st.session_state:
        st.session_state[key] = default

# Upload + parse PDF
def upload_and_process_pdf(uploaded_file) -> Dict[str, Any]:
    try:
        files = {'file': (uploaded_file.name, uploaded_file.getvalue(), 'application/pdf')}
        response = requests.post('http://localhost:8000/document', files=files)
        return response.json() if response.status_code == 200 else None
    except Exception as e:
        st.error(f"❌ API error: {str(e)}")
        return None

# Send chat query
def send_chat_query(user_query: str) -> Dict[str, Any]:
    try:
        payload = {
            "query": user_query,
            "metadata": {
                "source": "streamlit_app",
                "document_uploaded": st.session_state.document_uploaded
            }
        }
        response = requests.post('http://localhost:8000/chat', json=payload)
        return response.json() if response.status_code == 200 else None
    except Exception as e:
        st.error(f"❌ Chat API error: {str(e)}")
        return None

# Main App
def main():
    st.title("📚 PaperBreeze")
    st.subheader("Your AI Research Paper Assistant")

    # Sidebar
    with st.sidebar:
        st.header("📋 Navigation")
        if st.session_state.document_uploaded:
            st.success("✅ Document uploaded")
            st.write(f"📄 Chunks: {len(st.session_state.chunks)}")
            if st.button("🗑️ Clear Document"):
                for key in ["document_uploaded", "document_text", "chunks", "chat_history", "pinecone_ready"]:
                    st.session_state[key] = False if isinstance(st.session_state[key], bool) else []
                st.rerun()
        else:
            st.info("📤 Upload a PDF to get started")

    # Upload Section
    if not st.session_state.document_uploaded:
        st.header("📤 Upload Your Research Paper")
        uploaded_file = st.file_uploader("Choose a PDF file", type=["pdf"])

        if uploaded_file is not None:
            st.write(f"📄 File: {uploaded_file.name}")
            st.write(f"📏 Size: {uploaded_file.size / 1024 / 1024:.2f} MB")

            if st.button("🚀 Process Document", type="primary"):
                with st.spinner("Processing document..."):
                    result = upload_and_process_pdf(uploaded_file)
                    if result and result.get("success"):
                        st.session_state.document_text = result["text_content"]
                        st.session_state.document_uploaded = True
                        st.session_state.pinecone_ready = True
                        st.success("✅ Document processed!")
                        time.sleep(1)
                        st.rerun()
                    else:
                        st.error("❌ Failed to process document")

        # Features
        st.header("✨ Features")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown("**📚 Document Processing**\n- Text extraction\n- Chunking\n- Metadata parsing")
        with col2:
            st.markdown("**🔍 Smart Search**\n- Semantic search\n- Context-aware\n- Multi-chunk")
        with col3:
            st.markdown("**💬 AI Chat**\n- Natural language\n- Accurate answers\n- Chat memory")

    # Chat Section
    else:
        st.header("💬 Chat with Your Document")
        st.write("Ask questions based on your uploaded research paper.")

        # Display chat history
        for message in st.session_state.chat_history:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        # User input
        if prompt := st.chat_input("Ask a question about your document..."):
            # Add user message
            st.session_state.chat_history.append({
                "role": "user",
                "content": prompt
            })
            with st.chat_message("user"):
                st.markdown(prompt)

            # Get assistant response
            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    result = send_chat_query(prompt)
                    response_text = result["response"] if result else "❌ Error processing your query."
                    st.markdown(response_text)
                    st.session_state.chat_history.append({
                        "role": "assistant",
                        "content": response_text
                    })

        # Clear chat
        if st.session_state.chat_history and st.button("🗑️ Clear Chat"):
            st.session_state.chat_history = []
            st.rerun()

if __name__ == "__main__":
    main()
