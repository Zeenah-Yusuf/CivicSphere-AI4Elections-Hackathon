"""Transcribes one clip per language and prints the engine used and the time taken.

    python -m scripts.test_stt_fallback                       # normal order (YarnGPT, then NaijaVox)
    STT_ENGINE=naijavox python -m scripts.test_stt_fallback   # NaijaVox only path
    YARNGPT_API_KEY= python -m scripts.test_stt_fallback      # simulates YarnGPT failing
"""
import asyncio
import time

from app.services import stt_service

CLIPS = ["CS-002_en", "CS-002_pcm", "CS-002_ha", "CS-002_yo", "CS-002_ig", "CS-004_ha", "CS-008_ig"]


async def main():
    for name in CLIPS:
        lang = name.split("_")[1]
        data = open(f"voice_test/{name}.wav", "rb").read()
        t0 = time.time()
        try:
            text, engine = await stt_service.transcribe_with_engine(data, lang)
        except ValueError as e:
            text, engine = f"FAILED: {e}", "-"
        print(f"{name:11} | {engine:8} | {time.time() - t0:5.1f}s | {text}", flush=True)


asyncio.run(main())
