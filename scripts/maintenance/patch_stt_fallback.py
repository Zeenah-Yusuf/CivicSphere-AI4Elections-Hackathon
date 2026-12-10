"""Adds the fallback settings to config.py and the stt_engine field to voice.py. Safe to run more than once."""
import pathlib
import re

# 1. config.py: make sure the four settings exist
cfg = pathlib.Path("app/core/config.py")
src = cfg.read_text()
wanted = {
    "STT_ENGINE": '    STT_ENGINE: str = "yarngpt"  # first engine: "yarngpt" or "naijavox"',
    "STT_FALLBACK": '    STT_FALLBACK: str = "naijavox"  # second engine, or "" for none',
    "LOCAL_STT_DIR": '    LOCAL_STT_DIR: str = "models/naijavox-ct2"',
    "LOCAL_STT_PRELOAD": "    LOCAL_STT_PRELOAD: bool = True",
}
missing = [line for name, line in wanted.items() if not re.search(rf"^\s*{name}\s*:", src, re.M)]
if missing:
    anchor = re.search(r"^\s*STT_MODEL\s*:.*$", src, re.M) or re.search(r"^\s*STT_ENABLED\s*:.*$", src, re.M)
    if not anchor:
        raise SystemExit("Could not find STT_MODEL or STT_ENABLED in config.py; paste the file and ask.")
    src = src[:anchor.end()] + "\n" + "\n".join(missing) + src[anchor.end():]
    cfg.write_text(src)
print("config.py: added", len(missing), "setting(s)")

# 2. voice.py: use transcribe_with_engine and return which engine was used
voice = pathlib.Path("app/api/v1/endpoints/voice.py")
v = voice.read_text()
if "transcribe_with_engine" not in v:
    v = v.replace("transcript = await stt_service.transcribe(data)",
                  "transcript, stt_engine = await stt_service.transcribe_with_engine(data, language)")
    v = v.replace('"transcript": transcript, ', '"transcript": transcript, "stt_engine": stt_engine, ')
    voice.write_text(v)
old_confirm = '"confirm_transcript": language in ("ha", "yo", "ig")}'
if old_confirm in v:
    v = v.replace(old_confirm, '"confirm_transcript": language in ("ha", "yo", "ig") or stt_engine != "yarngpt"}')
    voice.write_text(v)
print("voice.py: confirm on local transcripts:", 'stt_engine != "yarngpt"' in v)
print("voice.py: uses", v.count("transcribe_with_engine"), "transcribe_with_engine call(s),",
      v.count('"stt_engine": stt_engine'), "stt_engine field(s)")
