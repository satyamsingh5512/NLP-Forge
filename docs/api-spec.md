# API Specification

Interactive docs available at `http://localhost:8000/docs` when running.

## Common Response Fields

Every POST endpoint response includes:

| Field | Type | Description |
|---|---|---|
| `request_id` | string (uuid4) | Unique request identifier |
| `cached` | boolean | Whether result came from cache |
| `latency_ms` | float | End-to-end handler time in milliseconds |

---

## GET /health

Always returns 200. Use for liveness probes.

```json
{"status": "ok"}
```

## GET /ready

Returns 200 when spaCy and sentence-transformers are loaded. Returns 503 during startup.

```json
{"status": "ready"}
// or
{"status": "not ready", "nlp": false, "st_model": false}
```

## GET /models

```json
{
  "spacy_model": "en_core_web_sm",
  "st_model": "all-MiniLM-L6-v2",
  "gemini_provider": "mock",
  "version": "1.0.0",
  "cache_available": true
}
```

## GET /metrics

```json
{
  "requests_total": 42,
  "cache_hits_total": 18,
  "cache_misses_total": 24,
  "cache_hit_rate": 0.429,
  "tasks": {
    "ner": {"count": 10, "avg_ms": 12.4, "p95_ms": 18.1}
  }
}
```

---

## POST /ner

```json
// Request
{"text": "Apple was founded by Steve Jobs in Cupertino."}

// Response
{
  "request_id": "...", "cached": false, "latency_ms": 8.2,
  "entities": [
    {"text": "Apple", "label": "ORG", "start": 0, "end": 5},
    {"text": "Steve Jobs", "label": "PERSON", "start": 21, "end": 31},
    {"text": "Cupertino", "label": "GPE", "start": 35, "end": 44}
  ]
}
```

## POST /keywords

```json
// Request
{"text": "...", "top_n": 10}

// Response
{
  "request_id": "...", "cached": false, "latency_ms": 5.1,
  "items": [
    {"text": "natural language processing", "score": 0.12},
    {"text": "deep learning", "score": 0.09}
  ]
}
```

## POST /readability

```json
// Request
{"text": "..."}

// Response
{
  "request_id": "...", "cached": false, "latency_ms": 2.3,
  "flesch_reading_ease": 61.2,
  "fk_grade": 8.4,
  "ari": 9.1,
  "word_count": 220,
  "sentence_count": 12,
  "syllable_count": 310,
  "reading_time_minutes": 1.1
}
```

## POST /summarize

```json
// Request
{"text": "...", "max_sentences": 3}

// Response
{
  "request_id": "...", "cached": false, "latency_ms": 420.0,
  "text": "A concise summary of the input text.",
  "provider": "gemini"  // or "mock"
}
```

## POST /embeddings

```json
// Request
{"text": "Hello world"}

// Response
{
  "request_id": "...", "cached": false, "latency_ms": 38.5,
  "vector": [0.0421, -0.0183, ...],  // 384 values
  "dims": 384,
  "model": "all-MiniLM-L6-v2"
}
```

## POST /similarity

```json
// Request
{"text_a": "The cat sat on the mat.", "text_b": "A feline rested on the rug."}

// Response
{
  "request_id": "...", "cached": false, "latency_ms": 71.2,
  "score": 0.847291,
  "model": "all-MiniLM-L6-v2"
}
```

## POST /analyze

```json
// Request
{
  "text": "...",
  "tasks": ["ner", "keywords", "readability", "summary", "embeddings"],
  "options": {
    "use_cache": true,
    "summary_max_sentences": 3,
    "keywords_top_n": 10
  }
}

// Response
{
  "request_id": "...",
  "cached": false,
  "latency_ms": 124.0,
  "results": {
    "ner": {"entities": [...]},
    "keywords": {"items": [...]},
    "readability": {"flesch_reading_ease": 61.2, ...},
    "summary": {"text": "...", "provider": "gemini"},
    "embeddings": {"vector": [...], "dims": 384, "model": "all-MiniLM-L6-v2"}
  },
  "meta": {
    "version": "1.0.0",
    "input_hash": "sha256:e3b0c44..."
  }
}
```
