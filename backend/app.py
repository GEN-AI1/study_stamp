"""Flask application for YouTube Playlist Knowledge Chat."""
from flask import Flask, request, jsonify
from flask_cors import CORS
import threading

from services.playlist import extract_playlist_info
from services.transcript import fetch_transcripts_for_videos
from services.chunker import chunk_videos
from services.vectorstore import build_index, is_index_ready, load_index, get_chunk_count, clear_index
from services.llm import set_provider, get_current_settings, list_ollama_models
from services.rag import query as rag_query

app = Flask(__name__)
CORS(app)

# Processing state
_processing_state = {
    "status": "idle",  # idle, processing, completed, error
    "progress": 0,
    "message": "",
    "playlist_title": "",
    "total_videos": 0,
    "processed_videos": 0,
    "chunks_created": 0
}
_processing_lock = threading.Lock()


def update_state(**kwargs):
    """Thread-safe state update."""
    with _processing_lock:
        _processing_state.update(kwargs)


def get_state():
    """Thread-safe state read."""
    with _processing_lock:
        return _processing_state.copy()


def process_playlist_async(playlist_url: str):
    """Process playlist in a background thread."""
    try:
        update_state(status="processing", progress=10, message="Extracting playlist information...")
        
        # Extract playlist info
        playlist_info = extract_playlist_info(playlist_url)
        update_state(
            playlist_title=playlist_info['playlist_title'],
            total_videos=playlist_info['total_videos'],
            progress=20,
            message=f"Found {playlist_info['total_videos']} videos. Fetching transcripts..."
        )
        
        # Fetch transcripts
        videos_with_transcripts = fetch_transcripts_for_videos(playlist_info['videos'])
        update_state(
            processed_videos=len(videos_with_transcripts),
            progress=50,
            message=f"Fetched transcripts for {len(videos_with_transcripts)} videos. Chunking..."
        )
        
        if not videos_with_transcripts:
            update_state(
                status="error",
                message="No transcripts found for any video in the playlist."
            )
            return
        
        # Chunk transcripts
        chunks = chunk_videos(videos_with_transcripts)
        update_state(
            chunks_created=len(chunks),
            progress=70,
            message=f"Created {len(chunks)} chunks. Building vector index..."
        )
        
        # Build index
        build_index(chunks)
        update_state(
            status="completed",
            progress=100,
            message=f"Successfully indexed {len(chunks)} chunks from {len(videos_with_transcripts)} videos."
        )
        
    except Exception as e:
        update_state(
            status="error",
            message=f"Error: {str(e)}"
        )


@app.route('/api/playlist/process', methods=['POST'])
def process_playlist():
    """Start processing a YouTube playlist."""
    data = request.get_json()
    
    if not data or 'url' not in data:
        return jsonify({"error": "Playlist URL required"}), 400
    
    playlist_url = data['url']
    
    # Check if already processing
    state = get_state()
    if state['status'] == 'processing':
        return jsonify({"error": "Already processing a playlist"}), 409
    
    # Clear previous index
    clear_index()
    
    # Reset state
    update_state(
        status="processing",
        progress=0,
        message="Starting...",
        playlist_title="",
        total_videos=0,
        processed_videos=0,
        chunks_created=0
    )
    
    # Start processing in background
    thread = threading.Thread(target=process_playlist_async, args=(playlist_url,))
    thread.daemon = True
    thread.start()
    
    return jsonify({"message": "Processing started", "status": "processing"})


@app.route('/api/playlist/status', methods=['GET'])
def playlist_status():
    """Get current processing status."""
    state = get_state()
    state['index_ready'] = is_index_ready()
    state['chunk_count'] = get_chunk_count()
    return jsonify(state)


@app.route('/api/chat', methods=['POST'])
def chat():
    """Send a chat message and get a RAG response."""
    if not is_index_ready():
        return jsonify({"error": "No playlist loaded. Please process a playlist first."}), 400
    
    data = request.get_json()
    
    if not data or 'message' not in data:
        return jsonify({"error": "Message required"}), 400
    
    message = data['message']
    
    try:
        result = rag_query(message)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/models/ollama', methods=['GET'])
def get_ollama_models():
    """List available Ollama models."""
    models = list_ollama_models()
    return jsonify({"models": models})


@app.route('/api/models/set', methods=['POST'])
def set_model():
    """Set the active LLM provider and model."""
    data = request.get_json()
    
    if not data or 'provider' not in data:
        return jsonify({"error": "Provider required"}), 400
    
    provider = data['provider']
    model = data.get('model')
    api_key = data.get('api_key')
    
    try:
        settings = set_provider(provider, model, api_key)
        return jsonify(settings)
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/models/current', methods=['GET'])
def get_model():
    """Get current LLM settings."""
    return jsonify(get_current_settings())


@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint."""
    return jsonify({"status": "healthy"})


if __name__ == '__main__':
    # Try to load existing index on startup
    load_index()
    app.run(debug=True, port=5000)
