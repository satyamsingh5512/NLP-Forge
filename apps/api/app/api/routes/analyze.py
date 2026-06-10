import asyncio
import hashlib
import time
import uuid

from fastapi import APIRouter, Request

from app.core.config import settings
from app.core.metrics import metrics
from app.schemas.models import AnalyzeMeta, AnalyzeRequest, AnalyzeResponse, TaskEnum
from app.services import embedding_service, keyword_service, ner_service, readability_service, summary_service
from app.utils.hash import make_cache_key
from app.utils.text_utils import normalize

router = APIRouter()

NER_TTL = 86400
KEYWORD_TTL = 86400
READABILITY_TTL = 86400
SUMMARY_TTL = 43200
EMBEDDING_TTL = 604800


async def _run_task(task: TaskEnum, req: AnalyzeRequest, request: Request) -> tuple[str, dict, bool]:
    cache = request.app.state.cache
    use_cache = req.options.use_cache

    async def _get(key: str):
        return await cache.get(key) if use_cache else None

    async def _set(key: str, value, ttl: int):
        if use_cache:
            await cache.set(key, value, ttl)

    if task == TaskEnum.ner:
        key = make_cache_key("ner", "spacy", req.text)
        if (hit := await _get(key)) is not None:
            return task.value, {"entities": hit}, True
        result = ner_service.extract_entities(req.text, request.app.state.nlp)
        await _set(key, result, NER_TTL)
        return task.value, {"entities": result}, False

    if task == TaskEnum.keywords:
        key = make_cache_key("keywords", "spacy", req.text)
        if (hit := await _get(key)) is not None:
            return task.value, {"items": hit}, True
        result = keyword_service.extract_keywords(req.text, request.app.state.nlp, req.options.keywords_top_n)
        await _set(key, result, KEYWORD_TTL)
        return task.value, {"items": result}, False

    if task == TaskEnum.readability:
        key = make_cache_key("readability", "formula", req.text)
        if (hit := await _get(key)) is not None:
            return task.value, hit, True
        result = readability_service.analyze_readability(req.text)
        await _set(key, result, READABILITY_TTL)
        return task.value, result, False

    if task == TaskEnum.summary:
        gemini = request.app.state.gemini_client
        key = make_cache_key("summary", gemini.provider, req.text)
        if (hit := await _get(key)) is not None:
            return task.value, hit, True
        result = await summary_service.summarize(req.text, gemini, req.options.summary_max_sentences)
        await _set(key, result, SUMMARY_TTL)
        return task.value, result, False

    if task == TaskEnum.embeddings:
        key = make_cache_key("embeddings", "all-MiniLM-L6-v2", req.text)
        if (hit := await _get(key)) is not None:
            return task.value, {"vector": hit, "dims": len(hit), "model": "all-MiniLM-L6-v2"}, True
        vector = await embedding_service.encode(req.text, request.app.state.st_model)
        await _set(key, vector, EMBEDDING_TTL)
        return task.value, {"vector": vector, "dims": len(vector), "model": "all-MiniLM-L6-v2"}, False

    raise ValueError(f"Unknown task: {task}")


@router.post("/analyze", response_model=AnalyzeResponse)
async def analyze(req: AnalyzeRequest, request: Request):
    t0 = time.perf_counter()
    task_results = await asyncio.gather(*[_run_task(t, req, request) for t in req.tasks])

    results = {}
    all_cached = True
    for task_name, data, was_cached in task_results:
        results[task_name] = data
        if not was_cached:
            all_cached = False
        metrics.record_latency(f"analyze.{task_name}", (time.perf_counter() - t0) * 1000)

    if all_cached and task_results:
        metrics.inc_cache_hit()
    elif task_results:
        metrics.inc_cache_miss()

    latency = round((time.perf_counter() - t0) * 1000, 2)
    metrics.record_latency("analyze", latency)
    input_hash = "sha256:" + hashlib.sha256(normalize(req.text).encode()).hexdigest()

    return AnalyzeResponse(
        request_id=str(uuid.uuid4()),
        cached=all_cached,
        latency_ms=latency,
        results=results,
        meta=AnalyzeMeta(version=settings.app_version, input_hash=input_hash),
    )
