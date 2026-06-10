from fastapi import APIRouter, Request, status
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.core.metrics import metrics

router = APIRouter()


@router.get("/health")
async def health():
    return {"status": "ok"}


@router.get("/ready")
async def ready(request: Request):
    nlp_ok = getattr(request.app.state, "nlp", None) is not None
    st_ok = getattr(request.app.state, "st_model", None) is not None
    if nlp_ok and st_ok:
        return {"status": "ready"}
    return JSONResponse(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        content={"status": "not ready", "nlp": nlp_ok, "st_model": st_ok},
    )


@router.get("/metrics")
async def get_metrics():
    return metrics.snapshot()


@router.get("/models")
async def get_models(request: Request):
    return {
        "spacy_model": settings.spacy_model,
        "st_model": settings.st_model,
        "gemini_provider": getattr(request.app.state.gemini_client, "provider", "unknown"),
        "version": settings.app_version,
        "cache_available": getattr(request.app.state.cache, "available", False),
    }
