# Responsible AI Usage Guidelines — TextInsight Pro

## Core Principles

1. **Never Share Secrets or Credentials**
   Never paste API keys, passwords, database connection strings, OAuth tokens, `.env` contents, or `secrets.toml` values into any AI coding assistant or external chat prompt.

2. **Protect Personal and Confidential Data**
   Never submit personally identifiable information (PII), private customer records, proprietary source texts, or confidential organizational documents to third-party AI tools. Use synthetic or public sample datasets during development and testing.

3. **Human Review Is Mandatory**
   Treat AI-generated code as a draft, not finished production software. Read every line, check edge cases (empty inputs, malformed encodings, boundary counts), and verify separation of concerns before integrating code.

4. **Verify Package Versions and Dependencies**
   Confirm that every library suggested by an AI assistant exists, is actively maintained, supports the target Python runtime, and has pinned versions verified inside a local virtual environment. Avoid unnecessary dependencies or paid external APIs when standard library or local computation suffices.

5. **Enforce Automated Testing and Validation**
   Never rely on visual inspection alone. Write independent `pytest` unit and integration tests covering normal inputs, boundary cases, malformed files, and CLI exit codes, and run the full test suite after every change.

6. **Audit Security and Input Validation**
   Ensure uploaded files and pasted text are bounded in size, restricted to supported `.txt` extensions and UTF-8 encoding, and validated cleanly. Use constant-time comparisons and password hashing for configurable demo credentials, and clearly document that demo login gates are not enterprise IAM.

7. **Report Results Honestly**
   Document only tests, commands, and deployment steps that were actually executed and observed. Never fabricate passing outputs or claim a live public deployment unless verified.
