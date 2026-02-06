"""
Simple API endpoint for Aviation RAG Chat
Provides REST API access to the RAG system with citations and retrieved chunks
"""

from flask import Flask, request, jsonify
from rag import AviationRAG
import time

app = Flask(__name__)

# Initialize RAG system
print("🔄 Initializing Aviation RAG system...")
rag = AviationRAG()
print("✅ RAG system ready!")

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "Aviation RAG API",
        "version": "1.0.0"
    })

@app.route('/ask', methods=['POST'])
def ask():
    """
    Ask a question and get answer with citations
    
    Request body:
    {
        "question": "What is a flight level?",
        "debug": false  // optional, default false
    }
    
    Response:
    {
        "answer": "...",
        "citations": [
            {
                "document": "filename.pdf",
                "page": 123,
                "chunk_id": 1,
                "snippet": "..."
            }
        ],
        "retrieved_chunks": [...],  // only if debug=true
        "routing": {
            "complexity": "simple|moderate|complex",
            "reasoning": {...},
            "model_settings": {...}
        },
        "confidence": {
            "score": 0.85,
            "level": "high|medium|low",
            "factors": {
                "retrieval": 0.9,
                "coherence": 0.8,
                "consistency": 0.85
            }
        },
        "decision": {
            "action": "proceed|clarify|refuse",
            "message": "...",
            "reasoning": "..."
        },
        "response_time": 2.5
    }
    """
    try:
        # Get request data
        data = request.get_json()
        
        if not data or 'question' not in data:
            return jsonify({
                "error": "Missing 'question' in request body"
            }), 400
        
        question = data['question']
        debug = data.get('debug', False)
        
        # Validate question
        if not question or not question.strip():
            return jsonify({
                "error": "Question cannot be empty"
            }), 400
        
        # Get answer
        start_time = time.time()
        result = rag.ask(question, debug=debug)
        elapsed_time = time.time() - start_time
        
        # Add response time
        result['response_time'] = round(elapsed_time, 2)
        
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({
            "error": str(e),
            "type": type(e).__name__
        }), 500

@app.route('/ask', methods=['GET'])
def ask_get():
    """
    Ask a question via GET request (for simple testing)
    
    Query parameters:
    - question: The question to ask
    - debug: true/false (optional)
    
    Example: /ask?question=What is QNH?&debug=true
    """
    try:
        question = request.args.get('question')
        debug = request.args.get('debug', 'false').lower() == 'true'
        
        if not question:
            return jsonify({
                "error": "Missing 'question' query parameter"
            }), 400
        
        # Get answer
        start_time = time.time()
        result = rag.ask(question, debug=debug)
        elapsed_time = time.time() - start_time
        
        # Add response time
        result['response_time'] = round(elapsed_time, 2)
        
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({
            "error": str(e),
            "type": type(e).__name__
        }), 500

if __name__ == '__main__':
    print("\n" + "="*50)
    print("🚀 Aviation RAG API Server")
    print("="*50)
    print("\n📍 Endpoints:")
    print("  GET  /health          - Health check")
    print("  POST /ask             - Ask a question (JSON body)")
    print("  GET  /ask?question=.. - Ask a question (query param)")
    print("\n💡 Example requests:")
    print("  curl http://localhost:5000/health")
    print('  curl -X POST http://localhost:5000/ask -H "Content-Type: application/json" -d \'{"question": "What is QNH?", "debug": true}\'')
    print("  curl http://localhost:5000/ask?question=What%20is%20QNH?")
    print("\n" + "="*50 + "\n")
    
    app.run(host='0.0.0.0', port=5000, debug=False)

