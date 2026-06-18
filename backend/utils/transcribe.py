from pathlib import Path

from .extract_audio import extract_audio


def _transcribe_audio(audio_path: str) -> str:
    raise NotImplementedError(
        "Audio transcription is not supported in this version. Use Gemini media analysis directly with the uploaded video."
    )


def transcribe_audio_bytes(audio_bytes: bytes) -> str:
    raise NotImplementedError(
        "Audio transcription is not supported in this version. Use Gemini media analysis directly with the uploaded video."
    )
