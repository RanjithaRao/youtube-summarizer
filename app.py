
import streamlit as st
import ssl
import certifi

import os

os.environ["SSL_CERT_FILE"] = certifi.where()
os.environ["REQUESTS_CA_BUNDLE"] = certifi.where()

from dotenv import load_dotenv
from google import genai
load_dotenv()
from youtube_transcript_api import YouTubeTranscriptApi
from urllib.parse import urlparse, parse_qs


# Load environment variables
load_dotenv()

# Configure Gemini API
#genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

PROMPT = """Please summarize this video transcript into 250 words or less,
highlighting key points clearly.

Transcript:
"""

# ------------------ Functions ------------------ #
def generate_gemini_content(transcript_text):
    try:
        client = genai.Client(
            api_key=os.getenv("GOOGLE_API_KEY")
        )

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=f"""
            Please summarize this YouTube transcript in 250 words or less.
            Highlight key points clearly.

            Transcript:
            {transcript_text}
            """
        )

        return response.text

    except Exception as e:
        st.error(f"Gemini error: {str(e)}")
        return None
    

def get_video_id(url):
    """Extract video ID from all YouTube URL formats"""
    parsed_url = urlparse(url)

    if parsed_url.hostname == "youtu.be":
        return parsed_url.path[1:]

    if parsed_url.hostname in ("www.youtube.com", "youtube.com"):
        if parsed_url.path == "/watch":
            return parse_qs(parsed_url.query)["v"][0]
        if parsed_url.path.startswith("/shorts/"):
            return parsed_url.path.split("/")[2]

    return None


def extract_transcript_details(youtube_video_url):
    try:
        video_id = get_video_id(youtube_video_url)

        if not video_id:
            return None

        api = YouTubeTranscriptApi()
        transcript_text = api.fetch(video_id)

        transcript = " ".join([entry.text for entry in transcript_text])
        return transcript

    except Exception as e:
        st.error(f"Transcript error: {str(e)}")
        return None




# ------------------ UI ------------------ #

st.markdown("## 🎬 YouTube Video Summarizer")

#youtube_link = st.text_input("Enter YouTube Video URL")

        # ---------- Page Config ----------
st.set_page_config(
    page_title="YouTube Summarizer",
    page_icon="▶️",
    layout="centered"
)

# ---------- Custom Styling ----------
st.markdown("""
    <style>
    .main-title {
        text-align: center;
        font-size: 40px;
        font-weight: bold;
    }
    .sub-title {
        text-align: center;
        font-size: 20px;
        margin-bottom: 30px;
    }
    .header-style {
        background-color: #111827;
        padding: 12px;
        text-align: center;
        color: white;
        font-size: 20px;
        border-radius: 8px;
        margin-bottom: 30px;
    }
    </style>
""", unsafe_allow_html=True)

# ---------- Header ----------
st.markdown('<div class="header-style">YouTube Summarizer by Ranjitha</div>', unsafe_allow_html=True)

# ---------- Logo ----------
st.image("https://cdn-icons-png.flaticon.com/512/1384/1384060.png", width=120)

# ---------- Title ----------
st.markdown('<div class="main-title">Your YouTube Video Helper</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">Enter YouTube Video Link Below:</div>', unsafe_allow_html=True)

# ---------- Input ----------
youtube_link = st.text_input("")


if st.button("Get Detailed Notes"):

    if not youtube_link:
        st.warning("Please enter a YouTube URL.")
    else:
        transcript_text = extract_transcript_details(youtube_link)

        if transcript_text:
            summary = generate_gemini_content(transcript_text)

            if summary:
                st.markdown("### 📌 Summary of the Video:")
                st.write(summary)
            else:
                st.error("Failed to generate summary.")
        else:
            st.error("Failed to extract transcript.")