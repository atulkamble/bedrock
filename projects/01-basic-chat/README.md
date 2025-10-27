# Project 1: Basic Chat Application with AWS Bedrock

This project demonstrates a simple chatbot using Claude 3 from AWS Bedrock.

## Features

- Text-based chat interface
- Conversation history
- Multiple model support
- Streaming responses
- CLI and web interface

## Setup

```bash
# Install dependencies
pip install -r requirements.txt

# Configure AWS credentials
aws configure

# Run CLI version
python chat_cli.py

# Run web version
python chat_web.py
```

## Usage

### CLI Version
```bash
python chat_cli.py
```

### Web Version
```bash
python chat_web.py
# Open browser to http://localhost:5000
```

## Configuration

Edit `config.py` to change:
- Model ID
- Max tokens
- Temperature
- Region

## Examples

```
You: What is machine learning?
Bot: Machine learning is a subset of artificial intelligence...

You: Give me an example
Bot: Sure! A common example is email spam detection...
```
