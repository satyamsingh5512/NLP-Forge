# NLPForge

A FastAPI-based NLP microservices platform for developer-facing text analysis APIs. Combines spaCy preprocessing, Redis caching, and LLM-powered summarization behind clean REST endpoints. Includes a Next.js playground, live metrics dashboard, and full test coverage.

---

## Features

- **Named Entity Recognition** — spaCy `en_core_web_sm`, extracts PERSON, ORG, GPE, DATE, LOC
- **Keyword Extraction** — noun chunks + token frequency, top-N ranked results
- **Readability Analysis** — Flesch Reading Ease, Flesch-Kincaid Grade, ARI, reading time
- **Summarization** — Gemini-powered abstractive summary; mock fallback when no API key is set
- **Text Embeddings** — 384-dim vectors via `sentence-transformers/all-MiniLM-L6-v2`, fully offline
- **Semantic Similarity** — cosine similarity between two texts using embeddings
- **Combined `/analyze`** — one endpoint, multiple NLP tasks in parallel, single JSON response
- **Redis caching** — optional; degrades gracefully if Redis is unavailable
- **Developer playground** — Next.js UI with task chips, result tabs, copy cURL/JSON
- **Live metrics** — request counts, cache hit rate, per-task p95 latency

---

## Architecture

```
Client
  → FastAPI Router
  → Pydantic v2 validation
  → Redis cache check
  → NLP service layer (spaCy / sentence-transformers / Gemini)
  → Cache set
  → Structured JSON response
```

**Stack:** Python 3.12 · FastAPI · Pydantic v2 · spaCy · sentence-transformers · Redis · Next.js · Tailwind · Docker Compose

---

## Folder Structure

```
nlpforge/
├── apps/
│   ├── api/
│   │   ├── app/
│   │   │   ├── main.py              # lifespan, app factory
│   │   │   ├── api/routes/          # system, nlp, ml, analyze
│   │   │   ├── schemas/models.py    # all Pydantic request/response models
│   │   │   ├── services/            # ner, keyword, readability, summary, embedding, similarity
│   │   │   ├── clients/             # gemini_client (real + mock)
│   │   │   ├── core/                # config, cache, metrics, prompts
│   │   │   └── utils/               # text_utils, hash
│   │   ├── tests/
│   │   │   ├── unit/
│   │   │   └── integration/
│   │   ├── Dockerfile
│   │   └── pyproject.toml
│   └── web/
│       ├── app/                     # Next.js App Router pages
│       ├── lib/api.ts               # typed API client
│       └── package.json
├── infra/
│   ├── docker-compose.yml
│   └── .github/workflows/ci.yml
└── README.md
```

---

## Local Setup

### Prerequisites
- Python 3.12+
- Node.js 22+
- Docker + Docker Compose (for Redis and full stack)

### Backend (standalone)

```bash
cd apps/api
pip install -e ".[dev]"
python -m spacy download en_core_web_sm
cp ../../.env.example .env
make dev
# API at http://localhost:8000/docs
```

### Frontend (standalone)

```bash
cd apps/web
npm install
NEXT_PUBLIC_API_URL=http://localhost:8000 npm run dev
# UI at http://localhost:3000
```

### Full stack with Docker Compose

```bash
cp .env.example .env
# (optional) add GEMINI_API_KEY to .env

docker compose -f infra/docker-compose.yml up --build
# API: http://localhost:8000/docs
# Redis: localhost:6379

# Include frontend:
docker compose -f infra/docker-compose.yml --profile web up --build
```

---

## Environment Variables

| Variable | Default | Description |
|---|---|---|
| `REDIS_URL` | `redis://localhost:6379` | Redis connection string (optional) |
| `GEMINI_API_KEY` | _(empty)_ | Gemini API key; mock used when unset |
| `LOG_LEVEL` | `INFO` | Python logging level |
| `APP_VERSION` | `1.0.0` | API version in responses |
| `SPACY_MODEL` | `en_core_web_sm` | spaCy model name |
| `ST_MODEL` | `all-MiniLM-L6-v2` | sentence-transformers model name |

---

## API Endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/health` | Liveness — always 200 |
| GET | `/ready` | Readiness — 503 until models loaded |
| GET | `/metrics` | Request counts, cache hit rate, latency |
| GET | `/models` | Loaded model info and provider |
| POST | `/ner` | Named entity recognition |
| POST | `/keywords` | Keyword extraction |
| POST | `/readability` | Readability metrics |
| POST | `/summarize` | Abstractive summarization |
| POST | `/embeddings` | Text embedding vector |
| POST | `/similarity` | Semantic similarity score |
| POST | `/analyze` | Combined multi-task analysis |

---

## Example Request / Response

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
  "latency_ms": 38.4,
  "results": {
    "ner": {
      "entities": [
        {"text": "Apple", "label": "ORG", "start": 0, "end": 5},
        {"text": "Steve Jobs", "label": "PERSON", "start": 21, "end": 31},
        {"text": "Cupertino", "label": "GPE", "start": 35, "end": 44}
      ]
    },
    "keywords": {
      "items": [{"text": "apple", "score": 0.2}, {"text": "steve jobs", "score": 0.15}]
    },
    "readability": {
      "flesch_reading_ease": 52.1,
      "fk_grade": 9.3,
      "ari": 10.1,
      "word_count": 11,
      "reading_time_minutes": 0.06
    }
  },
  "meta": {"version": "1.0.0", "input_hash": "sha256:e3b0c4..."}
}
```

---

## Testing

```bash
cd apps/api

# Run all tests
make test

# Run with coverage (fails below 80%)
make test-cov

# Lint
make lint
```

Test coverage includes:
- Unit: `normalize()`, `make_cache_key()`, readability formulas, prompt builder, cosine similarity, metrics counters
- Integration: all 11 endpoints, happy path + 422 validation errors + empty input edge cases
- Cache behavior: hit / miss / Redis-unavailable all three states

---

## Deployment

**Backend (AWS ECS/Fargate):**
```bash
docker build -t nlpforge-api apps/api/
# Push to ECR, deploy via ECS task definition
```

**Frontend (Vercel):**
```bash
cd apps/web
vercel deploy --prod
# Set NEXT_PUBLIC_API_URL to your backend URL in Vercel project settings
```

---

## Engineering Highlights

- 11 REST endpoints with typed Pydantic v2 schemas
- Redis caching with 3 TTL tiers: 24h (NER/keywords/readability), 12h (summary), 7d (embeddings/similarity)
- Cache degrades gracefully — app fully functional without Redis
- 384-dimensional embeddings via `all-MiniLM-L6-v2`, fully offline
- Gemini client injected via Protocol — mock when no key, real when set
- CPU-bound encoding runs in `asyncio.to_thread` to avoid blocking the event loop
- Every response includes `request_id`, `cached`, `latency_ms`
- All external calls (Gemini) retried 3× with exponential backoff

---

## Roadmap

- [ ] Auth middleware (API key header)
- [ ] Rate limiting per key
- [ ] Multilingual support (spaCy multi-language models)
- [ ] Prometheus metrics export
- [ ] Streaming summarization response
- [ ] Batch endpoint for multiple texts
