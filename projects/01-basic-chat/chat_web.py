"""
Web-based chat interface using Flask
"""

from flask import Flask, render_template, request, jsonify, Response
from bedrock_client import BedrockClient
from config import (
    AWS_REGION,
    MODEL_CONFIG,
    DEFAULT_MODEL,
    SYSTEM_PROMPT
)
import json
from typing import List, Dict

app = Flask(__name__)

# Store sessions (in production, use Redis or similar)
sessions = {}


class WebChatSession:
    """Chat session for web interface"""
    
    def __init__(self, session_id: str, model_name: str = DEFAULT_MODEL):
        self.session_id = session_id
        self.model_name = model_name
        self.model_config = MODEL_CONFIG[model_name]
        self.client = BedrockClient(region_name=AWS_REGION)
        self.conversation_history: List[Dict[str, str]] = []
    
    def add_message(self, role: str, content: str):
        """Add message to history"""
        self.conversation_history.append({
            "role": role,
            "content": content
        })
    
    def get_response(self, user_input: str) -> str:
        """Get chatbot response"""
        self.add_message("user", user_input)
        
        try:
            response = self.client.generate_text_claude(
                messages=self.conversation_history,
                model_id=self.model_config['model_id'],
                max_tokens=self.model_config['max_tokens'],
                temperature=self.model_config['temperature'],
                top_p=self.model_config['top_p'],
                system_prompt=SYSTEM_PROMPT
            )
            
            self.add_message("assistant", response)
            return response
            
        except Exception as e:
            return f"Error: {str(e)}"
    
    def stream_response(self, user_input: str):
        """Stream chatbot response"""
        self.add_message("user", user_input)
        
        try:
            full_response = ""
            for chunk in self.client.stream_text_claude(
                messages=self.conversation_history,
                model_id=self.model_config['model_id'],
                max_tokens=self.model_config['max_tokens'],
                temperature=self.model_config['temperature'],
                top_p=self.model_config['top_p'],
                system_prompt=SYSTEM_PROMPT
            ):
                full_response += chunk
                yield f"data: {json.dumps({'chunk': chunk})}\n\n"
            
            self.add_message("assistant", full_response)
            yield f"data: {json.dumps({'done': True})}\n\n"
            
        except Exception as e:
            yield f"data: {json.dumps({'error': str(e)})}\n\n"


@app.route('/')
def index():
    """Render main chat page"""
    return render_template('index.html', models=list(MODEL_CONFIG.keys()))


@app.route('/api/chat', methods=['POST'])
def chat():
    """Handle chat messages"""
    data = request.json
    session_id = data.get('session_id', 'default')
    message = data.get('message', '')
    model_name = data.get('model', DEFAULT_MODEL)
    
    if not message:
        return jsonify({'error': 'No message provided'}), 400
    
    # Get or create session
    if session_id not in sessions:
        sessions[session_id] = WebChatSession(session_id, model_name)
    
    session = sessions[session_id]
    
    # Get response
    response = session.get_response(message)
    
    return jsonify({
        'response': response,
        'session_id': session_id
    })


@app.route('/api/chat/stream', methods=['POST'])
def chat_stream():
    """Handle streaming chat messages"""
    data = request.json
    session_id = data.get('session_id', 'default')
    message = data.get('message', '')
    model_name = data.get('model', DEFAULT_MODEL)
    
    if not message:
        return jsonify({'error': 'No message provided'}), 400
    
    # Get or create session
    if session_id not in sessions:
        sessions[session_id] = WebChatSession(session_id, model_name)
    
    session = sessions[session_id]
    
    return Response(
        session.stream_response(message),
        mimetype='text/event-stream'
    )


@app.route('/api/clear', methods=['POST'])
def clear_history():
    """Clear conversation history"""
    data = request.json
    session_id = data.get('session_id', 'default')
    
    if session_id in sessions:
        sessions[session_id].conversation_history.clear()
    
    return jsonify({'status': 'cleared'})


@app.route('/api/models', methods=['GET'])
def get_models():
    """Get available models"""
    return jsonify({
        'models': list(MODEL_CONFIG.keys()),
        'default': DEFAULT_MODEL
    })


if __name__ == '__main__':
    app.run(debug=True, port=5000)
