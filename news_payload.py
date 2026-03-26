from fetch_yt import get_recent_videos
from fetch_subs import get_transcript_snippet

def build_news_data( channel_map):

    result = []

    for channel_url, channel_name in channel_map.items():

        channel_data = {
            "channel_name": channel_name,
            "channel_url": channel_url,
            "videos": []
        }

        try:
            videos = get_recent_videos(channel_url)
        except Exception as e:
            print(f"Failed to fetch videos for {channel_name}: {e}")
            continue
        
        if not videos:
            continue

        for video in videos:
            title = video.get("title")
            url = video.get("url")

            try:
                transcript = get_transcript_snippet(url)
            except Exception as e:
                print(f"Transcript failed for {title}: {e}")
                transcript = "No transcript available for this video"

            channel_data["videos"].append({
                "title": title,
                "url": url,
                "transcript": transcript
            })

        result.append(channel_data)

    return result

