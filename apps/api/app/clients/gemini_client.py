import asyncio
import logging
from typing import Protocol, runtime_checkable

import httpx

from app.core.prompts import build_summary_prompt

logger = logging.getLogger(__name__)

GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent"


@runtime_checkable
class GeminiClientProtocol(Protocol):
    async def summarize(self, text: str, max_sentences: int) -> str: ...
    @property
    def provider(self) -> str: ...


class MockGeminiClient:
    @property
    def provider(self) -> str:
        return "mock"

    async def summarize(self, text: str, max_sentences: int) -> str:
        return f"[Mock summary of {len(text)} chars in {max_sentences} sentences]"


class GeminiClient:
    def __init__(self, api_key: str) -> None:
        self._api_key = api_key

    @property
    def provider(self) -> str:
        return "gemini"

    async def summarize(self, text: str, max_sentences: int) -> str:
        prompt = build_summary_prompt(text, max_sentences)
        payload = {"contents": [{"parts": [{"text": prompt}]}]}
        last_exc: Exception = RuntimeError("No attempts made")
        async with httpx.AsyncClient(timeout=30) as client:
            for attempt in range(3):
                try:
                    resp = await client.post(
                        GEMINI_API_URL,
                        params={"key": self._api_key},
                        json=payload,
                    )
                    resp.raise_for_status()
                    data = resp.json()
                    return data["candidates"][0]["content"]["parts"][0]["text"].strip()
                except (httpx.HTTPStatusError, httpx.RequestError, KeyError) as exc:
                    last_exc = exc
                    if attempt < 2:
                        await asyncio.sleep(2**attempt)
        logger.error("Gemini failed after 3 attempts: %s", last_exc)
        raise RuntimeError(f"Gemini summarization failed: {last_exc}") from last_exc
