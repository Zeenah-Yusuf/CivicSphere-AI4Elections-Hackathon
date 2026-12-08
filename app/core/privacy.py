import hashlib
import hmac

from app.core.config import settings


def _key() -> bytes:
    """Set HASH_KEY in .env and never change it (changing it invalidates existing delete codes)."""
    return (settings.HASH_KEY or settings.ADMIN_KEY or "dev-only-key").encode()


def keyed_hash(text: str, n: int = 16) -> str:
    """Keyed hash for the evidence log. A plain SHA-256 of a short common question can be guessed; this cannot without the key."""
    return hmac.new(_key(), text.encode("utf-8"), hashlib.sha256).hexdigest()[:n]


def delete_code(incident_id: str) -> str:
    """Stateless code that lets an anonymous reporter delete their own report (no schema change, no identity stored)."""
    return hmac.new(_key(), f"delete:{incident_id}".encode(), hashlib.sha256).hexdigest()[:10].upper()


def verify_delete_code(incident_id: str, code: str) -> bool:
    return hmac.compare_digest(delete_code(incident_id), (code or "").strip().upper())
