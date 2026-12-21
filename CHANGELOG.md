# Changelog

All notable changes to **Automated Answer Checker** will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-12-21

### Security
- Removed hardcoded `OCR.Space` API key from `app.py`; now loaded from `OCR_SPACE_API_KEY` env var or password-masked sidebar input.

### Fixed
- Decoupled `ocr.py` from Streamlit (`logging`, request timeouts, explicit missing-key error, and `finally` temp-file cleanup).
- Fixed longest-first `_ANSWER_PREFIX_PATTERN` regex ordering in `pdf_to_answer_dict.py` and removed star imports.
- Removed star import and duplicate `import json` in `main.py`; added `grade_text_answers()` and sample demo data.
- Fixed total `max_marks` calculation using `calculate_max_marks()` from the answer key JSON.

### Added
- Offline pure-stdlib `lexical_cosine_similarity()` fallback and `grade_answer_detailed()` in `AnswerToMarks.py` (works cleanly without PyTorch or internet).
- Modernized self-contained Streamlit dashboard (`app.py`) with **Offline Demo & Text Grading** and **Batch PDF Grading (OCR)** tabs, KPI metrics, bar chart, sample JSON download, and CSV export.
- Offline `pytest` suite (`tests/test_core.py`, `tests/test_app.py` Streamlit `AppTest` smoke test).
- GitHub Actions CI workflow (`.github/workflows/ci.yml`) running `ruff check` and `pytest` on Python 3.11 & 3.12.
- Updated `README.md` (corrected license badge/section to match Apache-2.0 `LICENSE`), `pyproject.toml`, `.gitignore`, `.env.example`, and `CHANGELOG.md`.
