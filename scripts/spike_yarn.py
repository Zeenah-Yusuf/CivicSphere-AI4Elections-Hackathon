import csv
import os
import sys
import time
import uuid

import httpx

KEY = os.environ["YARNGPT_API_KEY"]
BASE = "https://api.yarngpt.ai/api/v1"
H = {"Authorization": f"Bearer {KEY}"}
rows = [r for r in csv.DictReader(open("voice_test/refs.csv", encoding="utf-8"))
        if len(sys.argv) < 3 or r["language"] == sys.argv[2]][: int(sys.argv[1]) if len(sys.argv) > 1 else 5]

for r in rows:
    t0 = time.time()
    with open(f"voice_test/{r['file']}", "rb") as f:
        up = httpx.post(f"{BASE}/asr", headers={**H, "Idempotency-Key": uuid.uuid4().hex},
                        files={"file": (r["file"], f, "audio/wav")}, timeout=60)
    if up.status_code != 202:
        print(r["file"], "UPLOAD", up.status_code, up.text[:200], flush=True)
        continue
    job, wait, hyp = up.json()["job_id"], 1.0, None
    while time.time() - t0 < 120:
        time.sleep(wait)
        s = httpx.get(f"{BASE}/asr/{job}", headers=H, timeout=30).json()
        if s.get("status") == "completed":
            hyp = s.get("transcript") or ""
            break
        if s.get("status") == "failed":
            hyp = f"FAILED: {s.get('error_message')}"
            break
        wait = min(wait * 1.5, 5)
    print(f"{r['file']} | {time.time() - t0:.1f}s | ref: {r['text']} | hyp: {hyp}", flush=True)
