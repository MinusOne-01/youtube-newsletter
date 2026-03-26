from youtube_transcript_api import YouTubeTranscriptApi
from config import TRANSCRIPT_DURATION

def get_video_id(video_url):
    if "youtube.com/watch?v=" in video_url:
        return video_url.split("v=")[-1].split("&")[0]
    return None

def get_transcript_snippet(video_url, seconds = TRANSCRIPT_DURATION):
    try:

        video_id = get_video_id(video_url)
        if not video_id:
            print(f"Could not extract video ID from: {video_url}")
            return None

        ytt = YouTubeTranscriptApi()
        transcript = ytt.fetch(video_id)

        snippets = [
            entry.text
            for entry in transcript 
            if entry.start <= seconds
        ]

        return " ".join(snippets)

    except Exception as e:
        print(f"Unexpected error for {video_id}: {e}")
        return None


