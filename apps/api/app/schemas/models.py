from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


# ── Shared base ──────────────────────────────────────────────────────────────

class BaseResponse(BaseModel):
    request_id: str
    cached: bool = False
    latency_ms: float


# ── NER ───────────────────────────────────────────────────────────────────────

class TextRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=50_000)


class Entity(BaseModel):
    text: str
    label: str
    start: int
    end: int


class NERResponse(BaseResponse):
    entities: list[Entity]


# ── Keywords ──────────────────────────────────────────────────────────────────

class KeywordRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=50_000)
    top_n: int = Field(default=10, ge=1, le=50)


class Keyword(BaseModel):
    text: str
    score: float


class KeywordsResponse(BaseResponse):
    items: list[Keyword]


# ── Readability ───────────────────────────────────────────────────────────────

class ReadabilityResponse(BaseResponse):
    flesch_reading_ease: float
    fk_grade: float
    ari: float
    word_count: int
    sentence_count: int
    syllable_count: int
    reading_time_minutes: float


# ── Summarize ─────────────────────────────────────────────────────────────────

class SummarizeRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=50_000)
    max_sentences: int = Field(default=3, ge=1, le=10)


class SummarizeResponse(BaseResponse):
    text: str
    provider: str


# ── Embeddings ────────────────────────────────────────────────────────────────

class EmbeddingResponse(BaseResponse):
    vector: list[float]
    dims: int
    model: str


# ── Similarity ────────────────────────────────────────────────────────────────

class SimilarityRequest(BaseModel):
    text_a: str = Field(..., min_length=1, max_length=50_000)
    text_b: str = Field(..., min_length=1, max_length=50_000)


class SimilarityResponse(BaseResponse):
    score: float
    model: str


# ── Analyze ───────────────────────────────────────────────────────────────────

class TaskEnum(str, Enum):
    ner = "ner"
    keywords = "keywords"
    readability = "readability"
    summary = "summary"
    embeddings = "embeddings"


class AnalyzeOptions(BaseModel):
    use_cache: bool = True
    summary_max_sentences: int = Field(default=3, ge=1, le=10)
    keywords_top_n: int = Field(default=10, ge=1, le=50)


class AnalyzeRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=50_000)
    tasks: list[TaskEnum] = Field(default_factory=lambda: list(TaskEnum))
    options: AnalyzeOptions = Field(default_factory=AnalyzeOptions)


class AnalyzeMeta(BaseModel):
    version: str
    input_hash: str


class AnalyzeResponse(BaseModel):
    request_id: str
    cached: bool
    latency_ms: float
    results: dict[str, Any]
    meta: AnalyzeMeta
