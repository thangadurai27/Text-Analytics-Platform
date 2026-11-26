"""Report formatting and export utilities (TXT, JSON, CSV)."""

from __future__ import annotations

import csv
import io
import json
from pathlib import Path
from typing import Any


def generate_report(analysis: dict[str, Any]) -> str:
    """Format an analysis result dictionary into a readable plain-text report."""
    top_words = analysis.get("top_words", [])
    top_count = len(top_words)

    lines = [
        "TEXTINSIGHT PRO \u2014 TEXT ANALYSIS REPORT",
        "",
        f"Total Words: {analysis['total_words']}",
        f"Unique Words: {analysis['unique_words']}",
        f"Total Characters: {analysis['total_characters']}",
        f"Characters (Excluding Spaces): {analysis['characters_excluding_spaces']}",
        f"Total Sentences: {analysis['total_sentences']}",
        f"Total Paragraphs: {analysis['total_paragraphs']}",
        f"Average Word Length: {analysis['average_word_length']}",
        f"Longest Word: {analysis['longest_word'] or 'N/A'}",
        f"Shortest Word: {analysis['shortest_word'] or 'N/A'}",
        f"Lexical Diversity: {analysis['lexical_diversity_pct']}% ({analysis['lexical_diversity']})",
        f"Estimated Reading Time: {analysis['reading_time_label']}",
        "",
        f"Top {top_count} Words:" if top_count > 0 else "Top Words: None",
    ]

    for idx, item in enumerate(top_words, start=1):
        lines.append(f"{idx}. {item['word']} \u2014 {item['count']}")

    return "\n".join(lines)


def generate_json_report(analysis: dict[str, Any]) -> str:
    """Serialize an analysis result dictionary to formatted JSON."""
    return json.dumps(analysis, indent=2, ensure_ascii=False)


def generate_csv_report(analysis: dict[str, Any]) -> str:
    """Generate a structured CSV report with summary metrics and top word counts."""
    buffer = io.StringIO()
    writer = csv.writer(buffer)

    writer.writerow(["Section", "Metric", "Value"])
    summary_rows = [
        ("Summary", "Total Words", analysis["total_words"]),
        ("Summary", "Unique Words", analysis["unique_words"]),
        ("Summary", "Total Characters", analysis["total_characters"]),
        (
            "Summary",
            "Characters Excluding Spaces",
            analysis["characters_excluding_spaces"],
        ),
        ("Summary", "Total Sentences", analysis["total_sentences"]),
        ("Summary", "Total Paragraphs", analysis["total_paragraphs"]),
        ("Summary", "Average Word Length", analysis["average_word_length"]),
        ("Summary", "Longest Word", analysis["longest_word"]),
        ("Summary", "Shortest Word", analysis["shortest_word"]),
        ("Summary", "Lexical Diversity", analysis["lexical_diversity"]),
        ("Summary", "Lexical Diversity (%)", analysis["lexical_diversity_pct"]),
        ("Summary", "Estimated Reading Time", analysis["reading_time_label"]),
    ]
    writer.writerows(summary_rows)

    writer.writerow([])
    writer.writerow(["Rank", "Word", "Count", "Share (%)"])
    for idx, item in enumerate(analysis.get("top_words", []), start=1):
        writer.writerow([idx, item["word"], item["count"], item["percentage"]])

    return buffer.getvalue()


def save_report_to_file(content: str, output_path: str | Path) -> Path:
    """Write a generated report string to disk using UTF-8 encoding."""
    path = Path(output_path)
    if path.parent and not path.parent.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return path
