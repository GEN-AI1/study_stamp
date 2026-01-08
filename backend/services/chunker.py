"""Text chunking service for splitting transcripts."""
from config import CHUNK_SIZE, CHUNK_OVERLAP


def chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    """
    Split text into overlapping chunks.
    
    Args:
        text: Text to chunk
        chunk_size: Maximum characters per chunk
        overlap: Number of overlapping characters between chunks
        
    Returns:
        List of text chunks
    """
    if not text:
        return []
    
    chunks = []
    start = 0
    text_length = len(text)
    
    while start < text_length:
        end = start + chunk_size
        
        # If we're not at the end, try to break at a space
        if end < text_length:
            # Look for the last space within the chunk
            space_pos = text.rfind(' ', start, end)
            if space_pos > start:
                end = space_pos
        
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        
        # Move start position, accounting for overlap
        start = end - overlap if end < text_length else text_length
    
    return chunks


def chunk_videos(videos_with_transcripts: list[dict]) -> list[dict]:
    """
    Chunk transcripts for all videos, preserving metadata.
    
    Args:
        videos_with_transcripts: List of videos with 'video_id', 'title', 'transcript'
        
    Returns:
        List of chunks with metadata: 'text', 'video_id', 'title', 'chunk_index'
    """
    all_chunks = []
    
    for video in videos_with_transcripts:
        video_id = video['video_id']
        title = video['title']
        transcript = video['transcript']
        
        text_chunks = chunk_text(transcript)
        
        for idx, chunk in enumerate(text_chunks):
            all_chunks.append({
                'text': chunk,
                'video_id': video_id,
                'title': title,
                'chunk_index': idx
            })
    
    return all_chunks
