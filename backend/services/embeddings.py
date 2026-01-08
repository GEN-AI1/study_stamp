"""Embedding service using sentence-transformers."""
from sentence_transformers import SentenceTransformer
import numpy as np
from config import EMBEDDING_MODEL

# Global model instance (loaded once)
_model = None


def get_model() -> SentenceTransformer:
    """Get or initialize the sentence transformer model."""
    global _model
    if _model is None:
        _model = SentenceTransformer(EMBEDDING_MODEL)
    return _model


def generate_embeddings(texts: list[str]) -> np.ndarray:
    """
    Generate embeddings for a list of texts.
    
    Args:
        texts: List of text strings to embed
        
    Returns:
        Numpy array of embeddings (shape: num_texts x embedding_dim)
    """
    model = get_model()
    embeddings = model.encode(texts, convert_to_numpy=True, show_progress_bar=False)
    return embeddings


def generate_query_embedding(query: str) -> np.ndarray:
    """
    Generate embedding for a single query.
    
    Args:
        query: Query string
        
    Returns:
        Numpy array of shape (embedding_dim,)
    """
    model = get_model()
    embedding = model.encode([query], convert_to_numpy=True, show_progress_bar=False)
    return embedding[0]
