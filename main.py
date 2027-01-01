from pathlib import Path
import subprocess
import uuid
from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from voice import VOICES, generate_voice

ROOT = Path(__file__).resolve().parent
STATIC = ROOT / "static"
GENERATED = STATIC / "generated"
GENERATED.mkdir(parents=True, exist_ok=True)
app = FastAPI(title="Njure AI Reels Studio", version="0.4.0")
app.mount("/static", StaticFiles(directory=str(STATIC)), name="static")

class VoiceRequest(BaseModel):
    text: str = Field(min_length=1, max_length=5000)
    voice: str = "Malayalam female"
    style: str = Field(default="Natural, clear narration", max_length=300)

@app.get("/health")
def health():
    return {"status": "ok", "service": "njure-ai-reels-studio"}

@app.get("/api/voice/status")
def voice_status():
    return {"provider": "edge-tts", "configured": True, "requires_internet": True,
            "voices": list(VOICES.keys()), "cost": "free community access; availability/terms may change"}

@app.post("/api/voice/generate")
def voice_generate(payload: VoiceRequest):
    try:
        return {"status": "success", "audio_url": generate_voice(payload.text, payload.voice, payload.style), "format": "mp3"}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Voice generation failed: {str(exc)[:300]}")

@app.post("/api/render")
async def render_reel(script: str = Form(...), title: str = Form(""),
                      voice: str = Form("Malayalam female"), duration: int = Form(30),
                      background: UploadFile = File(...)):
    if not script.strip() or len(script) > 5000:
        raise HTTPException(status_code=400, detail="Script must contain 1–5000 characters.")
    if duration not in (15, 30, 45, 60, 90):
        raise HTTPException(status_code=400, detail="Choose 15, 30, 45, 60 or 90 seconds.")
    suffix = Path(background.filename or "").suffix.lower()
    if suffix not in (".mp4", ".mov", ".m4v", ".webm", ".jpg", ".jpeg", ".png", ".webp"):
        raise HTTPException(status_code=400, detail="Upload MP4/MOV/WebM video or JPG/PNG/WebP image.")
    token = uuid.uuid4().hex
    source, title_file = GENERATED / f"{token}{suffix}", GENERATED / f"{token}.txt"
    try:
        data = await background.read()
        if not data or len(data) > 80 * 1024 * 1024:
            raise HTTPException(status_code=400, detail="Background file must be between 1 byte and 80 MB.")
        source.write_bytes(data)
        audio_url = generate_voice(script, voice)
        audio_path = STATIC / audio_url.removeprefix("/static/")
        output = GENERATED / f"{token}-reel.mp4"
        title_file.write_text(title.strip()[:100], encoding="utf-8")
        cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"]
        if suffix in (".jpg", ".jpeg", ".png", ".webp"):
            cmd += ["-loop", "1", "-framerate", "30", "-i", str(source)]
        else:
            cmd += ["-stream_loop", "-1", "-i", str(source)]
        cmd += ["-i", str(audio_path)]
        vf = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1"
        if title.strip():
            vf += f",drawtext=textfile='{title_file}':fontcolor=white:fontsize=64:borderw=3:bordercolor=black:x=(w-text_w)/2:y=h*0.12"
        cmd += ["-t", str(duration), "-vf", vf, "-r", "30", "-c:v", "libx264",
                "-preset", "ultrafast", "-crf", "25", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "128k", str(output)]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=900)
        if result.returncode or not output.exists():
            raise RuntimeError((result.stderr or "FFmpeg render failed")[-1200:])
        return {"status": "success", "video_url": f"/static/generated/{output.name}",
                "audio_url": audio_url, "format": "mp4", "resolution": "1080x1920"}
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Render failed: {str(exc)[:500]}")
    finally:
        source.unlink(missing_ok=True)
        title_file.unlink(missing_ok=True)

@app.get("/", response_class=HTMLResponse)
def home():
    return (STATIC / "index.html").read_text(encoding="utf-8")
