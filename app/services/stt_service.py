import asyncio
import subprocess

import numpy as np

from app.core.config import settings

_pipe = None
_lock = asyncio.Semaphore(1)  # one transcription at a time; the model is heavy


def _load():
    global _pipe
    if _pipe is None:
        from transformers import pipeline
        _pipe = pipeline("automatic-speech-recognition", model=settings.STT_MODEL)
    return _pipe


def decode(data: bytes) -> np.ndarray:
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", "pipe:0", "-f", "f32le", "-ac", "1", "-ar", "16000", "pipe:1"],
                       input=data, capture_output=True, timeout=30)
    if p.returncode != 0 or not p.stdout:
        raise ValueError("undecodable_audio")
    return np.frombuffer(p.stdout, dtype=np.float32)


def _run(audio: np.ndarray) -> str:
    return _load()({"raw": audio[: 16000 * 30], "sampling_rate": 16000})["text"].strip()


async def transcribe(data: bytes) -> str:
    audio = await asyncio.to_thread(decode, data)
    async with _lock:
        return await asyncio.to_thread(_run, audio)
