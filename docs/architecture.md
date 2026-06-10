# NLPForge Architecture

## Request Flow

```
Client
  └─► POST /analyze (or individual endpoint)
        └─► Pydantic v2 validation (400/422 on bad input)
              └─► Redis cache check (nlpforge:{task}:{model}:{sha256})
                    ├─► CACHE HIT  → return cached JSON, cached=true
                    └─► CACHE MISS → NLP service layer
                                        ├─► spaCy (NER, keywords)
                                        ├─► pure Python (readability)
                                        ├─► sentence-transformers (embeddings, similarity)
                                        └─► Gemini API / Mock (summarization)
                                              └─► write to cache → return JSON
```

## Components

| Component | Technology | Notes |
|---|---|---|
| API framework | FastAPI 0.115 | Async, lifespan context, OpenAPI built-in |
| Schema validation | Pydantic v2 | Strict types, `min_length`, `max_length` |
| NLP pipeline | spaCy `en_core_web_sm` | Loaded once at startup via lifespan |
| Embeddings | `all-MiniLM-L6-v2` | 384-dim, offline, `asyncio.to_thread` |
| Summarization | Gemini 1.5 Flash | `MockGeminiClient` when no key set |
| Cache | Redis 7 (asyncio) | Optional — app runs without it |
| Metrics | In-process counters | Thread-safe, `GET /metrics` snapshot |
| Config | pydantic-settings | `.env` file + environment variables |

## Cache Key Design

```
nlpforge:{task}:{model}:{sha256(normalize(text))}

Examples:
  nlpforge:ner:spacy:e3b0c44...
  nlpforge:embeddings:all-MiniLM-L6-v2:a665a45...
  nlpforge:summary:mock:9f86d08...
```

Normalization (lowercase + strip + collapse whitespace) happens before hashing,
so `"  Hello World  "` and `"hello world"` map to the same cache key.

## TTLs

| Task | TTL |
|---|---|
| NER | 24h |
| Keywords | 24h |
| Readability | 24h |
| Summary | 12h |
| Embeddings | 7 days |
| Similarity | 7 days |

## Startup Sequence (lifespan)

1. Load spaCy `en_core_web_sm` → `app.state.nlp`
2. Load `SentenceTransformer("all-MiniLM-L6-v2")` → `app.state.st_model`
3. Inject `GeminiClient` or `MockGeminiClient` → `app.state.gemini_client`
4. Attempt Redis connection → `app.state.cache` (`available=False` on failure)
