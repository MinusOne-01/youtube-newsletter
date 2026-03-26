import json
import os
from datetime import datetime, timezone
from config import CACHE_FILE

def load_cache():
    if not os.path.exists(CACHE_FILE):
        return None
    try:
        with open(CACHE_FILE, "r") as f:
            content = f.read().strip()
            if not content:
                return None
            return json.loads(content)
    except (json.JSONDecodeError, FileNotFoundError):
        return None

def save_cache(data):
    if not data:
        return None
    with open(CACHE_FILE, "w") as f:
        json.dump(
            {"news": data, "timestamp": datetime.now(timezone.utc).isoformat()}, f, indent=2)

def last_news_time():
    cache = load_cache()
    if cache and "timestamp" in cache:
        return datetime.fromisoformat(cache["timestamp"])
    return None

def last_news():
    cache = load_cache()
    if cache and "news" in cache:
        return cache["news"]
    return None

