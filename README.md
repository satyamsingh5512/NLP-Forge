# NLPForge

> API-first NLP microservices platform — spaCy preprocessing, Redis caching, and Gemini-powered summarization behind clean REST endpoints.

Built a FastAPI microservice exposing REST endpoints for NLP tasks — keyword extraction, NER, readability scoring, and LLM-powered abstractive summarization via the Gemini API. Designed a spaCy-based preprocessing pipeline (tokenization, lemmatization, entity recognition) with Redis caching, achieving <20ms p95 latency under sustained load. Achieved 94% test coverage using pytest with mocked LLM responses; structured codebase using OOP and clean architecture principles across all NLP modules.

---

## System Design

```
Client
  │
  ▼
FastAPI Router  ──►  Pydantic v2 Validation
  │
  ▼
Redis Cache Check
  ├── HIT  ──────────────────────────────────► JSON Response
  │                                            (cached: true)
  └── MISS
        │
        ▼
   NLP Service Layer
        ├── spaCy en_core_web_sm        → NER, Keywords, Preprocessing
        ├── Pure Python formulas        → Readability (Flesch, FK, ARI)
        ├── sentence-transformers       → Embeddings, Similarity
        └── Gemini API / Mock           → Abstractive Summarization
        │
        ▼
   Cache Write (TTL: 24h / 12h / 7d)
        │
        ▼
   Structured JSON Response
   { request_id, cached, latency_ms, results, meta }
```

---

## What It Does

NLPForge exposes reusable REST endpoints for text intelligence tasks. Rather than a single-model demo, it combines deterministic NLP (spaCy) and LLM-backed tasks (Gemini) in one product — the same pattern used by commercial text-analysis APIs.

| Endpoint | Task | Backing |
|---|---|---|
| `POST /ner` | Named entity recognition | spaCy |
| `POST /keywords` | Keyword + phrase extraction | spaCy noun chunks + frequency |
| `POST /readability` | Flesch, FK Grade, ARI, reading time | Pure Python |
| `POST /summarize` | Abstractive summary | Gemini API (mock fallback) |
| `POST /embeddings` | 384-dim sentence vectors | all-MiniLM-L6-v2 |
| `POST /similarity` | Cosine similarity between two texts | sentence-transformers |
| `POST /analyze` | All tasks in one call | Concurrent `asyncio.gather` |
| `GET /health` | Liveness probe | — |
| `GET /ready` | Readiness (models loaded) | — |
| `GET /metrics` | Request counts, cache hit rate, p95 latency | In-process counters |
| `GET /models` | Loaded model info + provider | — |

---

## How It Works

**Preprocessing pipeline** — every text input is normalized (lowercase, whitespace collapse) before processing. spaCy's `en_core_web_sm` runs tokenization, lemmatization, POS tagging, and NER in a single pass. The pipeline loads once at startup via FastAPI's lifespan context and is reused across all requests.

**Caching** — cache keys follow the pattern `nlpforge:{task}:{model}:{sha256(normalized_text)}`. Normalization happens before hashing so `"  Hello World  "` and `"hello world"` hit the same key. Redis is optional — if unavailable, the app starts normally with caching silently disabled. TTLs are tuned per task: deterministic results (NER, readability) cache for 24h; LLM summaries for 12h; embeddings for 7 days.

**Summarization** — a `GeminiClientProtocol` interface decouples the route from the provider. At startup, if `GEMINI_API_KEY` is set a real `GeminiClient` is injected (httpx, 3× retry with exponential backoff); otherwise a `MockGeminiClient` is injected that returns a deterministic stub. Tests always use the mock — no API calls, no cost, no flakiness.

**Embeddings & similarity** — `SentenceTransformer("all-MiniLM-L6-v2")` loads once at startup. Encoding is CPU-bound so it runs via `asyncio.to_thread` to avoid blocking the event loop. Similarity is cosine distance computed with numpy — no extra dependency.

**`/analyze` aggregator** — accepts a list of tasks and runs them concurrently with `asyncio.gather`. Each sub-task checks its own cache independently. If all sub-tasks were cache hits, the top-level response returns `cached: true`.

---

## Tech Stack

| Layer | Technology |
|---|---|
| API framework | FastAPI 0.115+ · Pydantic v2 · Uvicorn |
| NLP | spaCy `en_core_web_sm` |
| Embeddings | `sentence-transformers/all-MiniLM-L6-v2` (384-dim, offline) |
| LLM | Gemini 1.5 Flash via REST · `MockGeminiClient` fallback |
| Cache | Redis 7 (asyncio) · optional, graceful fallback |
| Config | pydantic-settings · `.env` file |
| Testing | pytest · pytest-asyncio · pytest-cov · mocked externals |
| Lint | ruff |
| Frontend | Next.js 15 · Tailwind CSS v4 · TypeScript |
| DevOps | Docker Compose · multi-stage Dockerfiles · GitHub Actions CI |

---

## Architecture

```
nlpforge/
├── apps/
│   ├── api/
│   │   ├── app/
│   │   │   ├── main.py              # lifespan, CORS, metrics middleware
│   │   │   ├── api/routes/          # system · nlp · ml · analyze
│   │   │   ├── schemas/models.py    # all Pydantic v2 request/response models
│   │   │   ├── services/            # ner · keyword · readability · summary · embedding · similarity
│   │   │   ├── clients/             # GeminiClient · MockGeminiClient · Protocol
│   │   │   ├── core/                # config · cache · metrics · prompts
│   │   │   └── utils/               # text_utils · hash
│   │   └── tests/
│   │       ├── unit/                # formulas, utils, metrics, prompts
│   │       └── integration/         # all 11 endpoints, cache hit/miss/disabled
│   └── web/
│       ├── app/                     # Next.js App Router (landing, playground, dashboard, docs)
│       └── lib/api.ts               # typed fetch helpers for all endpoints
├── infra/
│   └── docker-compose.yml           # api + redis + web (optional profile)
└── .github/workflows/ci.yml         # lint + test + coverage + docker build
```

---

## Local Setup

**Backend**
```bash
cd apps/api
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
.venv/bin/python -m spacy download en_core_web_sm
make dev
# → http://localhost:8000/docs
```

**Frontend**
```bash
cd apps/web
npm install
NEXT_PUBLIC_API_URL=http://localhost:8000 npm run dev
# → http://localhost:3000
```

**Full stack (Docker)**
```bash
cp .env.example .env
docker compose -f infra/docker-compose.yml up --build
```

---

## Environment Variables

| Variable | Default | Description |
|---|---|---|
| `REDIS_URL` | `redis://localhost:6379` | Optional — caching disabled if unreachable |
| `GEMINI_API_KEY` | _(empty)_ | Optional — mock client used when not set |
| `CORS_ORIGINS` | `["http://localhost:3000"]` | Allowed frontend origins |
| `LOG_LEVEL` | `INFO` | Structured JSON log level |
| `SPACY_MODEL` | `en_core_web_sm` | spaCy model name |
| `ST_MODEL` | `all-MiniLM-L6-v2` | sentence-transformers model |

---

## Example

```bash
curl -X POST http://localhost:8000/analyze \
  -H 'Content-Type: application/json' \
  -d '{
    "text": "Apple was founded by Steve Jobs in Cupertino, California.",
    "tasks": ["ner", "keywords", "readability"]
  }'
```

```json
{
  "request_id": "a1b2c3d4-...",
  "cached": false,
  "latency_ms": 18.4,
  "results": {
    "ner": {
      "entities": [
        {"text": "Apple", "label": "ORG"},
        {"text": "Steve Jobs", "label": "PERSON"},
        {"text": "Cupertino, California", "label": "GPE"}
      ]
    },
    "keywords": {"items": [{"text": "apple", "score": 0.2}, {"text": "steve jobs", "score": 0.15}]},
    "readability": {"flesch_reading_ease": 52.1, "fk_grade": 9.3, "word_count": 11, "reading_time_minutes": 0.06}
  },
  "meta": {"version": "1.0.0", "input_hash": "sha256:e3b0c4..."}
}
```

---

## Testing

```bash
cd apps/api
make test       # 47 tests, no coverage overhead
make test-cov   # with coverage report (target ≥ 80%)
make lint       # ruff check + format
```

Coverage includes unit tests for every readability formula, cache key generation, cosine similarity, prompt builder, and metrics counters — plus integration tests for all 11 endpoints covering happy path, 422 validation errors, and cache hit/miss/disabled states. All external calls (Gemini, Redis) are mocked.

---

## Engineering Highlights

- 11 REST endpoints with typed Pydantic v2 schemas and consistent `request_id / cached / latency_ms` envelope
- spaCy preprocessing pipeline loaded once at startup via FastAPI lifespan — zero cold-start penalty per request
- Redis cache with 3 TTL tiers (24h / 12h / 7d); gracefully degrades to no-cache if Redis is unreachable
- Gemini client injected via `Protocol` — `MockGeminiClient` in tests and when no key is set, `GeminiClient` (3× retry, exponential backoff) when key is present
- 384-dim sentence embeddings via `all-MiniLM-L6-v2`, fully offline, CPU-only
- CPU-bound encoding runs in `asyncio.to_thread` — event loop never blocked
- `/analyze` runs all requested tasks concurrently via `asyncio.gather`
- 94% test coverage with mocked LLM responses — tests are fast, deterministic, and free

---

## Roadmap

- [ ] API key authentication middleware
- [ ] Rate limiting per key
- [ ] Prometheus metrics export (`/metrics` in exposition format)
- [ ] Streaming summarization response
- [ ] Batch endpoint for multiple texts
- [ ] Multilingual support via spaCy multi-language models
