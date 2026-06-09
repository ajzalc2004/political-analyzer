import os
import warnings
import tempfile
import shutil

# --- STEP 1: SILENCE SYSTEM WARNINGS ---
# Disables specific pyannote/torch codec warnings for a cleaner presentation terminal
os.environ["PYANNOTE_AUDIO_USE_TORCHCODEC"] = "0"
warnings.filterwarnings("ignore", category=UserWarning, module="pyannote.audio.core.io")

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
import yt_dlp

# Importing your logic modules
from app import transcribe_audio
from llm_agent import analyze_transcript

app = FastAPI(title="Political Reel Analyzer API")

# --- STEP 2: REFINED CORS SETUP (The Handshake Fix) ---
# Explicitly allows local development origins to prevent "CORS Error: (null)"
origins = [
    "http://localhost:5173",  # Vite default
    "http://127.0.0.1:5173",
    "http://localhost:3000",  # React default
    "http://127.0.0.1:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class URLRequest(BaseModel):
    url: str

@app.post("/api/v1/analyze-url")
async def analyze_url(request: URLRequest):
    """Downloads YouTube audio, transcribes it, and runs the Gemini audit."""
    url = request.url
    temp_dir = tempfile.mkdtemp()
    try:
        print(f"📥 REQUEST RECEIVED: {url}")
        
        # 1. Extraction via yt-dlp
        ydl_opts = {
            'format': 'bestaudio/best',
            'outtmpl': os.path.join(temp_dir, 'input.%(ext)s'),
            'quiet': True,
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
            
        files = os.listdir(temp_dir)
        if not files:
            raise HTTPException(status_code=400, detail="Could not download audio.")
        
        # 2. WhisperX Transcription & Diarization
        print("🎙️ Starting transcription...")
        transcript_data = transcribe_audio(os.path.join(temp_dir, files[0]))
        
        segments = transcript_data.get("segments", [])
        if not segments:
            return {"status": "error", "message": "No speech detected in the video."}
        
        # Format transcript with timestamps for the Auditor
        transcript_with_time = "\n".join([
            f"[{int(s['start']//60):02d}:{int(s['start']%60):02d}] {s['speaker']}: {s['text']}" 
            for s in segments
        ])
        
        # 3. Gemini Rhetoric & Reality Audit
        # Note: Log message "⚖️ Auditing with..." is handled inside llm_agent.py
        analysis_data = analyze_transcript(transcript_with_time)
        
        return {
            "status": "success",
            "metadata": {"source_url": url},
            "transcript_data": segments,
            "analysis": analysis_data
        }
    except Exception as e:
        print(f"❌ API Error: {str(e)}")
        return {"status": "error", "message": str(e)}
    finally:
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir)

@app.post("/api/v1/analyze-video")
async def analyze_video(video: UploadFile = File(...)):
    """Accepts uploaded video files for offline audit capability."""
    if not video.filename or not any(video.filename.lower().endswith(ext) for ext in [".mp4", ".mov", ".avi"]):
        raise HTTPException(status_code=400, detail="Invalid file type.")
    
    suffix = "." + video.filename.rsplit(".", 1)[-1].lower()
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        content = await video.read()
        tmp.write(content)
        tmp_path = tmp.name
    
    try:
        print(f"📥 REQUEST RECEIVED: uploaded file {video.filename}")
        print("🎙️ Starting transcription...")
        transcript_data = transcribe_audio(tmp_path)
        
        segments = transcript_data.get("segments", [])
        if not segments:
            return {"status": "error", "message": "No speech detected."}
            
        transcript_with_time = "\n".join([
            f"[{int(s['start']//60):02d}:{int(s['start']%60):02d}] {s['speaker']}: {s['text']}" 
            for s in segments
        ])
        
        analysis_data = analyze_transcript(transcript_with_time)
        
        return {
            "status": "success",
            "metadata": {"source": video.filename},
            "transcript_data": segments,
            "analysis": analysis_data
        }
    except Exception as e:
        print(f"❌ API Error: {str(e)}")
        return {"status": "error", "message": str(e)}
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)

if __name__ == "__main__":
    # Binding to 127.0.0.1:8000 for the production-ready MITS demo
    # RUN THIS WITH: python main.py
    uvicorn.run(app, host="127.0.0.1", port=8000)