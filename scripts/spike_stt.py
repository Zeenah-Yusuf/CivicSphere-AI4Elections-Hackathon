"""python -m scripts.spike_stt Axiveri/NaijaVox-2.0   -> word error rate and latency on voice_test/ clips."""
import csv
import re
import sys
import time

import jiwer
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly
from transformers import pipeline

MODEL = sys.argv[1] if len(sys.argv) > 1 else "Axiveri/NaijaVox-2.0"
pipe = pipeline("automatic-speech-recognition", model=MODEL)
norm = lambda s: re.sub(r"\s+", " ", re.sub(r"[^\w\s]", "", s.lower())).strip()
res: dict[str, list] = {}
for r in csv.DictReader(open("voice_test/refs.csv", encoding="utf-8")):
    a, sr = sf.read(f"voice_test/{r['file']}", dtype="float32")
    a = a.mean(1) if a.ndim > 1 else a
    if sr != 16000:
        a = resample_poly(a, 16000, sr)
    t0 = time.time()
    hyp = pipe({"raw": a, "sampling_rate": 16000}, generate_kwargs={"max_new_tokens": 128})["text"].strip()
    dt = time.time() - t0
    w = jiwer.wer(norm(r["text"]), norm(hyp))
    res.setdefault(r["language"], []).append((w, dt))
    print(f"{r['language']:4} wer {w:.2f} {dt:5.1f}s | ref: {r['text']} | hyp: {hyp}")
print()
for lang, v in res.items():
    print(f"{lang}: mean WER {np.mean([x[0] for x in v]):.2f} over {len(v)} clips | mean latency {np.mean([x[1] for x in v]):.1f}s")
