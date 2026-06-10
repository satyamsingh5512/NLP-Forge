from contextlib import asynccontextmanager
from unittest.mock import AsyncMock, MagicMock

import pytest
import spacy
from fastapi.testclient import TestClient
from sentence_transformers import SentenceTransformer

from app.clients.gemini_client import MockGeminiClient
from app.core.cache import CacheClient
from app.main import app

SHORT_TEXT = "Apple is headquartered in Cupertino, California."
MEDIUM_TEXT = (
    "Natural language processing is a subfield of linguistics and artificial intelligence. "
    "It focuses on the interaction between computers and human language. "
    "Modern NLP systems use deep learning to process text at scale. "
    "Applications include machine translation, sentiment analysis, and summarization."
)
LONG_TEXT = MEDIUM_TEXT * 5


@pytest.fixture(scope="session")
def nlp_model():
    return spacy.load("en_core_web_sm")


@pytest.fixture(scope="session")
def st_model():
    return SentenceTransformer("all-MiniLM-L6-v2")


@pytest.fixture
def mock_cache():
    cache = MagicMock(spec=CacheClient)
    cache.available = False
    cache.get = AsyncMock(return_value=None)
    cache.set = AsyncMock(return_value=None)
    return cache


@pytest.fixture
def client(nlp_model, st_model, mock_cache):
    mock_gemini = MockGeminiClient()

    @asynccontextmanager
    async def test_lifespan(a):
        a.state.nlp = nlp_model
        a.state.st_model = st_model
        a.state.gemini_client = mock_gemini
        a.state.cache = mock_cache
        yield

    original_lifespan = app.router.lifespan_context
    app.router.lifespan_context = test_lifespan
    with TestClient(app, raise_server_exceptions=True) as c:
        yield c
    app.router.lifespan_context = original_lifespan


@pytest.fixture
def sample_texts():
    return {"short": SHORT_TEXT, "medium": MEDIUM_TEXT, "long": LONG_TEXT}
