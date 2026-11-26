"""Tests for core statistical text metrics."""

from __future__ import annotations

from textinsight.statistics import (
    calculate_average_word_length,
    calculate_lexical_diversity,
    count_characters,
    count_paragraphs,
    count_sentences,
    count_unique_words,
    count_words,
    estimate_reading_time,
    get_longest_and_shortest_words,
    get_top_words,
)


def test_repeated_words_and_frequency_ordering() -> None:
    text = "banana apple banana cherry apple banana date"
    assert count_words(text) == 7
    assert count_unique_words(text) == 4
    # Ties ("cherry", "date") break alphabetically ascending.
    assert get_top_words(text, limit=4) == [
        ("banana", 3),
        ("apple", 2),
        ("cherry", 1),
        ("date", 1),
    ]


def test_character_counts_with_and_without_spaces() -> None:
    text = "Hi there!\nNext line."
    counts = count_characters(text)
    assert counts["total"] == 20
    assert counts["excluding_spaces"] == 17


def test_multiple_spaces_and_multiple_paragraphs() -> None:
    text = (
        "First   paragraph has   two sentences. Here is the second!\n\n"
        "Second paragraph has one question?\n\n\n"
        "Third paragraph concludes."
    )
    assert count_paragraphs(text) == 3
    assert count_sentences(text) == 4
    assert count_words(text) == 17


def test_average_word_length_and_extremes() -> None:
    text = "AI builds intelligent systems"
    # lengths: 2, 6, 11, 7 -> sum 26 / 4 = 6.5
    assert calculate_average_word_length(text) == 6.5
    longest, shortest = get_longest_and_shortest_words(text)
    assert longest == "intelligent"
    assert shortest == "ai"


def test_lexical_diversity_and_reading_time() -> None:
    text = "data data model insight"
    # 3 unique / 4 total = 0.75
    assert calculate_lexical_diversity(text) == 0.75
    rt = estimate_reading_time(text, wpm=200)
    assert rt["minutes"] == 1
    assert rt["label"] == "1 minute"


def test_empty_string_statistics_return_zero() -> None:
    assert count_words("") == 0
    assert count_sentences("") == 0
    assert count_paragraphs("") == 0
    assert calculate_average_word_length("") == 0.0
    assert calculate_lexical_diversity("") == 0.0
    assert estimate_reading_time("")["minutes"] == 0
