"""Core statistical metrics and distributions for TextInsight Pro."""

from __future__ import annotations

import math
import re
from collections import Counter
from typing import Any

from textinsight.config import DEFAULT_WORDS_PER_MINUTE
from textinsight.preprocessing import normalize_whitespace, tokenize_words

_SENTENCE_SPLIT_PATTERN = re.compile(r"[.!?]+(?:\s+|$)")


def count_words(text: str, remove_stopwords: bool = False) -> int:
    """Count total alphabetic words in text."""
    return len(tokenize_words(text, lowercase=True, remove_stopwords=remove_stopwords))


def count_unique_words(text: str, remove_stopwords: bool = False) -> int:
    """Count unique case-insensitive words in text."""
    tokens = tokenize_words(text, lowercase=True, remove_stopwords=remove_stopwords)
    return len(set(tokens))


def count_characters(text: str) -> dict[str, int]:
    """Count total characters and characters excluding whitespace."""
    if not text:
        return {"total": 0, "excluding_spaces": 0}
    excluding_spaces = sum(1 for ch in text if not ch.isspace())
    return {
        "total": len(text),
        "excluding_spaces": excluding_spaces,
    }


def _split_sentences(text: str) -> list[str]:
    """Split text into non-empty sentence fragments."""
    cleaned = normalize_whitespace(text)
    if not cleaned:
        return []
    collapsed = cleaned.replace("\n", " ").strip()
    parts = [part.strip() for part in _SENTENCE_SPLIT_PATTERN.split(collapsed) if part.strip()]
    return parts


def count_sentences(text: str) -> int:
    """Count sentences using terminal punctuation (. ! ?) boundaries."""
    parts = _split_sentences(text)
    return len(parts)


def _split_paragraphs(text: str) -> list[str]:
    """Split text into non-empty paragraphs separated by blank lines."""
    if not text or not text.strip():
        return []
    normalized = text.replace("\r\n", "\n").replace("\r", "\n").strip()
    raw_paragraphs = re.split(r"\n\s*\n+", normalized)
    return [para.strip() for para in raw_paragraphs if para.strip()]


def count_paragraphs(text: str) -> int:
    """Count non-empty paragraphs in text."""
    return len(_split_paragraphs(text))


def calculate_average_word_length(text: str) -> float:
    """Calculate the mean character length of tokenized words."""
    tokens = tokenize_words(text, lowercase=True, remove_stopwords=False)
    if not tokens:
        return 0.0
    total_len = sum(len(token) for token in tokens)
    return round(total_len / len(tokens), 2)


def get_longest_and_shortest_words(text: str) -> tuple[str, str]:
    """Return the (longest_word, shortest_word) found in text."""
    tokens = tokenize_words(text, lowercase=True, remove_stopwords=False)
    if not tokens:
        return ("", "")
    # Deduplicate preserving order for deterministic selection.
    unique_tokens = list(dict.fromkeys(tokens))
    longest = max(unique_tokens, key=len)
    shortest = min(unique_tokens, key=len)
    return (longest, shortest)


def get_top_words(
    text: str,
    limit: int = 10,
    remove_stopwords: bool = False,
) -> list[tuple[str, int]]:
    """Return the top N most frequent words sorted by count desc, word asc."""
    if limit <= 0:
        return []
    tokens = tokenize_words(text, lowercase=True, remove_stopwords=remove_stopwords)
    if not tokens:
        return []
    counts = Counter(tokens)
    sorted_items = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    return sorted_items[:limit]


def get_word_frequency_records(
    text: str,
    limit: int | None = None,
    remove_stopwords: bool = False,
) -> list[dict[str, Any]]:
    """Return word frequency records including percentage share."""
    tokens = tokenize_words(text, lowercase=True, remove_stopwords=remove_stopwords)
    total = len(tokens)
    if total == 0:
        return []
    counts = Counter(tokens)
    sorted_items = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    if limit is not None and limit > 0:
        sorted_items = sorted_items[:limit]

    return [
        {
            "word": word,
            "count": count,
            "percentage": round((count / total) * 100, 2),
        }
        for word, count in sorted_items
    ]


def get_word_length_distribution(text: str) -> dict[int, int]:
    """Return a sorted mapping of word length -> word count."""
    tokens = tokenize_words(text, lowercase=True, remove_stopwords=False)
    if not tokens:
        return {}
    counts = Counter(len(token) for token in tokens)
    return dict(sorted(counts.items()))


def get_character_distribution(text: str) -> dict[str, int]:
    """Categorize characters into letters, digits, whitespace, and punctuation/other."""
    if not text:
        return {
            "Letters": 0,
            "Digits": 0,
            "Spaces": 0,
            "Punctuation & Symbols": 0,
        }

    letters = sum(1 for ch in text if ch.isalpha())
    digits = sum(1 for ch in text if ch.isdigit())
    spaces = sum(1 for ch in text if ch.isspace())
    punctuation = len(text) - letters - digits - spaces

    return {
        "Letters": letters,
        "Digits": digits,
        "Spaces": spaces,
        "Punctuation & Symbols": punctuation,
    }


def get_sentence_length_distribution(text: str) -> list[int]:
    """Return the word count for each detected sentence."""
    sentences = _split_sentences(text)
    return [count_words(sentence) for sentence in sentences if count_words(sentence) > 0]


def get_paragraph_stats(text: str) -> list[dict[str, Any]]:
    """Return word, sentence, and character counts for each paragraph."""
    paragraphs = _split_paragraphs(text)
    stats: list[dict[str, Any]] = []
    for index, para in enumerate(paragraphs, start=1):
        stats.append(
            {
                "paragraph": index,
                "words": count_words(para),
                "sentences": count_sentences(para),
                "characters": len(para),
            }
        )
    return stats


def calculate_lexical_diversity(text: str) -> float:
    """Calculate Type-Token Ratio (unique_words / total_words) between 0.0 and 1.0."""
    tokens = tokenize_words(text, lowercase=True, remove_stopwords=False)
    if not tokens:
        return 0.0
    return round(len(set(tokens)) / len(tokens), 4)


def estimate_reading_time(
    text: str,
    wpm: int = DEFAULT_WORDS_PER_MINUTE,
) -> dict[str, Any]:
    """Estimate reading time from total word count and words-per-minute rate."""
    if wpm <= 0:
        raise ValueError("Words per minute (wpm) must be a positive integer.")

    word_count = count_words(text)
    if word_count == 0:
        return {
            "minutes": 0,
            "seconds": 0,
            "total_minutes": 0.0,
            "label": "0 minutes",
        }

    total_seconds = math.ceil((word_count / wpm) * 60)
    rounded_minutes = max(1, math.ceil(word_count / wpm))
    label = "1 minute" if rounded_minutes == 1 else f"{rounded_minutes} minutes"

    return {
        "minutes": rounded_minutes,
        "seconds": total_seconds,
        "total_minutes": round(word_count / wpm, 2),
        "label": label,
    }
