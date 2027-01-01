import asyncio
import re
import uuid
from pathlib import Path

import edge_tts

AUDIO_DIR = Path("static/generated")
AUDIO_DIR.mkdir(parents=True, exist_ok=True)

VOICES = {
    "Malayalam female": "ml-IN-SobhanaNeural",
    "Malayalam male": "ml-IN-MidhunNeural",
    "English female": "en-US-JennyNeural",
    "English male": "en-US-GuyNeural",
    "English Indian female": "en-IN-NeerjaNeural",
    "English Indian male": "en-IN-PrabhatNeural",
}

async def _generate(text: str, voice: str, style: str) -> str:
    if voice not in VOICES:
        raise ValueError("Choose a voice from the available list.")
    filename = f"{uuid.uuid4().hex}.mp3"
    path = AUDIO_DIR / filename
    # Edge TTS is a free community client for Microsoft's online speech service.
    # It needs internet access and is not an offline or guaranteed-availability service.
    communicate = edge_tts.Communicate(text=text, voice=VOICES[voice])
    await communicate.save(str(path))
    return f"/static/generated/{filename}"

def generate_voice(text: str, voice: str = "Malayalam female", style: str = "") -> str:
    if not text.strip():
        raise ValueError("Narration text cannot be empty.")
    return asyncio.run(_generate(text, voice, style))
