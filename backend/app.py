import sys
from pathlib import Path

# Ensure project root is on sys.path so sibling packages (like `utlis`) can be imported
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from utlis.generate_content import generate_caption_hook
import shutil

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
async def health_check():
    return {"status": "ok"}

@app.post("/generate")
@app.post("/api/generate")
async def generate(file: UploadFile = File(...)):
    video_path = f"temp_{file.filename}"

    try:
        with open(video_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        result = generate_caption_hook(video_path)
        return result
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
    finally:
        try:
            if Path(video_path).exists():
                Path(video_path).unlink()
        except Exception:
            pass
