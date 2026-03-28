# SFC Voice — Project Guidelines

## Project Overview

A Dockerized voice-cloning web app. Users create and store **voice profiles** via one-shot voice cloning, then generate audio clips by typing text with a selected profile active.

**Stack**
- Backend: **FastAPI** (Python 3.11)
- Frontend: **Vue 3** with **TypeScript** and the Composition API
- Proxy: **Nginx** (reverse proxies `/api` to FastAPI, serves the Vue SPA)
- Container: **Docker Compose** (four services: `api`, `frontend`, `nginx`, `db`)
- Database: **PostgreSQL 16** with SQLAlchemy (async) + Alembic migrations
- TTS engine: **chatterbox-tts** (`ChatterboxTTS`) with `torchaudio`

## Architecture

```
sfc-voice/
├── api/                  # FastAPI application
│   ├── main.py
│   ├── routers/
│   │   ├── profiles.py   # CRUD for voice profiles
│   │   └── tts.py        # Text-to-speech generation endpoint
│   ├── models/           # Pydantic schemas
│   ├── services/
│   │   └── tts_service.py  # ChatterboxTTS wrapper, device detection
│   ├── storage/          # Persisted .wav files and profile metadata
│   │   └── base.wav      # Default voice profile audio
│   └── Dockerfile
├── frontend/             # Vue 3 + TypeScript SPA
│   ├── src/
│   │   ├── components/
│   │   │   ├── ProfileSidebar.vue   # Lists profiles; triggers selection
│   │   │   └── TTSForm.vue          # Text input; visible only when profile selected
│   │   ├── views/
│   │   │   └── HomeView.vue         # Landing page layout
│   │   ├── stores/
│   │   │   └── profiles.ts          # Pinia store for profile state
│   │   └── api/
│   │       └── client.ts            # Axios instance pointing to /api
│   └── Dockerfile
├── nginx/
│   └── nginx.conf
├── docker-compose.yml
├── alembic/              # DB migrations
└── requirements.txt      # Python deps: torch, torchaudio, chatterbox-tts, sqlalchemy, asyncpg, alembic
```

## Backend Conventions

- **Device detection** always follows this priority: CUDA → MPS → CPU.
- The `ChatterboxTTS` model is loaded **once at startup** (app lifespan), not per request.
- Voice profiles are stored as `.wav` files in `api/storage/profiles/`. Metadata (name, file path, created_at) is persisted in **PostgreSQL** via SQLAlchemy (async, using `asyncpg`). Use Alembic for migrations.
- `base.wav` in `api/storage/` is the **default profile**; seed it during container startup if absent.
- TTS endpoint accepts `{ text: str, profile_id: str }` and returns an audio file stream (`audio/wav`).
- Use `async def` for route handlers; run blocking TTS inference in a thread pool (`run_in_executor`).
- Return clear HTTP errors: 404 for missing profiles, 422 for validation, 500 with a message for inference failures.

## Frontend Conventions

- Use **Vue 3 Composition API** (`<script setup lang="ts">`) — no Options API.
- **Pinia** is the state manager. One store per domain (e.g., `useProfilesStore`).
- The TTS text input (`TTSForm.vue`) is only rendered when a profile is selected (`v-if="selectedProfile"`).
- The sidebar (`ProfileSidebar.vue`) lists profiles fetched on mount; highlights the active one.
- Audio responses from the API are played in-browser immediately via an `<audio>` element with a blob URL. A download button is shown after playback is ready but is optional — primary action is play.
- API calls go through a shared Axios instance in `src/api/client.ts` with `baseURL: '/api'`.
- Use TypeScript interfaces for all API response shapes; keep them in `src/types/`.

## Docker & Nginx

- `docker-compose.yml` defines four services: `api`, `frontend`, `nginx`, `db` (PostgreSQL 16).
- Nginx forwards `/api/` → `http://api:8000/` and serves the Vue build for all other routes (SPA fallback).
- Environment variables for the API (e.g., storage path, device override) are set in `docker-compose.yml` via `env_file` or `environment`.
- Production Vue build is copied into the Nginx image; no dev server in production.

## Auth

No authentication. The app is single-user / local use only. Do not add login, sessions, or any auth middleware.

## Key Behaviors

- On first load, if no profile is selected, the landing page sidebar prompts: *"Select a voice profile to get started."*
- The default profile (`base.wav`) appears in the sidebar as **"Default"** and is always present.
- Profile creation: user uploads a `.wav` reference clip and provides a name → API stores it and returns the new profile.
- Audio generation is triggered by form submission; show a loading state while the API call is in flight.
