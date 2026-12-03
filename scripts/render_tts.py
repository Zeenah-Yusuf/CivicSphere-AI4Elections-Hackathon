"""Run in a SEPARATE environment (for example Google Colab with a GPU), not the backend venv:
  pip install naijalingo-tts-2 "transformers==4.56.0"
  python render_tts.py <checkpoint-id-from-the-9jaLingo-page> [ha yo ig pcm en]
The exact checkpoint id and the package's import name must be read from the package page; verify before use."""
import json
import sys
from pathlib import Path

from naijalingo_tts_2 import NaijaLingoTTS

TAG = {"en": "en_NG", "pcm": "pcm", "ha": "ha", "yo": "yo", "ig": "ig"}
model_id, only = sys.argv[1], sys.argv[2:]
items = json.loads(Path("static/tts_manifest.json").read_text(encoding="utf-8"))
out = Path("static/audio")
out.mkdir(parents=True, exist_ok=True)
tts = NaijaLingoTTS(model_id, show_info=False)
for it in items:
    if (only and it["language"] not in only) or (out / it["file"]).exists():
        continue
    audio, _ = tts(it["text"], language_tag=TAG[it["language"]], temperature=0.7)
    tts.save_audio(audio, str(out / it["file"]))
    print("rendered", it["file"])
