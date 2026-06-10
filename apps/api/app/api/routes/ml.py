import time
import uuid

from fastapi import APIRouter, Request

from app.core.metrics import metrics
from app.schemas.models import (
    EmbeddingResponse,
    SimilarityRequest,
    SimilarityResponse,
    SummarizeRequest,
    SummarizeResponse,
    TextRequest,
)
from app.services import embedding_service, similarity_service, summary_service
from app.utils.hash import make_cache_key

router = APIRouter()

SUMMARY_TTL = 43200
EMBEDDING_TTL = 604800


@router.post("/summarize", response_model=SummarizeResponse)
async def summarize(req: SummarizeRequest, request: Request):
    t0 = time.perf_counter()
    cache = request.app.state.cache
    key = make_cache_key("summary", request.app.state.gemini_client.provider, req.text)
    cached_val = await cache.get(key)
    cached = cached_val is not None
    if cached:
        metrics.inc_cache_hit()
        result = cached_val
    else:
        metrics.inc_cache_miss()
        result = await summary_service.summarize(req.text, request.app.state.gemini_client, req.max_sentences)
        await cache.set(key, result, SUMMARY_TTL)

    latency = round((time.perf_counter() - t0) * 1000, 2)
    metrics.record_latency("summary", latency)
    return SummarizeResponse(request_id=str(uuid.uuid4()), cached=cached, latency_ms=latency, **result)


@router.post("/embeddings", response_model=EmbeddingResponse)
async def embeddings(req: TextRequest, request: Request):
    t0 = time.perf_counter()
    cache = request.app.state.cache
    key = make_cache_key("embeddings", "all-MiniLM-L6-v2", req.text)
    cached_val = await cache.get(key)
    cached = cached_val is not None
    if cached:
        metrics.inc_cache_hit()
        vector = cached_val
    else:
        metrics.inc_cache_miss()
        vector = await embedding_service.encode(req.text, request.app.state.st_model)
        await cache.set(key, vector, EMBEDDING_TTL)

    latency = round((time.perf_counter() - t0) * 1000, 2)
    metrics.record_latency("embeddings", latency)
    return EmbeddingResponse(
        request_id=str(uuid.uuid4()),
        cached=cached,
        latency_ms=latency,
        vector=vector,
        dims=len(vector),
        model="all-MiniLM-L6-v2",
    )


@router.post("/similarity", response_model=SimilarityResponse)
async def similarity(req: SimilarityRequest, request: Request):
    t0 = time.perf_counter()
    cache = request.app.state.cache
    # key is order-independent: sort the two texts
    combined = "\x00".join(sorted([req.text_a, req.text_b]))
    key = make_cache_key("similarity", "all-MiniLM-L6-v2", combined)
    cached_val = await cache.get(key)
    cached = cached_val is not None
    if cached:
        metrics.inc_cache_hit()
        score = cached_val
    else:
        metrics.inc_cache_miss()
        vec_a = await embedding_service.encode(req.text_a, request.app.state.st_model)
        vec_b = await embedding_service.encode(req.text_b, request.app.state.st_model)
        score = similarity_service.cosine_similarity(vec_a, vec_b)
        await cache.set(key, score, EMBEDDING_TTL)

    latency = round((time.perf_counter() - t0) * 1000, 2)
    metrics.record_latency("similarity", latency)
    return SimilarityResponse(
        request_id=str(uuid.uuid4()),
        cached=cached,
        latency_ms=latency,
        score=round(score, 6),
        model="all-MiniLM-L6-v2",
    )
