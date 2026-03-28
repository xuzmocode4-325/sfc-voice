import os
import asyncio
from contextlib import asynccontextmanager

import torch
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.database import engine, Base
from api.routers import profiles, tts
from api.services.tts_service import TTSService

STORAGE_DIR = os.environ.get("STORAGE_DIR", "/app/storage")
BASE_WAV = os.path.join(STORAGE_DIR, "base.wav")
PROFILES_DIR = os.path.join(STORAGE_DIR, "profiles")


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Ensure storage directories exist
    os.makedirs(PROFILES_DIR, exist_ok=True)

    # Create DB tables (Alembic handles migrations in prod; this is a fallback)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    # Detect device
    if torch.cuda.is_available():
        device = "cuda"
    elif torch.backends.mps.is_available():
        device = "mps"
    else:
        device = "cpu"

    # Load TTS model once at startup in a thread pool so we don't block the loop
    tts_service = TTSService()
    await asyncio.get_event_loop().run_in_executor(None, tts_service.load, device)
    app.state.tts_service = tts_service

    # Seed the default "Default" profile if it doesn't exist in the DB
    from api.services.profile_service import seed_default_profile
    await seed_default_profile(BASE_WAV)

    yield

    await engine.dispose()


app = FastAPI(title="SFC Voice", lifespan=lifespan)


@app.get("/api/health")
async def health():
    return {"status": "ok"}


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(profiles.router, prefix="/api/profiles", tags=["profiles"])
app.include_router(tts.router, prefix="/api/tts", tags=["tts"])
