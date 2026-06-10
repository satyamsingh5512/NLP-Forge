from collections import Counter
from typing import TYPE_CHECKING

from app.utils.text_utils import normalize

if TYPE_CHECKING:
    import spacy


def extract_keywords(text: str, nlp: "spacy.Language", top_n: int = 10) -> list[dict]:
    doc = nlp(normalize(text))
    # Noun chunks as candidates
    chunk_counts: Counter = Counter()
    for chunk in doc.noun_chunks:
        lemma = chunk.lemma_.lower().strip()
        if lemma:
            chunk_counts[lemma] += 1

    # Single tokens: non-stop, non-punct, alpha
    token_counts: Counter = Counter()
    for token in doc:
        if not token.is_stop and not token.is_punct and token.is_alpha and len(token.text) > 2:
            token_counts[token.lemma_.lower()] += 1

    # Merge: chunks take priority
    merged = {**token_counts, **chunk_counts}
    total = sum(merged.values()) or 1
    ranked = sorted(merged.items(), key=lambda x: x[1], reverse=True)[:top_n]
    return [{"text": kw, "score": round(count / total, 4)} for kw, count in ranked]
