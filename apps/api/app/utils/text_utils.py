import re
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import spacy


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip())


def preprocess(text: str, nlp: "spacy.Language") -> dict:
    doc = nlp(normalize(text))
    return {
        "tokens": [t.text for t in doc if not t.is_space],
        "lemmas": [t.lemma_ for t in doc if not t.is_space],
        "sentences": [s.text.strip() for s in doc.sents],
        "word_count": sum(1 for t in doc if not t.is_space and not t.is_punct),
        "sentence_count": len(list(doc.sents)),
    }
