import base64
import os
import re
import uuid
from pathlib import Path

from google import genai

AUDIO_DIR = Path("static/generated")
AUDIO_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_VOICES = {
    "Kore", "Puck", "Charon", "Fenrir", "Aoede", "Leda",
    "Orus", "Zephyr", "Callirrhoe", "Autonoe", "Enceladus",
    "Iapetus", "Umbriel", "Algieba", "Despina", "Erinome",
    "Algenib", "Rasalgethi", "Laomedeia", "Achernar", "Sadachbia",
    "Gacrux", "Pulcherrima", "Achird", "Zubenelgenubi", "Vindemiatrix",
    "Sadaltager", "Sulafat",
}

def generate_gemini_voice(text: str, voice: str = "Kore", style: str = "Natural, clear narration") -> str:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not configured in the deployment environment.")
    if voice not in ALLOWED_VOICES:
        raise ValueError("Unsupported Gemini voice selection.")

    client = genai.Client(api_key=api_key, http_options={"api_version": "v1beta"})
    interaction = client.interactions.create(
        model=os.getenv("GEMINI_TTS_MODEL", "gemini-3.8-flash-tts"),
        input=[{
            "type": "user_input",
            "content": [{
                "type": "text",
                "text": text,
                "annotations": [{
                    "type": "speech_metadata",
                    "style": style[:300],
                }],
            }],
        }],
        response_format={"type": "audio"},
        generation_config={"speech_config": [{"voice": voice}]},
    )

    encoded = interaction.output_audio.data
    if not encoded:
        raise RuntimeError("Gemini returned no audio data.")
    audio = base64.b64decode(encoded)
    filename = f"{uuid.uuid4().hex}.wav"
    path = AUDIO_DIR / filename
    path.write_bytes(audio)
    return f"/static/generated/{filename}"
