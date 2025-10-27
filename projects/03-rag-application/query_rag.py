"""
Query RAG system from command line
"""

import sys
from rag_client import RAGClient, format_citations
from config import (
    AWS_REGION,
    KNOWLEDGE_BASE_ID,
    LLM_MODEL_ID,
    NUMBER_OF_RESULTS,
    RAG_SYSTEM_PROMPT
)


def main():
    """Main query function"""
    
    if len(sys.argv) < 2:
        print("Usage: python query_rag.py 'Your question here'")
        print("\nExample: python query_rag.py 'What is the refund policy?'")
        sys.exit(1)
    
    query = ' '.join(sys.argv[1:])
    
    print(f"\n📝 Question: {query}\n")
    print("🔍 Searching knowledge base...\n")
    
    # Initialize client
    client = RAGClient(region_name=AWS_REGION)
    
    # Construct model ARN
    model_arn = f"arn:aws:bedrock:{AWS_REGION}::foundation-model/{LLM_MODEL_ID}"
    
    try:
        # Retrieve and generate
        result = client.retrieve_and_generate(
            query=query,
            knowledge_base_id=KNOWLEDGE_BASE_ID,
            model_arn=model_arn,
            number_of_results=NUMBER_OF_RESULTS
        )
        
        # Display answer
        print("💡 Answer:")
        print("-" * 60)
        print(result['answer'])
        print("-" * 60)
        
        # Display citations
        if result.get('citations'):
            citations_text = format_citations(result['citations'])
            print(citations_text)
        
        print(f"\n✓ Session ID: {result.get('session_id')}\n")
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
