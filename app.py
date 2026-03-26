import streamlit as st
import os
import json

from datetime import datetime, timedelta, timezone
from news_payload import build_news_data
from newsletter import generate_newsletter
from newsletter_local import newsletter_fallback
from cache import last_news, save_cache, last_news_time
from fetch_yt import get_channel_id
from config import DATA_FILE, NEWS_WINDOW_HOURS

####### Helpers #######

def load_data() -> dict:
    if not os.path.exists(DATA_FILE):
        return None
    try:
        with open(DATA_FILE, "r") as f:
            content = f.read().strip()
            if not content:
                return None
            return json.loads(content)
    except (json.JSONDecodeError, FileNotFoundError):
        return None

def save_data(data: dict) -> None:
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)

if "links" not in st.session_state:
    st.session_state.links = load_data()

def verify_channel(url):
    channel_id = get_channel_id(url)
    if not channel_id:
        return None
    return "https://youtube.com/channel/" + channel_id

def get_news():
    channel_data = build_news_data(st.session_state.links)
    if not channel_data:
        return None

    if USE_LLM:
        try:
            newsletter = generate_newsletter(channel_data)
            if not newsletter:
                raise ValueError("Invalid AI response")

        except Exception as e:
            print(f"AI failed: {e}")
            newsletter = newsletter_fallback(channel_data)
    else:
        newsletter = newsletter_fallback(channel_data)

    return newsletter

def load_cached_newsletter():
    newsletter = last_news()
    if not newsletter:
        st.error("Error loading, reset timer!")
    return newsletter

def fetch_fresh_newsletter():
    newsletter = get_news()
    if not newsletter:
        raise ValueError("Failed to generate newsletter")
    save_cache(newsletter)
    st.success("Your Newsletter is here!")
    return newsletter

def handle_newsletter(force_refresh):
    last = last_news_time()
    if last:
        next_time = last + timedelta(hours=NEWS_WINDOW_HOURS)
        too_soon = next_time > datetime.now(timezone.utc)

        if too_soon and not force_refresh:
            local_time = next_time.astimezone()
            formatted = local_time.strftime("%d %b %Y, %I:%M %p")
            st.warning(f"Next newsletter available after {formatted}")
            return load_cached_newsletter()

    return fetch_fresh_newsletter()


####### Main UI #######

####### Add Delete channel #######

st.title("Add new channels")

name = st.text_input("Name").strip()
link = st.text_input("Link").strip()

if st.button("Save"):

    if not name or not link:
        st.warning("Both name and link is required")
    elif "youtube.com/@" not in link:
        st.error("Enter a yt link with channel handle (e.g. https://www.youtube.com/@channelname)")

    else:
        verified_link = verify_channel(link)

        if not verified_link:
            st.error("Channel not found...")
        elif verified_link in st.session_state.links:
            st.error("This channel already exists")
        else:
            st.session_state.links[verified_link] = name
            save_data(st.session_state.links)
            st.success(f"Saved: {name} - {verified_link}")


if st.session_state.links:
    st.divider()
    st.subheader("Saved channels")
    for k, v in list(st.session_state.links.items()):
        col1, col2 = st.columns([6, 1])
        with col1:
            st.write(f"{v} - {k}")
        with col2:
            if st.button("X", key=k):           
                del st.session_state.links[k]
                save_data(st.session_state.links)
                st.rerun()   


####### Generate newsletter #######

force_refresh = st.checkbox("Reset Wait Time")
USE_LLM = st.checkbox("Use LLM if available")

if st.button("Get newsletter!"):

    if not st.session_state.links:
        st.error("Add some channels first!")
    else:
        with st.spinner("Getting the news..."):
            try:
                newsletter = handle_newsletter(force_refresh)
                st.write(newsletter)
            except Exception as e:
                st.error(f"Something went wrong: {e}")
        



    
