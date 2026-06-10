import time
import uuid

from fastapi import APIRouter, Request

from app.core.metrics import metrics
from app.schemas.models import (
    Entity,
    Keyword,
    KeywordRequest,
    KeywordsResponse,
    NERResponse,
    ReadabilityResponse,
    TextRequest,
)
from app.services import keyword_service, ner_service, readability_service
from app.utils.hash import make_cache_key

router = APIRouter()

NER_TTL = 86400
KEYWORD_TTL = 86400
READABILITY_TTL = 86400


@router.post("/ner", response_model=NERResponse)
async def ner(req: TextRequest, request: Request):
    t0 = time.perf_counter()
    cache = request.app.state.cache
    key = make_cache_key("ner", "spacy", req.text)
    cached_val = await cache.get(key)
    cached = cached_val is not None
    if cached:
        metrics.inc_cache_hit()
        entities = cached_val
    else:
        metrics.inc_cache_miss()
        entities = ner_service.extract_entities(req.text, request.app.state.nlp)
        await cache.set(key, entities, NER_TTL)

    latency = round((time.perf_counter() - t0) * 1000, 2)
    metrics.record_latency("ner", latency)
    return NERResponse(
        request_id=str(uuid.uuid4()),
        cached=cached,
        latency_ms=latency,
        entities=[Entity(**e) for e in entities],
    )


@router.post("/keywords", response_model=KeywordsResponse)
async def keywords(req: KeywordRequest, request: Request):
    t0 = time.perf_counter()
    cache = request.app.state.cache
    key = make_cache_key("keywords", "spacy", req.text)
    cached_val = await cache.get(key)
    cached = cached_val is not None
    if cached:
        metrics.inc_cache_hit()
        items = cached_val
    else:
        metrics.inc_cache_miss()
        items = keyword_service.extract_keywords(req.text, request.app.state.nlp, req.top_n)
        await cache.set(key, items, KEYWORD_TTL)

    latency = round((time.perf_counter() - t0) * 1000, 2)
    metrics.record_latency("keywords", latency)
    return KeywordsResponse(
        request_id=str(uuid.uuid4()),
        cached=cached,
        latency_ms=latency,
        items=[Keyword(**i) for i in items],
    )


@router.post("/readability", response_model=ReadabilityResponse)
async def readability(req: TextRequest, request: Request):
    t0 = time.perf_counter()
    cache = request.app.state.cache
    key = make_cache_key("readability", "formula", req.text)
    cached_val = await cache.get(key)
    cached = cached_val is not None
    if cached:
        metrics.inc_cache_hit()
        result = cached_val
    else:
        metrics.inc_cache_miss()
        result = readability_service.analyze_readability(req.text)
        await cache.set(key, result, READABILITY_TTL)

    latency = round((time.perf_counter() - t0) * 1000, 2)
    metrics.record_latency("readability", latency)
    return ReadabilityResponse(request_id=str(uuid.uuid4()), cached=cached, latency_ms=latency, **result)
