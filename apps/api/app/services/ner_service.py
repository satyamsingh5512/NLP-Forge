from typing import TYPE_CHECKING

from app.utils.text_utils import normalize

if TYPE_CHECKING:
    import spacy


def extract_entities(text: str, nlp: "spacy.Language") -> list[dict]:
    doc = nlp(normalize(text))
    return [
        {"text": ent.text, "label": ent.label_, "start": ent.start_char, "end": ent.end_char}
        for ent in doc.ents
    ]
