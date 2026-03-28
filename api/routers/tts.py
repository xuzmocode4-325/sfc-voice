import io
import asyncio

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
import torchaudio as ta
from sqlalchemy.ext.asyncio import AsyncSession

from api.database import get_db
from api.services import profile_service
from api.services.tts_service import TTSService

router = APIRouter()


class TTSRequest(BaseModel):
    text: str
    profile_id: str


@router.post("/generate")
async def generate_speech(
    body: TTSRequest,
    request: Request,
    session: AsyncSession = Depends(get_db),
):
    profile = await profile_service.get_profile_by_id(session, body.profile_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")

    tts_service: TTSService = request.app.state.tts_service

    try:
        loop = asyncio.get_event_loop()
        wav, sr = await loop.run_in_executor(
            None,
            lambda: tts_service.generate(body.text, profile.file_path),
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"TTS inference failed: {exc}")

    buf = io.BytesIO()
    ta.save(buf, wav, sr, format="wav")
    buf.seek(0)

    return StreamingResponse(buf, media_type="audio/wav")
