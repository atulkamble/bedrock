# AWS Bedrock Setup Guide

## Step 1: AWS Account Setup

1. **Create AWS Account** (if you don't have one)
   - Go to https://aws.amazon.com/
   - Click "Create an AWS Account"
   - Follow the registration process

2. **Enable Bedrock in Your Region**
   - Bedrock is available in: us-east-1, us-west-2, ap-southeast-1, etc.
   - Check current availability: https://docs.aws.amazon.com/bedrock/

## Step 2: Request Model Access

1. Navigate to AWS Console → Bedrock → Model access
2. Click "Request model access" or "Manage model access"
3. Select models you want to use:
   - ✅ Anthropic Claude 3 (Haiku, Sonnet, Opus)
   - ✅ Amazon Titan Text
   - ✅ Amazon Titan Embeddings
   - ✅ Stability AI (for image generation)
   - ✅ Meta Llama 3
   - ✅ Cohere Command

4. Click "Request model access"
5. Wait for approval (usually instant for most models)

## Step 3: Install AWS CLI

### macOS
```bash
brew install awscli
```

### Linux
```bash
curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o "awscliv2.zip"
unzip awscliv2.zip
sudo ./aws/install
```

### Windows
Download from: https://aws.amazon.com/cli/

### Verify Installation
```bash
aws --version
```

## Step 4: Configure AWS Credentials

### Option 1: Interactive Configuration
```bash
aws configure
```

Enter:
- AWS Access Key ID
- AWS Secret Access Key
- Default region (e.g., us-east-1)
- Default output format (json)

### Option 2: Environment Variables
```bash
export AWS_ACCESS_KEY_ID=your_access_key
export AWS_SECRET_ACCESS_KEY=your_secret_key
export AWS_DEFAULT_REGION=us-east-1
```

### Option 3: IAM Role (for EC2/ECS)
No configuration needed if using IAM roles

## Step 5: Create IAM User/Role

### Minimum Required Permissions

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "BedrockAccess",
      "Effect": "Allow",
      "Action": [
        "bedrock:InvokeModel",
        "bedrock:InvokeModelWithResponseStream",
        "bedrock:ListFoundationModels",
        "bedrock:GetFoundationModel"
      ],
      "Resource": "*"
    }
  ]
}
```

## Step 6: Test Your Setup

```bash
# List available models
aws bedrock list-foundation-models --region us-east-1

# Test inference
aws bedrock-runtime invoke-model \
  --model-id anthropic.claude-3-haiku-20240307-v1:0 \
  --body '{"anthropic_version":"bedrock-2023-05-31","max_tokens":100,"messages":[{"role":"user","content":"Hi"}]}' \
  --region us-east-1 \
  output.json

# Check output
cat output.json
```

## Step 7: Install Python SDK

```bash
# Create virtual environment
python3 -m venv bedrock-env
source bedrock-env/bin/activate  # On Windows: bedrock-env\Scripts\activate

# Install boto3
pip install boto3

# Test Python connection
python -c "import boto3; client = boto3.client('bedrock', region_name='us-east-1'); print(client.list_foundation_models())"
```

## Step 8: Clone This Repository

```bash
git clone <your-repo-url>
cd Bedrock

# Install dependencies
pip install -r requirements.txt

# Run basic chat example
cd projects/01-basic-chat
python chat_cli.py
```

## Troubleshooting

### Issue: "AccessDeniedException"
**Solution**: Check IAM permissions and ensure Bedrock is enabled in your region

### Issue: "ModelNotFound"
**Solution**: Request model access in Bedrock console

### Issue: "ResourceNotFoundException"
**Solution**: Verify you're using the correct region and model ID

### Issue: "ThrottlingException"
**Solution**: Implement retry logic or request quota increase

## Security Best Practices

1. ✅ **Never commit credentials** to version control
2. ✅ **Use IAM roles** instead of access keys when possible
3. ✅ **Rotate credentials** regularly
4. ✅ **Use least-privilege** IAM policies
5. ✅ **Enable MFA** on AWS account
6. ✅ **Monitor usage** with CloudWatch
7. ✅ **Set up billing alarms**

## Cost Management

### Set Up Billing Alerts

1. Go to AWS Billing Console
2. Navigate to Budgets
3. Create a new budget:
   - Type: Cost budget
   - Amount: Your threshold (e.g., $10/month)
   - Alert threshold: 80%
   - Email notification

### Monitor Usage

```bash
# Get cost estimates
aws ce get-cost-and-usage \
  --time-period Start=2024-01-01,End=2024-01-31 \
  --granularity MONTHLY \
  --metrics UnblendedCost \
  --filter file://filter.json
```

## Next Steps

1. ✅ Complete the setup steps above
2. 📚 Read the theory documentation: `docs/01-theory.md`
3. 💻 Try code snippets: `docs/03-snippets.md`
4. 🚀 Build a project: `projects/01-basic-chat/`
5. 🎓 Learn best practices: `docs/04-best-practices.md`

## Resources

- [AWS Bedrock Documentation](https://docs.aws.amazon.com/bedrock/)
- [Boto3 Documentation](https://boto3.amazonaws.com/v1/documentation/api/latest/index.html)
- [Claude Documentation](https://docs.anthropic.com/)
- [AWS Free Tier](https://aws.amazon.com/free/)

## Support

- AWS Support: https://console.aws.amazon.com/support/
- Bedrock FAQs: https://aws.amazon.com/bedrock/faqs/
- Community Forums: https://repost.aws/
