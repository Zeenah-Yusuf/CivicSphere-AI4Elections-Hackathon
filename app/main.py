import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

from app.api.v1.router import api_router
from app.core.config import settings
from app.core.security import rate_limit_middleware
from app.ml import triage
from app.services import claim_service, law_service, voter_service

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
log = logging.getLogger("civicsphere")


@asynccontextmanager
async def lifespan(app: FastAPI):
    triage.load()
    if settings.PRELOAD_MODELS:
        try:
            await voter_service.load_index()
            await claim_service.load_index()
            await law_service.load_index()
        except Exception:
            log.exception("preload failed; the voter index will load on first request")
    yield


app = FastAPI(title="CivicSphere NG API", version="0.3.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=[o.strip() for o in settings.CORS_ORIGINS.split(",")],
                   allow_methods=["GET", "POST"], allow_headers=["*"])
app.middleware("http")(rate_limit_middleware)
app.include_router(api_router, prefix="/v1")

Path(settings.AUDIO_DIR).mkdir(parents=True, exist_ok=True)
app.mount("/audio", StaticFiles(directory=settings.AUDIO_DIR), name="audio")


@app.exception_handler(Exception)
async def unhandled(request: Request, exc: Exception):
    log.exception("unhandled error on %s", request.url.path)
    return JSONResponse({"detail": "internal_error"}, status_code=500)


@app.get("/", include_in_schema=False)
async def root():
    return RedirectResponse("/docs")
