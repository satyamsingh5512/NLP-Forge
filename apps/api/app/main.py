import logging
import logging.config
import time
from contextlib import asynccontextmanager

import spacy
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from sentence_transformers import SentenceTransformer

from app.api import api_router
from app.clients.gemini_client import GeminiClient, MockGeminiClient
from app.core.cache import CacheClient
from app.core.config import settings
from app.core.metrics import metrics

logging.config.dictConfig({
    "version": 1,
    "formatters": {
        "json": {
            "format": '{"time":"%(asctime)s","level":"%(levelname)s","name":"%(name)s","msg":"%(message)s"}'
        }
    },
    "handlers": {"console": {"class": "logging.StreamHandler", "formatter": "json"}},
    "root": {"level": settings.log_level, "handlers": ["console"]},
    "disable_existing_loggers": False,
})
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Loading spaCy model: %s", settings.spacy_model)
    app.state.nlp = spacy.load(settings.spacy_model)

    logger.info("Loading sentence-transformers model: %s", settings.st_model)
    app.state.st_model = SentenceTransformer(settings.st_model)

    if settings.gemini_api_key:
        app.state.gemini_client = GeminiClient(settings.gemini_api_key)
        logger.info("Gemini client: real")
    else:
        app.state.gemini_client = MockGeminiClient()
        logger.info("Gemini client: mock (GEMINI_API_KEY not set)")

    cache = CacheClient()
    await cache.connect(settings.redis_url)
    app.state.cache = cache

    yield

    await cache.close()
    logger.info("Shutdown complete")


app = FastAPI(
    title="NLPForge",
    version=settings.app_version,
    description="API-first NLP microservices platform",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(api_router)


@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    metrics.inc_requests()
    t0 = time.perf_counter()
    response = await call_next(request)
    response.headers["X-Latency-Ms"] = str(round((time.perf_counter() - t0) * 1000, 2))
    return response
