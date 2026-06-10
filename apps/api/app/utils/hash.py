import hashlib

from app.utils.text_utils import normalize


def make_cache_key(task: str, model: str, text: str) -> str:
    digest = hashlib.sha256(normalize(text).encode()).hexdigest()
    return f"nlpforge:{task}:{model}:{digest}"
