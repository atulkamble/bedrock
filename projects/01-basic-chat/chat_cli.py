"""
Command-line chat interface for AWS Bedrock
"""

import sys
from typing import List, Dict
from bedrock_client import BedrockClient
from config import (
    AWS_REGION,
    MODEL_CONFIG,
    DEFAULT_MODEL,
    SYSTEM_PROMPT,
    MAX_HISTORY,
    ENABLE_STREAMING
)


class ChatSession:
    """Manage chat conversation history"""
    
    def __init__(self, model_name: str = DEFAULT_MODEL):
        """
        Initialize chat session
        
        Args:
            model_name: Name of the model configuration to use
        """
        self.model_name = model_name
        self.model_config = MODEL_CONFIG[model_name]
        self.client = BedrockClient(region_name=AWS_REGION)
        self.conversation_history: List[Dict[str, str]] = []
    
    def add_user_message(self, message: str):
        """Add user message to history"""
        self.conversation_history.append({
            "role": "user",
            "content": message
        })
        
        # Trim history if too long
        if len(self.conversation_history) > MAX_HISTORY * 2:
            self.conversation_history = self.conversation_history[-(MAX_HISTORY * 2):]
    
    def add_assistant_message(self, message: str):
        """Add assistant message to history"""
        self.conversation_history.append({
            "role": "assistant",
            "content": message
        })
    
    def get_response(self, user_input: str) -> str:
        """
        Get chatbot response
        
        Args:
            user_input: User's message
            
        Returns:
            Assistant's response
        """
        self.add_user_message(user_input)
        
        try:
            if ENABLE_STREAMING:
                return self._get_streaming_response()
            else:
                return self._get_standard_response()
                
        except Exception as e:
            error_msg = f"Error: {str(e)}"
            print(error_msg)
            return "I apologize, but I encountered an error processing your request."
    
    def _get_standard_response(self) -> str:
        """Get standard (non-streaming) response"""
        if 'titan' in self.model_name:
            # Titan uses different format
            prompt = self._format_history_for_titan()
            response = self.client.generate_text_titan(
                prompt=prompt,
                model_id=self.model_config['model_id'],
                max_tokens=self.model_config['max_tokens'],
                temperature=self.model_config['temperature'],
                top_p=self.model_config['top_p']
            )
        else:
            # Claude models
            response = self.client.generate_text_claude(
                messages=self.conversation_history,
                model_id=self.model_config['model_id'],
                max_tokens=self.model_config['max_tokens'],
                temperature=self.model_config['temperature'],
                top_p=self.model_config['top_p'],
                system_prompt=SYSTEM_PROMPT
            )
        
        self.add_assistant_message(response)
        return response
    
    def _get_streaming_response(self) -> str:
        """Get streaming response"""
        if 'titan' in self.model_name:
            # Titan doesn't support streaming well, use standard
            return self._get_standard_response()
        
        print("\nAssistant: ", end='', flush=True)
        
        full_response = ""
        for chunk in self.client.stream_text_claude(
            messages=self.conversation_history,
            model_id=self.model_config['model_id'],
            max_tokens=self.model_config['max_tokens'],
            temperature=self.model_config['temperature'],
            top_p=self.model_config['top_p'],
            system_prompt=SYSTEM_PROMPT
        ):
            print(chunk, end='', flush=True)
            full_response += chunk
        
        print()  # New line after streaming
        
        self.add_assistant_message(full_response)
        return full_response
    
    def _format_history_for_titan(self) -> str:
        """Format conversation history for Titan"""
        formatted = []
        for msg in self.conversation_history:
            role = "Human" if msg['role'] == 'user' else "Assistant"
            formatted.append(f"{role}: {msg['content']}")
        
        formatted.append("Assistant:")
        return "\n\n".join(formatted)


def print_welcome():
    """Print welcome message"""
    print("=" * 60)
    print("AWS Bedrock Chat Interface")
    print("=" * 60)
    print(f"\nUsing model: {DEFAULT_MODEL}")
    print("\nCommands:")
    print("  - Type your message and press Enter")
    print("  - Type 'quit' or 'exit' to end the conversation")
    print("  - Type 'clear' to clear conversation history")
    print("  - Type 'switch' to switch models")
    print("\n" + "=" * 60 + "\n")


def main():
    """Main chat loop"""
    print_welcome()
    
    session = ChatSession()
    
    while True:
        try:
            # Get user input
            user_input = input("\nYou: ").strip()
            
            if not user_input:
                continue
            
            # Handle commands
            if user_input.lower() in ['quit', 'exit']:
                print("\nGoodbye! 👋")
                break
            
            elif user_input.lower() == 'clear':
                session.conversation_history.clear()
                print("\n✓ Conversation history cleared")
                continue
            
            elif user_input.lower() == 'switch':
                print("\nAvailable models:")
                for i, model_name in enumerate(MODEL_CONFIG.keys(), 1):
                    print(f"  {i}. {model_name}")
                
                choice = input("\nSelect model number: ").strip()
                try:
                    model_idx = int(choice) - 1
                    model_name = list(MODEL_CONFIG.keys())[model_idx]
                    session = ChatSession(model_name)
                    print(f"\n✓ Switched to {model_name}")
                except (ValueError, IndexError):
                    print("\n✗ Invalid choice")
                continue
            
            # Get and display response
            if not ENABLE_STREAMING:
                print("\nAssistant: ", end='', flush=True)
                response = session.get_response(user_input)
                print(response)
            else:
                session.get_response(user_input)
            
        except KeyboardInterrupt:
            print("\n\nGoodbye! 👋")
            break
        
        except Exception as e:
            print(f"\nError: {str(e)}")
            print("Please try again or type 'quit' to exit.")


if __name__ == "__main__":
    main()
