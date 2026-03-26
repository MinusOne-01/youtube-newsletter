from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

def generate_newsletter(news_payload):
    if not news_payload:
        return None
        
    prompt = f"""You are a newsletter writer. Below are transcript snippets from Recent YouTube videos.
Create a short, simple daily newsletter!!
Here are the videos:
{news_payload}
"""

    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    response = client.chat.completions.create(
        model="gpt-4o",
        max_tokens=1500,
        messages=[{"role": "user", "content": prompt}]
    )

    return response.choices[0].message.content
