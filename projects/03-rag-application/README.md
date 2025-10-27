# Project 3: RAG Application with AWS Bedrock

Retrieval Augmented Generation (RAG) application using AWS Bedrock Knowledge Bases.

## Features

- Document ingestion from various sources
- Vector embeddings with Amazon Titan
- Semantic search
- Context-aware responses
- Multiple data source support

## Architecture

```
Documents (PDF, TXT, etc.)
    ↓
S3 Bucket
    ↓
Knowledge Base (OpenSearch Serverless)
    ↓
Embedding Model (Titan)
    ↓
Query → Retrieve Context → LLM (Claude) → Response
```

## Setup

### 1. Prerequisites

```bash
pip install -r requirements.txt
```

### 2. AWS Resources

Create the following AWS resources:

1. **S3 Bucket** for documents
2. **OpenSearch Serverless Collection**
3. **Bedrock Knowledge Base**
4. **IAM Roles** with appropriate permissions

### 3. Configuration

Edit `config.py` with your AWS resource IDs.

## Usage

### Ingest Documents

```python
python ingest_documents.py --source ./documents --bucket my-kb-bucket
```

### Query Knowledge Base

```python
python query_rag.py "What is our refund policy?"
```

### Run Web Interface

```python
python rag_web.py
```

## Example Queries

- "What are the system requirements?"
- "Explain the installation process"
- "What are the pricing plans?"
- "How do I troubleshoot connection issues?"

## Document Sources Supported

- PDF files
- Text files
- Word documents (.docx)
- Markdown files
- HTML files
