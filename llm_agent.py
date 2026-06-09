import os
import json
import time
from groq import Groq
from dotenv import load_dotenv

# Path handling for MITS project environment
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, '.env'))

# --- CONFIGURATION ---
# Using Llama 3.3 70B for high-end reasoning (comparable to Gemini)
CHOSEN_MODEL = "llama-3.3-70b-versatile" 
MOCK_MODE = False 

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def _call_groq_api(prompt):
    if MOCK_MODE:
        return {"fallacies": [], "historical_claims": [], "bias_score": 0.5, "emotional_manipulation_score": 0.5}

    try:
        # Groq uses the standard ChatCompletion format
        chat_completion = client.chat.completions.create(
            model=CHOSEN_MODEL,
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"}
        )
        return json.loads(chat_completion.choices[0].message.content)
    except Exception as e:
        if "429" in str(e):
            print("🛑 Groq Rate Limit Hit. Waiting 10s...")
            time.sleep(10)
        else:
            print(f"❌ Groq API Error: {e}")
        return None

def analyze_transcript(transcript_text):
    # Professional logging for your MITS demo
    print(f"🚀 Lightning Audit with Groq ({CHOSEN_MODEL})...")

    # Your EXACT system prompt preserved
    system_prompt_base = """
    You are an expert Political Discourse Auditor. Analyze the transcript for RHETORIC and REALITY with EQUAL priority.
    
    INSTRUCTION BLOCK 1: DEEP FALLACY SCAN (RHETORIC)
    - Every finding MUST have a clear 'type' string and a detailed 'explanation'.

    INSTRUCTION BLOCK 2: FACT-CHECK & CONTEXT (REALITY)
    - Provide a 'historical_correction' box for Partial Truths.

    INSTRUCTION BLOCK 3: INTENSITY METRICS
    - bias_score: 0.0 to 1.0.
    - emotional_manipulation_score: 0.0 to 1.0.

    JSON SCHEMA:
    {
      "fallacies": [{"type": "string", "timestamp": "MM:SS", "confidence": 0.9, "explanation": "string"}],
      "historical_claims": [{"timestamp": "MM:SS", "claim_made": "string", "truth_status": "string", "historical_correction": "string", "evidence_url": "string"}],
      "bias_score": 0.5,
      "emotional_manipulation_score": 0.5
    }
    """

    # For a 1-minute YouTube Short, we don't need chunking
    res = _call_groq_api(f"{system_prompt_base}\n\n[INPUT]\n{transcript_text}")
    
    if res:
        return res
    return {"fallacies": [], "historical_claims": [], "bias_score": 0.5, "emotional_manipulation_score": 0.5}