"""
RAG Configuration
"""

# AWS Configuration
AWS_REGION = 'us-east-1'

# Knowledge Base Configuration
KNOWLEDGE_BASE_ID = 'YOUR_KB_ID_HERE'  # Replace with your KB ID
DATA_SOURCE_ID = 'YOUR_DS_ID_HERE'     # Replace with your data source ID

# S3 Configuration
DOCUMENTS_BUCKET = 'your-documents-bucket'  # Replace with your bucket
DOCUMENTS_PREFIX = 'knowledge-base/'

# Model Configuration
EMBEDDING_MODEL_ID = 'amazon.titan-embed-text-v1'
LLM_MODEL_ID = 'anthropic.claude-3-sonnet-20240229-v1:0'

# Generation Configuration
MAX_TOKENS = 2048
TEMPERATURE = 0.7
TOP_P = 0.9

# Retrieval Configuration
NUMBER_OF_RESULTS = 5  # Number of relevant chunks to retrieve
MIN_SCORE_THRESHOLD = 0.7  # Minimum relevance score

# System Prompt for RAG
RAG_SYSTEM_PROMPT = """You are a helpful assistant that answers questions based on the provided context.

Guidelines:
1. Answer questions using ONLY the information from the provided context
2. If the context doesn't contain enough information, say so
3. Be concise but thorough
4. Cite specific parts of the context when relevant
5. If you're uncertain, express that uncertainty

Do not make up information or use knowledge outside the provided context.
"""

# Chunking Configuration (for custom ingestion)
CHUNK_SIZE = 1000  # Characters per chunk
CHUNK_OVERLAP = 200  # Overlap between chunks
