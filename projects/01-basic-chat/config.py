"""
AWS Bedrock Chat Configuration
"""

# AWS Configuration
AWS_REGION = 'us-east-1'

# Model Configuration
MODEL_CONFIG = {
    'claude-3-sonnet': {
        'model_id': 'anthropic.claude-3-sonnet-20240229-v1:0',
        'max_tokens': 2048,
        'temperature': 0.7,
        'top_p': 0.9
    },
    'claude-3-haiku': {
        'model_id': 'anthropic.claude-3-haiku-20240307-v1:0',
        'max_tokens': 2048,
        'temperature': 0.7,
        'top_p': 0.9
    },
    'titan': {
        'model_id': 'amazon.titan-text-express-v1',
        'max_tokens': 1024,
        'temperature': 0.7,
        'top_p': 0.9
    }
}

# Default model
DEFAULT_MODEL = 'claude-3-haiku'

# System prompt
SYSTEM_PROMPT = "You are a helpful AI assistant. Provide clear, concise, and accurate responses."

# Chat settings
MAX_HISTORY = 10  # Number of previous messages to keep
ENABLE_STREAMING = True
