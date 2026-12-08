import hashlib

from app.core.privacy import delete_code, keyed_hash, verify_delete_code


def test_keyed_hash_is_stable_and_not_a_plain_sha256():
    h = keyed_hash("Where can I vote?")
    assert h == keyed_hash("Where can I vote?")
    assert h != hashlib.sha256(b"Where can I vote?").hexdigest()[:16]


def test_delete_code_roundtrip():
    c = delete_code("OBS-123")
    assert verify_delete_code("OBS-123", c)
    assert verify_delete_code("OBS-123", c.lower())
    assert not verify_delete_code("OBS-124", c)
    assert not verify_delete_code("OBS-123", "")
