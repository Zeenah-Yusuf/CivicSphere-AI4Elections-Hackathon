from app.core.config import settings


def suppress_small(rows: list[dict], count_key: str = "count", k: int | None = None) -> list[dict]:
    k = k or settings.K_ANON
    return [r if r[count_key] >= k else {**r, count_key: f"<{k}"} for r in rows]
