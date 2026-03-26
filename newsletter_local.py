

def newsletter_fallback(channel_data):

    lines = []
    lines.append("# Your Newsletter\n")

    for channel in channel_data:
        channel_name = channel.get("channel_name", "Unknown Channel")
        videos = channel.get("videos", [])

        if not videos:
            continue

        lines.append(f"## {channel_name}\n")

        for video in videos:
            title = video.get("title", "Untitled")
            url = video.get("url", "")
            transcript = video.get("transcript", "")

            snippet = transcript.strip()
            snippet += "..."

            lines.append(f"### {title}")
            if url:
                lines.append(f"{url}")

            if snippet:
                lines.append(f"> {snippet}")

            lines.append("") 

        lines.append("---\n")

    return "\n".join(lines)

