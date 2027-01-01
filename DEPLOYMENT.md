# Free-first setup

This repository is configured for local execution to avoid surprise cloud charges.

## Run
1. Install Python 3.11+, FFmpeg and Git.
2. Clone this repository.
3. Create and activate a virtual environment.
4. Run `pip install -r requirements.txt`.
5. Start with `uvicorn main:app --host 127.0.0.1 --port 8080`.
6. Open `http://127.0.0.1:8080`.

## Free service notes
- Voice: Edge TTS community client, no API key, internet required. Availability and terms are controlled by the upstream service and may change.
- Video: FFmpeg is free and open source. WAN-family generation requires suitable hardware and model downloads; no free hosted WAN endpoint is assumed.
- HyperFrames: run `npx hyperframes skills update` in a compatible coding-agent terminal. This chat cannot run commands on your device.
- GitHub Pages can serve static files only, not the Python/FastAPI service.
- Free hosting tiers can sleep, impose CPU/RAM/storage limits, and change their terms. Local execution is the dependable no-bill option.

## Removed paid dependency
Gemini API credentials and paid cloud deployment are not required for the current project. Do not add paid services unless you explicitly choose to.
