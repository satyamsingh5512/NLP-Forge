import re


def _count_syllables(word: str) -> int:
    word = word.lower().strip(".,!?;:")
    if not word:
        return 0
    vowels = "aeiouy"
    count = 0
    prev_vowel = False
    for ch in word:
        is_vowel = ch in vowels
        if is_vowel and not prev_vowel:
            count += 1
        prev_vowel = is_vowel
    # silent e
    if word.endswith("e") and count > 1:
        count -= 1
    return max(1, count)


def analyze_readability(text: str) -> dict:
    sentences = [s.strip() for s in re.split(r"[.!?]+", text) if s.strip()]
    words = [w for w in re.findall(r"\b[a-zA-Z']+\b", text) if w]
    sentence_count = max(len(sentences), 1)
    word_count = max(len(words), 1)
    syllable_count = sum(_count_syllables(w) for w in words)
    char_count = sum(len(w) for w in words)

    # Flesch Reading Ease
    fre = 206.835 - 1.015 * (word_count / sentence_count) - 84.6 * (syllable_count / word_count)
    # Flesch-Kincaid Grade
    fk = 0.39 * (word_count / sentence_count) + 11.8 * (syllable_count / word_count) - 15.59
    # Automated Readability Index
    ari = 4.71 * (char_count / word_count) + 0.5 * (word_count / sentence_count) - 21.43

    return {
        "flesch_reading_ease": round(fre, 2),
        "fk_grade": round(fk, 2),
        "ari": round(ari, 2),
        "word_count": word_count,
        "sentence_count": sentence_count,
        "syllable_count": syllable_count,
        "reading_time_minutes": round(word_count / 200, 2),  # ~200 wpm average
    }
