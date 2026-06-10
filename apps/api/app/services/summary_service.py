from app.clients.gemini_client import GeminiClientProtocol


async def summarize(text: str, client: GeminiClientProtocol, max_sentences: int = 3) -> dict:
    result = await client.summarize(text, max_sentences)
    return {"text": result.strip(), "provider": client.provider}
