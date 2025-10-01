# server.py
import os
import shutil
from fastapi import FastAPI, File, UploadFile, Form
from fastapi.responses import HTMLResponse
import openai

app = FastAPI()

# Use environment variable
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise RuntimeError("Set OPENAI_API_KEY in your environment before running.")

openai.api_key = OPENAI_API_KEY

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@app.get("/", response_class=HTMLResponse)
async def index():
    # Minimal upload form
    return """
    <html>
      <body>
        <h2>Upload meeting audio (mp3/mp4/wav)</h2>
        <form action="/upload" enctype="multipart/form-data" method="post">
          <input name="file" type="file" accept="audio/*,video/*"/>
          <input type="submit"/>
        </form>
      </body>
    </html>
    """


@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    # Save uploaded file to disk
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Call OpenAI Whisper transcription
    # Note: small files are fine; large files may need splitting
    try:
        with open(file_path, "rb") as audio_file:
            # Using the OpenAI Python library's audio transcription interface
            # The exact method name or client may change in future releases; this pattern is standard.
            transcript = openai.Audio.transcribe("whisper-1", audio_file)
    except Exception as e:
        return {"error": str(e)}

    # transcript is typically a dict with 'text'
    text = transcript.get("text") if isinstance(transcript, dict) else str(transcript)

    # Return simple HTML with transcript
    return HTMLResponse(f"<h3>Transcript</h3><pre>{text}</pre>")
