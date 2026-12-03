"""Run this first on a new PC: python -m scripts.check_env
Checks Python, packages, .env values, database connection, table row counts, data files and the model cache."""
import asyncio
import importlib
import sys
from pathlib import Path

ok = True


def line(flag: str, msg: str):
    print(f"[{flag}] {msg}")


print(f"Python {sys.version.split()[0]}")
if sys.version_info < (3, 10):
    line("FAIL", "Python 3.10 or newer is required")
    ok = False

for pkg in ("fastapi", "uvicorn", "sqlalchemy", "asyncpg", "pydantic_settings", "pandas", "numpy", "sklearn",
            "sentence_transformers", "joblib", "httpx", "openpyxl"):
    try:
        importlib.import_module(pkg)
        line("ok", f"package {pkg}")
    except Exception as e:
        line("FAIL", f"package {pkg} missing ({e.__class__.__name__}). Run: pip install -r requirements.txt")
        ok = False

try:
    from app.core.config import settings
    line("ok", ".env loaded")
    line("ok" if settings.ADMIN_KEY else "WARN", "ADMIN_KEY " + ("set" if settings.ADMIN_KEY else "empty (admin endpoints disabled)"))
    line("ok", f"thresholds SIM_THRESHOLD={settings.SIM_THRESHOLD} MIN_MARGIN={settings.MIN_MARGIN}")
except Exception as e:
    line("FAIL", f".env problem: {e}. Copy .env.example to .env and fill DATABASE_URL")
    sys.exit(1)


async def db_check():
    global ok
    from sqlalchemy import text
    from app.dependencies.database import SessionLocal, engine
    try:
        async with SessionLocal() as s:
            await s.execute(text("SELECT 1"))
            line("ok", "database reachable")
            for t in ("polling_units", "results", "claims", "reports", "corpus_docs", "evidence_log", "review_items"):
                try:
                    n = (await s.execute(text(f"SELECT count(*) FROM {t}"))).scalar()
                    line("ok" if n else "WARN", f"table {t}: {n} rows")
                except Exception:
                    await s.rollback()
                    line("FAIL", f"table {t} missing. Run: python -m scripts.create_tables")
                    ok = False
    except Exception as e:
        line("FAIL", f"cannot reach database: {e.__class__.__name__}: {e}")
        line("hint", "Check DATABASE_URL, your internet, and set Windows DNS to 1.1.1.1 / 1.0.0.1 if you see getaddrinfo errors")
        ok = False
    finally:
        await engine.dispose()


asyncio.run(db_check())

for f in ("polling_units_synthetic.csv", "results_synthetic.csv", "misinformation_claims_synthetic.jsonl",
          "incident_reports_synthetic.csv", "anomaly_labels_HELD_OUT.csv"):
    p = Path("data/synthetic") / f
    line("ok" if p.exists() else "WARN", f"data/synthetic/{f}" + ("" if p.exists() else " missing (see SETUP_NEW_PC.md step 8)"))

cache = Path.home() / ".cache" / "huggingface" / "hub"
has_model = cache.exists() and any("bge-m3" in d.name for d in cache.iterdir())
line("ok" if has_model else "WARN", "bge-m3 model " + ("cached" if has_model else "not downloaded yet (about 2.3 GB, downloads on first use)"))
line("ok" if Path("models/triage.joblib").exists() else "WARN",
     "models/triage.joblib " + ("present" if Path("models/triage.joblib").exists() else "missing: run python -m scripts.train_triage"))
print("\nRESULT:", "READY" if ok else "FIX THE FAIL LINES ABOVE")
