"""Transcript fetching service using youtube-transcript-api with yt-dlp fallback."""
import os
import tempfile
import re
from youtube_transcript_api import YouTubeTranscriptApi
import yt_dlp


# Preferred languages in order
PREFERRED_LANGUAGES = ['en', 'en-US', 'en-GB', 'en-IN', 'hi', 'es', 'fr', 'de', 'pt', 'ja', 'ko', 'zh']

# Path to cookies file (place cookies.txt in the backend directory)
COOKIES_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'cookies.txt')

# Browser to extract cookies from (options: 'chrome', 'firefox', 'edge', 'safari', 'opera', 'brave')
# Set to None to disable browser cookie extraction
COOKIES_FROM_BROWSER = 'chrome'


def fetch_transcript_ytdlp(video_id: str) -> str | None:
    """
    Fetch transcript using yt-dlp as a fallback.
    
    Args:
        video_id: YouTube video ID
        
    Returns:
        Transcript text or None if unavailable
    """
    url = f"https://www.youtube.com/watch?v={video_id}"
    
    with tempfile.TemporaryDirectory() as tmpdir:
        subtitle_file = os.path.join(tmpdir, "subtitle")
        
        ydl_opts = {
            'skip_download': True,
            'writesubtitles': True,
            'writeautomaticsub': True,
            'subtitleslangs': ['en', 'en-US', 'en-GB'],
            'subtitlesformat': 'vtt',
            'outtmpl': subtitle_file,
            'quiet': True,
            'no_warnings': True,
        }
        
        # Add cookie support
        if os.path.exists(COOKIES_FILE):
            ydl_opts['cookiefile'] = COOKIES_FILE
            print(f"[Transcript] Using cookies from: {COOKIES_FILE}")
        elif COOKIES_FROM_BROWSER:
            ydl_opts['cookiesfrombrowser'] = (COOKIES_FROM_BROWSER,)
            print(f"[Transcript] Using cookies from browser: {COOKIES_FROM_BROWSER}")
        
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
            
            # Find the subtitle file (could have language suffix)
            for filename in os.listdir(tmpdir):
                if filename.endswith('.vtt'):
                    filepath = os.path.join(tmpdir, filename)
                    with open(filepath, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    # Parse VTT and extract text
                    text = parse_vtt_to_text(content)
                    if text:
                        print(f"[Transcript] Successfully fetched via yt-dlp for: {video_id}")
                        return text
            
            print(f"[Transcript] yt-dlp: No subtitle file found for {video_id}")
            return None
            
        except Exception as e:
            print(f"[Transcript] yt-dlp fallback failed for {video_id}: {str(e)}")
            return None


def parse_vtt_to_text(vtt_content: str) -> str:
    """
    Parse VTT subtitle content and extract plain text.
    
    Args:
        vtt_content: Raw VTT file content
        
    Returns:
        Plain text extracted from subtitles
    """
    lines = vtt_content.split('\n')
    text_lines = []
    
    for line in lines:
        line = line.strip()
        # Skip empty lines, WEBVTT header, timestamps, and metadata
        if not line:
            continue
        if line.startswith('WEBVTT'):
            continue
        if line.startswith('Kind:') or line.startswith('Language:'):
            continue
        if '-->' in line:
            continue
        if re.match(r'^\d+$', line):
            continue
        
        # Remove VTT tags like <c> </c> and timing tags
        line = re.sub(r'<[^>]+>', '', line)
        line = re.sub(r'\[.*?\]', '', line)
        
        if line:
            text_lines.append(line)
    
    # Join and deduplicate consecutive duplicate lines (common in auto-subs)
    result = []
    prev_line = None
    for line in text_lines:
        if line != prev_line:
            result.append(line)
            prev_line = line
    
    return ' '.join(result)


def fetch_transcript(video_id: str) -> str | None:
    """
    Fetch transcript for a YouTube video.
    Tries youtube-transcript-api first, falls back to yt-dlp.
    
    Args:
        video_id: YouTube video ID
        
    Returns:
        Transcript text or None if unavailable
    """
    # Create an instance of the API (new v1.0.0+ style)
    ytt_api = YouTubeTranscriptApi()
    
    # Try fetching with preferred languages first
    for lang in PREFERRED_LANGUAGES:
        try:
            transcript_list = ytt_api.fetch(video_id, languages=[lang])
            full_text = ' '.join([segment.text for segment in transcript_list])
            print(f"[Transcript] Successfully fetched transcript for: {video_id} (language: {lang})")
            return full_text
        except Exception:
            continue
    
    # If no preferred language works, try without specifying language (get any available)
    try:
        transcript_list = ytt_api.fetch(video_id)
        full_text = ' '.join([segment.text for segment in transcript_list])
        print(f"[Transcript] Successfully fetched transcript for: {video_id} (default language)")
        return full_text
    except Exception as e:
        print(f"[Transcript] youtube-transcript-api failed for {video_id}, trying yt-dlp fallback...")
        
        # Fallback to yt-dlp
        return fetch_transcript_ytdlp(video_id)


def fetch_transcripts_for_videos(videos: list[dict]) -> list[dict]:
    """
    Fetch transcripts for a list of videos.
    
    Args:
        videos: List of video dictionaries with 'video_id' and 'title'
        
    Returns:
        List of videos with transcripts (skips videos without transcripts)
    """
    results = []
    
    for video in videos:
        video_id = video['video_id']
        title = video['title']
        
        transcript = fetch_transcript(video_id)
        
        if transcript:
            results.append({
                'video_id': video_id,
                'title': title,
                'transcript': transcript
            })
    
    return results

