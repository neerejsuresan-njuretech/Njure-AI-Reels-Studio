# Njure AI Reels Studio

Free-first, local-first Malayalam + English short-video studio.

## Free stack
- FastAPI dashboard and API.
- Edge TTS community client for Malayalam and English narration (internet required; service availability and terms can change).
- FFmpeg for video assembly and subtitles.
- MoneyPrinterTurbo as the planned upstream video workflow.
- HyperFrames for timeline/composition in a supported local coding environment.
- WAN-family video generation only where a genuinely free local model/runtime is available; no paid API is assumed.

## Run locally
Install Python 3.11+, FFmpeg and Git. Then:

```bash
git clone https://github.com/neerejsuresan-njuretech/Njure-AI-Reels-Studio.git
cd Njure-AI-Reels-Studio
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --host 127.0.0.1 --port 8080
```

Open http://127.0.0.1:8080

## HyperFrames
In the project folder, run `npx hyperframes skills update` in a compatible coding-agent terminal. This command is not executed by the hosted website.

## Free hosting
The app is designed to run locally without cloud charges. GitHub Pages can host only a static landing page, not this Python API. Free hosted compute may sleep, have quotas, or change terms; do not assume always-on rendering or persistent storage.

## Current status and limitations
The current app includes a dashboard and voiceover generation endpoint. It does **not yet** implement end-to-end automatic Reel creation, WAN generation, MoneyPrinterTurbo orchestration, subtitle timing, or Instagram publishing. The voiceover uses a free community client to an online speech service; it is not guaranteed or offline. Generated audio is stored in the app's local `static/generated` folder and may be lost on ephemeral hosting.

No paid cloud deployment workflow is enabled. No API secrets are required for the current voice endpoint.
