import streamlit as st
import whisperx
import yt_dlp
import tempfile
import os
import torch
import gc
import re
from whisperx.diarize import DiarizationPipeline
from deep_translator import GoogleTranslator

# --- Configuration ---
HF_TOKEN = os.getenv("HF_TOKEN")

# Standardizing FFMPEG for local MITS environments
FFMPEG_PATH = r"C:\Users\ajuaj\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.WinGet.Source_8wekyb3d8bbwe\ffmpeg-8.0.1-full_build\bin"
if FFMPEG_PATH not in os.environ.get("PATH", ""):
    os.environ["PATH"] = FFMPEG_PATH + ";" + os.environ.get("PATH", "")

# --- Page Setup ---
st.set_page_config(page_title="Discourse Auditor Pro", page_icon="⚖️", layout="wide")
st.title("⚖️ Political Reel Analyzer: Transcription Engine")
st.markdown("Auditing rhetoric and reality in political discourse using **Large-v3** and **Phonetic Alignment**.")

def clear_gpu():
    """Aggressive VRAM clearing to allow Large-v3 to breathe during documentaries."""
    gc.collect()
    torch.cuda.empty_cache()
    if torch.cuda.is_available():
        torch.cuda.synchronize()

def format_timestamp(seconds):
    """Converts seconds to [MM:SS] for your Political Reel Analyzer LLM prompt."""
    mins = int(seconds // 60)
    secs = int(seconds % 60)
    return f"[{mins:02d}:{secs:02d}]"

def contextual_repair(text):
    """Fixes common Malayalam-to-English phonetic errors (Optimized for Politics)."""
    replacements = {
        r"\btarjit\b": "targeted",
        r"\bthurannam\b": "erupted",
        r"\baangoute\b": "towards",
        r"\bbackfiring\b": "retaliating",
        r"\bna\b": "", 
        r"\baithu\b": "has",
        r"\bkundu\b": "taken",
    }
    for pattern, replacement in replacements.items():
        text = re.sub(pattern, replacement, text, flags=re.IGNORECASE)
    
    return re.sub(r'\s+', ' ', text).strip()

def transcribe_audio(file_path):
    """Backend-friendly pipeline: returns {segments: [...]} for FastAPI. No Streamlit."""
    device = "cuda" if torch.cuda.is_available() else "cpu"
    compute_type = "float16" if device == "cuda" else "int8"
    audio = whisperx.load_audio(file_path)

    # --- STEP 1: TRANSCRIPTION ---
    asr_options = {
        "beam_size": 4, 
        "repetition_penalty": 1.2,
        "initial_prompt": "Malayalam political debate, Legislative Assembly, news report, Kerala politics."
    }
    model = whisperx.load_model("large-v3", device, compute_type=compute_type, asr_options=asr_options)
    result = model.transcribe(audio, batch_size=4, language="ml")
    del model
    clear_gpu()

    # --- STEP 2: ALIGNMENT ---
    try:
        model_a, metadata = whisperx.load_align_model(language_code="ml", device=device, 
                                                     model_name="gvs/wav2vec2-large-xlsr-malayalam")
        result = whisperx.align(result["segments"], model_a, metadata, audio, device, return_char_alignments=False)
        del model_a
        clear_gpu()
    except: pass

    # --- STEP 3: DIARIZATION ---
    try:
        diarize_model = DiarizationPipeline(model_name="pyannote/speaker-diarization-3.1", 
                                            token=HF_TOKEN, device=device)
        diarize_segments = diarize_model(audio)
        result = whisperx.assign_word_speakers(diarize_segments, result)
        del diarize_model
        clear_gpu()
    except: pass

    # --- STEP 4: TRANSLATION & FORMATTING (return segments for API) ---
    translator = GoogleTranslator(source='ml', target='en')
    segments_out = []
    for segment in result["segments"]:
        try:
            raw_text = segment['text'].strip()
            if not raw_text: continue
            translated = translator.translate(raw_text)
            eng_text = contextual_repair(translated)
            segments_out.append({
                "start": segment.get("start", 0.0),
                "end": segment.get("end", 0.0),
                "speaker": segment.get("speaker", "SPEAKER_01"),
                "text": eng_text
            })
        except:
            continue
    return {"segments": segments_out}


def process_audio(file_path):
    """Streamlit UI wrapper: runs transcribe_audio and displays results."""
    result = transcribe_audio(file_path)
    st.divider()
    st.subheader("💬 Generated Audit Transcript")
    full_transcript = ""
    for s in result["segments"]:
        ts = format_timestamp(s["start"])
        line = f"{ts} {s['speaker']}: {s['text']}"
        full_transcript += line + "\n"
        st.markdown(f"**{ts} {s['speaker']}**: {s['text']}")
    st.download_button("Download Audit-Ready Script", full_transcript, file_name="Audit_Script.txt")

# --- UI TABS ---
tab1, tab2 = st.tabs(["📤 Upload Video", "🔗 YouTube Link"])

with tab1:
    uploaded_file = st.file_uploader("Select Video", type=["mp4", "mov", "avi"])
    if uploaded_file and st.button("Start Analysis"):
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp4") as tmp:
            tmp.write(uploaded_file.read())
            tmp_path = tmp.name
        try: process_audio(tmp_path)
        finally: 
            if os.path.exists(tmp_path): os.remove(tmp_path)

with tab2:
    url = st.text_input("YouTube URL")
    if url and st.button("Audit URL"):
        temp_dir = tempfile.mkdtemp()
        try:
            ydl_opts = {'format': 'bestaudio/best', 'outtmpl': os.path.join(temp_dir, 'input.%(ext)s'), 'quiet': True}
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
            files = os.listdir(temp_dir)
            if files: process_audio(os.path.join(temp_dir, files[0]))
        except Exception as e: st.error(f"Error: {e}")
        finally:
            for f in os.listdir(temp_dir):
                try: os.remove(os.path.join(temp_dir, f))
                except: pass
            os.rmdir(temp_dir)