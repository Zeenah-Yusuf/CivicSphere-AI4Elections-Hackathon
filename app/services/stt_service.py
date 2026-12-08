import asyncio
import re
import subprocess
import time
import uuid

import httpx

from app.core.config import settings

BASE = "https://api.yarngpt.ai/api/v1"
DEADLINE_S = 25

# Common mishearings of election terms, fixed before retrieval.
FIXES = [
    (re.compile(r"\b(beavers?|bivas|b\.?\s?v\.?\s?a\.?\s?s)\b", re.I), "BVAS"),
    (re.compile(r"\bp\.?\s?v\.?\s?c\b", re.I), "PVC"),
    (re.compile(r"\bi\.?\s?n\.?\s?e\.?\s?c\b", re.I), "INEC"),
]


def normalise(text: str) -> str:
    for pattern, repl in FIXES:
        text = pattern.sub(repl, text)
    return text.strip()


def to_padded_wav(data: bytes) -> bytes:
    """Convert any input to 16 kHz mono WAV, padded with silence to at least 2.5 s."""
    try:
        p = subprocess.run(
            ["ffmpeg", "-v", "error", "-i", "pipe:0", "-ac", "1", "-ar", "16000",
             "-af", "apad=whole_dur=2.5", "-f", "wav", "pipe:1"],
            input=data, capture_output=True, timeout=30)
    except subprocess.TimeoutExpired:
        raise ValueError("undecodable_audio")
    if p.returncode != 0 or not p.stdout:
        raise ValueError("undecodable_audio")
    return p.stdout


async def transcribe(data: bytes) -> str:
    if not settings.YARNGPT_API_KEY:
        raise ValueError("stt_not_configured")
    wav = await asyncio.to_thread(to_padded_wav, data)
    headers = {"Authorization": f"Bearer {settings.YARNGPT_API_KEY}"}
    start = time.monotonic()
    async with httpx.AsyncClient(timeout=30) as client:
        up = await client.post(f"{BASE}/asr",
                               headers={**headers, "Idempotency-Key": uuid.uuid4().hex},
                               files={"file": ("speech.wav", wav, "audio/wav")})
        if up.status_code != 202:
            raise ValueError("stt_upload_failed")
        job_id = up.json()["job_id"]
        wait = 0.7
        while time.monotonic() - start < DEADLINE_S:
            await asyncio.sleep(wait)
            status = (await client.get(f"{BASE}/asr/{job_id}", headers=headers)).json()
            if status.get("status") == "completed":
                return normalise(status.get("transcript") or "")
            if status.get("status") == "failed":
                raise ValueError("stt_failed")
            wait = min(wait * 1.5, 3.0)
    raise ValueError("stt_timeout")
