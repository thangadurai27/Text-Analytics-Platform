"""High-level text analysis and document comparison engine."""

from __future__ import annotations

from collections import Counter
from typing import Any

from textinsight.config import DEFAULT_WORDS_PER_MINUTE
from textinsight.preprocessing import (
    TextValidationError,
    get_preprocessing_summary,
    tokenize_words,
    validate_text,
)
from textinsight.statistics import (
    calculate_average_word_length,
    calculate_lexical_diversity,
    count_characters,
    count_paragraphs,
    count_sentences,
    count_unique_words,
    count_words,
    estimate_reading_time,
    get_character_distribution,
    get_longest_and_shortest_words,
    get_paragraph_stats,
    get_sentence_length_distribution,
    get_word_frequency_records,
    get_word_length_distribution,
)


def analyze_text(
    text: str,
    top_n: int = 10,
    remove_stopwords: bool = False,
    wpm: int = DEFAULT_WORDS_PER_MINUTE,
) -> dict[str, Any]:
    """Run a comprehensive statistical and lexical analysis on input text.

    Args:
        text: Input string to analyze. Must contain non-whitespace characters.
        top_n: Maximum number of frequent words to return.
        remove_stopwords: Whether to exclude common English stopwords from
            the primary `top_words` list.
        wpm: Reading speed in words per minute used for reading time estimate.

    Returns:
        Dictionary containing core metrics, distributions, top word frequencies,
        and preprocessing statistics.

    Raises:
        TextValidationError: If input text is invalid or top_n is not positive.
    """
    validate_text(text, allow_empty=False)

    if top_n <= 0:
        raise TextValidationError("The top_n parameter must be a positive integer.")

    char_counts = count_characters(text)
    total_words = count_words(text, remove_stopwords=False)
    unique_words = count_unique_words(text, remove_stopwords=False)
    unique_filtered = count_unique_words(text, remove_stopwords=True)
    longest_word, shortest_word = get_longest_and_shortest_words(text)
    reading_time = estimate_reading_time(text, wpm=wpm)
    lexical_diversity = calculate_lexical_diversity(text)
    sentence_lengths = get_sentence_length_distribution(text)

    avg_sentence_length = (
        round(sum(sentence_lengths) / len(sentence_lengths), 2)
        if sentence_lengths
        else 0.0
    )

    return {
        "total_words": total_words,
        "unique_words": unique_words,
        "unique_words_filtered": unique_filtered,
        "total_characters": char_counts["total"],
        "characters_excluding_spaces": char_counts["excluding_spaces"],
        "total_sentences": count_sentences(text),
        "total_paragraphs": count_paragraphs(text),
        "average_word_length": calculate_average_word_length(text),
        "average_sentence_length": avg_sentence_length,
        "longest_word": longest_word,
        "shortest_word": shortest_word,
        "lexical_diversity": lexical_diversity,
        "lexical_diversity_pct": round(lexical_diversity * 100, 2),
        "reading_time_minutes": reading_time["minutes"],
        "reading_time_seconds": reading_time["seconds"],
        "reading_time_total_minutes": reading_time["total_minutes"],
        "reading_time_label": reading_time["label"],
        "stopwords_filtered": remove_stopwords,
        "top_words": get_word_frequency_records(
            text, limit=top_n, remove_stopwords=remove_stopwords
        ),
        "top_words_all": get_word_frequency_records(
            text, limit=top_n, remove_stopwords=False
        ),
        "top_words_filtered": get_word_frequency_records(
            text, limit=top_n, remove_stopwords=True
        ),
        "word_length_distribution": get_word_length_distribution(text),
        "character_distribution": get_character_distribution(text),
        "sentence_lengths": sentence_lengths,
        "paragraph_stats": get_paragraph_stats(text),
        "preprocessing_summary": get_preprocessing_summary(text),
    }


def compare_documents(
    text1: str,
    text2: str,
    remove_stopwords: bool = True,
    top_n: int = 15,
) -> dict[str, Any]:
    """Compare two text documents across vocabulary, metrics, and word frequencies.

    Args:
        text1: First document text.
        text2: Second document text.
        remove_stopwords: Exclude common English stopwords when comparing vocabulary
            and word frequency differences.
        top_n: Maximum number of words to include in the frequency comparison table.

    Returns:
        Structured comparison dictionary suitable for dashboards and reports.

    Raises:
        TextValidationError: If either document is empty or invalid.
    """
    validate_text(text1, allow_empty=False)
    validate_text(text2, allow_empty=False)

    if top_n <= 0:
        raise TextValidationError("The top_n parameter must be a positive integer.")

    analysis1 = analyze_text(text1, top_n=top_n, remove_stopwords=remove_stopwords)
    analysis2 = analyze_text(text2, top_n=top_n, remove_stopwords=remove_stopwords)

    tokens1 = tokenize_words(text1, lowercase=True, remove_stopwords=remove_stopwords)
    tokens2 = tokenize_words(text2, lowercase=True, remove_stopwords=remove_stopwords)

    set1 = set(tokens1)
    set2 = set(tokens2)

    common_words = sorted(set1 & set2)
    unique_to_doc1 = sorted(set1 - set2)
    unique_to_doc2 = sorted(set2 - set1)
    union_words = set1 | set2
    jaccard_similarity = (
        round(len(common_words) / len(union_words), 4) if union_words else 0.0
    )

    counts1 = Counter(tokens1)
    counts2 = Counter(tokens2)
    combined_counts = counts1 + counts2

    sorted_shared_vocab = sorted(
        combined_counts.items(),
        key=lambda item: (-item[1], item[0]),
    )[:top_n]

    frequency_comparison = [
        {
            "word": word,
            "doc1_count": counts1.get(word, 0),
            "doc2_count": counts2.get(word, 0),
            "difference": counts1.get(word, 0) - counts2.get(word, 0),
            "total_count": total_count,
        }
        for word, total_count in sorted_shared_vocab
    ]

    return {
        "doc1": {
            "total_words": analysis1["total_words"],
            "unique_words": analysis1["unique_words"],
            "total_characters": analysis1["total_characters"],
            "total_sentences": analysis1["total_sentences"],
            "total_paragraphs": analysis1["total_paragraphs"],
            "average_word_length": analysis1["average_word_length"],
            "lexical_diversity": analysis1["lexical_diversity"],
            "lexical_diversity_pct": analysis1["lexical_diversity_pct"],
            "reading_time_label": analysis1["reading_time_label"],
        },
        "doc2": {
            "total_words": analysis2["total_words"],
            "unique_words": analysis2["unique_words"],
            "total_characters": analysis2["total_characters"],
            "total_sentences": analysis2["total_sentences"],
            "total_paragraphs": analysis2["total_paragraphs"],
            "average_word_length": analysis2["average_word_length"],
            "lexical_diversity": analysis2["lexical_diversity"],
            "lexical_diversity_pct": analysis2["lexical_diversity_pct"],
            "reading_time_label": analysis2["reading_time_label"],
        },
        "stopwords_filtered": remove_stopwords,
        "common_words": common_words,
        "common_word_count": len(common_words),
        "unique_to_doc1": unique_to_doc1,
        "unique_to_doc1_count": len(unique_to_doc1),
        "unique_to_doc2": unique_to_doc2,
        "unique_to_doc2_count": len(unique_to_doc2),
        "jaccard_similarity": jaccard_similarity,
        "jaccard_similarity_pct": round(jaccard_similarity * 100, 2),
        "frequency_comparison": frequency_comparison,
    }
