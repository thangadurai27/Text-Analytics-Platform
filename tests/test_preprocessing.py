"""Tests for text preprocessing, normalization, and tokenization."""

from __future__ import annotations

import pytest

from textinsight.preprocessing import (
    TextValidationError,
    get_preprocessing_summary,
    normalize_whitespace,
    tokenize_words,
)


def test_tokenize_normal_text_case_insensitive() -> None:
    tokens = tokenize_words("Python transforms Data into actionable data insights.")
    assert tokens == [
        "python",
        "transforms",
        "data",
        "into",
        "actionable",
        "data",
        "insights",
    ]


def test_tokenize_empty_and_whitespace_string() -> None:
    assert tokenize_words("") == []
    assert tokenize_words("   \n\t  ") == []


def test_tokenize_single_word() -> None:
    assert tokenize_words("Analytics") == ["analytics"]


def test_tokenize_punctuation_and_contractions() -> None:
    text = "Wait—don't stop! Isn't \"TextInsight\" fast, accurate, and clear?"
    tokens = tokenize_words(text)
    assert tokens == [
        "wait",
        "don't",
        "stop",
        "isn't",
        "textinsight",
        "fast",
        "accurate",
        "and",
        "clear",
    ]


def test_tokenize_numbers_and_special_characters() -> None:
    text = "Release 2026: 100% ready @dev #NLP $500!!!"
    tokens = tokenize_words(text)
    assert tokens == ["release", "ready", "dev", "nlp"]


def test_tokenize_stopword_filtering() -> None:
    text = "The quick fox is in the forest"
    tokens = tokenize_words(text, remove_stopwords=True)
    assert tokens == ["quick", "fox", "forest"]


def test_normalize_whitespace_collapses_spaces_and_lines() -> None:
    raw = "  Hello    world \r\n\r\n\r\n  Second\t\tparagraph   "
    assert normalize_whitespace(raw) == "Hello world\n\nSecond paragraph"


def test_preprocessing_summary_counts() -> None:
    summary = get_preprocessing_summary("The AI 2026! AI is fast.")
    assert summary["raw_token_count"] == 6
    assert summary["cleaned_token_count"] == 5
    assert summary["filtered_token_count"] == 3
    assert summary["stopwords_removed_count"] == 2


def test_tokenize_rejects_non_string() -> None:
    with pytest.raises(TextValidationError):
        tokenize_words(None)  # type: ignore[arg-type]
