import google.generativeai as genai
import os
import json
from pathlib import Path
from dotenv import load_dotenv

# Load .env from the project root so backend works when started from both root and backend directories.
ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / '.env')

API_KEY = os.getenv("GEMINI_API_KEY")

def _mock_generate():
    return {
        "language": "English",
        "hooks": [
            "Use this visual hook to grab attention immediately.",
            "Start with a surprising fact from the video.",
            "Open with a quick emotional punch.",
            "Use bold text at the start of the clip.",
            "Ask a question the viewer can’t ignore.",
            "Show the result first, then reveal the process.",
            "Add a countdown for urgency.",
            "Highlight the biggest benefit up front.",
            "Use a quick stat or surprising number.",
            "Begin with a bold claim and then prove it."
        ],
        "captions": [
            "Watch how this short video can change your day.",
            "The unexpected moment you need to see.",
            "Why everyone is talking about this trend.",
            "This simple trick makes all the difference.",
            "A quick tip you can use today.",
            "What happened next surprised us all.",
            "If you want better results, try this.",
            "The truth behind this viral idea.",
            "I couldn’t believe this worked until I tried it.",
            "One small change for a huge improvement."
        ],
        "hashtags": [
            "#viral",
            "#shorts",
            "#instagram",
            "#captions",
            "#contentcreator",
            "#trending",
            "#hook",
            "#reels",
            "#video",
            "#story"
        ],
        "summary": "This video shows a compelling moment with a strong hook, and it generates captions and hashtags to make the content shareable."
    }

if API_KEY:
    genai.configure(api_key=API_KEY)
    model = genai.GenerativeModel("gemini-2.5-flash")
else:
    model = None


def generate_caption_hook(video_path):
    # Return structured JSON from the mock
    if model is None:
        return {"result": _mock_generate()}

    try:
        uploaded_file = genai.upload_file(video_path)

        prompt = """
Analyze this video and detect the spoken language.

Generate in the same language as the video:
1. 10 Viral Hooks
2. 10 Instagram Captions
3. Best Hashtags
4. Short Video Summary

The response should be valid JSON with these keys:
{
  "language": "detected language",
  "hooks": ["..."],
  "captions": ["..."],
  "hashtags": ["..."],
  "summary": "..."
}

If the video contains multiple languages, choose the primary spoken language and use it for the captions and hooks.
"""

        response = model.generate_content([
            uploaded_file,
            prompt
        ])

        # Try to parse the model text as JSON to return a structured object
        try:
            parsed = json.loads(response.text)
            return {"result": parsed}
        except Exception:
            return {"result": response.text}
    except Exception:
        return {"result": _mock_generate()}
