# AI Caption Generator

## Backend setup

1. Install Python dependencies:

   ```bash
   python -m pip install -r backend/requirements.txt
   ```

2. Install FFmpeg on your system and ensure `ffmpeg` is available on `PATH`.

3. Create a `.env` file in the `backend` folder with:

   ```ini
   GEMINI_API_KEY=your_gemini_api_key_here
   ```

4. Start the Flask backend:

   ```bash
   python main.py
   ```

## Frontend setup

1. Install frontend dependencies:

   ```bash
   cd frontend
   npm install
   ```

2. Start the React app:

   ```bash
   npm run dev
   ```

## Usage

Upload a video file and the backend will:

- extract audio with FFmpeg
- analyze video content with Gemini
- detect language automatically
- generate hooks, captions, hashtags, and a summary

The backend returns JSON with:

```json
{
  "language": "",
  "summary": "",
  "hooks": [],
  "captions": [],
  "hashtags": []
}
```
