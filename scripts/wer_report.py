"""Word error rate per language from a spike_yarn log.

Usage:
    python -m scripts.spike_yarn 40 > voice_results.txt
    python -m scripts.wer_report voice_results.txt
"""
import re
import statistics
import sys
import unicodedata
from collections import defaultdict

import jiwer


def norm(text: str) -> str:
    text = unicodedata.normalize("NFC", text.lower())
    text = re.sub(r"[^\w\s']", " ", text)  # drop punctuation, keep letters with tone marks
    return re.sub(r"\s+", " ", text).strip()


rows = defaultdict(list)
times = defaultdict(list)
for line in open(sys.argv[1], encoding="utf-8"):
    m = re.match(r"(\S+?)_(\w+)\.wav \| ([\d.]+)s \| ref: (.*) \| hyp: (.*)$", line.strip())
    if not m:
        continue
    _, lang, secs, ref, hyp = m.groups()
    if ref.strip() == "TODO" or hyp.startswith("FAILED"):
        continue
    rows[lang].append((norm(ref), norm(hyp)))
    times[lang].append(float(secs))

print(f"{'lang':6} {'clips':>5} {'WER':>7} {'median s':>9}")
for lang in ["en", "pcm", "ha", "yo", "ig"]:
    pairs = rows.get(lang)
    if not pairs:
        continue
    wer = jiwer.wer([r for r, _ in pairs], [h for _, h in pairs])
    print(f"{lang:6} {len(pairs):5d} {wer:7.1%} {statistics.median(times[lang]):9.1f}")
