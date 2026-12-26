"""Optional translate-first matching (Azure AI Translator).

A Hausa, Yoruba or Igbo question is translated to English, and the English text is matched against the
approved answers alongside the original question. The voter never sees the translation: they still get the
reviewed answer in their own language, or a refusal. Off unless TRANSLATE_ENABLED is true and a key is set.
Any error or timeout falls back to matching the original question only. Question text is never logged."""
import logging
from collections import OrderedDict

import httpx

from app.core.config import settings

log = logging.getLogger(__name__)
_cache: "OrderedDict[tuple[str, str], str]" = OrderedDict()
_CACHE_MAX = 2000
_client: httpx.AsyncClient | None = None


def enabled_for(language: str, force: bool = False) -> bool:
    """force=True ignores TRANSLATE_ENABLED (used by scripts/compare_translate.py); a key is still needed."""
    langs = {x.strip() for x in settings.TRANSLATE_LANGS.split(",") if x.strip()}
    return bool((force or settings.TRANSLATE_ENABLED) and settings.AZURE_TRANSLATOR_KEY and language in langs)


def _get_client() -> httpx.AsyncClient:
    global _client
    if _client is None:
        _client = httpx.AsyncClient(timeout=settings.TRANSLATE_TIMEOUT_S)
    return _client


async def to_english(text: str, language: str, client: httpx.AsyncClient | None = None,
                     force: bool = False) -> str | None:
    """English translation of text, or None when translation is off, unsupported or fails."""
    if not enabled_for(language, force) or not text.strip():
        return None
    key = (language, text)
    if key in _cache:
        _cache.move_to_end(key)
        return _cache[key]
    headers = {"Ocp-Apim-Subscription-Key": settings.AZURE_TRANSLATOR_KEY, "Content-Type": "application/json"}
    if settings.AZURE_TRANSLATOR_REGION:
        headers["Ocp-Apim-Subscription-Region"] = settings.AZURE_TRANSLATOR_REGION
    url = settings.AZURE_TRANSLATOR_ENDPOINT.rstrip("/") + "/translate"
    try:
        r = await (client or _get_client()).post(
            url, params={"api-version": "3.0", "from": language, "to": "en"}, headers=headers, json=[{"Text": text}])
        r.raise_for_status()
        out = r.json()[0]["translations"][0]["text"].strip()
    except Exception as e:  # network, quota, bad key, unexpected body: match the original question only
        log.warning("translation skipped (%s): %s", language, type(e).__name__)
        return None
    if not out:
        return None
    _cache[key] = out
    if len(_cache) > _CACHE_MAX:
        _cache.popitem(last=False)
    return out
