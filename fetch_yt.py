import os
from datetime import datetime, timedelta, timezone
from googleapiclient.discovery import build
from dotenv import load_dotenv
from config import NEWS_WINDOW_HOURS

load_dotenv()

api_key = os.getenv("YOUTUBE_API_KEY")
youtube = build("youtube", "v3", developerKey=api_key)


def get_channel_id(channel_url):
    
    handle = channel_url.split("/@")[-1].strip("/")
    if not handle:
        return None
    
    response = youtube.search().list(
        part="snippet",
        q=handle,
        type="channel",
        maxResults=1
    ).execute()

    items = response.get("items", [])
    if items:
        return items[0]["snippet"]["channelId"]
    return None


def get_recent_videos(channel_url):

    videos = []

    channel_id = get_channel_id(channel_url)
    if not channel_id:
        print(f"Could not resolve channel ID for: {channel_url}")
        return []

    cutoff = (datetime.now(timezone.utc) - timedelta(hours=NEWS_WINDOW_HOURS)).isoformat()

    response = youtube.search().list(
        part="snippet",
        channelId=channel_id,
        publishedAfter=cutoff,     
        order="date",             
        type="video",
        maxResults=10
    ).execute()

    for item in response.get("items", []):
        video_id = item["id"]["videoId"]
        snippet = item["snippet"]
        videos.append({
            "title": snippet["title"],
            "url": f"https://www.youtube.com/watch?v={video_id}",
            "video_id": video_id,
            "uploaded": snippet["publishedAt"],
        })

    return videos


