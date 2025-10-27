# AWS Bedrock - Code Snippets

## Table of Contents
1. [Python SDK (Boto3)](#python-sdk-boto3)
2. [JavaScript/Node.js](#javascriptnodejs)
3. [Java](#java)
4. [Common Patterns](#common-patterns)
5. [Error Handling](#error-handling)

## Python SDK (Boto3)

### Setup and Configuration

```python
import boto3
import json
from botocore.exceptions import ClientError

# Initialize Bedrock client
bedrock = boto3.client(
    service_name='bedrock',
    region_name='us-east-1'
)

# Initialize Bedrock Runtime client (for inference)
bedrock_runtime = boto3.client(
    service_name='bedrock-runtime',
    region_name='us-east-1'
)

# With specific profile
session = boto3.Session(profile_name='bedrock-dev')
bedrock_runtime = session.client('bedrock-runtime', region_name='us-east-1')
```

### Text Generation - Claude 3

```python
def generate_text_claude(prompt, max_tokens=1024, temperature=0.7):
    """Generate text using Claude 3 Sonnet"""
    
    body = json.dumps({
        "anthropic_version": "bedrock-2023-05-31",
        "max_tokens": max_tokens,
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ],
        "temperature": temperature,
        "top_p": 0.9
    })
    
    try:
        response = bedrock_runtime.invoke_model(
            modelId='anthropic.claude-3-sonnet-20240229-v1:0',
            body=body
        )
        
        response_body = json.loads(response['body'].read())
        return response_body['content'][0]['text']
        
    except ClientError as e:
        print(f"Error: {e}")
        return None

# Usage
result = generate_text_claude("Explain quantum computing in simple terms")
print(result)
```

### Text Generation with System Prompt

```python
def generate_with_system_prompt(system_prompt, user_prompt, max_tokens=2048):
    """Generate text with system prompt"""
    
    body = json.dumps({
        "anthropic_version": "bedrock-2023-05-31",
        "max_tokens": max_tokens,
        "system": system_prompt,
        "messages": [
            {
                "role": "user",
                "content": user_prompt
            }
        ],
        "temperature": 0.7
    })
    
    response = bedrock_runtime.invoke_model(
        modelId='anthropic.claude-3-sonnet-20240229-v1:0',
        body=body
    )
    
    response_body = json.loads(response['body'].read())
    return response_body['content'][0]['text']

# Usage
system = "You are a Python expert. Provide concise, well-commented code."
user = "Write a function to reverse a linked list"
code = generate_with_system_prompt(system, user)
print(code)
```

### Conversational Chat

```python
def chat_conversation(messages, max_tokens=1024):
    """
    Continue a conversation with Claude
    messages: List of dicts with 'role' and 'content'
    """
    
    body = json.dumps({
        "anthropic_version": "bedrock-2023-05-31",
        "max_tokens": max_tokens,
        "messages": messages
    })
    
    response = bedrock_runtime.invoke_model(
        modelId='anthropic.claude-3-sonnet-20240229-v1:0',
        body=body
    )
    
    response_body = json.loads(response['body'].read())
    return response_body['content'][0]['text']

# Usage
conversation = [
    {"role": "user", "content": "What is Python?"},
    {"role": "assistant", "content": "Python is a high-level programming language..."},
    {"role": "user", "content": "What are its main features?"}
]

response = chat_conversation(conversation)
print(response)
```

### Streaming Response

```python
def stream_text_claude(prompt):
    """Stream response from Claude"""
    
    body = json.dumps({
        "anthropic_version": "bedrock-2023-05-31",
        "max_tokens": 1024,
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ]
    })
    
    response = bedrock_runtime.invoke_model_with_response_stream(
        modelId='anthropic.claude-3-sonnet-20240229-v1:0',
        body=body
    )
    
    stream = response.get('body')
    if stream:
        for event in stream:
            chunk = event.get('chunk')
            if chunk:
                chunk_obj = json.loads(chunk.get('bytes').decode())
                if chunk_obj['type'] == 'content_block_delta':
                    if chunk_obj['delta']['type'] == 'text_delta':
                        print(chunk_obj['delta']['text'], end='', flush=True)

# Usage
stream_text_claude("Write a poem about AI")
```

### Amazon Titan Text

```python
def generate_text_titan(prompt, max_tokens=512):
    """Generate text using Amazon Titan"""
    
    body = json.dumps({
        "inputText": prompt,
        "textGenerationConfig": {
            "maxTokenCount": max_tokens,
            "temperature": 0.7,
            "topP": 0.9,
            "stopSequences": []
        }
    })
    
    response = bedrock_runtime.invoke_model(
        modelId='amazon.titan-text-express-v1',
        body=body
    )
    
    response_body = json.loads(response['body'].read())
    return response_body['results'][0]['outputText']

# Usage
result = generate_text_titan("Write a professional email about project delays")
print(result)
```

### Meta Llama 3

```python
def generate_text_llama(prompt, max_tokens=512):
    """Generate text using Llama 3"""
    
    body = json.dumps({
        "prompt": prompt,
        "max_gen_len": max_tokens,
        "temperature": 0.7,
        "top_p": 0.9
    })
    
    response = bedrock_runtime.invoke_model(
        modelId='meta.llama3-70b-instruct-v1:0',
        body=body
    )
    
    response_body = json.loads(response['body'].read())
    return response_body['generation']

# Usage
result = generate_text_llama("Explain recursion with examples")
print(result)
```

### Image Generation - Stable Diffusion

```python
import base64
from PIL import Image
from io import BytesIO

def generate_image(prompt, width=1024, height=1024, seed=42):
    """Generate image using Stable Diffusion XL"""
    
    body = json.dumps({
        "text_prompts": [
            {
                "text": prompt,
                "weight": 1.0
            }
        ],
        "cfg_scale": 10,
        "steps": 50,
        "seed": seed,
        "width": width,
        "height": height
    })
    
    response = bedrock_runtime.invoke_model(
        modelId='stability.stable-diffusion-xl-v1',
        body=body
    )
    
    response_body = json.loads(response['body'].read())
    
    # Decode base64 image
    image_data = base64.b64decode(response_body['artifacts'][0]['base64'])
    image = Image.open(BytesIO(image_data))
    
    return image

# Usage
image = generate_image("A serene mountain landscape at sunset, photorealistic")
image.save("output.png")
image.show()
```

### Image-to-Image Transformation

```python
def transform_image(input_image_path, prompt, strength=0.5):
    """Transform existing image"""
    
    # Read and encode input image
    with open(input_image_path, "rb") as image_file:
        input_image = base64.b64encode(image_file.read()).decode('utf-8')
    
    body = json.dumps({
        "text_prompts": [
            {
                "text": prompt,
                "weight": 1.0
            }
        ],
        "init_image": input_image,
        "cfg_scale": 10,
        "image_strength": strength,
        "steps": 50
    })
    
    response = bedrock_runtime.invoke_model(
        modelId='stability.stable-diffusion-xl-v1',
        body=body
    )
    
    response_body = json.loads(response['body'].read())
    image_data = base64.b64decode(response_body['artifacts'][0]['base64'])
    image = Image.open(BytesIO(image_data))
    
    return image

# Usage
transformed = transform_image("input.png", "watercolor painting style")
transformed.save("watercolor.png")
```

### Text Embeddings

```python
def get_embeddings(text):
    """Generate embeddings using Titan"""
    
    body = json.dumps({
        "inputText": text
    })
    
    response = bedrock_runtime.invoke_model(
        modelId='amazon.titan-embed-text-v1',
        body=body
    )
    
    response_body = json.loads(response['body'].read())
    return response_body['embedding']

# Usage
embedding = get_embeddings("Machine learning is transforming industries")
print(f"Embedding dimension: {len(embedding)}")
print(f"First 5 values: {embedding[:5]}")
```

### Batch Embeddings

```python
def get_batch_embeddings(texts):
    """Generate embeddings for multiple texts"""
    embeddings = []
    
    for text in texts:
        body = json.dumps({"inputText": text})
        response = bedrock_runtime.invoke_model(
            modelId='amazon.titan-embed-text-v1',
            body=body
        )
        response_body = json.loads(response['body'].read())
        embeddings.append(response_body['embedding'])
    
    return embeddings

# Usage
texts = [
    "AWS Bedrock is a managed AI service",
    "Machine learning models can be deployed easily",
    "Natural language processing enables chatbots"
]
embeddings = get_batch_embeddings(texts)
print(f"Generated {len(embeddings)} embeddings")
```

### Knowledge Base Query

```python
def query_knowledge_base(question, kb_id, model_arn):
    """Query knowledge base using RAG"""
    
    bedrock_agent = boto3.client('bedrock-agent-runtime', region_name='us-east-1')
    
    response = bedrock_agent.retrieve_and_generate(
        input={
            'text': question
        },
        retrieveAndGenerateConfiguration={
            'type': 'KNOWLEDGE_BASE',
            'knowledgeBaseConfiguration': {
                'knowledgeBaseId': kb_id,
                'modelArn': model_arn
            }
        }
    )
    
    return response['output']['text']

# Usage
kb_id = "YOUR_KB_ID"
model_arn = "arn:aws:bedrock:us-east-1::foundation-model/anthropic.claude-3-sonnet-20240229-v1:0"
answer = query_knowledge_base("What is our refund policy?", kb_id, model_arn)
print(answer)
```

### List Available Models

```python
def list_models(provider=None):
    """List available foundation models"""
    
    params = {}
    if provider:
        params['byProvider'] = provider
    
    response = bedrock.list_foundation_models(**params)
    
    models = []
    for model in response['modelSummaries']:
        models.append({
            'modelId': model['modelId'],
            'modelName': model['modelName'],
            'provider': model['providerName'],
            'input_modalities': model.get('inputModalities', []),
            'output_modalities': model.get('outputModalities', [])
        })
    
    return models

# Usage
all_models = list_models()
for model in all_models[:5]:
    print(f"{model['modelName']} ({model['provider']})")

# Filter by provider
claude_models = list_models(provider='Anthropic')
```

## JavaScript/Node.js

### Setup

```javascript
// Install: npm install @aws-sdk/client-bedrock @aws-sdk/client-bedrock-runtime

const { 
    BedrockClient, 
    ListFoundationModelsCommand 
} = require('@aws-sdk/client-bedrock');

const { 
    BedrockRuntimeClient, 
    InvokeModelCommand,
    InvokeModelWithResponseStreamCommand
} = require('@aws-sdk/client-bedrock-runtime');

// Initialize clients
const bedrockClient = new BedrockClient({ region: 'us-east-1' });
const bedrockRuntime = new BedrockRuntimeClient({ region: 'us-east-1' });
```

### Text Generation - Claude 3

```javascript
async function generateTextClaude(prompt, maxTokens = 1024) {
    const body = JSON.stringify({
        anthropic_version: "bedrock-2023-05-31",
        max_tokens: maxTokens,
        messages: [
            {
                role: "user",
                content: prompt
            }
        ],
        temperature: 0.7,
        top_p: 0.9
    });

    const command = new InvokeModelCommand({
        modelId: 'anthropic.claude-3-sonnet-20240229-v1:0',
        body: body,
        contentType: 'application/json',
        accept: 'application/json'
    });

    try {
        const response = await bedrockRuntime.send(command);
        const responseBody = JSON.parse(new TextDecoder().decode(response.body));
        return responseBody.content[0].text;
    } catch (error) {
        console.error('Error:', error);
        throw error;
    }
}

// Usage
generateTextClaude("Explain async/await in JavaScript")
    .then(result => console.log(result))
    .catch(error => console.error(error));
```

### Streaming Response

```javascript
async function streamTextClaude(prompt) {
    const body = JSON.stringify({
        anthropic_version: "bedrock-2023-05-31",
        max_tokens: 1024,
        messages: [
            {
                role: "user",
                content: prompt
            }
        ]
    });

    const command = new InvokeModelWithResponseStreamCommand({
        modelId: 'anthropic.claude-3-sonnet-20240229-v1:0',
        body: body,
        contentType: 'application/json',
        accept: 'application/json'
    });

    try {
        const response = await bedrockRuntime.send(command);
        
        for await (const event of response.body) {
            if (event.chunk) {
                const chunk = JSON.parse(new TextDecoder().decode(event.chunk.bytes));
                if (chunk.type === 'content_block_delta') {
                    if (chunk.delta?.type === 'text_delta') {
                        process.stdout.write(chunk.delta.text);
                    }
                }
            }
        }
    } catch (error) {
        console.error('Error:', error);
    }
}

// Usage
streamTextClaude("Write a story about space exploration");
```

### Amazon Titan

```javascript
async function generateTextTitan(prompt, maxTokens = 512) {
    const body = JSON.stringify({
        inputText: prompt,
        textGenerationConfig: {
            maxTokenCount: maxTokens,
            temperature: 0.7,
            topP: 0.9,
            stopSequences: []
        }
    });

    const command = new InvokeModelCommand({
        modelId: 'amazon.titan-text-express-v1',
        body: body,
        contentType: 'application/json',
        accept: 'application/json'
    });

    const response = await bedrockRuntime.send(command);
    const responseBody = JSON.parse(new TextDecoder().decode(response.body));
    return responseBody.results[0].outputText;
}

// Usage
generateTextTitan("Summarize the benefits of cloud computing")
    .then(console.log);
```

### Image Generation

```javascript
const fs = require('fs');

async function generateImage(prompt, seed = 42) {
    const body = JSON.stringify({
        text_prompts: [
            {
                text: prompt,
                weight: 1.0
            }
        ],
        cfg_scale: 10,
        steps: 50,
        seed: seed,
        width: 1024,
        height: 1024
    });

    const command = new InvokeModelCommand({
        modelId: 'stability.stable-diffusion-xl-v1',
        body: body,
        contentType: 'application/json',
        accept: 'application/json'
    });

    const response = await bedrockRuntime.send(command);
    const responseBody = JSON.parse(new TextDecoder().decode(response.body));
    
    // Save image
    const imageData = Buffer.from(responseBody.artifacts[0].base64, 'base64');
    fs.writeFileSync('output.png', imageData);
    
    return 'Image saved as output.png';
}

// Usage
generateImage("A futuristic city at night, cyberpunk style")
    .then(console.log);
```

### Embeddings

```javascript
async function getEmbeddings(text) {
    const body = JSON.stringify({
        inputText: text
    });

    const command = new InvokeModelCommand({
        modelId: 'amazon.titan-embed-text-v1',
        body: body,
        contentType: 'application/json',
        accept: 'application/json'
    });

    const response = await bedrockRuntime.send(command);
    const responseBody = JSON.parse(new TextDecoder().decode(response.body));
    return responseBody.embedding;
}

// Usage
getEmbeddings("Natural language processing")
    .then(embedding => console.log(`Dimension: ${embedding.length}`));
```

### List Models

```javascript
async function listModels(provider = null) {
    const params = {};
    if (provider) {
        params.byProvider = provider;
    }

    const command = new ListFoundationModelsCommand(params);
    const response = await bedrockClient.send(command);
    
    return response.modelSummaries.map(model => ({
        modelId: model.modelId,
        modelName: model.modelName,
        provider: model.providerName,
        inputModalities: model.inputModalities || [],
        outputModalities: model.outputModalities || []
    }));
}

// Usage
listModels('Anthropic')
    .then(models => models.forEach(m => console.log(m.modelName)));
```

## Java

### Setup

```xml
<!-- Add to pom.xml -->
<dependency>
    <groupId>software.amazon.awssdk</groupId>
    <artifactId>bedrock</artifactId>
</dependency>
<dependency>
    <groupId>software.amazon.awssdk</groupId>
    <artifactId>bedrockruntime</artifactId>
</dependency>
```

### Text Generation

```java
import software.amazon.awssdk.core.SdkBytes;
import software.amazon.awssdk.regions.Region;
import software.amazon.awssdk.services.bedrockruntime.BedrockRuntimeClient;
import software.amazon.awssdk.services.bedrockruntime.model.InvokeModelRequest;
import software.amazon.awssdk.services.bedrockruntime.model.InvokeModelResponse;
import org.json.JSONObject;
import org.json.JSONArray;

public class BedrockExample {
    
    public static String generateTextClaude(String prompt) {
        BedrockRuntimeClient client = BedrockRuntimeClient.builder()
            .region(Region.US_EAST_1)
            .build();
        
        JSONObject body = new JSONObject();
        body.put("anthropic_version", "bedrock-2023-05-31");
        body.put("max_tokens", 1024);
        
        JSONArray messages = new JSONArray();
        JSONObject message = new JSONObject();
        message.put("role", "user");
        message.put("content", prompt);
        messages.put(message);
        
        body.put("messages", messages);
        
        InvokeModelRequest request = InvokeModelRequest.builder()
            .modelId("anthropic.claude-3-sonnet-20240229-v1:0")
            .body(SdkBytes.fromUtf8String(body.toString()))
            .build();
        
        InvokeModelResponse response = client.invokeModel(request);
        JSONObject responseBody = new JSONObject(response.body().asUtf8String());
        
        return responseBody.getJSONArray("content")
            .getJSONObject(0)
            .getString("text");
    }
    
    public static void main(String[] args) {
        String result = generateTextClaude("Explain OOP principles");
        System.out.println(result);
    }
}
```

## Common Patterns

### Retry Logic with Exponential Backoff

```python
import time
from botocore.exceptions import ClientError

def invoke_with_retry(model_id, body, max_retries=3):
    """Invoke model with exponential backoff retry"""
    
    for attempt in range(max_retries):
        try:
            response = bedrock_runtime.invoke_model(
                modelId=model_id,
                body=body
            )
            return json.loads(response['body'].read())
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            
            if error_code == 'ThrottlingException':
                if attempt < max_retries - 1:
                    wait_time = (2 ** attempt) + (random.random())
                    print(f"Throttled. Retrying in {wait_time:.2f}s...")
                    time.sleep(wait_time)
                else:
                    raise
            else:
                raise
    
    return None
```

### Token Counting

```python
import tiktoken

def count_tokens(text, model="cl100k_base"):
    """Estimate token count for text"""
    encoding = tiktoken.get_encoding(model)
    return len(encoding.encode(text))

# Usage
prompt = "Your long prompt here..."
token_count = count_tokens(prompt)
print(f"Tokens: {token_count}")

# Adjust max_tokens based on prompt length
max_response_tokens = 4096 - token_count
```

### Prompt Templates

```python
class PromptTemplate:
    """Reusable prompt templates"""
    
    @staticmethod
    def summarize(text, length="brief"):
        return f"""Please provide a {length} summary of the following text:

{text}

Summary:"""
    
    @staticmethod
    def code_review(code, language):
        return f"""Review the following {language} code and provide feedback on:
1. Code quality
2. Best practices
3. Potential bugs
4. Suggestions for improvement

```{language}
{code}
```

Review:"""
    
    @staticmethod
    def translate(text, target_language):
        return f"""Translate the following text to {target_language}:

{text}

Translation:"""

# Usage
prompt = PromptTemplate.summarize("Long article text...", "detailed")
result = generate_text_claude(prompt)
```

### Response Caching

```python
import hashlib
import json
from functools import lru_cache

class BedrockCache:
    """Simple response caching"""
    
    def __init__(self):
        self.cache = {}
    
    def _generate_key(self, model_id, prompt, params):
        """Generate cache key"""
        content = f"{model_id}:{prompt}:{json.dumps(params, sort_keys=True)}"
        return hashlib.md5(content.encode()).hexdigest()
    
    def get(self, model_id, prompt, params):
        """Get cached response"""
        key = self._generate_key(model_id, prompt, params)
        return self.cache.get(key)
    
    def set(self, model_id, prompt, params, response):
        """Cache response"""
        key = self._generate_key(model_id, prompt, params)
        self.cache[key] = response
    
    def invoke_with_cache(self, model_id, prompt, **params):
        """Invoke model with caching"""
        cached = self.get(model_id, prompt, params)
        if cached:
            return cached
        
        # Generate new response
        response = generate_text_claude(prompt, **params)
        self.set(model_id, prompt, params, response)
        return response

# Usage
cache = BedrockCache()
result = cache.invoke_with_cache("claude-3-sonnet", "Hello", max_tokens=100)
```

## Error Handling

### Comprehensive Error Handling

```python
from botocore.exceptions import ClientError, BotoCoreError

def safe_invoke_model(model_id, body):
    """Invoke model with comprehensive error handling"""
    
    try:
        response = bedrock_runtime.invoke_model(
            modelId=model_id,
            body=body
        )
        return json.loads(response['body'].read())
        
    except ClientError as e:
        error_code = e.response['Error']['Code']
        error_message = e.response['Error']['Message']
        
        if error_code == 'ThrottlingException':
            print("Rate limit exceeded. Please retry later.")
        elif error_code == 'ValidationException':
            print(f"Invalid request: {error_message}")
        elif error_code == 'ModelTimeoutException':
            print("Model timed out. Try reducing request size.")
        elif error_code == 'AccessDeniedException':
            print("Access denied. Check IAM permissions.")
        elif error_code == 'ResourceNotFoundException':
            print("Model not found or not accessible in this region.")
        else:
            print(f"AWS Error ({error_code}): {error_message}")
        
        return None
        
    except BotoCoreError as e:
        print(f"Boto3 error: {e}")
        return None
        
    except Exception as e:
        print(f"Unexpected error: {e}")
        return None
```

### Validation

```python
def validate_request(prompt, max_tokens=4096):
    """Validate request parameters"""
    
    if not prompt or not prompt.strip():
        raise ValueError("Prompt cannot be empty")
    
    token_count = count_tokens(prompt)
    if token_count > max_tokens:
        raise ValueError(f"Prompt too long: {token_count} tokens (max: {max_tokens})")
    
    return True

# Usage
try:
    validate_request("Your prompt")
    result = generate_text_claude("Your prompt")
except ValueError as e:
    print(f"Validation error: {e}")
```
