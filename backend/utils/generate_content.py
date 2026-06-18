import json
import os
import tempfile
import traceback
import requests

from google.ai.generativelanguage_v1 import Blob, Content, GenerativeServiceClient, ModelServiceClient, Part
from google.api_core.client_options import ClientOptions
from google.api_core import exceptions as api_exceptions


def create_gemini_client(api_key: str):
    if not api_key:
        return None

    client_options = ClientOptions(api_key=api_key)
    return GenerativeServiceClient(client_options=client_options)


def _extract_json_object(text: str) -> str:
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1:
        raise ValueError("Unable to parse JSON from model response.")
    return text[start : end + 1]


def _unique_strings(items, minimum_count: int, label: str):
    if not isinstance(items, list):
        raise ValueError(f"Expected a list for {label}.")

    seen = set()
    unique = []
    for item in items:
        if not isinstance(item, str):
            continue
        normalized = item.strip()
        if normalized and normalized not in seen:
            seen.add(normalized)
            unique.append(normalized)

    if len(unique) < minimum_count:
        raise ValueError(
            f"Model returned too few unique values for {label}. Expected at least {minimum_count}."
        )

    return unique[:minimum_count]


def _normalize_text(value, label):
    if not value or not isinstance(value, str):
        raise ValueError(f"Model response must include a valid {label} string.")
    return value.strip()


def generate_content(video_bytes: bytes, filename: str, mime_type: str, client=None) -> dict:
    if client is None:
        raise ValueError("Gemini client is not configured.")

    if not video_bytes:
        raise ValueError("Video bytes are empty. Cannot generate content.")

    if not filename or not isinstance(filename, str):
        raise ValueError("Filename is required for the uploaded video.")

    if not mime_type or not isinstance(mime_type, str):
        raise ValueError("MIME type is required for the uploaded video.")

    prompt_text = (
        "You are a creative social media assistant.\n"
        "Analyze the video content and spoken language. "
        "Generate a short summary, 10 viral hooks, 10 captions, and 20 hashtags.\n"
        "Output only a single valid JSON object with keys: language, summary, hooks, captions, hashtags.\n"
        "Detect the primary spoken language and keep the same script. "
        "If the language is Tamil, use Tamil script only. "
        "If the language is Hindi, use Devanagari script only. "
        "Do not transliterate Tamil or Hindi into Latin characters.\n"
        "Return only JSON."
    )

    contents = [
        Content(parts=[Part(text=prompt_text)]),
        Content(parts=[Part(inline_data=Blob(mime_type=mime_type, data=video_bytes))]),
    ]

    # Try to select a working model. Some environments may not support
    # the originally targeted model name. We'll retrieve available models
    # and try candidates in order until one succeeds.
    candidate_models = [
        "models/gemini-3.1-flash-preview",
        "models/gemini-3.1-pro-preview",
        "models/gemini-2.5-flash",
        "models/gemini-2.5-pro",
        "models/gemini-flash-latest",
        "models/gemini-pro-latest",
    ]

    # List models only through the v1 ModelServiceClient, if available.
    try:
        model_client = ModelServiceClient(client_options=ClientOptions(api_key=os.getenv("GEMINI_API_KEY")))
        list_models_request = model_client.list_models()
        for m in list_models_request:
            name = getattr(m, "name", None)
            if name and name not in candidate_models:
                candidate_models.append(name)
    except Exception:
        pass

    response = None
    last_exc = None
    for model_name in candidate_models:
        try:
            response = client.generate_content(model=model_name, contents=contents)
            break
        except api_exceptions.NotFound as nf:
            last_exc = nf
            continue
        except api_exceptions.InvalidArgument as ia:
            last_exc = ia
            continue
        except Exception as e:
            last_exc = e
            continue

    if response is None:
        # Try to provide diagnostics: list available models via REST if API key present
        api_key = os.getenv("GEMINI_API_KEY")
        model_list_info = None
        if api_key:
            try:
                r = requests.get(
                    f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}",
                    timeout=10,
                )
                model_list_info = r.json()
            except Exception:
                model_list_info = None

        # Attempt to save uploaded bytes to a temp file (for local debugging / optional transcription)
        tmp_video_path = None
        try:
            fd, tmp_video_path = tempfile.mkstemp(suffix="_upload")
            with os.fdopen(fd, "wb") as f:
                f.write(video_bytes)
        except Exception:
            tmp_video_path = None

        msg_lines = [
            "No available Gemini model accepted the media generation request.",
        ]
        if model_list_info:
            try:
                models = model_list_info.get("models") or []
                names = [m.get("name") for m in models[:20]]
                msg_lines.append("Available models (sample): " + ", ".join(names))
            except Exception:
                msg_lines.append("Could not parse model list response.")

        if tmp_video_path:
            msg_lines.append(
                f"Saved uploaded video to temporary path: {tmp_video_path}."
                " You can manually transcribe audio and provide a transcript to Gemini."
            )

        msg_lines.append(
            "Recommended: either enable a Gemini model that supports media inputs for your API key,"
            " or extract audio and use a speech-to-text service, then call Gemini with the transcript."
        )

        # include original exception text for debugging
        if last_exc:
            trace = traceback.format_exception_only(type(last_exc), last_exc)
            msg_lines.append("Last error: " + " ".join([l.strip() for l in trace]))

        raise ValueError(" \n".join(msg_lines))
    candidates = getattr(response, "candidates", None)
    if not candidates:
        raise ValueError("Gemini response did not return any candidates.")

    first_candidate = candidates[0]
    if not hasattr(first_candidate, "content"):
        raise ValueError("Gemini candidate did not contain content.")

    # The model may return content text as plain text parts.
    output_text = None
    for part in first_candidate.content.parts:
        if getattr(part, "text", None):
            output_text = part.text
            break

    if not output_text:
        raise ValueError("Gemini response did not return valid text content.")

    parsed = json.loads(_extract_json_object(output_text))

    return {
        "language": _normalize_text(parsed.get("language"), "language"),
        "summary": _normalize_text(parsed.get("summary"), "summary"),
        "hooks": _unique_strings(parsed.get("hooks"), 10, "hooks"),
        "captions": _unique_strings(parsed.get("captions"), 10, "captions"),
        "hashtags": _unique_strings(parsed.get("hashtags"), 20, "hashtags"),
    }
