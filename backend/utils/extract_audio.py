import ffmpeg
import shutil
from pathlib import Path


def extract_audio(video_path: str, audio_path: str) -> None:
    video_file = Path(video_path)
    audio_file = Path(audio_path)

    if not video_file.exists():
        raise FileNotFoundError(f"Video file not found: {video_file}")

    ffmpeg_path = shutil.which("ffmpeg")
    if ffmpeg_path is None:
        raise RuntimeError(
            "FFmpeg is not installed or not found on PATH. Install FFmpeg and ensure it is accessible."
        )

    ffmpeg.input(str(video_file)).output(
        str(audio_file),
        format="wav",
        acodec="pcm_s16le",
        ac=1,
        ar="16000",
    ).overwrite_output().run(quiet=True)
