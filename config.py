# config.py

import os

# Pinecone
PINECONE_API_KEY = os.getenv('PINECONE_API_KEY')
PINECONE_ENVIRONMENT = os.getenv('PINECONE_ENVIRONMENT', 'us-east-1')
PINECONE_INDEX = os.getenv('PINECONE_INDEX', 'paperbreeze-new')

# Gemini
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
GEMINI_EMBED_MODEL = 'models/text-embedding-004'  # text-embedding-004
GEMINI_CHAT_MODEL = 'gemini-2.0-flash'  # or your preferred chat model 