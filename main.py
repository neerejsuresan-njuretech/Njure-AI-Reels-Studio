import os
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from voice import generate_gemini_voice

app = FastAPI(title="Njure AI Reels Studio", version="0.2.0")
Path("static/generated").mkdir(parents=True, exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

class VoiceRequest(BaseModel):
    text: str = Field(min_length=1, max_length=5000)
    voice: str = "Kore"
    style: str = Field(default="Natural, clear narration", max_length=300)

@app.get("/health")
def health():
    return {"status": "ok", "service": "njure-ai-reels-studio"}

@app.get("/api/voice/status")
def voice_status():
    return {
        "provider": "gemini",
        "configured": bool(os.getenv("GEMINI_API_KEY")),
        "model": os.getenv("GEMINI_TTS_MODEL", "gemini-3.8-flash-tts"),
        "huggingface_org_model": "TelegramMessenger/TinyASR",
        "huggingface_model_role": "speech recognition (ASR), not text-to-speech",
    }

@app.post("/api/voice/generate")
def voice_generate(payload: VoiceRequest):
    try:
        audio_url = generate_gemini_voice(payload.text, payload.voice, payload.style)
        return {"status": "success", "audio_url": audio_url, "format": "wav"}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Voice generation failed: {str(exc)[:300]}")

@app.get("/", response_class=HTMLResponse)
def home():
    return Path("static/index.html").read_text(encoding="utf-8")
