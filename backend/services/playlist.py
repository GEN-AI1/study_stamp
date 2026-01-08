"""Playlist extraction service using yt-dlp."""
import yt_dlp


def extract_playlist_info(playlist_url: str) -> dict:
    """
    Extract video IDs and titles from a YouTube playlist URL.
    
    Args:
        playlist_url: YouTube playlist URL
        
    Returns:
        Dictionary with playlist title and list of videos with id and title
    """
    ydl_opts = {
        'quiet': True,
        'no_warnings': True,
        'extract_flat': True,  # Don't download, just extract info
        'skip_download': True,
    }
    
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(playlist_url, download=False)
        
        if info is None:
            raise ValueError("Could not extract playlist information")
        
        playlist_title = info.get('title', 'Unknown Playlist')
        entries = info.get('entries', [])
        
        videos = []
        for entry in entries:
            if entry is None:
                continue
            video_id = entry.get('id')
            video_title = entry.get('title', 'Unknown Title')
            if video_id:
                videos.append({
                    'video_id': video_id,
                    'title': video_title
                })
        
        return {
            'playlist_title': playlist_title,
            'videos': videos,
            'total_videos': len(videos)
        }
