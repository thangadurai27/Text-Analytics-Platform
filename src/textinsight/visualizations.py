"""Interactive Plotly visualization builders for TextInsight Pro."""

from __future__ import annotations

from typing import Any

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

_COLOR_PALETTE = [
    "#8B5CF6",
    "#6366F1",
    "#38BDF8",
    "#A78BFA",
    "#818CF8",
    "#2DD4BF",
]

_LAYOUT_DEFAULTS = {
    "paper_bgcolor": "rgba(0,0,0,0)",
    "plot_bgcolor": "rgba(15, 23, 42, 0.55)",
    "font": {"color": "#E2E8F0", "family": "Inter, Segoe UI, sans-serif", "size": 12},
    "margin": {"l": 20, "r": 20, "t": 48, "b": 24},
    "xaxis": {
        "gridcolor": "rgba(148, 163, 184, 0.14)",
        "zerolinecolor": "rgba(148, 163, 184, 0.2)",
    },
    "yaxis": {
        "gridcolor": "rgba(148, 163, 184, 0.14)",
        "zerolinecolor": "rgba(148, 163, 184, 0.2)",
    },
}


def _apply_theme(fig: go.Figure, title: str, height: int = 380) -> go.Figure:
    """Apply consistent dark navy and purple SaaS styling to a Plotly figure."""
    fig.update_layout(
        **_LAYOUT_DEFAULTS,
        title={"text": title, "font": {"size": 16, "color": "#F8FAFC"}, "x": 0.01},
        height=height,
        hoverlabel={
            "bgcolor": "#1E1B4B",
            "font_color": "#F8FAFC",
            "bordercolor": "#8B5CF6",
        },
    )
    return fig


def create_word_frequency_chart(
    top_words: list[dict[str, Any]],
    title: str = "Most Frequent Words",
) -> go.Figure:
    """Build a horizontal interactive bar chart for top word frequencies."""
    if not top_words:
        fig = go.Figure()
        return _apply_theme(fig, title)

    df = pd.DataFrame(top_words).iloc[::-1]
    fig = px.bar(
        df,
        x="count",
        y="word",
        orientation="h",
        text="count",
        color="count",
        color_continuous_scale=["#4F46E5", "#8B5CF6", "#38BDF8"],
        custom_data=["percentage"],
    )
    fig.update_traces(
        textposition="outside",
        hovertemplate="<b>%{y}</b><br>Count: %{x}<br>Share: %{customdata[0]}%<extra></extra>",
        marker_line_width=0,
    )
    fig.update_layout(
        coloraxis_showscale=False,
        xaxis_title="Occurrences",
        yaxis_title="",
    )
    return _apply_theme(fig, title, height=max(340, 28 * len(top_words) + 110))


def create_word_length_chart(word_length_dist: dict[int, int]) -> go.Figure:
    """Build a bar chart showing word length distribution."""
    if not word_length_dist:
        return _apply_theme(go.Figure(), "Word Length Distribution")

    df = pd.DataFrame(
        [
            {"length": f"{length} chars", "length_num": length, "count": count}
            for length, count in sorted(word_length_dist.items())
        ]
    )
    fig = px.bar(
        df,
        x="length",
        y="count",
        text="count",
        color_discrete_sequence=["#8B5CF6"],
    )
    fig.update_traces(
        textposition="outside",
        hovertemplate="Length: %{x}<br>Words: %{y}<extra></extra>",
    )
    fig.update_layout(xaxis_title="Word Length", yaxis_title="Number of Words")
    return _apply_theme(fig, "Word Length Distribution")


def create_character_distribution_chart(char_dist: dict[str, int]) -> go.Figure:
    """Build a donut chart displaying character composition."""
    filtered = {k: v for k, v in char_dist.items() if v > 0}
    if not filtered:
        return _apply_theme(go.Figure(), "Character Composition")

    fig = go.Figure(
        data=[
            go.Pie(
                labels=list(filtered.keys()),
                values=list(filtered.values()),
                hole=0.52,
                marker={
                    "colors": _COLOR_PALETTE[: len(filtered)],
                    "line": {"color": "#0B1120", "width": 2},
                },
                textinfo="label+percent",
                hovertemplate="<b>%{label}</b><br>Count: %{value:,}<br>Share: %{percent}<extra></extra>",
            )
        ]
    )
    fig.update_layout(showlegend=True, legend={"orientation": "h", "y": -0.12})
    return _apply_theme(fig, "Character Composition")


def create_sentence_length_chart(sentence_lengths: list[int]) -> go.Figure:
    """Build a bar/line chart of words per sentence across the document."""
    if not sentence_lengths:
        return _apply_theme(go.Figure(), "Sentence Length Profile")

    df = pd.DataFrame(
        [
            {"sentence": f"S{idx}", "words": length}
            for idx, length in enumerate(sentence_lengths, start=1)
        ]
    )
    fig = px.bar(
        df,
        x="sentence",
        y="words",
        color="words",
        color_continuous_scale=["#6366F1", "#A78BFA", "#38BDF8"],
    )
    fig.update_traces(
        hovertemplate="Sentence %{x}<br>Words: %{y}<extra></extra>",
    )
    fig.update_layout(
        coloraxis_showscale=False,
        xaxis_title="Sentence Sequence",
        yaxis_title="Words per Sentence",
    )
    return _apply_theme(fig, "Sentence Length Analysis")


def create_paragraph_chart(paragraph_stats: list[dict[str, Any]]) -> go.Figure:
    """Build a grouped chart comparing word and sentence counts per paragraph."""
    if not paragraph_stats:
        return _apply_theme(go.Figure(), "Paragraph Breakdown")

    df = pd.DataFrame(paragraph_stats)
    df["label"] = df["paragraph"].apply(lambda idx: f"P{idx}")

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            name="Words",
            x=df["label"],
            y=df["words"],
            marker_color="#8B5CF6",
        )
    )
    fig.add_trace(
        go.Bar(
            name="Sentences",
            x=df["label"],
            y=df["sentences"],
            marker_color="#38BDF8",
        )
    )
    fig.update_layout(
        barmode="group",
        xaxis_title="Paragraph",
        yaxis_title="Count",
        legend={"orientation": "h", "y": 1.08, "x": 0.75},
    )
    return _apply_theme(fig, "Paragraph Size & Structure")


def create_comparison_metrics_chart(
    comparison: dict[str, Any],
    doc1_label: str = "Document A",
    doc2_label: str = "Document B",
) -> go.Figure:
    """Compare core structural metrics between two documents."""
    d1 = comparison["doc1"]
    d2 = comparison["doc2"]

    metrics = ["Total Words", "Unique Words", "Sentences", "Paragraphs"]
    doc1_vals = [
        d1["total_words"],
        d1["unique_words"],
        d1["total_sentences"],
        d1["total_paragraphs"],
    ]
    doc2_vals = [
        d2["total_words"],
        d2["unique_words"],
        d2["total_sentences"],
        d2["total_paragraphs"],
    ]

    fig = go.Figure()
    fig.add_trace(
        go.Bar(name=doc1_label, x=metrics, y=doc1_vals, marker_color="#8B5CF6")
    )
    fig.add_trace(
        go.Bar(name=doc2_label, x=metrics, y=doc2_vals, marker_color="#38BDF8")
    )
    fig.update_layout(
        barmode="group",
        xaxis_title="Metric",
        yaxis_title="Count",
        legend={"orientation": "h", "y": 1.08, "x": 0.65},
    )
    return _apply_theme(fig, "Structural Comparison")


def create_comparison_frequency_chart(
    comparison: dict[str, Any],
    doc1_label: str = "Document A",
    doc2_label: str = "Document B",
) -> go.Figure:
    """Compare top shared vocabulary frequencies between two documents."""
    records = comparison.get("frequency_comparison", [])
    if not records:
        return _apply_theme(go.Figure(), "Word Frequency Comparison")

    df = pd.DataFrame(records)
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            name=doc1_label,
            x=df["word"],
            y=df["doc1_count"],
            marker_color="#8B5CF6",
        )
    )
    fig.add_trace(
        go.Bar(
            name=doc2_label,
            x=df["word"],
            y=df["doc2_count"],
            marker_color="#38BDF8",
        )
    )
    fig.update_layout(
        barmode="group",
        xaxis_title="Term",
        yaxis_title="Occurrences",
        legend={"orientation": "h", "y": 1.08, "x": 0.65},
    )
    return _apply_theme(fig, "Top Vocabulary Frequency Comparison", height=400)
