# AWS Bedrock - Complete Guide

## Overview
This repository contains comprehensive materials for learning and working with AWS Bedrock, including theory, commands, code snippets, and practical projects.

## Contents

### 📚 Documentation
- `docs/01-theory.md` - Comprehensive AWS Bedrock theory and concepts
- `docs/02-commands.md` - AWS CLI commands for Bedrock
- `docs/03-snippets.md` - Code snippets for common operations
- `docs/04-best-practices.md` - Best practices and security guidelines

### 💻 Projects
1. **Basic Chat Application** (`projects/01-basic-chat/`)
   - Simple chatbot using Bedrock LLMs
   - Text generation with Claude

2. **Image Generation App** (`projects/02-image-generation/`)
   - Generate images using Stability AI models
   - Image-to-image transformations

3. **RAG Application** (`projects/03-rag-application/`)
   - Retrieval Augmented Generation
   - Knowledge base integration
   - Vector embeddings with Titan

4. **Streaming Chat** (`projects/04-streaming-chat/`)
   - Real-time streaming responses
   - WebSocket integration

5. **Multi-Agent System** (`projects/05-agents/`)
   - Bedrock Agents implementation
   - Function calling and tool use

## Prerequisites

- AWS Account with Bedrock access
- Python 3.8+
- Node.js 16+ (for some projects)
- AWS CLI configured
- Appropriate IAM permissions

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Configure AWS credentials
aws configure

# Enable Bedrock models (one-time setup)
# Go to AWS Console > Bedrock > Model access
```

## Model Access

Before using Bedrock, you need to request access to models:
1. Navigate to AWS Bedrock Console
2. Go to "Model access"
3. Request access to desired models (Claude, Titan, Stable Diffusion, etc.)

## License
MIT
