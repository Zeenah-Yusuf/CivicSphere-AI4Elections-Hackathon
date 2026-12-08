"""Speech-to-text with a primary engine and a fallback.

Engines:
  yarngpt  - hosted YarnGPT API: fast (1 to 3 s), audio leaves our server.
  naijavox - Axiveri/NaijaVox-2.0 converted to CTranslate2 int8, runs on our own server:
             slower (about 10 to 20 s), audio never leaves our server.

STT_ENGINE picks the first engine, STT_FALLBACK the second ("" for none).
Bad audio (undecodable) is never retried; any other failure moves to the fallback.
"""
import asyncio
import re
import subprocess
import threading
import time
import uuid
from pathlib import Path

import httpx
import numpy as np

from app.core.config import settings

YARN_BASE = "https://api.yarngpt.ai/api/v1"
YARN_DEADLINE_S = 25
LOCAL_TIMEOUT_S = 45
MAX_SECONDS = 30

# Common mishearings of election terms, fixed before retrieval.
FIXES = [
    (re.compile(r"\b(beavers?|bivas|vivas|b\.?\s?v\.?\s?a\.?\s?s)\b", re.I), "BVAS"),
    (re.compile(r"\bp\.?\s?v\.?\s?c\b", re.I), "PVC"),
    (re.compile(r"\bi\.?\s?n\.?\s?e\.?\s?c\b", re.I), "INEC"),
]


def normalise(text: str) -> str:
    for pattern, repl in FIXES:
        text = pattern.sub(repl, text)
    return text.strip()


def _ffmpeg(data: bytes, out_args: list[str]) -> bytes:
    try:
        p = subprocess.run(["ffmpeg", "-v", "error", "-i", "pipe:0", "-ac", "1", "-ar", "16000", *out_args, "pipe:1"],
                           input=data, capture_output=True, timeout=30)
    except subprocess.TimeoutExpired:
        raise ValueError("undecodable_audio")
    if p.returncode != 0 or not p.stdout:
        raise ValueError("undecodable_audio")
    return p.stdout


def to_padded_wav(data: bytes) -> bytes:
    """16 kHz mono WAV, padded with silence to at least 2.5 s (YarnGPT rejects clips under 2 s)."""
    return _ffmpeg(data, ["-af", "apad=whole_dur=2.5", "-f", "wav"])


def to_float32(data: bytes) -> np.ndarray:
    """16 kHz mono float samples for the local model, cut to MAX_SECONDS."""
    audio = np.frombuffer(_ffmpeg(data, ["-f", "f32le"]), dtype=np.float32)
    return audio[: 16000 * MAX_SECONDS]


# ---------- YarnGPT (hosted) ----------

async def _yarngpt(data: bytes, lang: str) -> str:
    if not settings.YARNGPT_API_KEY:
        raise ValueError("stt_not_configured")
    wav = await asyncio.to_thread(to_padded_wav, data)
    headers = {"Authorization": f"Bearer {settings.YARNGPT_API_KEY}"}
    start = time.monotonic()
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            up = await client.post(f"{YARN_BASE}/asr",
                                   headers={**headers, "Idempotency-Key": uuid.uuid4().hex},
                                   files={"file": ("speech.wav", wav, "audio/wav")})
            if up.status_code != 202:
                raise ValueError("stt_upload_failed")
            job_id = up.json()["job_id"]
            wait = 0.7
            while time.monotonic() - start < YARN_DEADLINE_S:
                await asyncio.sleep(wait)
                status = (await client.get(f"{YARN_BASE}/asr/{job_id}", headers=headers)).json()
                if status.get("status") == "completed":
                    return status.get("transcript") or ""
                if status.get("status") == "failed":
                    raise ValueError("stt_failed")
                wait = min(wait * 1.5, 3.0)
    except (httpx.HTTPError, KeyError, TypeError) as e:
        raise ValueError("stt_unavailable") from e
    except ValueError as e:
        if str(e).startswith("stt_"):
            raise
        raise ValueError("stt_unavailable") from e  # bad JSON from the service
    raise ValueError("stt_timeout")


# ---------- NaijaVox (local, on our server) ----------

_local = None
_local_load_lock = threading.Lock()
_local_run = asyncio.Semaphore(1)  # one local transcription at a time; the model is heavy


def _load_local():
    global _local
    with _local_load_lock:
        if _local is None:
            from faster_whisper import WhisperModel  # imported here so machines without it can still run the API
            _local = WhisperModel(settings.LOCAL_STT_DIR, device="cpu", compute_type="int8", cpu_threads=4)
    return _local


def _local_language(model, lang: str) -> str:
    """Use the language's own code when the model knows it; otherwise English (Pidgin has no code)."""
    supported = set(getattr(model, "supported_languages", None) or [])
    return lang if lang in supported else "en"


def _run_local(audio: np.ndarray, lang: str) -> str:
    model = _load_local()
    segments, _ = model.transcribe(audio, language=_local_language(model, lang), beam_size=1, temperature=0.0,
                                   condition_on_previous_text=False, without_timestamps=True, max_new_tokens=96)
    return " ".join(s.text for s in segments).strip()


async def _naijavox(data: bytes, lang: str) -> str:
    if not Path(settings.LOCAL_STT_DIR).exists():
        raise ValueError("stt_not_configured")
    audio = await asyncio.to_thread(to_float32, data)
    async with _local_run:
        try:
            return await asyncio.wait_for(asyncio.to_thread(_run_local, audio, lang), LOCAL_TIMEOUT_S)
        except asyncio.TimeoutError:
            raise ValueError("stt_timeout")
        except ValueError:
            raise
        except Exception as e:  # model errors must not crash the request
            raise ValueError("stt_failed") from e


ENGINES = {"yarngpt": _yarngpt, "naijavox": _naijavox}


async def transcribe_with_engine(data: bytes, language="en") -> tuple[str, str]:
    """Returns (transcript, engine name). Raises ValueError if every engine fails."""
    lang = str(getattr(language, "value", language) or "en")
    order = [settings.STT_ENGINE]
    if settings.STT_FALLBACK and settings.STT_FALLBACK != settings.STT_ENGINE:
        order.append(settings.STT_FALLBACK)
    last_error = ValueError("stt_failed")
    for name in order:
        engine = ENGINES.get(name)
        if engine is None:
            continue
        try:
            return normalise(await engine(data, lang)), name
        except ValueError as e:
            if str(e) == "undecodable_audio":
                raise
            last_error = e
    raise last_error


async def transcribe(data: bytes, language="en") -> str:
    text, _ = await transcribe_with_engine(data, language)
    return text


# Load the local model in the background at start-up, so the first fallback is not slowed by loading.
if settings.LOCAL_STT_PRELOAD and "naijavox" in (settings.STT_ENGINE, settings.STT_FALLBACK) \
        and Path(settings.LOCAL_STT_DIR).exists():
    threading.Thread(target=_load_local, daemon=True).start()
