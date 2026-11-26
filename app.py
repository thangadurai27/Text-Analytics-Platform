"""Streamlit web application for TextInsight Pro."""

from __future__ import annotations

import base64
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

import pandas as pd
import streamlit as st

_SRC_DIR = Path(__file__).resolve().parent / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from textinsight.analyzer import analyze_text, compare_documents
from textinsight.authentication import (
    PUBLIC_DEMO_USERNAME,
    load_auth_config,
    verify_credentials,
)
from textinsight.config import (
    APP_NAME,
    APP_TAGLINE,
    get_assets_dir,
    list_sample_datasets,
    load_settings,
)
from textinsight.preprocessing import (
    TextValidationError,
    decode_text_bytes,
    read_text_file,
)
from textinsight.report_generator import (
    generate_csv_report,
    generate_json_report,
    generate_report,
)
from textinsight.visualizations import (
    create_character_distribution_chart,
    create_comparison_frequency_chart,
    create_comparison_metrics_chart,
    create_paragraph_chart,
    create_sentence_length_chart,
    create_word_frequency_chart,
    create_word_length_chart,
)

st.set_page_config(
    page_title=APP_NAME,
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)


def _get_secrets_mapping() -> dict[str, object] | None:
    """Safely read Streamlit secrets when available."""
    try:
        return dict(st.secrets)
    except (AttributeError, FileNotFoundError, RuntimeError, TypeError):
        return None


def _inject_styles() -> None:
    """Apply dark navy and purple SaaS styling."""
    st.markdown(
        """
        <style>
        .stApp {
            background: radial-gradient(circle at top right, #1e1b4b 0%, #0b1120 48%, #070b14 100%);
        }
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #0f172a 0%, #131c31 100%);
            border-right: 1px solid rgba(139, 92, 246, 0.22);
        }
        .ti-hero {
            background: linear-gradient(135deg, rgba(49, 46, 129, 0.65) 0%, rgba(19, 28, 49, 0.92) 100%);
            border: 1px solid rgba(139, 92, 246, 0.35);
            border-radius: 16px;
            padding: 1.75rem 2rem;
            margin-bottom: 1.25rem;
        }
        .ti-hero h1 {
            margin: 0;
            font-size: 2.1rem;
            font-weight: 700;
            color: #F8FAFC;
            letter-spacing: -0.02em;
        }
        .ti-hero p {
            margin: 0.45rem 0 0 0;
            color: #CBD5E1;
            font-size: 1.02rem;
        }
        .ti-card {
            background: rgba(19, 28, 49, 0.85);
            border: 1px solid rgba(139, 92, 246, 0.24);
            border-radius: 12px;
            padding: 1.1rem 1.25rem;
            margin-bottom: 0.9rem;
        }
        .ti-card h4 {
            margin: 0 0 0.35rem 0;
            color: #E2E8F0;
            font-size: 1rem;
        }
        .ti-card p {
            margin: 0;
            color: #94A3B8;
            font-size: 0.9rem;
            line-height: 1.45;
        }
        .ti-badge {
            display: inline-block;
            padding: 0.2rem 0.65rem;
            border-radius: 999px;
            background: rgba(139, 92, 246, 0.2);
            border: 1px solid rgba(167, 139, 250, 0.4);
            color: #DDD6FE;
            font-size: 0.78rem;
            font-weight: 600;
            margin-bottom: 0.5rem;
        }
        [data-testid="stMetric"] {
            background: rgba(19, 28, 49, 0.88);
            border: 1px solid rgba(99, 102, 241, 0.28);
            border-radius: 12px;
            padding: 0.85rem 1rem;
        }
        [data-testid="stMetricLabel"] {
            color: #94A3B8;
            font-size: 0.85rem;
        }
        [data-testid="stMetricValue"] {
            color: #F8FAFC;
            font-weight: 700;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _logo_data_uri() -> str | None:
    """Return a base64 SVG data URI for the bundled application logo."""
    logo_path = get_assets_dir() / "logo.svg"
    if not logo_path.is_file():
        return None
    encoded = base64.b64encode(logo_path.read_bytes()).decode("ascii")
    return f"data:image/svg+xml;base64,{encoded}"


def _load_sample_text(title: str) -> str:
    """Read a bundled sample dataset by its display title."""
    datasets = list_sample_datasets()
    if title not in datasets:
        raise TextValidationError(f"Unknown sample dataset: '{title}'.")
    return read_text_file(datasets[title]["path"])


def _record_analysis(text: str, source_name: str, analysis: dict[str, Any]) -> None:
    """Store the active analysis and append a session history entry."""
    st.session_state["active_text"] = text
    st.session_state["active_source"] = source_name
    st.session_state["active_analysis"] = analysis

    history: list[dict[str, Any]] = st.session_state.setdefault("analysis_history", [])
    history.insert(
        0,
        {
            "Timestamp": datetime.now().strftime("%H:%M:%S"),
            "Source": source_name,
            "Words": analysis["total_words"],
            "Unique Words": analysis["unique_words"],
            "Sentences": analysis["total_sentences"],
            "Lexical Diversity": f"{analysis['lexical_diversity_pct']}%",
            "Reading Time": analysis["reading_time_label"],
        },
    )
    st.session_state["analysis_history"] = history[:10]


def _init_session_state(auth_enabled: bool) -> None:
    """Initialize required Streamlit session keys once."""
    if "authenticated" not in st.session_state:
        st.session_state["authenticated"] = not auth_enabled
    if "auth_username" not in st.session_state:
        st.session_state["auth_username"] = "public-user" if not auth_enabled else ""
    if "nav_page" not in st.session_state:
        st.session_state["nav_page"] = "Main Dashboard"
    if "show_login_panel" not in st.session_state:
        st.session_state["show_login_panel"] = False
    if "analysis_history" not in st.session_state:
        st.session_state["analysis_history"] = []

    if "active_analysis" not in st.session_state:
        datasets = list_sample_datasets()
        default_title = next(iter(datasets))
        try:
            sample_text = _load_sample_text(default_title)
            analysis = analyze_text(sample_text, top_n=10, remove_stopwords=True)
            _record_analysis(sample_text, f"{default_title} (Sample)", analysis)
        except (FileNotFoundError, TextValidationError, OSError):
            st.session_state["active_text"] = ""
            st.session_state["active_source"] = "None"
            st.session_state["active_analysis"] = None


def _render_brand_banner(subtitle: str) -> None:
    """Render the top hero banner with logo and title."""
    logo_uri = _logo_data_uri()
    logo_html = (
        f'<img src="{logo_uri}" width="52" height="52" alt="TextInsight Pro Logo" '
        f'style="border-radius:12px;flex-shrink:0;" />'
        if logo_uri
        else ""
    )
    st.markdown(
        f"""
        <div class="ti-hero">
            <div style="display:flex;align-items:center;gap:1rem;">
                {logo_html}
                <div>
                    <span class="ti-badge">NLP &amp; STATISTICAL ANALYTICS</span>
                    <h1>{APP_NAME}</h1>
                    <p>{subtitle}</p>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_landing_and_login(secrets: dict[str, object] | None) -> None:
    """Render the public Welcome / Landing page and Demo Authentication flow."""
    _render_brand_banner(APP_TAGLINE)

    cta_col1, cta_col2, _cta_col3 = st.columns([1.2, 1.2, 3.6])
    with cta_col1:
        if st.button("Explore Demo", type="primary", use_container_width=True):
            st.session_state["authenticated"] = True
            st.session_state["auth_username"] = PUBLIC_DEMO_USERNAME
            st.session_state["nav_page"] = "Main Dashboard"
            st.rerun()
    with cta_col2:
        if st.button("Sign In with Credentials", use_container_width=True):
            st.session_state["show_login_panel"] = True

    if st.session_state.get("show_login_panel"):
        st.info("Use the Demo Evaluator Login form on the right with username `demo` and password `TextInsight@2026`.")

    st.markdown("### Platform Capabilities")
    feat_cols = st.columns(4)
    features = [
        (
            "Instant Text Metrics",
            "Compute word counts, lexical diversity, sentence profiles, and reading time in milliseconds.",
        ),
        (
            "Interactive Visuals",
            "Inspect word frequencies, character composition, and sentence lengths with Plotly charts.",
        ),
        (
            "Document Comparison",
            "Compare vocabulary overlap, Jaccard similarity, and term differences across two documents.",
        ),
        (
            "Multi-Format Reports",
            "Export structured analytics in CSV, JSON, and plain-text formats with one click.",
        ),
    ]
    for col, (title, desc) in zip(feat_cols, features):
        with col:
            st.markdown(
                f'<div class="ti-card"><h4>{title}</h4><p>{desc}</p></div>',
                unsafe_allow_html=True,
            )

    left_col, right_col = st.columns([1.25, 1.0], gap="large")

    with left_col:
        st.markdown("### How It Works")
        st.markdown(
            """
            <div class="ti-card">
                <h4>1. Provide or Select Text</h4>
                <p>Paste raw text, upload a UTF-8 <code>.txt</code> file, or choose one of four bundled domain datasets.</p>
            </div>
            <div class="ti-card">
                <h4>2. Clean &amp; Analyze</h4>
                <p>The shared Python NLP engine normalizes whitespace, filters punctuation and optional stopwords, and computes all statistics.</p>
            </div>
            <div class="ti-card">
                <h4>3. Visualize &amp; Export</h4>
                <p>Explore interactive distributions, compare documents side-by-side, and download CSV, JSON, or TXT reports.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown("### Sample Analytics Preview")
        preview_analysis = st.session_state.get("active_analysis")
        if preview_analysis:
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Total Words", f"{preview_analysis['total_words']:,}")
            m2.metric("Unique Words", f"{preview_analysis['unique_words']:,}")
            m3.metric("Lexical Diversity", f"{preview_analysis['lexical_diversity_pct']}%")
            m4.metric("Reading Time", preview_analysis["reading_time_label"])

            st.plotly_chart(
                create_word_frequency_chart(
                    preview_analysis["top_words_filtered"][:6],
                    title="Preview: Top Terms (Technology & AI Sample)",
                ),
                use_container_width=True,
            )

    with right_col:
        st.markdown("### Demo Evaluator Login")
        auth_cfg = load_auth_config(secrets=secrets)
        if not auth_cfg.using_custom_credentials:
            st.info(
                "**Public Demo Credentials**\n\n"
                f"- **Username:** `{PUBLIC_DEMO_USERNAME}`\n"
                "- **Password:** `TextInsight@2026`"
            )
        else:
            st.info("Sign in with the credentials configured for this deployment.")

        with st.form("login_form", clear_on_submit=False):
            username = st.text_input("Username", placeholder="Enter username (e.g. demo)")
            password = st.text_input(
                "Password",
                type="password",
                placeholder="Enter password",
            )
            submitted = st.form_submit_button("Login", type="primary", use_container_width=True)

            if submitted:
                ok, message = verify_credentials(username, password, secrets=secrets)
                if ok:
                    st.session_state["authenticated"] = True
                    st.session_state["auth_username"] = username.strip()
                    st.session_state["nav_page"] = "Main Dashboard"
                    st.success(message)
                    st.rerun()
                else:
                    st.error(message)

        st.caption(
            "Security Note: Demo authentication provides lightweight session gating for public evaluation "
            "and is not enterprise-grade IAM. Credentials can be overridden via environment variables or "
            "Streamlit secrets, or disabled with `TEXTINSIGHT_AUTH_ENABLED=false`."
        )


def _render_metric_grid(analysis: dict[str, Any]) -> None:
    """Render the primary 8-card KPI grid."""
    row1 = st.columns(4)
    row1[0].metric("Total Words", f"{analysis['total_words']:,}")
    row1[1].metric("Unique Words", f"{analysis['unique_words']:,}")
    row1[2].metric("Total Characters", f"{analysis['total_characters']:,}")
    row1[3].metric("Total Sentences", f"{analysis['total_sentences']:,}")

    row2 = st.columns(4)
    row2[0].metric("Total Paragraphs", f"{analysis['total_paragraphs']:,}")
    row2[1].metric("Avg. Word Length", f"{analysis['average_word_length']} chars")
    row2[2].metric("Lexical Diversity", f"{analysis['lexical_diversity_pct']}%")
    row2[3].metric("Reading Time", analysis["reading_time_label"])


def _render_main_dashboard() -> None:
    """Render the Main Dashboard page."""
    _render_brand_banner("Executive overview of your active text analysis and session history.")

    analysis = st.session_state.get("active_analysis")
    active_source = st.session_state.get("active_source", "None")

    if not analysis:
        st.warning("No text analyzed yet. Use the Text Analyzer or Sample Datasets page to start.")
        return

    st.caption(f"Active Document: **{active_source}**")
    _render_metric_grid(analysis)

    st.markdown("---")
    filter_col, _ = st.columns([1.5, 3.5])
    with filter_col:
        exclude_stops = st.toggle(
            "Filter common English stopwords",
            value=True,
            key="dashboard_filter_stops",
        )

    top_records = (
        analysis["top_words_filtered"] if exclude_stops else analysis["top_words_all"]
    )

    chart_col, table_col = st.columns([1.5, 1.0], gap="large")
    with chart_col:
        st.plotly_chart(
            create_word_frequency_chart(
                top_records,
                title="Top Word Frequencies"
                + (" (Stopwords Excluded)" if exclude_stops else " (All Words)"),
            ),
            use_container_width=True,
        )
    with table_col:
        st.markdown("#### Most Frequently Used Words")
        if top_records:
            df_top = pd.DataFrame(top_records)
            df_top.index = range(1, len(df_top) + 1)
            df_top.columns = ["Word", "Count", "Share (%)"]
            st.dataframe(df_top, use_container_width=True, height=340)
        else:
            st.info("No words available after filtering.")

    st.markdown("### Text Structure & Distribution")
    viz_left, viz_right = st.columns(2, gap="large")
    with viz_left:
        st.plotly_chart(
            create_word_length_chart(analysis["word_length_distribution"]),
            use_container_width=True,
        )
    with viz_right:
        st.plotly_chart(
            create_character_distribution_chart(analysis["character_distribution"]),
            use_container_width=True,
        )

    st.markdown("### Sample Data Quick Access")
    datasets = list_sample_datasets()
    quick_cols = st.columns(len(datasets))
    for col, (title, meta) in zip(quick_cols, datasets.items()):
        with col:
            if st.button(f"Load: {meta['category']}", key=f"quick_{title}", use_container_width=True):
                try:
                    with st.spinner(f"Analyzing {title}..."):
                        sample_text = _load_sample_text(title)
                        new_analysis = analyze_text(sample_text, top_n=10, remove_stopwords=True)
                        _record_analysis(sample_text, f"{title} (Sample)", new_analysis)
                    st.success(f"Loaded and analyzed '{title}'.")
                    st.rerun()
                except (FileNotFoundError, TextValidationError, OSError) as exc:
                    st.error(f"Failed to load sample dataset: {exc}")

    st.markdown("### Recent Analysis History (Current Session)")
    history = st.session_state.get("analysis_history", [])
    if history:
        st.dataframe(pd.DataFrame(history), use_container_width=True, hide_index=True)
    else:
        st.info("Run an analysis to populate session history.")


def _render_text_analyzer(max_file_bytes: int) -> None:
    """Render the interactive Text Analyzer page."""
    _render_brand_banner("Paste text, upload a .txt file, or select a sample dataset for full statistical profiling.")

    input_mode = st.radio(
        "Choose Input Source",
        options=["Paste Text", "Upload .txt File", "Select Sample Dataset"],
        horizontal=True,
    )

    candidate_text = ""
    source_label = "Custom Input"
    input_error: str | None = None

    if input_mode == "Paste Text":
        candidate_text = st.text_area(
            "Enter or paste text to analyze",
            value=st.session_state.get("active_text", ""),
            height=220,
            placeholder="Paste an article, essay, report, or notes here...",
        )
        source_label = "Pasted Text"

    elif input_mode == "Upload .txt File":
        uploaded = st.file_uploader(
            "Upload a UTF-8 .txt file (max 5 MB)",
            type=None,
            help="Only plain-text .txt files encoded in UTF-8 are accepted.",
        )
        if uploaded is not None:
            try:
                candidate_text = decode_text_bytes(
                    uploaded.getvalue(),
                    filename=uploaded.name,
                    max_bytes=max_file_bytes,
                )
                source_label = f"Uploaded: {uploaded.name}"
                st.success(f"Validated '{uploaded.name}' ({len(candidate_text):,} characters).")
            except TextValidationError as exc:
                input_error = str(exc)
    else:
        datasets = list_sample_datasets()
        selected_title = st.selectbox("Choose a sample dataset", options=list(datasets.keys()))
        try:
            candidate_text = _load_sample_text(selected_title)
            source_label = f"{selected_title} (Sample)"
            with st.expander("Preview selected sample text", expanded=False):
                st.text(candidate_text)
        except (FileNotFoundError, TextValidationError) as exc:
            input_error = str(exc)

    opt_col1, opt_col2 = st.columns([1.2, 1.8])
    with opt_col1:
        top_n = st.slider("Top Frequent Words", min_value=5, max_value=25, value=10, step=1)
    with opt_col2:
        remove_stopwords = st.checkbox(
            "Exclude common English stopwords from top words",
            value=True,
        )

    analyze_clicked = st.button("Analyze Text", type="primary")

    if input_error:
        st.error(input_error)

    if analyze_clicked:
        if input_error:
            st.error("Please resolve the file validation issue before analyzing.")
        else:
            try:
                with st.spinner("Running statistical and lexical analysis..."):
                    result = analyze_text(
                        candidate_text,
                        top_n=top_n,
                        remove_stopwords=remove_stopwords,
                    )
                    _record_analysis(candidate_text, source_label, result)
                st.success(f"Analysis completed for '{source_label}'.")
            except TextValidationError as exc:
                st.error(f"Validation Error: {exc}")

    analysis = st.session_state.get("active_analysis")
    if analysis:
        st.markdown("---")
        st.markdown(f"### Analysis Results — {st.session_state.get('active_source', '')}")
        _render_metric_grid(analysis)

        extra_cols = st.columns(4)
        extra_cols[0].metric(
            "Characters (No Spaces)",
            f"{analysis['characters_excluding_spaces']:,}",
        )
        extra_cols[1].metric(
            "Longest Word",
            analysis["longest_word"] or "N/A",
        )
        extra_cols[2].metric(
            "Shortest Word",
            analysis["shortest_word"] or "N/A",
        )
        extra_cols[3].metric(
            "Avg. Sentence Length",
            f"{analysis['average_sentence_length']} words",
        )

        res_left, res_right = st.columns([1.4, 1.0], gap="large")
        with res_left:
            st.plotly_chart(
                create_word_frequency_chart(
                    analysis["top_words"],
                    title=f"Top {len(analysis['top_words'])} Words",
                ),
                use_container_width=True,
            )
        with res_right:
            st.markdown("#### Frequency Table")
            if analysis["top_words"]:
                df_words = pd.DataFrame(analysis["top_words"])
                df_words.index = range(1, len(df_words) + 1)
                df_words.columns = ["Word", "Count", "Share (%)"]
                st.dataframe(df_words, use_container_width=True)
            else:
                st.info("No words matched the current filtering criteria.")


def _render_advanced_analytics() -> None:
    """Render the Advanced Analytics page."""
    _render_brand_banner("Deep-dive vocabulary distributions, sentence cadence, paragraph structure, and preprocessing impact.")

    text = st.session_state.get("active_text", "")
    if not text.strip():
        st.warning("No active text found. Analyze a document or load a sample dataset first.")
        return

    ctrl1, ctrl2 = st.columns([1.2, 2.0])
    with ctrl1:
        top_limit = st.radio("Top Words Count", options=[10, 20], horizontal=True)
    with ctrl2:
        filter_stopwords = st.toggle(
            "Exclude common English stopwords (recommended)",
            value=True,
        )

    analysis = analyze_text(text, top_n=top_limit, remove_stopwords=filter_stopwords)

    st.plotly_chart(
        create_word_frequency_chart(
            analysis["top_words"],
            title=f"Top {top_limit} Frequent Words"
            + (" (Stopwords Filtered)" if filter_stopwords else " (Including Stopwords)"),
        ),
        use_container_width=True,
    )

    row1_left, row1_right = st.columns(2, gap="large")
    with row1_left:
        st.plotly_chart(
            create_word_length_chart(analysis["word_length_distribution"]),
            use_container_width=True,
        )
    with row1_right:
        st.plotly_chart(
            create_character_distribution_chart(analysis["character_distribution"]),
            use_container_width=True,
        )

    row2_left, row2_right = st.columns(2, gap="large")
    with row2_left:
        st.plotly_chart(
            create_sentence_length_chart(analysis["sentence_lengths"]),
            use_container_width=True,
        )
        if analysis["sentence_lengths"]:
            s_lens = analysis["sentence_lengths"]
            s_cols = st.columns(3)
            s_cols[0].metric("Shortest Sentence", f"{min(s_lens)} words")
            s_cols[1].metric("Average Sentence", f"{analysis['average_sentence_length']} words")
            s_cols[2].metric("Longest Sentence", f"{max(s_lens)} words")
    with row2_right:
        st.plotly_chart(
            create_paragraph_chart(analysis["paragraph_stats"]),
            use_container_width=True,
        )
        if analysis["paragraph_stats"]:
            df_para = pd.DataFrame(analysis["paragraph_stats"])
            df_para.columns = ["Paragraph #", "Words", "Sentences", "Characters"]
            st.dataframe(df_para, use_container_width=True, hide_index=True)

    st.markdown("### Preprocessing Comparison (Before vs. After Cleaning)")
    prep = analysis["preprocessing_summary"]
    p_cols = st.columns(5)
    p_cols[0].metric("Raw Characters", f"{prep['raw_character_count']:,}")
    p_cols[1].metric("Normalized Chars", f"{prep['normalized_character_count']:,}")
    p_cols[2].metric("Raw Split Tokens", f"{prep['raw_token_count']:,}")
    p_cols[3].metric("Cleaned Word Tokens", f"{prep['cleaned_token_count']:,}")
    p_cols[4].metric("Stopwords Removed", f"{prep['stopwords_removed_count']:,}")

    prev1, prev2, prev3 = st.columns(3)
    with prev1:
        st.markdown("**Before Cleaning (Raw Split)**")
        st.code(", ".join(prep["raw_preview"]) or "(none)", language="text")
    with prev2:
        st.markdown("**After Punctuation & Case Cleaning**")
        st.code(", ".join(prep["cleaned_preview"]) or "(none)", language="text")
    with prev3:
        st.markdown("**After Stopword Removal**")
        st.code(", ".join(prep["filtered_preview"]) or "(none)", language="text")


def _document_input_widget(label: str, key_prefix: str, default_sample_idx: int, max_file_bytes: int) -> tuple[str, str, str | None]:
    """Reusable input widget for Document Comparison."""
    st.markdown(f"#### {label}")
    mode = st.radio(
        f"{label} Source",
        options=["Sample Dataset", "Paste Text", "Upload .txt File"],
        horizontal=True,
        key=f"{key_prefix}_mode",
    )

    datasets = list_sample_datasets()
    dataset_names = list(datasets.keys())

    if mode == "Sample Dataset":
        selected = st.selectbox(
            f"Select dataset for {label}",
            options=dataset_names,
            index=min(default_sample_idx, len(dataset_names) - 1),
            key=f"{key_prefix}_sample",
        )
        text = _load_sample_text(selected)
        return text, selected, None

    if mode == "Paste Text":
        text = st.text_area(
            f"Paste text for {label}",
            height=180,
            key=f"{key_prefix}_paste",
            placeholder=f"Paste content for {label}...",
        )
        return text, label, None

    uploaded = st.file_uploader(
        f"Upload .txt for {label}",
        type=None,
        key=f"{key_prefix}_upload",
    )
    if uploaded is None:
        return "", label, None
    try:
        text = decode_text_bytes(
            uploaded.getvalue(),
            filename=uploaded.name,
            max_bytes=max_file_bytes,
        )
        return text, uploaded.name, None
    except TextValidationError as exc:
        return "", label, str(exc)


def _render_document_comparison(max_file_bytes: int) -> None:
    """Render the side-by-side Document Comparison page."""
    _render_brand_banner("Compare vocabulary richness, shared terminology, and frequency divergence across two documents.")

    col_a, col_b = st.columns(2, gap="large")
    with col_a:
        text_a, label_a, err_a = _document_input_widget("Document A", "cmp_a", 0, max_file_bytes)
    with col_b:
        text_b, label_b, err_b = _document_input_widget("Document B", "cmp_b", 1, max_file_bytes)

    filter_stops = st.toggle(
        "Exclude common English stopwords during vocabulary comparison",
        value=True,
        key="cmp_filter_stops",
    )

    if err_a:
        st.error(f"Document A Error: {err_a}")
    if err_b:
        st.error(f"Document B Error: {err_b}")

    if st.button("Compare Documents", type="primary"):
        if err_a or err_b:
            st.error("Please resolve file validation errors before comparing.")
        else:
            try:
                with st.spinner("Comparing documents..."):
                    comparison = compare_documents(
                        text_a,
                        text_b,
                        remove_stopwords=filter_stops,
                        top_n=15,
                    )
                st.session_state["last_comparison"] = {
                    "result": comparison,
                    "label_a": label_a,
                    "label_b": label_b,
                }
                st.success("Document comparison complete.")
            except TextValidationError as exc:
                st.error(f"Validation Error: {exc}")

    stored = st.session_state.get("last_comparison")
    if not stored:
        return

    comparison = stored["result"]
    name_a = stored["label_a"]
    name_b = stored["label_b"]

    st.markdown("---")
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Common Vocabulary", f"{comparison['common_word_count']:,} words")
    k2.metric("Unique to Doc A", f"{comparison['unique_to_doc1_count']:,} words")
    k3.metric("Unique to Doc B", f"{comparison['unique_to_doc2_count']:,} words")
    k4.metric("Jaccard Similarity", f"{comparison['jaccard_similarity_pct']}%")

    summary_df = pd.DataFrame(
        [
            {
                "Metric": "Total Words",
                name_a: comparison["doc1"]["total_words"],
                name_b: comparison["doc2"]["total_words"],
            },
            {
                "Metric": "Unique Words",
                name_a: comparison["doc1"]["unique_words"],
                name_b: comparison["doc2"]["unique_words"],
            },
            {
                "Metric": "Average Word Length",
                name_a: comparison["doc1"]["average_word_length"],
                name_b: comparison["doc2"]["average_word_length"],
            },
            {
                "Metric": "Lexical Diversity (%)",
                name_a: comparison["doc1"]["lexical_diversity_pct"],
                name_b: comparison["doc2"]["lexical_diversity_pct"],
            },
            {
                "Metric": "Sentences",
                name_a: comparison["doc1"]["total_sentences"],
                name_b: comparison["doc2"]["total_sentences"],
            },
            {
                "Metric": "Reading Time",
                name_a: comparison["doc1"]["reading_time_label"],
                name_b: comparison["doc2"]["reading_time_label"],
            },
        ]
    )
    st.dataframe(summary_df, use_container_width=True, hide_index=True)

    c1, c2 = st.columns(2, gap="large")
    with c1:
        st.plotly_chart(
            create_comparison_metrics_chart(comparison, name_a, name_b),
            use_container_width=True,
        )
    with c2:
        st.plotly_chart(
            create_comparison_frequency_chart(comparison, name_a, name_b),
            use_container_width=True,
        )

    st.markdown("### Word Frequency Differences")
    freq_df = pd.DataFrame(comparison["frequency_comparison"])
    if not freq_df.empty:
        freq_df.columns = ["Word", f"{name_a} Count", f"{name_b} Count", "Difference (A - B)", "Combined Total"]
        st.dataframe(freq_df, use_container_width=True, hide_index=True)

    w1, w2, w3 = st.columns(3)
    with w1, st.expander(f"Common Words ({comparison['common_word_count']})"):
        st.write(", ".join(comparison["common_words"][:60]) or "None")
    with w2, st.expander(f"Only in {name_a} ({comparison['unique_to_doc1_count']})"):
        st.write(", ".join(comparison["unique_to_doc1"][:60]) or "None")
    with w3, st.expander(f"Only in {name_b} ({comparison['unique_to_doc2_count']})"):
        st.write(", ".join(comparison["unique_to_doc2"][:60]) or "None")


def _render_sample_datasets() -> None:
    """Render the Sample Dataset Explorer page."""
    _render_brand_banner("Explore four original domain datasets and run instant analytics with one click.")

    datasets = list_sample_datasets()
    cols = st.columns(2, gap="large")

    for idx, (title, meta) in enumerate(datasets.items()):
        col = cols[idx % 2]
        with col:
            try:
                sample_text = _load_sample_text(title)
                quick_stats = analyze_text(sample_text, top_n=5, remove_stopwords=True)
                snippet = sample_text[:240].strip() + "..."
                st.markdown(
                    f"""
                    <div class="ti-card">
                        <span class="ti-badge">{meta['category']}</span>
                        <h4>{title}</h4>
                        <p>{meta['description']}</p>
                        <p style="margin-top:0.65rem;color:#CBD5E1;">
                            <b>Words:</b> {quick_stats['total_words']} &nbsp;|&nbsp;
                            <b>Sentences:</b> {quick_stats['total_sentences']} &nbsp;|&nbsp;
                            <b>Paragraphs:</b> {quick_stats['total_paragraphs']} &nbsp;|&nbsp;
                            <b>Read Time:</b> {quick_stats['reading_time_label']}
                        </p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                with st.expander("Preview text"):
                    st.write(snippet)
                if st.button(f"Analyze '{title}'", key=f"explore_{title}", type="primary", use_container_width=True):
                    with st.spinner(f"Analyzing {title}..."):
                        full_analysis = analyze_text(sample_text, top_n=10, remove_stopwords=True)
                        _record_analysis(sample_text, f"{title} (Sample)", full_analysis)
                    st.success(f"'{title}' is now active across Dashboard, Advanced Analytics, and Report Export.")
            except (FileNotFoundError, TextValidationError, OSError) as exc:
                st.error(f"Could not load '{title}': {exc}")


def _render_report_export() -> None:
    """Render the Report Export page for CSV, JSON, and TXT downloads."""
    _render_brand_banner("Download structured analysis reports in CSV, JSON, or plain-text format.")

    analysis = st.session_state.get("active_analysis")
    source_name = st.session_state.get("active_source", "textinsight")

    if not analysis:
        st.warning("No analysis available to export. Run an analysis first.")
        return

    st.info(f"Preparing exports for: **{source_name}** ({analysis['total_words']:,} words)")

    try:
        txt_content = generate_report(analysis)
        json_content = generate_json_report(analysis)
        csv_content = generate_csv_report(analysis)
    except (KeyError, TypeError, ValueError) as exc:
        st.error(f"Error generating export payloads: {exc}")
        return

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    d1, d2, d3 = st.columns(3)
    with d1:
        st.download_button(
            label="Download CSV Report",
            data=csv_content,
            file_name=f"textinsight_report_{stamp}.csv",
            mime="text/csv",
            type="primary",
            use_container_width=True,
        )
    with d2:
        st.download_button(
            label="Download JSON Report",
            data=json_content,
            file_name=f"textinsight_report_{stamp}.json",
            mime="application/json",
            type="primary",
            use_container_width=True,
        )
    with d3:
        st.download_button(
            label="Download TXT Summary",
            data=txt_content,
            file_name=f"textinsight_report_{stamp}.txt",
            mime="text/plain",
            type="primary",
            use_container_width=True,
        )

    st.markdown("### Report Preview")
    tab_txt, tab_json, tab_csv = st.tabs(["TXT Summary", "JSON Report", "CSV Report"])
    with tab_txt:
        st.code(txt_content, language="text")
    with tab_json:
        st.code(json_content, language="json")
    with tab_csv:
        st.code(csv_content, language="csv")


def main() -> None:
    """Entry point for the TextInsight Pro Streamlit application."""
    _inject_styles()
    secrets = _get_secrets_mapping()
    settings = load_settings(secrets=secrets)
    auth_cfg = load_auth_config(secrets=secrets)
    _init_session_state(auth_cfg.enabled)

    if auth_cfg.enabled and not st.session_state.get("authenticated", False):
        _render_landing_and_login(secrets=secrets)
        return

    with st.sidebar:
        logo_uri = _logo_data_uri()
        if logo_uri:
            st.markdown(
                f'<div style="display:flex;align-items:center;gap:0.75rem;margin-bottom:0.75rem;">'
                f'<img src="{logo_uri}" width="36" height="36" alt="Logo" />'
                f'<div><strong style="font-size:1.1rem;color:#F8FAFC;">{APP_NAME}</strong><br/>'
                f'<span style="font-size:0.78rem;color:#94A3B8;">Text Analytics Platform</span></div></div>',
                unsafe_allow_html=True,
            )
        else:
            st.title(APP_NAME)

        pages = [
            "Main Dashboard",
            "Text Analyzer",
            "Advanced Analytics",
            "Document Comparison",
            "Sample Datasets",
            "Report Export",
        ]
        selected_page = st.radio(
            "Navigation",
            options=pages,
            index=pages.index(st.session_state.get("nav_page", "Main Dashboard")),
        )
        st.session_state["nav_page"] = selected_page

        st.markdown("---")
        active_analysis = st.session_state.get("active_analysis")
        if active_analysis:
            st.caption("Active Document")
            st.markdown(
                f"**{st.session_state.get('active_source', 'N/A')}**\n\n"
                f"{active_analysis['total_words']:,} words · "
                f"{active_analysis['total_sentences']} sentences"
            )

        if auth_cfg.enabled:
            st.markdown("---")
            st.caption(f"Signed in as: `{st.session_state.get('auth_username', 'demo')}`")
            if st.button("Logout", use_container_width=True):
                st.session_state["authenticated"] = False
                st.session_state["auth_username"] = ""
                st.rerun()

    if selected_page == "Main Dashboard":
        _render_main_dashboard()
    elif selected_page == "Text Analyzer":
        _render_text_analyzer(settings.max_file_size_bytes)
    elif selected_page == "Advanced Analytics":
        _render_advanced_analytics()
    elif selected_page == "Document Comparison":
        _render_document_comparison(settings.max_file_size_bytes)
    elif selected_page == "Sample Datasets":
        _render_sample_datasets()
    elif selected_page == "Report Export":
        _render_report_export()


if __name__ == "__main__":
    main()
