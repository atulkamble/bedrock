"""
AWS Bedrock Client Wrapper
"""

import boto3
import json
from typing import List, Dict, Optional
from botocore.exceptions import ClientError


class BedrockClient:
    """Wrapper for AWS Bedrock Runtime client"""
    
    def __init__(self, region_name: str = 'us-east-1'):
        """
        Initialize Bedrock client
        
        Args:
            region_name: AWS region name
        """
        self.bedrock_runtime = boto3.client(
            service_name='bedrock-runtime',
            region_name=region_name
        )
    
    def generate_text_claude(
        self,
        messages: List[Dict[str, str]],
        model_id: str,
        max_tokens: int = 2048,
        temperature: float = 0.7,
        top_p: float = 0.9,
        system_prompt: Optional[str] = None
    ) -> str:
        """
        Generate text using Claude models
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            model_id: Model identifier
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature
            top_p: Nucleus sampling parameter
            system_prompt: Optional system prompt
            
        Returns:
            Generated text response
        """
        body_dict = {
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": max_tokens,
            "messages": messages,
            "temperature": temperature,
            "top_p": top_p
        }
        
        if system_prompt:
            body_dict["system"] = system_prompt
        
        body = json.dumps(body_dict)
        
        try:
            response = self.bedrock_runtime.invoke_model(
                modelId=model_id,
                body=body
            )
            
            response_body = json.loads(response['body'].read())
            return response_body['content'][0]['text']
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            error_message = e.response['Error']['Message']
            raise Exception(f"Bedrock Error ({error_code}): {error_message}")
    
    def stream_text_claude(
        self,
        messages: List[Dict[str, str]],
        model_id: str,
        max_tokens: int = 2048,
        temperature: float = 0.7,
        top_p: float = 0.9,
        system_prompt: Optional[str] = None
    ):
        """
        Stream text generation using Claude models
        
        Args:
            messages: List of message dicts
            model_id: Model identifier
            max_tokens: Maximum tokens
            temperature: Sampling temperature
            top_p: Nucleus sampling
            system_prompt: Optional system prompt
            
        Yields:
            Text chunks as they are generated
        """
        body_dict = {
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": max_tokens,
            "messages": messages,
            "temperature": temperature,
            "top_p": top_p
        }
        
        if system_prompt:
            body_dict["system"] = system_prompt
        
        body = json.dumps(body_dict)
        
        try:
            response = self.bedrock_runtime.invoke_model_with_response_stream(
                modelId=model_id,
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
                                yield chunk_obj['delta']['text']
                                
        except ClientError as e:
            error_code = e.response['Error']['Code']
            error_message = e.response['Error']['Message']
            raise Exception(f"Bedrock Error ({error_code}): {error_message}")
    
    def generate_text_titan(
        self,
        prompt: str,
        model_id: str,
        max_tokens: int = 1024,
        temperature: float = 0.7,
        top_p: float = 0.9
    ) -> str:
        """
        Generate text using Amazon Titan
        
        Args:
            prompt: Input text prompt
            model_id: Model identifier
            max_tokens: Maximum tokens
            temperature: Sampling temperature
            top_p: Nucleus sampling
            
        Returns:
            Generated text
        """
        body = json.dumps({
            "inputText": prompt,
            "textGenerationConfig": {
                "maxTokenCount": max_tokens,
                "temperature": temperature,
                "topP": top_p,
                "stopSequences": []
            }
        })
        
        try:
            response = self.bedrock_runtime.invoke_model(
                modelId=model_id,
                body=body
            )
            
            response_body = json.loads(response['body'].read())
            return response_body['results'][0]['outputText']
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            error_message = e.response['Error']['Message']
            raise Exception(f"Bedrock Error ({error_code}): {error_message}")
