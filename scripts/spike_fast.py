import csv
import sys
import time
import wave

import numpy as np
from faster_whisper import WhisperModel

# usage: python -m scripts.spike_fast Systran/faster-whisper-small
model = WhisperModel(sys.argv[1], device="cpu", compute_type="int8")
rows = list(csv.DictReader(open("voice_test/refs.csv")))


def load(path):
    with wave.open(path, "rb") as w:
        assert w.getframerate() == 16000 and w.getnchannels() == 1 and w.getsampwidth() == 2, path
        data = w.readframes(w.getnframes())
    return np.frombuffer(data, dtype=np.int16).astype(np.float32) / 32768.0


for r in rows:
    lang = r["language"] if r["language"] in {"en", "ha", "yo"} else None  # Whisper has no Igbo or Pidgin code
    audio = load(f"voice_test/{r['file']}")
    t0 = time.time()
    segments, _ = model.transcribe(audio, language=lang, beam_size=1)
    hyp = " ".join(s.text for s in segments).strip()
    print(f"{r['file']} | {time.time() - t0:.1f}s | ref: {r['text']} | hyp: {hyp}", flush=True)
