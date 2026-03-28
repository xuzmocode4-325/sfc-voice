import os
import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from api.database import AsyncSessionLocal
from api.models.profile import VoiceProfile

STORAGE_DIR = os.environ.get("STORAGE_DIR", "/app/storage")


async def seed_default_profile(base_wav_path: str) -> None:
    """Insert the Default profile row if it doesn't already exist."""
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(VoiceProfile).where(VoiceProfile.name == "Default")
        )
        if result.scalar_one_or_none() is None:
            profile = VoiceProfile(
                id=str(uuid.uuid4()),
                name="Default",
                file_path=base_wav_path,
            )
            session.add(profile)
            await session.commit()


async def get_all_profiles(session: AsyncSession) -> list[VoiceProfile]:
    result = await session.execute(select(VoiceProfile).order_by(VoiceProfile.created_at))
    return list(result.scalars().all())


async def get_profile_by_id(session: AsyncSession, profile_id: str) -> VoiceProfile | None:
    result = await session.execute(
        select(VoiceProfile).where(VoiceProfile.id == profile_id)
    )
    return result.scalar_one_or_none()


async def create_profile(session: AsyncSession, name: str, file_path: str) -> VoiceProfile:
    profile = VoiceProfile(id=str(uuid.uuid4()), name=name, file_path=file_path)
    session.add(profile)
    await session.commit()
    await session.refresh(profile)
    return profile


async def delete_profile(session: AsyncSession, profile: VoiceProfile) -> None:
    await session.delete(profile)
    await session.commit()
