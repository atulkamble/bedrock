# AWS Bedrock - Best Practices

## Table of Contents
1. [Security](#security)
2. [Cost Optimization](#cost-optimization)
3. [Performance](#performance)
4. [Prompt Engineering](#prompt-engineering)
5. [Production Readiness](#production-readiness)

## Security

### IAM Permissions

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "BedrockInference",
      "Effect": "Allow",
      "Action": [
        "bedrock:InvokeModel",
        "bedrock:InvokeModelWithResponseStream"
      ],
      "Resource": [
        "arn:aws:bedrock:*::foundation-model/anthropic.claude-3-sonnet-20240229-v1:0",
        "arn:aws:bedrock:*::foundation-model/amazon.titan-text-express-v1"
      ]
    },
    {
      "Sid": "BedrockModelList",
      "Effect": "Allow",
      "Action": [
        "bedrock:ListFoundationModels",
        "bedrock:GetFoundationModel"
      ],
      "Resource": "*"
    }
  ]
}
```

### Use VPC Endpoints

```python
import boto3

# Create VPC endpoint for Bedrock
bedrock_runtime = boto3.client(
    'bedrock-runtime',
    region_name='us-east-1',
    endpoint_url='https://vpce-xxx.bedrock-runtime.us-east-1.vpce.amazonaws.com'
)
```

### Secrets Management

```python
import boto3
import json

def get_api_config():
    """Retrieve configuration from Secrets Manager"""
    client = boto3.client('secretsmanager', region_name='us-east-1')
    
    response = client.get_secret_value(SecretId='bedrock/config')
    return json.loads(response['SecretString'])

# Usage
config = get_api_config()
model_id = config['model_id']
max_tokens = config['max_tokens']
```

### Data Encryption

```python
# Enable encryption at rest
bedrock_runtime = boto3.client(
    'bedrock-runtime',
    region_name='us-east-1',
    config=boto3.session.Config(
        signature_version='v4',
        s3={'use_sse_kms_encryption': True}
    )
)
```

### Input Validation and Sanitization

```python
import re

def sanitize_input(user_input, max_length=10000):
    """Sanitize user input before sending to Bedrock"""
    
    # Remove excessive whitespace
    sanitized = re.sub(r'\s+', ' ', user_input).strip()
    
    # Truncate if too long
    if len(sanitized) > max_length:
        sanitized = sanitized[:max_length]
    
    # Remove potentially harmful patterns
    sanitized = re.sub(r'<script.*?</script>', '', sanitized, flags=re.DOTALL)
    
    return sanitized

# Usage
user_prompt = sanitize_input(untrusted_input)
```

## Cost Optimization

### Choose the Right Model

```python
# Model selection based on requirements
MODEL_TIERS = {
    'simple': 'anthropic.claude-3-haiku-20240307-v1:0',     # Cheapest
    'balanced': 'anthropic.claude-3-sonnet-20240229-v1:0',  # Mid-range
    'complex': 'anthropic.claude-3-opus-20240229-v1:0'      # Most capable
}

def select_model(task_complexity):
    """Select appropriate model based on task"""
    return MODEL_TIERS.get(task_complexity, MODEL_TIERS['balanced'])

# Usage
model = select_model('simple')  # Use cheaper model for simple tasks
```

### Token Optimization

```python
def optimize_prompt(prompt, max_tokens=4096):
    """Optimize prompt to reduce token usage"""
    
    # Remove redundant whitespace
    optimized = ' '.join(prompt.split())
    
    # Use concise instructions
    optimized = optimized.replace(
        "Please provide a detailed explanation",
        "Explain"
    )
    
    # Truncate if necessary
    token_count = count_tokens(optimized)
    if token_count > max_tokens * 0.8:  # Leave room for response
        # Implement smart truncation logic
        optimized = optimized[:int(max_tokens * 0.8 * 4)]  # ~4 chars per token
    
    return optimized
```

### Response Caching Strategy

```python
import redis
import hashlib
import json

class RedisCache:
    """Production-ready caching with Redis"""
    
    def __init__(self, host='localhost', port=6379, ttl=3600):
        self.redis = redis.Redis(host=host, port=port, decode_responses=True)
        self.ttl = ttl
    
    def _get_key(self, prompt, model_id, params):
        """Generate cache key"""
        cache_input = {
            'prompt': prompt,
            'model': model_id,
            'params': params
        }
        key_string = json.dumps(cache_input, sort_keys=True)
        return f"bedrock:{hashlib.sha256(key_string.encode()).hexdigest()}"
    
    def get(self, prompt, model_id, params):
        """Get cached response"""
        key = self._get_key(prompt, model_id, params)
        cached = self.redis.get(key)
        return json.loads(cached) if cached else None
    
    def set(self, prompt, model_id, params, response):
        """Cache response with TTL"""
        key = self._get_key(prompt, model_id, params)
        self.redis.setex(key, self.ttl, json.dumps(response))
```

### Batch Processing

```python
import asyncio
from concurrent.futures import ThreadPoolExecutor

async def process_batch(prompts, model_id, batch_size=10):
    """Process prompts in batches to optimize throughput"""
    
    results = []
    
    with ThreadPoolExecutor(max_workers=batch_size) as executor:
        loop = asyncio.get_event_loop()
        tasks = [
            loop.run_in_executor(
                executor,
                generate_text_claude,
                prompt
            )
            for prompt in prompts
        ]
        results = await asyncio.gather(*tasks)
    
    return results

# Usage
prompts = ["Prompt 1", "Prompt 2", "Prompt 3"]
results = asyncio.run(process_batch(prompts))
```

### Cost Monitoring

```python
import boto3
from datetime import datetime, timedelta

def get_bedrock_costs(days=30):
    """Get Bedrock costs from Cost Explorer"""
    
    ce = boto3.client('ce', region_name='us-east-1')
    
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=days)
    
    response = ce.get_cost_and_usage(
        TimePeriod={
            'Start': start_date.isoformat(),
            'End': end_date.isoformat()
        },
        Granularity='DAILY',
        Filter={
            'Dimensions': {
                'Key': 'SERVICE',
                'Values': ['Amazon Bedrock']
            }
        },
        Metrics=['UnblendedCost']
    )
    
    total_cost = sum(
        float(day['Total']['UnblendedCost']['Amount'])
        for day in response['ResultsByTime']
    )
    
    return total_cost

# Usage
cost = get_bedrock_costs(30)
print(f"Bedrock cost (last 30 days): ${cost:.2f}")
```

## Performance

### Connection Pooling

```python
import boto3
from botocore.config import Config

# Configure client with connection pooling
config = Config(
    max_pool_connections=50,
    retries={
        'max_attempts': 3,
        'mode': 'adaptive'
    },
    connect_timeout=5,
    read_timeout=60
)

bedrock_runtime = boto3.client(
    'bedrock-runtime',
    region_name='us-east-1',
    config=config
)
```

### Async Processing

```python
import asyncio
import aioboto3

async def async_generate_text(prompt, session):
    """Async text generation"""
    
    async with session.client('bedrock-runtime', region_name='us-east-1') as client:
        body = json.dumps({
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": 1024,
            "messages": [{"role": "user", "content": prompt}]
        })
        
        response = await client.invoke_model(
            modelId='anthropic.claude-3-sonnet-20240229-v1:0',
            body=body
        )
        
        response_body = json.loads(await response['body'].read())
        return response_body['content'][0]['text']

async def process_multiple_prompts(prompts):
    """Process multiple prompts concurrently"""
    
    session = aioboto3.Session()
    tasks = [async_generate_text(prompt, session) for prompt in prompts]
    return await asyncio.gather(*tasks)

# Usage
prompts = ["Question 1", "Question 2", "Question 3"]
results = asyncio.run(process_multiple_prompts(prompts))
```

### Streaming for Better UX

```python
def stream_response(prompt, callback):
    """Stream response with callback for real-time updates"""
    
    body = json.dumps({
        "anthropic_version": "bedrock-2023-05-31",
        "max_tokens": 1024,
        "messages": [{"role": "user", "content": prompt}]
    })
    
    response = bedrock_runtime.invoke_model_with_response_stream(
        modelId='anthropic.claude-3-sonnet-20240229-v1:0',
        body=body
    )
    
    full_response = ""
    for event in response.get('body'):
        chunk = event.get('chunk')
        if chunk:
            chunk_obj = json.loads(chunk.get('bytes').decode())
            if chunk_obj['type'] == 'content_block_delta':
                text = chunk_obj['delta'].get('text', '')
                full_response += text
                callback(text)  # Real-time callback
    
    return full_response

# Usage with WebSocket
def websocket_callback(text):
    """Send text to WebSocket client"""
    websocket.send(text)

stream_response("Tell me a story", websocket_callback)
```

### Request Timeout Handling

```python
from botocore.config import Config
from botocore.exceptions import ReadTimeoutError

config = Config(
    read_timeout=60,
    connect_timeout=5,
    retries={'max_attempts': 2}
)

def invoke_with_timeout(model_id, body, timeout=60):
    """Invoke with custom timeout"""
    
    client = boto3.client(
        'bedrock-runtime',
        config=Config(read_timeout=timeout)
    )
    
    try:
        response = client.invoke_model(modelId=model_id, body=body)
        return json.loads(response['body'].read())
    except ReadTimeoutError:
        print(f"Request timed out after {timeout}s")
        return None
```

## Prompt Engineering

### Effective Prompt Structure

```python
class PromptBuilder:
    """Build well-structured prompts"""
    
    @staticmethod
    def build_structured_prompt(
        task,
        context=None,
        examples=None,
        constraints=None,
        output_format=None
    ):
        """Build a comprehensive prompt"""
        
        parts = []
        
        # Task description
        parts.append(f"Task: {task}")
        
        # Context
        if context:
            parts.append(f"\nContext: {context}")
        
        # Examples (few-shot learning)
        if examples:
            parts.append("\nExamples:")
            for i, example in enumerate(examples, 1):
                parts.append(f"{i}. Input: {example['input']}")
                parts.append(f"   Output: {example['output']}")
        
        # Constraints
        if constraints:
            parts.append(f"\nConstraints: {', '.join(constraints)}")
        
        # Output format
        if output_format:
            parts.append(f"\nOutput Format: {output_format}")
        
        parts.append("\nPlease proceed:")
        
        return '\n'.join(parts)

# Usage
prompt = PromptBuilder.build_structured_prompt(
    task="Classify the sentiment of customer reviews",
    context="You are analyzing product reviews for an e-commerce platform",
    examples=[
        {"input": "Great product!", "output": "Positive"},
        {"input": "Terrible quality", "output": "Negative"}
    ],
    constraints=["Output must be one word: Positive, Negative, or Neutral"],
    output_format="Single word"
)
```

### Chain of Thought Prompting

```python
def chain_of_thought_prompt(question):
    """Use chain-of-thought for complex reasoning"""
    
    return f"""Let's solve this step by step:

Question: {question}

Please show your reasoning process:
1. First, identify what we know
2. Then, determine what we need to find
3. Finally, solve step by step

Your solution:"""

# Usage
result = generate_text_claude(
    chain_of_thought_prompt("If a train travels 120 km in 2 hours, how far will it travel in 5 hours at the same speed?")
)
```

### Role-Based Prompting

```python
def role_based_prompt(role, task, style=None):
    """Create prompts with specific roles"""
    
    prompt = f"You are a {role}. "
    
    if style:
        prompt += f"Use a {style} tone. "
    
    prompt += f"\n\n{task}"
    
    return prompt

# Usage
code_review = role_based_prompt(
    role="senior software engineer",
    task="Review this Python code for best practices:\n\n[code here]",
    style="constructive and educational"
)
```

### Few-Shot Learning

```python
def few_shot_prompt(task_description, examples, new_input):
    """Create few-shot learning prompt"""
    
    prompt = f"{task_description}\n\n"
    
    for example in examples:
        prompt += f"Input: {example['input']}\n"
        prompt += f"Output: {example['output']}\n\n"
    
    prompt += f"Input: {new_input}\nOutput:"
    
    return prompt

# Usage
examples = [
    {"input": "Hello", "output": "Hola"},
    {"input": "Goodbye", "output": "Adiós"},
    {"input": "Thank you", "output": "Gracias"}
]

prompt = few_shot_prompt(
    "Translate English to Spanish:",
    examples,
    "Good morning"
)
```

## Production Readiness

### Logging and Monitoring

```python
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('bedrock.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger('bedrock_app')

def monitored_invoke(model_id, prompt, **kwargs):
    """Invoke model with comprehensive logging"""
    
    start_time = datetime.now()
    
    logger.info(f"Starting inference with {model_id}")
    logger.debug(f"Prompt length: {len(prompt)} chars")
    
    try:
        response = generate_text_claude(prompt, **kwargs)
        
        duration = (datetime.now() - start_time).total_seconds()
        logger.info(f"Inference completed in {duration:.2f}s")
        logger.debug(f"Response length: {len(response)} chars")
        
        # Log metrics to CloudWatch
        cloudwatch = boto3.client('cloudwatch')
        cloudwatch.put_metric_data(
            Namespace='Bedrock/App',
            MetricData=[
                {
                    'MetricName': 'InferenceLatency',
                    'Value': duration,
                    'Unit': 'Seconds'
                },
                {
                    'MetricName': 'ResponseLength',
                    'Value': len(response),
                    'Unit': 'Count'
                }
            ]
        )
        
        return response
        
    except Exception as e:
        logger.error(f"Inference failed: {str(e)}", exc_info=True)
        raise
```

### Rate Limiting

```python
from time import time, sleep
from collections import deque

class RateLimiter:
    """Token bucket rate limiter"""
    
    def __init__(self, requests_per_second=10):
        self.requests_per_second = requests_per_second
        self.requests = deque()
    
    def wait_if_needed(self):
        """Wait if rate limit would be exceeded"""
        now = time()
        
        # Remove requests older than 1 second
        while self.requests and self.requests[0] < now - 1:
            self.requests.popleft()
        
        # Check if we're at the limit
        if len(self.requests) >= self.requests_per_second:
            sleep_time = 1 - (now - self.requests[0])
            if sleep_time > 0:
                sleep(sleep_time)
        
        self.requests.append(time())

# Usage
rate_limiter = RateLimiter(requests_per_second=5)

def rate_limited_invoke(prompt):
    rate_limiter.wait_if_needed()
    return generate_text_claude(prompt)
```

### Circuit Breaker Pattern

```python
from enum import Enum
from datetime import datetime, timedelta

class CircuitState(Enum):
    CLOSED = 1  # Normal operation
    OPEN = 2    # Failing, reject requests
    HALF_OPEN = 3  # Testing if service recovered

class CircuitBreaker:
    """Prevent cascading failures"""
    
    def __init__(self, failure_threshold=5, timeout=60):
        self.failure_threshold = failure_threshold
        self.timeout = timeout
        self.failures = 0
        self.last_failure_time = None
        self.state = CircuitState.CLOSED
    
    def call(self, func, *args, **kwargs):
        """Call function with circuit breaker protection"""
        
        if self.state == CircuitState.OPEN:
            if datetime.now() - self.last_failure_time > timedelta(seconds=self.timeout):
                self.state = CircuitState.HALF_OPEN
            else:
                raise Exception("Circuit breaker is OPEN")
        
        try:
            result = func(*args, **kwargs)
            self.on_success()
            return result
        except Exception as e:
            self.on_failure()
            raise
    
    def on_success(self):
        """Reset on successful call"""
        self.failures = 0
        self.state = CircuitState.CLOSED
    
    def on_failure(self):
        """Increment failures and open circuit if threshold reached"""
        self.failures += 1
        self.last_failure_time = datetime.now()
        
        if self.failures >= self.failure_threshold:
            self.state = CircuitState.OPEN

# Usage
circuit_breaker = CircuitBreaker(failure_threshold=3, timeout=60)

def protected_invoke(prompt):
    return circuit_breaker.call(generate_text_claude, prompt)
```

### Health Checks

```python
def health_check():
    """Check Bedrock service health"""
    
    try:
        # Simple inference to test connectivity
        body = json.dumps({
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": 10,
            "messages": [{"role": "user", "content": "Hi"}]
        })
        
        response = bedrock_runtime.invoke_model(
            modelId='anthropic.claude-3-haiku-20240307-v1:0',
            body=body
        )
        
        return {
            "status": "healthy",
            "timestamp": datetime.now().isoformat(),
            "latency": response['ResponseMetadata']['HTTPHeaders'].get('x-amzn-requestid')
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "timestamp": datetime.now().isoformat(),
            "error": str(e)
        }

# Usage in health endpoint
from flask import Flask, jsonify

app = Flask(__name__)

@app.route('/health')
def health():
    return jsonify(health_check())
```

### Graceful Degradation

```python
class BedrockWithFallback:
    """Implement fallback strategies"""
    
    def __init__(self):
        self.primary_model = 'anthropic.claude-3-sonnet-20240229-v1:0'
        self.fallback_model = 'anthropic.claude-3-haiku-20240307-v1:0'
        self.cache = {}
    
    def generate(self, prompt, use_cache=True):
        """Generate with fallback strategy"""
        
        # Try cache first
        if use_cache and prompt in self.cache:
            logger.info("Returning cached response")
            return self.cache[prompt]
        
        # Try primary model
        try:
            result = self._invoke_model(self.primary_model, prompt)
            self.cache[prompt] = result
            return result
        except Exception as e:
            logger.warning(f"Primary model failed: {e}")
        
        # Try fallback model
        try:
            logger.info("Using fallback model")
            result = self._invoke_model(self.fallback_model, prompt)
            return result
        except Exception as e:
            logger.error(f"Fallback model failed: {e}")
        
        # Return default response
        return "I apologize, but I'm unable to process your request at this time."
    
    def _invoke_model(self, model_id, prompt):
        """Internal method to invoke model"""
        body = json.dumps({
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": 1024,
            "messages": [{"role": "user", "content": prompt}]
        })
        
        response = bedrock_runtime.invoke_model(modelId=model_id, body=body)
        response_body = json.loads(response['body'].read())
        return response_body['content'][0]['text']
```

### Testing Strategy

```python
import unittest
from unittest.mock import Mock, patch

class TestBedrockIntegration(unittest.TestCase):
    """Unit tests for Bedrock integration"""
    
    @patch('boto3.client')
    def test_generate_text_success(self, mock_boto_client):
        """Test successful text generation"""
        
        # Mock response
        mock_response = {
            'body': Mock(read=Mock(return_value=json.dumps({
                'content': [{'text': 'Test response'}]
            }).encode()))
        }
        
        mock_client = Mock()
        mock_client.invoke_model.return_value = mock_response
        mock_boto_client.return_value = mock_client
        
        # Test
        result = generate_text_claude("Test prompt")
        self.assertEqual(result, "Test response")
    
    @patch('boto3.client')
    def test_generate_text_rate_limit(self, mock_boto_client):
        """Test rate limit handling"""
        
        mock_client = Mock()
        mock_client.invoke_model.side_effect = ClientError(
            {'Error': {'Code': 'ThrottlingException'}},
            'InvokeModel'
        )
        mock_boto_client.return_value = mock_client
        
        # Test
        with self.assertRaises(ClientError):
            generate_text_claude("Test prompt")

if __name__ == '__main__':
    unittest.main()
```

## General Best Practices

1. **Always validate inputs** before sending to Bedrock
2. **Implement proper error handling** for all scenarios
3. **Use guardrails** for production applications
4. **Monitor costs** regularly and set up billing alarms
5. **Cache responses** for repeated queries
6. **Use streaming** for better user experience
7. **Choose appropriate models** based on task complexity
8. **Implement rate limiting** to prevent quota exhaustion
9. **Log all interactions** for debugging and analysis
10. **Test thoroughly** before production deployment
11. **Use IAM roles** instead of hardcoded credentials
12. **Implement circuit breakers** for resilience
13. **Version your prompts** for reproducibility
14. **Monitor latency** and optimize as needed
15. **Follow security best practices** for sensitive data
