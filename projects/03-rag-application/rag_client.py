"""
RAG Client for AWS Bedrock Knowledge Bases
"""

import boto3
import json
from typing import List, Dict, Optional
from botocore.exceptions import ClientError


class RAGClient:
    """Client for RAG operations with Bedrock Knowledge Bases"""
    
    def __init__(self, region_name: str = 'us-east-1'):
        """
        Initialize RAG client
        
        Args:
            region_name: AWS region name
        """
        self.bedrock_agent_runtime = boto3.client(
            service_name='bedrock-agent-runtime',
            region_name=region_name
        )
        self.bedrock_runtime = boto3.client(
            service_name='bedrock-runtime',
            region_name=region_name
        )
        self.bedrock_agent = boto3.client(
            service_name='bedrock-agent',
            region_name=region_name
        )
    
    def retrieve_and_generate(
        self,
        query: str,
        knowledge_base_id: str,
        model_arn: str,
        number_of_results: int = 5
    ) -> Dict:
        """
        Retrieve relevant documents and generate answer
        
        Args:
            query: User query
            knowledge_base_id: Knowledge base ID
            model_arn: ARN of the foundation model
            number_of_results: Number of documents to retrieve
            
        Returns:
            Dictionary containing generated answer and citations
        """
        try:
            response = self.bedrock_agent_runtime.retrieve_and_generate(
                input={
                    'text': query
                },
                retrieveAndGenerateConfiguration={
                    'type': 'KNOWLEDGE_BASE',
                    'knowledgeBaseConfiguration': {
                        'knowledgeBaseId': knowledge_base_id,
                        'modelArn': model_arn,
                        'retrievalConfiguration': {
                            'vectorSearchConfiguration': {
                                'numberOfResults': number_of_results
                            }
                        }
                    }
                }
            )
            
            return {
                'answer': response['output']['text'],
                'citations': response.get('citations', []),
                'session_id': response.get('sessionId')
            }
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            error_message = e.response['Error']['Message']
            raise Exception(f"RAG Error ({error_code}): {error_message}")
    
    def retrieve_only(
        self,
        query: str,
        knowledge_base_id: str,
        number_of_results: int = 5
    ) -> List[Dict]:
        """
        Retrieve relevant documents without generation
        
        Args:
            query: User query
            knowledge_base_id: Knowledge base ID
            number_of_results: Number of documents to retrieve
            
        Returns:
            List of retrieved document chunks
        """
        try:
            response = self.bedrock_agent_runtime.retrieve(
                knowledgeBaseId=knowledge_base_id,
                retrievalQuery={
                    'text': query
                },
                retrievalConfiguration={
                    'vectorSearchConfiguration': {
                        'numberOfResults': number_of_results
                    }
                }
            )
            
            results = []
            for result in response.get('retrievalResults', []):
                results.append({
                    'content': result['content']['text'],
                    'score': result['score'],
                    'location': result.get('location', {}),
                    'metadata': result.get('metadata', {})
                })
            
            return results
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            error_message = e.response['Error']['Message']
            raise Exception(f"Retrieval Error ({error_code}): {error_message}")
    
    def generate_with_context(
        self,
        query: str,
        context_chunks: List[str],
        model_id: str,
        max_tokens: int = 2048,
        temperature: float = 0.7,
        system_prompt: Optional[str] = None
    ) -> str:
        """
        Generate answer using retrieved context
        
        Args:
            query: User query
            context_chunks: List of relevant text chunks
            model_id: Model identifier
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature
            system_prompt: Optional system prompt
            
        Returns:
            Generated answer
        """
        # Construct prompt with context
        context_text = "\n\n".join([
            f"Context {i+1}:\n{chunk}"
            for i, chunk in enumerate(context_chunks)
        ])
        
        full_prompt = f"""Context Information:
{context_text}

Question: {query}

Please answer the question based solely on the context provided above. If the context doesn't contain sufficient information to answer the question, say so."""
        
        body = json.dumps({
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": max_tokens,
            "messages": [
                {
                    "role": "user",
                    "content": full_prompt
                }
            ],
            "temperature": temperature
        })
        
        if system_prompt:
            body_dict = json.loads(body)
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
            raise Exception(f"Generation Error ({error_code}): {error_message}")
    
    def start_ingestion_job(
        self,
        knowledge_base_id: str,
        data_source_id: str
    ) -> Dict:
        """
        Start ingestion job to sync data source
        
        Args:
            knowledge_base_id: Knowledge base ID
            data_source_id: Data source ID
            
        Returns:
            Ingestion job details
        """
        try:
            response = self.bedrock_agent.start_ingestion_job(
                knowledgeBaseId=knowledge_base_id,
                dataSourceId=data_source_id
            )
            
            return {
                'job_id': response['ingestionJob']['ingestionJobId'],
                'status': response['ingestionJob']['status'],
                'started_at': response['ingestionJob']['startedAt']
            }
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            error_message = e.response['Error']['Message']
            raise Exception(f"Ingestion Error ({error_code}): {error_message}")
    
    def get_ingestion_job_status(
        self,
        knowledge_base_id: str,
        data_source_id: str,
        job_id: str
    ) -> Dict:
        """
        Get status of ingestion job
        
        Args:
            knowledge_base_id: Knowledge base ID
            data_source_id: Data source ID
            job_id: Ingestion job ID
            
        Returns:
            Job status information
        """
        try:
            response = self.bedrock_agent.get_ingestion_job(
                knowledgeBaseId=knowledge_base_id,
                dataSourceId=data_source_id,
                ingestionJobId=job_id
            )
            
            job = response['ingestionJob']
            return {
                'job_id': job['ingestionJobId'],
                'status': job['status'],
                'started_at': job.get('startedAt'),
                'updated_at': job.get('updatedAt'),
                'statistics': job.get('statistics', {})
            }
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            error_message = e.response['Error']['Message']
            raise Exception(f"Status Error ({error_code}): {error_message}")


def format_citations(citations: List[Dict]) -> str:
    """
    Format citations for display
    
    Args:
        citations: List of citation objects
        
    Returns:
        Formatted citations string
    """
    if not citations:
        return ""
    
    formatted = "\n\nSources:\n"
    for i, citation in enumerate(citations, 1):
        for ref in citation.get('retrievedReferences', []):
            location = ref.get('location', {})
            s3_location = location.get('s3Location', {})
            uri = s3_location.get('uri', 'Unknown source')
            
            formatted += f"{i}. {uri}\n"
    
    return formatted
