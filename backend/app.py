import os
import traceback
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, jsonify, request
from flask_cors import CORS

# Import helper functions from the utils module. Support both running
# from the repository root (`python main.py`) and running directly
# from the `backend` folder (`python app.py`). Try absolute import
# first, then fall back to the local package import.
try:
    from backend.utils.generate_content import create_gemini_client, generate_content
except Exception:
    from utils.generate_content import create_gemini_client, generate_content

ROOT_DIR = Path(__file__).resolve().parent
load_dotenv(ROOT_DIR / ".env")

gemini_api_key = os.getenv("GEMINI_API_KEY")
gemini_client = create_gemini_client(gemini_api_key) if gemini_api_key else None

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}})
app.logger.setLevel("DEBUG")

print("BACKEND STARTING")
print("GEMINI_API_KEY loaded:", bool(gemini_api_key))
print("gemini_client loaded:", gemini_client is not None)


ALLOWED_EXTENSIONS = {"mp4", "mov", "mkv", "avi", "webm", "flv", "mpeg", "mpg"}


def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def cleanup_paths(*paths: Path) -> None:
    for path in paths:
        try:
            if path and path.exists():
                path.unlink()
        except Exception:
            pass


@app.route("/health", methods=["GET"])
def health_check():
    return jsonify({"status": "ok"})


@app.route("/generate", methods=["POST"])
@app.route("/api/generate", methods=["POST"])
def generate():
    print("REQUEST /generate received")
    print("Request files:", list(request.files.keys()))
    print("Content length:", request.content_length)

    if gemini_client is None:
        error_msg = "GEMINI_API_KEY is required for Gemini generation. Set GEMINI_API_KEY in backend/.env."
        print("ERROR:", error_msg)
        return jsonify({"error": error_msg}), 500

    uploaded_file = request.files.get("file")
    if uploaded_file is None:
        error_msg = "Missing video file in request"
        print("ERROR:", error_msg)
        return jsonify({"error": error_msg}), 400

    if uploaded_file.filename == "":
        error_msg = "Uploaded file must have a filename"
        print("ERROR:", error_msg)
        return jsonify({"error": error_msg}), 400

    if not allowed_file(uploaded_file.filename):
        error_msg = "Unsupported file type. Upload a valid video."
        print("ERROR:", error_msg, "filename=", uploaded_file.filename)
        return jsonify({"error": error_msg}), 400

    video_bytes = uploaded_file.read()
    if not video_bytes:
        error_msg = "Uploaded video file is empty."
        print("ERROR:", error_msg)
        return jsonify({"error": error_msg}), 400

    mime_type = uploaded_file.mimetype or "application/octet-stream"

    try:
        output = generate_content(
            video_bytes,
            uploaded_file.filename,
            mime_type,
            gemini_client,
        )
        print("Generation succeeded with keys", list(output.keys()))
        return jsonify(output)
    except Exception as exc:
        print("ERROR on /generate:", str(exc))
        traceback.print_exc()
        return jsonify({"error": str(exc)}), 500

if __name__ == "__main__":
    print("Starting Flask server...")
    app.run(host="0.0.0.0", port=5000, debug=True)