import os
import shutil
import uuid

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession

from api.database import get_db
from api.models.schemas import ProfileResponse
from api.services import profile_service

router = APIRouter()

STORAGE_DIR = os.environ.get("STORAGE_DIR", "/app/storage")
PROFILES_DIR = os.path.join(STORAGE_DIR, "profiles")


@router.get("/", response_model=list[ProfileResponse])
async def list_profiles(session: AsyncSession = Depends(get_db)):
    return await profile_service.get_all_profiles(session)


@router.get("/{profile_id}", response_model=ProfileResponse)
async def get_profile(profile_id: str, session: AsyncSession = Depends(get_db)):
    profile = await profile_service.get_profile_by_id(session, profile_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    return profile


@router.post("/", response_model=ProfileResponse, status_code=201)
async def create_profile(
    name: str = Form(...),
    file: UploadFile = File(...),
    session: AsyncSession = Depends(get_db),
):
    if not file.filename.endswith(".wav"):
        raise HTTPException(status_code=422, detail="Only .wav files are accepted")

    file_id = str(uuid.uuid4())
    dest_path = os.path.join(PROFILES_DIR, f"{file_id}.wav")

    with open(dest_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    return await profile_service.create_profile(session, name=name, file_path=dest_path)


@router.delete("/{profile_id}", status_code=204)
async def delete_profile(profile_id: str, session: AsyncSession = Depends(get_db)):
    profile = await profile_service.get_profile_by_id(session, profile_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    if profile.name == "Default":
        raise HTTPException(status_code=400, detail="Cannot delete the Default profile")

    if os.path.exists(profile.file_path):
        os.remove(profile.file_path)

    await profile_service.delete_profile(session, profile)
