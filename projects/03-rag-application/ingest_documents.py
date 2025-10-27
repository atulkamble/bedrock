"""
Document ingestion utility
"""

import boto3
import os
import sys
from pathlib import Path
from typing import List
from rag_client import RAGClient
from config import (
    AWS_REGION,
    KNOWLEDGE_BASE_ID,
    DATA_SOURCE_ID,
    DOCUMENTS_BUCKET,
    DOCUMENTS_PREFIX
)


class DocumentIngester:
    """Handle document ingestion to S3 and Knowledge Base"""
    
    def __init__(self, bucket_name: str, region_name: str = 'us-east-1'):
        """
        Initialize ingester
        
        Args:
            bucket_name: S3 bucket name
            region_name: AWS region
        """
        self.bucket_name = bucket_name
        self.s3_client = boto3.client('s3', region_name=region_name)
        self.rag_client = RAGClient(region_name=region_name)
    
    def upload_document(self, file_path: str, s3_key: str = None) -> str:
        """
        Upload document to S3
        
        Args:
            file_path: Local file path
            s3_key: S3 key (defaults to filename)
            
        Returns:
            S3 URI of uploaded file
        """
        if s3_key is None:
            s3_key = DOCUMENTS_PREFIX + os.path.basename(file_path)
        
        print(f"Uploading {file_path} to s3://{self.bucket_name}/{s3_key}")
        
        self.s3_client.upload_file(file_path, self.bucket_name, s3_key)
        
        return f"s3://{self.bucket_name}/{s3_key}"
    
    def upload_directory(self, directory_path: str) -> List[str]:
        """
        Upload all files in directory
        
        Args:
            directory_path: Local directory path
            
        Returns:
            List of S3 URIs
        """
        uploaded = []
        path = Path(directory_path)
        
        # Supported file extensions
        extensions = ['.txt', '.pdf', '.docx', '.md', '.html']
        
        for file_path in path.rglob('*'):
            if file_path.is_file() and file_path.suffix.lower() in extensions:
                try:
                    uri = self.upload_document(str(file_path))
                    uploaded.append(uri)
                except Exception as e:
                    print(f"Error uploading {file_path}: {e}")
        
        return uploaded
    
    def trigger_ingestion(
        self,
        knowledge_base_id: str,
        data_source_id: str
    ) -> str:
        """
        Trigger knowledge base ingestion
        
        Args:
            knowledge_base_id: KB ID
            data_source_id: Data source ID
            
        Returns:
            Job ID
        """
        print("\n🔄 Starting ingestion job...")
        
        result = self.rag_client.start_ingestion_job(
            knowledge_base_id=knowledge_base_id,
            data_source_id=data_source_id
        )
        
        print(f"✓ Ingestion job started: {result['job_id']}")
        print(f"  Status: {result['status']}")
        
        return result['job_id']
    
    def check_ingestion_status(
        self,
        knowledge_base_id: str,
        data_source_id: str,
        job_id: str
    ):
        """
        Check ingestion job status
        
        Args:
            knowledge_base_id: KB ID
            data_source_id: Data source ID
            job_id: Job ID
        """
        status = self.rag_client.get_ingestion_job_status(
            knowledge_base_id=knowledge_base_id,
            data_source_id=data_source_id,
            job_id=job_id
        )
        
        print(f"\n📊 Ingestion Job Status:")
        print(f"  Job ID: {status['job_id']}")
        print(f"  Status: {status['status']}")
        print(f"  Started: {status.get('started_at')}")
        print(f"  Updated: {status.get('updated_at')}")
        
        if status.get('statistics'):
            stats = status['statistics']
            print(f"\n  Statistics:")
            print(f"    Documents scanned: {stats.get('numberOfDocumentsScanned', 0)}")
            print(f"    Documents indexed: {stats.get('numberOfDocumentsIndexed', 0)}")
            print(f"    Documents failed: {stats.get('numberOfDocumentsFailed', 0)}")


def main():
    """Main ingestion function"""
    
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python ingest_documents.py <file_or_directory>")
        print("\nExamples:")
        print("  python ingest_documents.py document.pdf")
        print("  python ingest_documents.py ./documents/")
        sys.exit(1)
    
    source_path = sys.argv[1]
    
    if not os.path.exists(source_path):
        print(f"Error: {source_path} does not exist")
        sys.exit(1)
    
    # Initialize ingester
    ingester = DocumentIngester(
        bucket_name=DOCUMENTS_BUCKET,
        region_name=AWS_REGION
    )
    
    # Upload files
    print(f"\n📤 Uploading files from {source_path}...\n")
    
    if os.path.isfile(source_path):
        uploaded = [ingester.upload_document(source_path)]
    else:
        uploaded = ingester.upload_directory(source_path)
    
    print(f"\n✓ Uploaded {len(uploaded)} files")
    
    # Trigger ingestion
    if uploaded:
        job_id = ingester.trigger_ingestion(
            knowledge_base_id=KNOWLEDGE_BASE_ID,
            data_source_id=DATA_SOURCE_ID
        )
        
        print(f"\n💡 Use this command to check status:")
        print(f"   python check_ingestion.py {job_id}")


if __name__ == "__main__":
    main()
