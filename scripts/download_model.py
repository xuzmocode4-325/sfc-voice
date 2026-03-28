#!/usr/bin/env python3
"""
Download the ChatterboxTTS model to ./models/ once.
Run this on the host before `docker compose up --build`.

Usage:
    conda activate sfc-env
    python scripts/download_model.py
"""
import os
from pathlib import Path

dest = Path(__file__).parent.parent / "models"
dest.mkdir(parents=True, exist_ok=True)

# Point HF_HOME at our local models dir so the library caches there
os.environ["HF_HOME"] = str(dest)

print(f"Downloading chatterbox model to {dest} ...")
from chatterbox.tts import ChatterboxTTS
ChatterboxTTS.from_pretrained(device="cpu")
print(f"Done. Model cached in {dest}")
print("You can now run: docker compose up --build")
