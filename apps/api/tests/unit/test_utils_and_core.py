import pytest

from app.core.metrics import MetricsStore
from app.core.prompts import build_summary_prompt
from app.utils.hash import make_cache_key
from app.utils.text_utils import normalize, preprocess


# ── normalize ─────────────────────────────────────────────────────────────────

def test_normalize_strips_whitespace():
    assert normalize("  hello  ") == "hello"


def test_normalize_collapses_spaces():
    assert normalize("hello   world") == "hello world"


def test_normalize_same_hash_for_whitespace_variants():
    k1 = make_cache_key("ner", "spacy", "  hello world  ")
    k2 = make_cache_key("ner", "spacy", "hello world")
    assert k1 == k2


# ── preprocess ────────────────────────────────────────────────────────────────

def test_preprocess_token_count(nlp_model):
    result = preprocess("The cat sat.", nlp_model)
    assert result["word_count"] >= 3


def test_preprocess_sentence_split(nlp_model):
    result = preprocess("Hello world. Goodbye world.", nlp_model)
    assert result["sentence_count"] == 2


def test_preprocess_lemmas_present(nlp_model):
    result = preprocess("running cats", nlp_model)
    assert "run" in result["lemmas"] or "running" in result["tokens"]


# ── make_cache_key ────────────────────────────────────────────────────────────

def test_cache_key_format():
    key = make_cache_key("ner", "spacy", "hello")
    assert key.startswith("nlpforge:ner:spacy:")
    assert len(key.split(":")) == 4


def test_cache_key_different_tasks():
    k1 = make_cache_key("ner", "spacy", "hello")
    k2 = make_cache_key("keywords", "spacy", "hello")
    assert k1 != k2


# ── readability ───────────────────────────────────────────────────────────────

def test_readability_known_text():
    from app.services.readability_service import analyze_readability
    result = analyze_readability("The cat sat on the mat. It was a fat cat.")
    assert "flesch_reading_ease" in result
    assert "fk_grade" in result
    assert "ari" in result
    assert result["word_count"] > 0
    assert result["reading_time_minutes"] > 0


def test_readability_word_count():
    from app.services.readability_service import analyze_readability
    result = analyze_readability("one two three four five")
    assert result["word_count"] == 5


def test_readability_sentence_count():
    from app.services.readability_service import analyze_readability
    result = analyze_readability("First sentence. Second sentence. Third sentence.")
    assert result["sentence_count"] == 3


def test_syllable_counting():
    from app.services.readability_service import _count_syllables
    assert _count_syllables("cat") == 1
    assert _count_syllables("beautiful") >= 3
    assert _count_syllables("the") == 1


# ── prompts ───────────────────────────────────────────────────────────────────

def test_prompt_contains_text():
    prompt = build_summary_prompt("Hello world", 3)
    assert "Hello world" in prompt
    assert "3" in prompt


def test_prompt_format():
    prompt = build_summary_prompt("test", 2)
    assert isinstance(prompt, str)
    assert len(prompt) > 20


# ── similarity ────────────────────────────────────────────────────────────────

def test_cosine_identical_vectors():
    from app.services.similarity_service import cosine_similarity
    v = [1.0, 0.0, 0.0]
    assert cosine_similarity(v, v) == pytest.approx(1.0)


def test_cosine_orthogonal_vectors():
    from app.services.similarity_service import cosine_similarity
    assert cosine_similarity([1.0, 0.0], [0.0, 1.0]) == pytest.approx(0.0)


def test_cosine_zero_vector():
    from app.services.similarity_service import cosine_similarity
    assert cosine_similarity([0.0, 0.0], [1.0, 0.0]) == 0.0


# ── metrics ───────────────────────────────────────────────────────────────────

def test_metrics_increment():
    store = MetricsStore()
    store.inc_requests()
    store.inc_requests()
    assert store.snapshot()["requests_total"] == 2


def test_metrics_cache_hit_rate():
    store = MetricsStore()
    store.inc_cache_hit()
    store.inc_cache_hit()
    store.inc_cache_miss()
    snap = store.snapshot()
    assert snap["cache_hit_rate"] == pytest.approx(2 / 3, abs=0.001)


def test_metrics_latency():
    store = MetricsStore()
    store.record_latency("ner", 10.0)
    store.record_latency("ner", 20.0)
    snap = store.snapshot()
    assert snap["tasks"]["ner"]["avg_ms"] == pytest.approx(15.0)
