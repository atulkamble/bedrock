# AWS Bedrock - CLI Commands

## Table of Contents
1. [Setup](#setup)
2. [Model Management](#model-management)
3. [Inference Commands](#inference-commands)
4. [Knowledge Bases](#knowledge-bases)
5. [Agents](#agents)
6. [Guardrails](#guardrails)
7. [Model Customization](#model-customization)

## Setup

### Install AWS CLI

```bash
# macOS
brew install awscli

# Verify installation
aws --version
```

### Configure AWS Credentials

```bash
# Interactive configuration
aws configure

# Set specific profile
aws configure --profile bedrock-dev

# Environment variables
export AWS_ACCESS_KEY_ID=your_access_key
export AWS_SECRET_ACCESS_KEY=your_secret_key
export AWS_DEFAULT_REGION=us-east-1
```

### Verify Bedrock Access

```bash
# Check available regions for Bedrock
aws bedrock list-foundation-models --region us-east-1

# List available models
aws bedrock list-foundation-models \
    --region us-east-1 \
    --output table
```

## Model Management

### List Foundation Models

```bash
# List all available models
aws bedrock list-foundation-models \
    --region us-east-1

# Filter by provider
aws bedrock list-foundation-models \
    --by-provider anthropic \
    --region us-east-1

# Filter by output modality
aws bedrock list-foundation-models \
    --by-output-modality TEXT \
    --region us-east-1

# Filter by inference type
aws bedrock list-foundation-models \
    --by-inference-type ON_DEMAND \
    --region us-east-1

# Get specific model details
aws bedrock get-foundation-model \
    --model-identifier anthropic.claude-3-sonnet-20240229-v1:0 \
    --region us-east-1
```

### Model Access Management

```bash
# List model access status
aws bedrock list-model-customization-jobs \
    --region us-east-1

# Note: Model access is typically managed through AWS Console
# You need to request access for each model family
```

## Inference Commands

### Text Generation (InvokeModel)

#### Claude 3 Sonnet

```bash
# Basic text generation
aws bedrock-runtime invoke-model \
    --model-id anthropic.claude-3-sonnet-20240229-v1:0 \
    --body '{
        "anthropic_version": "bedrock-2023-05-31",
        "max_tokens": 1024,
        "messages": [
            {
                "role": "user",
                "content": "Explain quantum computing in simple terms"
            }
        ]
    }' \
    --region us-east-1 \
    output.json

# View response
cat output.json | jq '.content[0].text'
```

#### Claude with System Prompt

```bash
aws bedrock-runtime invoke-model \
    --model-id anthropic.claude-3-sonnet-20240229-v1:0 \
    --body '{
        "anthropic_version": "bedrock-2023-05-31",
        "max_tokens": 2048,
        "system": "You are a helpful coding assistant specialized in Python",
        "messages": [
            {
                "role": "user",
                "content": "Write a function to calculate fibonacci numbers"
            }
        ],
        "temperature": 0.7,
        "top_p": 0.9
    }' \
    --region us-east-1 \
    output.json
```

#### Amazon Titan

```bash
aws bedrock-runtime invoke-model \
    --model-id amazon.titan-text-express-v1 \
    --body '{
        "inputText": "Write a professional email about project updates",
        "textGenerationConfig": {
            "maxTokenCount": 512,
            "temperature": 0.7,
            "topP": 0.9,
            "stopSequences": []
        }
    }' \
    --region us-east-1 \
    output.json

# Extract response
cat output.json | jq -r '.results[0].outputText'
```

#### Meta Llama 3

```bash
aws bedrock-runtime invoke-model \
    --model-id meta.llama3-70b-instruct-v1:0 \
    --body '{
        "prompt": "Explain the concept of recursion with an example",
        "max_gen_len": 512,
        "temperature": 0.7,
        "top_p": 0.9
    }' \
    --region us-east-1 \
    output.json
```

#### Cohere Command

```bash
aws bedrock-runtime invoke-model \
    --model-id cohere.command-r-v1:0 \
    --body '{
        "message": "What are the benefits of cloud computing?",
        "max_tokens": 1000,
        "temperature": 0.7
    }' \
    --region us-east-1 \
    output.json
```

### Streaming Inference

```bash
# Invoke model with streaming
aws bedrock-runtime invoke-model-with-response-stream \
    --model-id anthropic.claude-3-sonnet-20240229-v1:0 \
    --body '{
        "anthropic_version": "bedrock-2023-05-31",
        "max_tokens": 1024,
        "messages": [
            {
                "role": "user",
                "content": "Write a short story about AI"
            }
        ]
    }' \
    --region us-east-1 \
    output.txt
```

### Image Generation

#### Stable Diffusion XL

```bash
# Generate image
aws bedrock-runtime invoke-model \
    --model-id stability.stable-diffusion-xl-v1 \
    --body '{
        "text_prompts": [
            {
                "text": "A serene mountain landscape at sunset, photorealistic",
                "weight": 1.0
            }
        ],
        "cfg_scale": 10,
        "steps": 50,
        "seed": 42,
        "width": 1024,
        "height": 1024
    }' \
    --region us-east-1 \
    output.json

# Extract and save base64 image
cat output.json | jq -r '.artifacts[0].base64' | base64 -d > image.png
```

#### Image-to-Image

```bash
# Convert existing image to base64
base64 -i input_image.png > image_base64.txt

# Generate variation
aws bedrock-runtime invoke-model \
    --model-id stability.stable-diffusion-xl-v1 \
    --body '{
        "text_prompts": [
            {
                "text": "Transform into watercolor painting style",
                "weight": 1.0
            }
        ],
        "init_image": "'$(cat image_base64.txt)'",
        "cfg_scale": 10,
        "image_strength": 0.5,
        "steps": 50
    }' \
    --region us-east-1 \
    output.json
```

### Embeddings

#### Titan Embeddings

```bash
# Generate text embeddings
aws bedrock-runtime invoke-model \
    --model-id amazon.titan-embed-text-v1 \
    --body '{
        "inputText": "Machine learning is transforming industries"
    }' \
    --region us-east-1 \
    output.json

# View embeddings
cat output.json | jq '.embedding'
```

#### Cohere Embeddings

```bash
aws bedrock-runtime invoke-model \
    --model-id cohere.embed-english-v3 \
    --body '{
        "texts": ["Hello world", "AWS Bedrock is great"],
        "input_type": "search_document"
    }' \
    --region us-east-1 \
    output.json
```

## Knowledge Bases

### Create Knowledge Base

```bash
# Create knowledge base
aws bedrock-agent create-knowledge-base \
    --name "my-knowledge-base" \
    --description "Company documentation knowledge base" \
    --role-arn "arn:aws:iam::ACCOUNT_ID:role/BedrockKnowledgeBaseRole" \
    --knowledge-base-configuration '{
        "type": "VECTOR",
        "vectorKnowledgeBaseConfiguration": {
            "embeddingModelArn": "arn:aws:bedrock:us-east-1::foundation-model/amazon.titan-embed-text-v1"
        }
    }' \
    --storage-configuration '{
        "type": "OPENSEARCH_SERVERLESS",
        "opensearchServerlessConfiguration": {
            "collectionArn": "arn:aws:aoss:us-east-1:ACCOUNT_ID:collection/COLLECTION_ID",
            "vectorIndexName": "bedrock-knowledge-base",
            "fieldMapping": {
                "vectorField": "vector",
                "textField": "text",
                "metadataField": "metadata"
            }
        }
    }' \
    --region us-east-1
```

### List Knowledge Bases

```bash
aws bedrock-agent list-knowledge-bases \
    --region us-east-1 \
    --output table
```

### Create Data Source

```bash
# Add S3 data source to knowledge base
aws bedrock-agent create-data-source \
    --knowledge-base-id "KB123456" \
    --name "s3-documents" \
    --data-source-configuration '{
        "type": "S3",
        "s3Configuration": {
            "bucketArn": "arn:aws:s3:::my-documents-bucket"
        }
    }' \
    --region us-east-1
```

### Sync Data Source

```bash
# Start ingestion job
aws bedrock-agent start-ingestion-job \
    --knowledge-base-id "KB123456" \
    --data-source-id "DS123456" \
    --region us-east-1

# Check ingestion status
aws bedrock-agent list-ingestion-jobs \
    --knowledge-base-id "KB123456" \
    --data-source-id "DS123456" \
    --region us-east-1
```

### Query Knowledge Base

```bash
# Retrieve and generate
aws bedrock-agent-runtime retrieve-and-generate \
    --input '{
        "text": "What is our company policy on remote work?"
    }' \
    --retrieve-and-generate-configuration '{
        "type": "KNOWLEDGE_BASE",
        "knowledgeBaseConfiguration": {
            "knowledgeBaseId": "KB123456",
            "modelArn": "arn:aws:bedrock:us-east-1::foundation-model/anthropic.claude-3-sonnet-20240229-v1:0"
        }
    }' \
    --region us-east-1
```

## Agents

### Create Agent

```bash
aws bedrock-agent create-agent \
    --agent-name "customer-service-agent" \
    --foundation-model "anthropic.claude-3-sonnet-20240229-v1:0" \
    --instruction "You are a helpful customer service agent. Answer questions about products and help with orders." \
    --agent-resource-role-arn "arn:aws:iam::ACCOUNT_ID:role/BedrockAgentRole" \
    --region us-east-1
```

### List Agents

```bash
aws bedrock-agent list-agents \
    --region us-east-1 \
    --output table
```

### Create Agent Action Group

```bash
# Create action group with Lambda function
aws bedrock-agent create-agent-action-group \
    --agent-id "AGENT123" \
    --agent-version "DRAFT" \
    --action-group-name "order-actions" \
    --action-group-executor '{
        "lambda": "arn:aws:lambda:us-east-1:ACCOUNT_ID:function:order-handler"
    }' \
    --api-schema '{
        "payload": "{\"openapi\":\"3.0.0\",\"info\":{\"title\":\"Order API\"},\"paths\":{\"/orders\":{\"get\":{\"description\":\"Get order status\"}}}}"
    }' \
    --region us-east-1
```

### Prepare Agent

```bash
# Prepare agent for use
aws bedrock-agent prepare-agent \
    --agent-id "AGENT123" \
    --region us-east-1
```

### Invoke Agent

```bash
# Start agent session
aws bedrock-agent-runtime invoke-agent \
    --agent-id "AGENT123" \
    --agent-alias-id "ALIAS123" \
    --session-id "session-001" \
    --input-text "What's the status of order #12345?" \
    --region us-east-1 \
    output.txt
```

## Guardrails

### Create Guardrail

```bash
aws bedrock create-guardrail \
    --name "content-filter" \
    --description "Filter inappropriate content" \
    --content-policy-config '{
        "filtersConfig": [
            {
                "type": "SEXUAL",
                "inputStrength": "HIGH",
                "outputStrength": "HIGH"
            },
            {
                "type": "VIOLENCE",
                "inputStrength": "HIGH",
                "outputStrength": "HIGH"
            },
            {
                "type": "HATE",
                "inputStrength": "HIGH",
                "outputStrength": "HIGH"
            },
            {
                "type": "INSULTS",
                "inputStrength": "MEDIUM",
                "outputStrength": "MEDIUM"
            }
        ]
    }' \
    --blocked-input-messaging "Sorry, I cannot process that request." \
    --blocked-outputs-messaging "I cannot provide that information." \
    --region us-east-1
```

### List Guardrails

```bash
aws bedrock list-guardrails \
    --region us-east-1
```

### Apply Guardrail to Inference

```bash
aws bedrock-runtime invoke-model \
    --model-id anthropic.claude-3-sonnet-20240229-v1:0 \
    --guardrail-identifier "GUARDRAIL_ID" \
    --guardrail-version "1" \
    --body '{
        "anthropic_version": "bedrock-2023-05-31",
        "max_tokens": 1024,
        "messages": [
            {
                "role": "user",
                "content": "Your message here"
            }
        ]
    }' \
    --region us-east-1 \
    output.json
```

## Model Customization

### Create Fine-Tuning Job

```bash
# Create model customization job
aws bedrock create-model-customization-job \
    --job-name "custom-claude-finance" \
    --custom-model-name "claude-finance-advisor" \
    --role-arn "arn:aws:iam::ACCOUNT_ID:role/BedrockCustomizationRole" \
    --base-model-identifier "anthropic.claude-3-sonnet-20240229-v1:0" \
    --training-data-config '{
        "s3Uri": "s3://my-bucket/training-data/"
    }' \
    --output-data-config '{
        "s3Uri": "s3://my-bucket/output/"
    }' \
    --hyper-parameters '{
        "epochCount": "3",
        "batchSize": "8",
        "learningRate": "0.00001"
    }' \
    --region us-east-1
```

### List Customization Jobs

```bash
aws bedrock list-model-customization-jobs \
    --region us-east-1 \
    --output table

# Get specific job
aws bedrock get-model-customization-job \
    --job-identifier "job-123" \
    --region us-east-1
```

### List Custom Models

```bash
aws bedrock list-custom-models \
    --region us-east-1
```

## Monitoring and Logging

### CloudWatch Logs

```bash
# View Bedrock logs
aws logs tail /aws/bedrock/modelinvocations \
    --follow \
    --region us-east-1

# Filter logs
aws logs filter-log-events \
    --log-group-name /aws/bedrock/modelinvocations \
    --filter-pattern "ERROR" \
    --region us-east-1
```

### CloudTrail Events

```bash
# View Bedrock API calls
aws cloudtrail lookup-events \
    --lookup-attributes AttributeKey=EventSource,AttributeValue=bedrock.amazonaws.com \
    --region us-east-1
```

### Usage Metrics

```bash
# Get token usage metrics
aws cloudwatch get-metric-statistics \
    --namespace AWS/Bedrock \
    --metric-name TokensUsed \
    --dimensions Name=ModelId,Value=anthropic.claude-3-sonnet-20240229-v1:0 \
    --start-time 2024-01-01T00:00:00Z \
    --end-time 2024-01-02T00:00:00Z \
    --period 3600 \
    --statistics Sum \
    --region us-east-1
```

## Useful Shell Scripts

### Batch Processing

```bash
#!/bin/bash
# Process multiple prompts from file

while IFS= read -r prompt; do
    echo "Processing: $prompt"
    aws bedrock-runtime invoke-model \
        --model-id anthropic.claude-3-sonnet-20240229-v1:0 \
        --body "{
            \"anthropic_version\": \"bedrock-2023-05-31\",
            \"max_tokens\": 512,
            \"messages\": [{\"role\": \"user\", \"content\": \"$prompt\"}]
        }" \
        --region us-east-1 \
        "output_$(echo $prompt | md5).json"
done < prompts.txt
```

### Cost Estimation

```bash
#!/bin/bash
# Estimate token costs

INPUT_TOKENS=1000000
OUTPUT_TOKENS=500000
INPUT_PRICE=0.003  # per 1K tokens
OUTPUT_PRICE=0.015

INPUT_COST=$(echo "$INPUT_TOKENS / 1000 * $INPUT_PRICE" | bc -l)
OUTPUT_COST=$(echo "$OUTPUT_TOKENS / 1000 * $OUTPUT_PRICE" | bc -l)
TOTAL=$(echo "$INPUT_COST + $OUTPUT_COST" | bc -l)

echo "Estimated Cost: \$$TOTAL"
```

## Tips and Best Practices

1. **Always specify region**: Bedrock availability varies by region
2. **Use jq for JSON**: Parse responses easily with jq
3. **Set resource limits**: Prevent runaway costs
4. **Enable CloudWatch**: Monitor usage and errors
5. **Use profiles**: Separate dev/prod credentials
6. **Cache responses**: For repeated queries
7. **Implement retry logic**: Handle rate limits
8. **Version control**: Track model versions used
