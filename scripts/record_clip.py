"""python -m scripts.record_clip pcm "Wetin I need make I fit vote?" [seconds]
Records one 16 kHz clip into voice_test/ and appends the reference text to voice_test/refs.csv. Get consent first."""
import csv
import sys
from pathlib import Path

import sounddevice as sd
import soundfile as sf

lang, text = sys.argv[1], sys.argv[2]
secs = float(sys.argv[3]) if len(sys.argv) > 3 else 6
d = Path("voice_test")
d.mkdir(exist_ok=True)
name = f"{lang}_{len(list(d.glob('*.wav'))) + 1:03d}.wav"
input(f"Press Enter, then say: {text}")
a = sd.rec(int(secs * 16000), samplerate=16000, channels=1, dtype="float32")
sd.wait()
sf.write(d / name, a, 16000)
new = not (d / "refs.csv").exists()
with open(d / "refs.csv", "a", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    if new:
        w.writerow(["file", "language", "text"])
    w.writerow([name, lang, text])
print("saved", name)
