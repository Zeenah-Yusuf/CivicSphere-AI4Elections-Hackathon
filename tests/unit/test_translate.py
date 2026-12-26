import asyncio

import httpx

from app.core.config import settings
from app.services import translate_service as ts


def _client(handler):
    return httpx.AsyncClient(transport=httpx.MockTransport(handler))


def _run(coro):
    return asyncio.run(coro)


def _setup(monkeypatch, enabled=True, key="k"):
    monkeypatch.setattr(settings, "TRANSLATE_ENABLED", enabled)
    monkeypatch.setattr(settings, "AZURE_TRANSLATOR_KEY", key)
    monkeypatch.setattr(settings, "TRANSLATE_LANGS", "ha,yo,ig")
    ts._cache.clear()


def test_off_by_default_returns_none(monkeypatch):
    _setup(monkeypatch, enabled=False)
    called = []
    c = _client(lambda r: called.append(r) or httpx.Response(200, json=[]))
    assert _run(ts.to_english("A ina zan yi zabe?", "ha", client=c)) is None
    assert called == []


def test_english_and_pidgin_are_never_sent(monkeypatch):
    _setup(monkeypatch)
    called = []
    c = _client(lambda r: called.append(r) or httpx.Response(200, json=[]))
    assert _run(ts.to_english("Where do I vote?", "en", client=c)) is None
    assert _run(ts.to_english("Where I go vote?", "pcm", client=c)) is None
    assert called == []


def test_translates_and_caches(monkeypatch):
    _setup(monkeypatch)
    calls = []

    def handler(req):
        calls.append(req)
        assert req.url.params["from"] == "ha" and req.url.params["to"] == "en"
        assert req.headers["Ocp-Apim-Subscription-Key"] == "k"
        return httpx.Response(200, json=[{"translations": [{"text": "Where can I vote?", "to": "en"}]}])

    c = _client(handler)
    assert _run(ts.to_english("A ina zan iya yin zabe?", "ha", client=c)) == "Where can I vote?"
    assert _run(ts.to_english("A ina zan iya yin zabe?", "ha", client=c)) == "Where can I vote?"
    assert len(calls) == 1


def test_errors_fall_back_to_none(monkeypatch):
    _setup(monkeypatch)
    c = _client(lambda r: httpx.Response(429, json={"error": "quota"}))
    assert _run(ts.to_english("Ibo ni mo ti le dibo?", "yo", client=c)) is None
    c = _client(lambda r: httpx.Response(200, json={"unexpected": True}))
    assert _run(ts.to_english("Ebee ka m ga-atu vootu?", "ig", client=c)) is None


def test_force_needs_a_key(monkeypatch):
    _setup(monkeypatch, enabled=False, key="")
    assert not ts.enabled_for("ha", force=True)
    monkeypatch.setattr(settings, "AZURE_TRANSLATOR_KEY", "k")
    assert ts.enabled_for("ha", force=True)
