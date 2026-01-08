"""RAG (Retrieval Augmented Generation) pipeline."""
from services.vectorstore import search
from services.llm import generate_response

# System prompt for the RAG assistant
SYSTEM_PROMPT = """You are a helpful assistant that answers questions based on the content of YouTube videos. 
You have been provided with relevant excerpts from video transcripts. 
Use this context to answer the user's question accurately and helpfully.
If the context doesn't contain enough information to answer the question, say so honestly.
Always be concise and to the point in your responses."""


def build_context(chunks: list[dict]) -> str:
    """
    Build context string from retrieved chunks.
    
    Args:
        chunks: List of chunk dictionaries with 'text', 'title', 'video_id'
        
    Returns:
        Formatted context string
    """
    context_parts = []
    
    for i, chunk in enumerate(chunks, 1):
        title = chunk.get('title', 'Unknown')
        video_id = chunk.get('video_id', '')
        text = chunk.get('text', '')
        
        context_parts.append(
            f"[Excerpt {i} from \"{title}\" (Video ID: {video_id})]\n{text}"
        )
    
    return "\n\n".join(context_parts)


def query(user_message: str, top_k: int = 5) -> dict:
    """
    Process a user query using RAG.
    
    Args:
        user_message: User's question
        top_k: Number of chunks to retrieve
        
    Returns:
        Dictionary with 'response' and 'sources'
    """
    # Retrieve relevant chunks
    chunks = search(user_message, top_k=top_k)
    
    if not chunks:
        return {
            "response": "I couldn't find any relevant information in the playlist to answer your question.",
            "sources": []
        }
    
    # Build context
    context = build_context(chunks)
    
    # Build prompt
    prompt = f"""Context from YouTube videos:

{context}

User Question: {user_message}

Please answer the question based on the context provided above."""
    
    # Generate response
    response_text = generate_response(prompt, SYSTEM_PROMPT)
    
    # Build sources list
    sources = []
    seen_videos = set()
    for chunk in chunks:
        video_id = chunk.get('video_id')
        if video_id and video_id not in seen_videos:
            seen_videos.add(video_id)
            sources.append({
                "video_id": video_id,
                "title": chunk.get('title', 'Unknown'),
                "url": f"https://www.youtube.com/watch?v={video_id}"
            })
    
    return {
        "response": response_text,
        "sources": sources
    }
