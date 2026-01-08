# YouTube Playlist Knowledge Chat

A single-user web application to chat with knowledge from YouTube playlists using RAG (Retrieval Augmented Generation).

![Architecture](https://img.shields.io/badge/Backend-Flask-blue)
![Frontend](https://img.shields.io/badge/Frontend-React%20%2B%20Vite-purple)
![LLM](https://img.shields.io/badge/LLM-Ollama%20%7C%20Gemini-green)

## Features

- 🎬 **Playlist Processing**: Extract video metadata and transcripts from YouTube playlists
- 🧠 **Local Embeddings**: Uses sentence-transformers (no API calls for embeddings)
- 🔍 **RAG-based Chat**: Retrieval Augmented Generation for contextual answers
- 🦙 **Ollama Support**: Use local LLMs like Llama, Mistral, etc.
- ✨ **Gemini Support**: Use Google's Gemini API
- 💾 **File-based Storage**: No database required, FAISS index saved locally
- 🎨 **Modern UI**: Dark theme chat interface inspired by ChatGPT/Gemini

## Quick Start

### Prerequisites

- Python 3.10+
- Node.js 18+
- Ollama (optional, for local LLMs)
- Gemini API Key (optional, for Gemini)

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the server
python app.py
```

The backend will start at `http://localhost:5000`

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev
```

The frontend will start at `http://localhost:5173`

## Usage

1. **Load a Playlist**: Paste a YouTube playlist URL and click the arrow button
2. **Wait for Processing**: The app will extract transcripts and build the knowledge base
3. **Configure LLM**:
   - **Ollama**: Make sure Ollama is running, then select a model from the dropdown
   - **Gemini**: Enter your API key and model name
4. **Chat**: Ask questions about the playlist content!

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/playlist/process` | POST | Process a YouTube playlist URL |
| `/api/playlist/status` | GET | Get processing status |
| `/api/chat` | POST | Send a chat message |
| `/api/models/ollama` | GET | List Ollama models |
| `/api/models/set` | POST | Set LLM provider/model |
| `/api/models/current` | GET | Get current model settings |

## Tech Stack

### Backend
- **Flask** - Web framework
- **yt-dlp** - YouTube playlist extraction
- **youtube-transcript-api** - Transcript fetching
- **sentence-transformers** - Local embeddings
- **FAISS** - Vector similarity search
- **Ollama** - Local LLM integration
- **Google Generative AI** - Gemini integration

### Frontend
- **React 18** - UI framework
- **Vite** - Build tool
- **react-markdown** - Markdown rendering

## Storage

All data is stored locally without any database:

- `backend/data/faiss.index` - FAISS vector index
- `backend/data/chunks.json` - Text chunks with metadata

## Notes

- Videos without transcripts are automatically skipped
- The app uses yt-dlp for metadata only (no downloads)
- First time loading sentence-transformers will download the model (~90MB)

## License

MIT - For educational purposes
