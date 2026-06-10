import asyncio
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from sentence_transformers import SentenceTransformer


async def encode(text: str, model: "SentenceTransformer") -> list[float]:
    vector = await asyncio.to_thread(model.encode, text, normalize_embeddings=True)
    return vector.tolist()
