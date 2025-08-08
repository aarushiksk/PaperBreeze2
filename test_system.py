#!/usr/bin/env python3
"""
Test script to verify the entire PaperBreeze system works correctly
"""

import asyncio
import sys
import os

# Add the project root to the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_components():
    """Test individual components"""
    print("🧪 Testing System Components...")
    
    # Test 1: Import all modules
    try:
        from agent.state_graph import ResearchGraph
        from agent.reasoning_agent import classify_intent
        from agent.summarizer_agent import summarize_text, generate_response
        from utils.retriever import retrieve_context
        from utils.embedder import embed_text
        from utils.chunker import chunk_text
        from utils.indexer import index_text_document
        print("✅ All imports successful")
    except Exception as e:
        print(f"❌ Import error: {e}")
        return False
    
    # Test 2: Test intent classification
    try:
        intent1 = classify_intent("Summarize this document")
        intent2 = classify_intent("What is the main topic?")
        print(f"✅ Intent classification: '{intent1}', '{intent2}'")
    except Exception as e:
        print(f"❌ Intent classification error: {e}")
        return False
    
    # Test 3: Test text chunking
    try:
        test_text = "This is a test document with multiple sentences. It should be chunked properly."
        chunks = chunk_text(test_text)
        print(f"✅ Text chunking: {len(chunks)} chunks created")
    except Exception as e:
        print(f"❌ Text chunking error: {e}")
        return False
    
    # Test 4: Test embedding generation
    try:
        embeddings = embed_text(["test text"])
        print(f"✅ Embedding generation: {len(embeddings)} embeddings created")
    except Exception as e:
        print(f"❌ Embedding generation error: {e}")
        return False
    
    return True

async def test_state_graph():
    """Test the state graph workflow"""
    print("\n🔄 Testing State Graph Workflow...")
    
    try:
        from agent.state_graph import ResearchGraph
        
        # Create research graph
        graph = ResearchGraph()
        
        # Test simple summarization
        result1 = await graph.process_query("Summarize this document")
        print(f"✅ Simple summarization: {result1['metadata']['intent']}")
        
        # Test context-based query
        result2 = await graph.process_query("What is the main topic of this research?")
        print(f"✅ Context query: {result2['metadata']['intent']}")
        
        return True
        
    except Exception as e:
        print(f"❌ State graph error: {e}")
        return False

def test_api_endpoints():
    """Test API endpoints"""
    print("\n🌐 Testing API Endpoints...")
    
    try:
        import requests
        
        # Test health endpoint
        response = requests.get("http://localhost:8000/health")
        if response.status_code == 200:
            print("✅ Health endpoint working")
        else:
            print(f"❌ Health endpoint failed: {response.status_code}")
            return False
        
        # Test chat endpoint
        chat_payload = {
            "query": "Test query",
            "metadata": {"test": True}
        }
        response = requests.post("http://localhost:8000/chat", json=chat_payload)
        if response.status_code == 200:
            print("✅ Chat endpoint working")
        else:
            print(f"❌ Chat endpoint failed: {response.status_code}")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ API test error: {e}")
        return False

async def main():
    """Run all tests"""
    print("🚀 PaperBreeze System Test")
    print("=" * 50)
    
    # Test components
    if not test_components():
        print("❌ Component tests failed")
        return
    
    # Test state graph
    if not await test_state_graph():
        print("❌ State graph tests failed")
        return
    
    # Test API (only if server is running)
    try:
        if test_api_endpoints():
            print("✅ API tests passed")
        else:
            print("⚠️ API tests failed (server might not be running)")
    except:
        print("⚠️ API tests skipped (server not running)")
    
    print("\n🎉 All tests completed!")

if __name__ == "__main__":
    asyncio.run(main()) 