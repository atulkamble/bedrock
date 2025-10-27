# AWS Bedrock Quick Reference

## Essential Commands

### List Models
```bash
aws bedrock list-foundation-models --region us-east-1 --query 'modelSummaries[*].[modelName,modelId]' --output table
```

### Invoke Claude 3
```bash
aws bedrock-runtime invoke-model \
  --model-id anthropic.claude-3-sonnet-20240229-v1:0 \
  --body '{"anthropic_version":"bedrock-2023-05-31","max_tokens":1024,"messages":[{"role":"user","content":"Hello"}]}' \
  --region us-east-1 output.json
```

### Generate Image
```bash
aws bedrock-runtime invoke-model \
  --model-id stability.stable-diffusion-xl-v1 \
  --body '{"text_prompts":[{"text":"sunset over mountains"}],"cfg_scale":10,"steps":50}' \
  --region us-east-1 image.json
```

## Python Quick Start

```python
import boto3
import json

# Initialize client
bedrock = boto3.client('bedrock-runtime', region_name='us-east-1')

# Generate text
response = bedrock.invoke_model(
    modelId='anthropic.claude-3-sonnet-20240229-v1:0',
    body=json.dumps({
        "anthropic_version": "bedrock-2023-05-31",
        "max_tokens": 1024,
        "messages": [{"role": "user", "content": "Hello"}]
    })
)

result = json.loads(response['body'].read())
print(result['content'][0]['text'])
```

## Common Model IDs

### Text Models
- Claude 3 Opus: `anthropic.claude-3-opus-20240229-v1:0`
- Claude 3 Sonnet: `anthropic.claude-3-sonnet-20240229-v1:0`
- Claude 3 Haiku: `anthropic.claude-3-haiku-20240307-v1:0`
- Titan Express: `amazon.titan-text-express-v1`
- Llama 3 70B: `meta.llama3-70b-instruct-v1:0`

### Image Models
- Stable Diffusion XL: `stability.stable-diffusion-xl-v1`

### Embedding Models
- Titan Embeddings: `amazon.titan-embed-text-v1`

## Pricing (Approximate)

| Model | Input (per 1M tokens) | Output (per 1M tokens) |
|-------|----------------------|------------------------|
| Claude 3 Haiku | $0.25 | $1.25 |
| Claude 3 Sonnet | $3.00 | $15.00 |
| Claude 3 Opus | $15.00 | $75.00 |
| Titan Express | $0.20 | $0.60 |

## Useful Links

- [Bedrock Documentation](https://docs.aws.amazon.com/bedrock/)
- [Model Access](https://console.aws.amazon.com/bedrock/home#/modelaccess)
- [Pricing](https://aws.amazon.com/bedrock/pricing/)
- [API Reference](https://docs.aws.amazon.com/bedrock/latest/APIReference/)
