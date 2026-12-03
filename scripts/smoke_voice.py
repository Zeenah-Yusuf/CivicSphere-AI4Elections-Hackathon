"""python -m scripts.smoke_voice voice_test/pcm_001.wav pcm   (needs STT_ENABLED=true and ffmpeg)"""
import sys

import httpx

f, lang = sys.argv[1], sys.argv[2]
r = httpx.post("http://127.0.0.1:8000/v1/voice/ask", files={"audio": open(f, "rb")}, data={"language": lang}, timeout=300)
print(r.status_code, r.json())
