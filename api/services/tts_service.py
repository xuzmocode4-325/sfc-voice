import os
import torchaudio as ta
from chatterbox.tts import ChatterboxTTS


class TTSService:
    def __init__(self):
        self.model: ChatterboxTTS | None = None

    def load(self, device: str) -> None:
        # HF_HOME env var (set in docker-compose) redirects the cache to the
        # bind-mounted ./models volume, so no network download occurs after the
        # first run of scripts/download_model.py.
        self.model = ChatterboxTTS.from_pretrained(device=device)

    def generate(self, text: str, audio_prompt_path: str) -> tuple:
        if self.model is None:
            raise RuntimeError("TTS model is not loaded")
        wav = self.model.generate(text, audio_prompt_path=audio_prompt_path)
        return wav, self.model.sr
