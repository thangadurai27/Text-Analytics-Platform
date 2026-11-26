"""Tests for high-level analyzer, document comparison, and report generation."""

from __future__ import annotations

import json

import pytest

from textinsight.analyzer import analyze_text, compare_documents
from textinsight.preprocessing import TextValidationError
from textinsight.report_generator import (
    generate_csv_report,
    generate_json_report,
    generate_report,
)


def test_analyze_text_full_pipeline() -> None:
    sample = (
        "Machine learning models process language data efficiently. "
        "Clean data improves model accuracy.\n\n"
        "Automated analytics save engineering teams time."
    )
    result = analyze_text(sample, top_n=5, remove_stopwords=True)

    assert result["total_words"] == 18
    assert result["total_sentences"] == 3
    assert result["total_paragraphs"] == 2
    assert result["top_words"][0]["word"] == "data"
    assert result["top_words"][0]["count"] == 2
    assert 0.0 < result["lexical_diversity"] <= 1.0
    assert result["reading_time_label"] == "1 minute"


def test_analyze_text_rejects_empty_string() -> None:
    with pytest.raises(TextValidationError):
        analyze_text("")


def test_document_comparison_metrics_and_similarity() -> None:
    doc1 = "Python analytics engine processes text data fast."
    doc2 = "Python engine visualizes text metrics clearly."

    cmp_result = compare_documents(doc1, doc2, remove_stopwords=True, top_n=10)

    # Common filtered words: python, engine, text (3)
    # Unique to doc1: analytics, processes, data, fast (4)
    # Unique to doc2: visualizes, metrics, clearly (3)
    # Union = 10 -> Jaccard = 0.3
    assert cmp_result["common_words"] == ["engine", "python", "text"]
    assert cmp_result["common_word_count"] == 3
    assert cmp_result["unique_to_doc1"] == ["analytics", "data", "fast", "processes"]
    assert cmp_result["unique_to_doc2"] == ["clearly", "metrics", "visualizes"]
    assert cmp_result["jaccard_similarity"] == 0.3


def test_report_generators_produce_valid_outputs() -> None:
    analysis = analyze_text("Alpha beta alpha gamma. Second sentence!", top_n=3)

    txt_report = generate_report(analysis)
    assert "TEXTINSIGHT PRO" in txt_report
    assert "Total Words: 6" in txt_report
    assert "1. alpha — 2" in txt_report

    json_report = generate_json_report(analysis)
    parsed = json.loads(json_report)
    assert parsed["total_words"] == 6

    csv_report = generate_csv_report(analysis)
    assert "Section,Metric,Value" in csv_report
    assert "Summary,Total Words,6" in csv_report
    assert "1,alpha,2," in csv_report
