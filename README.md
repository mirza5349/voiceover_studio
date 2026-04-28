# Voiceover Studio
<img width="1848" height="928" alt="image" src="https://github.com/user-attachments/assets/ab7ab28e-ac56-4c7b-bbbd-f58b7fbf53cf" />


Voiceover Studio is a desktop-grade text-to-speech voiceover dashboard built around a
FastAPI backend and a React + Vite + Tailwind frontend. It uses Microsoft's free
`edge-tts` neural voices (Jenny, Guy, Aria, Davis, etc.) as the primary engine
with full SSML prosody (rate, pitch, volume, paragraph pauses, speaking styles)
and falls back to the offline Kokoro pipeline when needed.

The legacy Gradio UI is preserved at `legacy/app_gradio.py` for users who want a
purely-offline workflow.

## Stack

- Backend: FastAPI, SQLAlchemy (SQLite), edge-tts, pydub, numpy/soundfile/scipy/librosa
- Frontend: React 18, Vite, TypeScript, Tailwind CSS, Zustand, lucide-react
- Storage: local files at `~/.sybrotix-voice-studio/outputs/` and metadata in
  `~/.sybrotix-voice-studio/library.db`

## Prerequisites

- Python 3.10+
- Node.js 18+ and npm
- `ffmpeg` available on the PATH (used by pydub when re-encoding to WAV or a
  different mp3 bitrate)
  ```bash
  sudo apt-get install -y ffmpeg
  ```

## Setup

```bash
# 1. Install Python dependencies
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 2. Build the frontend bundle (only once, or after frontend changes)
cd frontend
npm install
npm run build
cd ..
```

## Run

The simplest way is to use the helper script:

```bash
./launch.sh
```

This launches FastAPI on `http://127.0.0.1:7860` and serves the built frontend
from the same origin. If `frontend/dist` is missing the script will build it
for you before starting.

For frontend hot reload during development:

```bash
# Terminal 1
python3 -m uvicorn backend.main:app --host 127.0.0.1 --port 7860 --reload

# Terminal 2
cd frontend && npm run dev   # Vite dev server at :5173 with /api proxy
```

## Environment variables

All optional:

| Variable                       | Default                              | Description                              |
| ------------------------------ | ------------------------------------ | ---------------------------------------- |
| `VOICEOVER_HOST`               | `127.0.0.1`                          | Host the FastAPI server binds to         |
| `VOICEOVER_PORT`               | `7860`                               | Port the FastAPI server listens on       |
| `VOICEOVER_STORAGE_DIR`        | `~/.sybrotix-voice-studio`           | Root data directory                      |
| `VOICEOVER_STORAGE_QUOTA_GB`   | `10`                                 | Storage quota shown in the sidebar       |
| `VOICEOVER_MAX_CHARS`          | `5000`                               | Max characters accepted in one request   |
| `VOICEOVER_PUBLIC_BASE_URL`    | _request-derived_                    | Override base URL used in `audioUrl`     |

## REST API

| Method | Path                                | Description                                |
| ------ | ----------------------------------- | ------------------------------------------ |
| POST   | `/api/tts/generate`                 | Generate one or many audios from input text |
| GET    | `/api/audios`                       | List generated audios                       |
| GET    | `/api/audios/storage`               | Return current storage usage                |
| GET    | `/api/audios/{id}`                  | Get one audio                               |
| PATCH  | `/api/audios/{id}`                  | Rename an audio                             |
| DELETE | `/api/audios/{id}`                  | Delete an audio                             |
| GET    | `/api/audios/{id}/download`         | Download a single audio file                |
| POST   | `/api/audios/export-all`            | Stream a zip of selected/all audios         |
| GET    | `/api/voices`                       | Voice catalog                               |
| GET    | `/api/voices/{id}/preview`          | Stream a short cached voice sample          |

`POST /api/tts/generate` request body:

```json
{
  "text": "string",
  "mode": "single" | "multiple",
  "language": "en-US",
  "voice": "en-US-JennyNeural",
  "speakingStyle": "General",
  "speed": 1.0,
  "pitch": 0,
  "volume": 1.0,
  "format": "mp3",
  "quality": "High (320 kbps)",
  "addPauseBetweenParagraphs": true
}
```

In `multiple` mode the server splits the text on blank-line paragraphs and
generates one audio per paragraph, each appearing as a separate row in the
library. In `single` mode the entire input becomes a single file (with optional
inter-paragraph pauses inserted via SSML when supported by the provider).

## Voices

The catalog contains:

- English (US): Jenny, Guy, Aria, Davis - all `en-US-*Neural` from edge-tts
- English (UK): Sonia, Ryan
- English (Australia): Natasha
- Plus Spanish (Elvira), French (Denise), German (Katja)
- Offline Kokoro fallback voices: Emma, George, Alice, Fable, Lewis

When a voice from the offline Kokoro provider is selected, pitch and volume
are post-processed using librosa and a numpy gain. Speaking styles are only
applied when the selected edge-tts voice supports them.

## Legacy Gradio UI

```bash
python3 legacy/app_gradio.py
```

The original Kokoro-only Gradio interface still works for offline use.

## Testing the new flow

1. Start the app with `./launch.sh` and open `http://127.0.0.1:7860`.
2. Select **Multiple Audio** mode (default) and paste a multi-paragraph script.
3. Pick a voice (e.g. Jenny), tweak Speed/Pitch/Volume, then **Generate Audio**.
4. Each paragraph appears as its own row in **Generated Audios** with a
   waveform, play button, download link, and rename / delete menu.
5. Click play on any row - the persistent bottom player loads it and supports
   prev/next, seek, volume, and a playlist jump button.
6. **Export All** downloads a zip of every audio (or just the selected ones if
   you've checked rows or **Select All**).
7. **Preview Voice** plays a short cached sample of the selected voice.
