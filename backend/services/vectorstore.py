"""FAISS vector store service for similarity search."""
import json
import pickle
import faiss
import numpy as np
from pathlib import Path
from config import FAISS_INDEX_PATH, CHUNKS_PATH, TOP_K_RESULTS
from services.embeddings import generate_embeddings, generate_query_embedding

# Global state
_index = None
_chunks = []


def build_index(chunks: list[dict]) -> None:
    """
    Build FAISS index from chunks and save to disk.
    
    Args:
        chunks: List of chunk dictionaries with 'text' and metadata
    """
    global _index, _chunks
    
    if not chunks:
        raise ValueError("No chunks provided to build index")
    
    # Extract texts for embedding
    texts = [chunk['text'] for chunk in chunks]
    
    # Generate embeddings
    embeddings = generate_embeddings(texts)
    
    # Get embedding dimension
    dim = embeddings.shape[1]
    
    # Create FAISS index (using L2 distance)
    _index = faiss.IndexFlatL2(dim)
    
    # Add embeddings to index
    _index.add(embeddings.astype(np.float32))
    
    # Store chunks
    _chunks = chunks
    
    # Save to disk
    save_index()


def save_index() -> None:
    """Save FAISS index and chunks to disk."""
    global _index, _chunks
    
    if _index is not None:
        faiss.write_index(_index, str(FAISS_INDEX_PATH))
    
    if _chunks:
        with open(CHUNKS_PATH, 'w') as f:
            json.dump(_chunks, f)


def load_index() -> bool:
    """
    Load FAISS index and chunks from disk.
    
    Returns:
        True if loaded successfully, False otherwise
    """
    global _index, _chunks
    
    if not Path(FAISS_INDEX_PATH).exists() or not Path(CHUNKS_PATH).exists():
        return False
    
    try:
        _index = faiss.read_index(str(FAISS_INDEX_PATH))
        
        with open(CHUNKS_PATH, 'r') as f:
            _chunks = json.load(f)
        
        return True
    except Exception:
        return False


def search(query: str, top_k: int = TOP_K_RESULTS) -> list[dict]:
    """
    Search for similar chunks given a query.
    
    Args:
        query: Search query string
        top_k: Number of results to return
        
    Returns:
        List of matching chunks with scores
    """
    global _index, _chunks
    
    if _index is None or not _chunks:
        raise ValueError("Index not initialized. Please process a playlist first.")
    
    # Generate query embedding
    query_embedding = generate_query_embedding(query)
    query_embedding = query_embedding.reshape(1, -1).astype(np.float32)
    
    # Search
    distances, indices = _index.search(query_embedding, top_k)
    
    # Build results
    results = []
    for i, idx in enumerate(indices[0]):
        if idx < len(_chunks):
            chunk = _chunks[idx].copy()
            chunk['score'] = float(distances[0][i])
            results.append(chunk)
    
    return results


def is_index_ready() -> bool:
    """Check if the index is ready for queries."""
    global _index, _chunks
    return _index is not None and len(_chunks) > 0


def clear_index() -> None:
    """Clear the current index from memory and disk."""
    global _index, _chunks
    _index = None
    _chunks = []
    
    if Path(FAISS_INDEX_PATH).exists():
        Path(FAISS_INDEX_PATH).unlink()
    if Path(CHUNKS_PATH).exists():
        Path(CHUNKS_PATH).unlink()


def get_chunk_count() -> int:
    """Get the number of chunks in the index."""
    global _chunks
    return len(_chunks)
