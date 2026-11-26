# TextInsight Pro — Intelligent Text Analytics & Statistics Platform

**TextInsight Pro** is a modular, production-ready Python text analytics application featuring both an interactive **Streamlit SaaS web dashboard** and an independent **argparse command-line interface (CLI)** powered by a shared core NLP engine (`src/textinsight`).

---

## Features

- **Dual Execution Modes:** Full-featured Streamlit web platform (`app.py`) and standalone CLI (`main.py`) sharing identical core logic with zero code duplication.
- **Comprehensive Text Metrics:** Total words, unique words, total characters, characters excluding spaces, sentences, paragraphs, average word length, longest/shortest words, lexical diversity (Type-Token Ratio), and reading time estimation.
- **Interactive Plotly Visualizations:** Top word frequency bar charts, word length distribution, character composition donut chart, sentence length cadence, and paragraph breakdown.
- **Stopword Filtering & Preprocessing Inspection:** Built-in offline English stopword filtering with toggleable comparison of raw, cleaned, and filtered tokens.
- **Document Comparison:** Side-by-side comparison of two documents with Jaccard similarity, common vocabulary, unique terms per document, and word frequency deltas.
- **Sample Dataset Explorer:** Four original domain datasets bundled locally under `data/` (Technology & AI, Cybersecurity, Environmental Awareness, Education & Research).
- **Multi-Format Report Export:** Download complete reports in **CSV**, **JSON**, and **TXT** formats.
- **Input Validation & Error Handling:** Strict checks for empty input, missing files, unsupported extensions, invalid UTF-8 encoding, and oversized payloads.
- **Configurable Demo Authentication:** Session-based demo login supporting environment variables, Streamlit secrets, SHA-256 credential verification, and optional bypass for open deployments.

---

## Technology Stack

- **Language:** Python 3.11+ (tested on Python 3.13.11)
- **Web Framework:** Streamlit
- **Data Processing:** Pandas, NumPy
- **Visualizations:** Plotly
- **NLP Engine:** Pure-Python regex tokenization, statistical modeling, and curated stopword filtering (no paid APIs or external downloads required)
- **Configuration:** python-dotenv
- **Testing & Linting:** Pytest, Ruff

---

## Project Structure

```text
textinsight-pro/
│
├── app.py
├── main.py
├── env_check.py
├── requirements.txt
├── pytest.ini
├── runtime.txt
├── .env.example
├── .gitignore
├── README.md
├── AI_ASSIST_LOG.md
│
├── .streamlit/
│   └── config.toml
│
├── src/
│   └── textinsight/
│       ├── __init__.py
│       ├── analyzer.py
│       ├── authentication.py
│       ├── config.py
│       ├── preprocessing.py
│       ├── report_generator.py
│       ├── statistics.py
│       └── visualizations.py
│
├── tests/
│   ├── __init__.py
│   ├── test_analyzer.py
│   ├── test_cli.py
│   ├── test_preprocessing.py
│   ├── test_statistics.py
│   └── test_validation.py
│
├── data/
│   ├── sample_article.txt
│   ├── sample_cybersecurity.txt
│   ├── sample_environment.txt
│   └── sample_research.txt
│
├── assets/
│   └── logo.svg
│
└── docs/
    └── responsible_ai.md
```

---

## Prerequisites & Setup

### 1. Python Prerequisites
- Python **3.12 or newer** (tested on Python 3.13.11; required by pinned `numpy==2.5.5`)
- `pip` and `git`

### 2. Clone or Download the Repository

```bash
git clone <your-repository-url>
cd textinsight-pro
```

### 3. Create a Virtual Environment

```bash
python -m venv .venv
```

### 4. Activate the Virtual Environment

- **Windows PowerShell:**
  ```powershell
  .\.venv\Scripts\Activate.ps1
  ```
- **Windows Command Prompt (CMD):**
  ```cmd
  .venv\Scripts\activate.bat
  ```
- **Linux / macOS:**
  ```bash
  source .venv/bin/activate
  ```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Validate Environment

```bash
python env_check.py
```

---

## Usage

### Launch the Streamlit Web Application

```bash
streamlit run app.py
```

#### Public Demo Login Credentials
For evaluators and public demonstration:
- **Username:** `demo`
- **Password:** `TextInsight@2026`

> **Security Note:** Demo authentication provides lightweight session gating for public evaluation and is **not** enterprise-grade authentication. You can customize credentials via environment variables / Streamlit secrets (`TEXTINSIGHT_DEMO_USERNAME`, `TEXTINSIGHT_DEMO_PASSWORD_HASH`) or disable login with `TEXTINSIGHT_AUTH_ENABLED=false`.

### Run the Command-Line Interface (CLI)

Basic analysis:
```bash
python main.py data/sample_article.txt
```

Top 5 words excluding stopwords:
```bash
python main.py data/sample_article.txt --top 5 --no-stopwords
```

Top 10 words:
```bash
python main.py data/sample_article.txt --top 10
```

JSON output:
```bash
python main.py data/sample_article.txt --json
```

Save report to file:
```bash
python main.py data/sample_article.txt --output report.txt
```

### Sample CLI Output

Output from `python main.py data/sample_article.txt --top 5 --no-stopwords`:

```text
TEXTINSIGHT PRO — TEXT ANALYSIS REPORT

Total Words: 157
Unique Words: 125
Total Characters: 1288
Characters (Excluding Spaces): 1132
Total Sentences: 9
Total Paragraphs: 3
Average Word Length: 7.03
Longest Word: interpretability
Shortest Word: a
Lexical Diversity: 79.62% (0.7962)
Estimated Reading Time: 1 minute

Top 5 Words:
1. artificial — 4
2. data — 4
3. intelligence — 4
4. engineering — 2
5. human — 2
```

---

## Running Automated Tests & Linting

Run the full Pytest suite:
```bash
pytest
```

Run Ruff linter:
```bash
ruff check .
```

---

## Deployment on Streamlit Community Cloud

1. Push this repository to GitHub (verify `.env`, `.streamlit/secrets.toml`, `.venv/`, `__pycache__/`, and `.pytest_cache/` are excluded by `.gitignore`).
2. Ensure `data/` sample datasets, `assets/logo.svg`, `requirements.txt`, `runtime.txt`, `.streamlit/config.toml`, and `app.py` are committed.
3. Open [Streamlit Community Cloud](https://share.streamlit.io/) and click **New app**.
4. Select your GitHub repository and branch, and set **Main file path** to `app.py`.
5. *(Optional)* Add custom credentials or `TEXTINSIGHT_AUTH_ENABLED = "false"` under **Advanced settings -> Secrets**.
6. Click **Deploy** and verify the live app URL loads cleanly.

---

## Responsible AI Usage

Development followed strict responsible AI guidelines documented in [AI_ASSIST_LOG.md](AI_ASSIST_LOG.md) and [docs/responsible_ai.md](docs/responsible_ai.md):
- Never paste API keys, passwords, tokens, or PII into AI prompts.
- Review and test all AI-assisted code locally before committing.
- Verify pinned dependencies and enforce strict input validation.

---

## Limitations & Future Enhancements

- **Current Scope:** Optimized for English text and UTF-8 `.txt` files up to 5 MB.
- **Future Enhancements:** Multi-language stopword packs, PDF/DOCX ingestion, n-gram phrase extraction, and sentiment polarity scoring.
