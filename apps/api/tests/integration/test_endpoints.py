import pytest
from unittest.mock import AsyncMock


# ── /health ───────────────────────────────────────────────────────────────────

def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


# ── /ready ────────────────────────────────────────────────────────────────────

def test_ready(client):
    resp = client.get("/ready")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ready"


# ── /metrics ──────────────────────────────────────────────────────────────────

def test_metrics_keys(client):
    resp = client.get("/metrics")
    assert resp.status_code == 200
    data = resp.json()
    assert "requests_total" in data
    assert "cache_hits_total" in data
    assert "cache_hit_rate" in data


def test_metrics_increments_on_request(client):
    before = client.get("/metrics").json()["requests_total"]
    client.get("/health")
    after = client.get("/metrics").json()["requests_total"]
    assert after > before


# ── /models ───────────────────────────────────────────────────────────────────

def test_models(client):
    resp = client.get("/models")
    assert resp.status_code == 200
    data = resp.json()
    assert "spacy_model" in data
    assert "st_model" in data


# ── /ner ──────────────────────────────────────────────────────────────────────

def test_ner_happy_path(client):
    resp = client.post("/ner", json={"text": "Apple is in Cupertino, California."})
    assert resp.status_code == 200
    data = resp.json()
    assert "entities" in data
    assert "request_id" in data
    assert "latency_ms" in data
    assert isinstance(data["entities"], list)


def test_ner_returns_entities(client):
    resp = client.post("/ner", json={"text": "Barack Obama was born in Hawaii."})
    assert resp.status_code == 200
    labels = [e["label"] for e in resp.json()["entities"]]
    assert any(l in labels for l in ["PERSON", "GPE", "LOC"])


def test_ner_empty_text_rejected(client):
    resp = client.post("/ner", json={"text": ""})
    assert resp.status_code == 422


def test_ner_cached_flag(client, mock_cache):
    mock_cache.get = AsyncMock(return_value=[{"text": "Apple", "label": "ORG", "start": 0, "end": 5}])
    resp = client.post("/ner", json={"text": "Apple Inc."})
    assert resp.status_code == 200
    assert resp.json()["cached"] is True


# ── /keywords ─────────────────────────────────────────────────────────────────

def test_keywords_happy_path(client, sample_texts):
    resp = client.post("/keywords", json={"text": sample_texts["medium"]})
    assert resp.status_code == 200
    data = resp.json()
    assert "items" in data
    assert len(data["items"]) > 0
    assert all("text" in kw and "score" in kw for kw in data["items"])


def test_keywords_top_n(client, sample_texts):
    resp = client.post("/keywords", json={"text": sample_texts["medium"], "top_n": 3})
    assert resp.status_code == 200
    assert len(resp.json()["items"]) <= 3


def test_keywords_empty_text_rejected(client):
    assert client.post("/keywords", json={"text": ""}).status_code == 422


# ── /readability ──────────────────────────────────────────────────────────────

def test_readability_happy_path(client, sample_texts):
    resp = client.post("/readability", json={"text": sample_texts["medium"]})
    assert resp.status_code == 200
    data = resp.json()
    for field in ["flesch_reading_ease", "fk_grade", "ari", "word_count", "reading_time_minutes"]:
        assert field in data


def test_readability_empty_text_rejected(client):
    assert client.post("/readability", json={"text": ""}).status_code == 422


# ── /summarize ────────────────────────────────────────────────────────────────

def test_summarize_mock(client, sample_texts):
    resp = client.post("/summarize", json={"text": sample_texts["medium"]})
    assert resp.status_code == 200
    data = resp.json()
    assert "text" in data
    assert data["provider"] == "mock"


def test_summarize_empty_text_rejected(client):
    assert client.post("/summarize", json={"text": ""}).status_code == 422


# ── /embeddings ───────────────────────────────────────────────────────────────

def test_embeddings_happy_path(client):
    resp = client.post("/embeddings", json={"text": "Hello world"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["dims"] == 384
    assert len(data["vector"]) == 384
    assert data["model"] == "all-MiniLM-L6-v2"


def test_embeddings_empty_text_rejected(client):
    assert client.post("/embeddings", json={"text": ""}).status_code == 422


# ── /similarity ───────────────────────────────────────────────────────────────

def test_similarity_identical_texts(client):
    resp = client.post("/similarity", json={"text_a": "Hello world", "text_b": "Hello world"})
    assert resp.status_code == 200
    assert resp.json()["score"] >= 0.99


def test_similarity_different_texts(client):
    resp = client.post("/similarity", json={
        "text_a": "The cat sat on the mat.",
        "text_b": "Quantum computing uses qubits for computation."
    })
    assert resp.status_code == 200
    assert 0.0 <= resp.json()["score"] <= 1.0


def test_similarity_empty_text_rejected(client):
    assert client.post("/similarity", json={"text_a": "", "text_b": "hello"}).status_code == 422


# ── /analyze ─────────────────────────────────────────────────────────────────

def test_analyze_all_tasks(client, sample_texts):
    resp = client.post("/analyze", json={
        "text": sample_texts["medium"],
        "tasks": ["ner", "keywords", "readability", "summary", "embeddings"],
    })
    assert resp.status_code == 200
    data = resp.json()
    assert "results" in data
    assert "meta" in data
    for task in ["ner", "keywords", "readability", "summary", "embeddings"]:
        assert task in data["results"]


def test_analyze_single_task(client, sample_texts):
    resp = client.post("/analyze", json={
        "text": sample_texts["short"],
        "tasks": ["readability"],
    })
    assert resp.status_code == 200
    results = resp.json()["results"]
    assert "readability" in results
    assert "ner" not in results


def test_analyze_meta_present(client, sample_texts):
    resp = client.post("/analyze", json={"text": sample_texts["short"], "tasks": ["ner"]})
    assert resp.status_code == 200
    meta = resp.json()["meta"]
    assert "version" in meta
    assert meta["input_hash"].startswith("sha256:")


def test_analyze_empty_text_rejected(client):
    assert client.post("/analyze", json={"text": "", "tasks": ["ner"]}).status_code == 422


# ── cache miss/hit behavior ───────────────────────────────────────────────────

def test_cache_miss_returns_false(client, mock_cache):
    mock_cache.get = AsyncMock(return_value=None)
    resp = client.post("/ner", json={"text": "Test sentence."})
    assert resp.json()["cached"] is False


def test_no_redis_app_still_works(client, mock_cache):
    mock_cache.available = False
    mock_cache.get = AsyncMock(return_value=None)
    resp = client.post("/readability", json={"text": "Simple sentence here."})
    assert resp.status_code == 200
