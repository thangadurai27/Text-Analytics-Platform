# AI Assistance Log — TextInsight Pro

This log documents how AI assistance was used during the design, implementation, and verification of **TextInsight Pro**, following responsible engineering practices.

---

## Prompt Log

### Prompt 1 — Designing the Modular Project Architecture
- **Prompt submitted:**
  > Design a modular Python package structure (`src/textinsight/`) that shares a single text-processing engine between an `argparse` CLI (`main.py`) and a Streamlit dashboard (`app.py`), with clear separation for preprocessing, statistics, report generation, visualizations, and configurable demo authentication.
- **What the AI generated:**
  Proposed a multi-module layout splitting `preprocessing.py`, `statistics.py`, `analyzer.py`, `report_generator.py`, `visualizations.py`, `authentication.py`, and `config.py`, plus a `tests/` directory and `data/` sample corpus.
- **What I modified or rejected:**
  Rejected importing `streamlit` inside `config.py` or `authentication.py`, and rejected relying on runtime `nltk.download("stopwords")` calls that fail in offline or sandboxed environments. Instead, I passed optional `secrets` mappings into `config.py`/`authentication.py` and embedded a curated offline English `STOPWORDS` set in `preprocessing.py`.
- **Why I made the modification:**
  Keeping `src/textinsight` independent of Streamlit allows the CLI and `pytest` suite to execute without UI side effects, and removing runtime corpus downloads guarantees deterministic offline behavior on Streamlit Community Cloud and local machines.
- **How I verified the generated code:**
  Verified `python main.py data/sample_article.txt` runs cleanly without importing Streamlit, and confirmed `env_check.py` reports all required packages and optional NLTK status accurately.

---

### Prompt 2 — Implementing the Core Text Analyzer and Edge-Case Handling
- **Prompt submitted:**
  > Implement `tokenize_words`, `count_sentences`, `count_paragraphs`, `calculate_lexical_diversity`, `estimate_reading_time`, `analyze_text`, and `compare_documents` with Python type hints, deterministic tie-breaking, and strict handling of punctuation, numbers, special characters, multiple spaces, and empty inputs.
- **What the AI generated:**
  Generated regex-based tokenization, sentence splitting on `[.!?]+`, paragraph splitting on blank lines, Type-Token Ratio lexical diversity, and a word frequency counter.
- **What I modified or rejected:**
  Modified `tokenize_words` to normalize curly apostrophes (`\u2018`, `\u2019`) before matching `[A-Za-z]+(?:'[A-Za-z]+)?` so contractions like `don’t` remain intact while standalone numbers and symbols are excluded from word length averages. Also added deterministic tie-breaking (`(-count, word)`) in `get_top_words` and explicit `TextValidationError` checks in `analyze_text` and `read_text_file` (size limit, `.txt` extension check, UTF-8 decoding).
- **Why I made the modification:**
  Default `Counter.most_common()` tie-ordering depends on insertion order, and raw whitespace splitting skews average word length when punctuation or numbers appear in input text.
- **How I verified the generated code:**
  Ran unit tests across normal articles, single-word strings, punctuation-heavy text, numbers/special characters, repeated spaces, multi-paragraph documents, empty strings, and invalid encodings.

---

### Prompt 3 — Creating Automated Tests and Improving Input Validation
- **Prompt submitted:**
  > Write independent `pytest` test cases covering text preprocessing, statistics, document comparison, file validation (missing files, empty files, unsupported extensions, invalid UTF-8), and CLI exit codes using `tmp_path` fixtures.
- **What the AI generated:**
  Drafted test modules under `tests/` (`test_preprocessing.py`, `test_statistics.py`, `test_analyzer.py`, `test_validation.py`, `test_cli.py`) using `pytest` fixtures and `subprocess` / `main()` calls.
- **What I modified or rejected:**
  Removed tests that mirrored implementation helper functions and replaced them with concrete expected values verified manually on small fixtures (exact word counts, character counts with/without spaces, paragraph counts, Jaccard similarity, and CLI exit code `1` on errors). Added tests for `compare_documents`, CSV/JSON/TXT report outputs, and CLI `--json` and `--output` flags.
- **Why I made the modification:**
  Tests that simply call the same internal logic provide false confidence; explicit expected assertions catch regressions in tokenization, boundary conditions, and CLI error handling.
- **How I verified the generated code:**
  Executed `pytest` in the project environment after all edits and confirmed every test passed without skipped assertions.

---

## Responsible AI Usage Practices

- **Never paste secrets or credentials:** API keys, passwords, access tokens, `.env` files, and `secrets.toml` must never be entered into AI tools.
- **Never share private or PII data:** Only synthetic or public sample text should be shared during development.
- **Review all generated code:** Every generated function is inspected for correctness, readability, PEP 8 compliance, and separation of concerns.
- **Verify package versions and dependencies:** All direct dependencies are tested locally and pinned in `requirements.txt`.
- **Run automated tests:** `pytest`, `env_check.py`, and CLI verification commands are executed after code changes rather than assuming correctness.
- **Check security and input validation:** File uploads and text inputs enforce extension, size, and encoding checks; demo authentication uses SHA-256 digest comparison (`hmac.compare_digest`) and clearly states it is for public evaluation only.
- **Never blindly trust AI output:** Outputs are treated as proposals requiring empirical verification.

See also [docs/responsible_ai.md](docs/responsible_ai.md).
