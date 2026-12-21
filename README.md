# 📝 Automated Answer Checker

[![CI](https://github.com/DumboDhruvi/Automated-Answer-Checker/actions/workflows/ci.yml/badge.svg)](https://github.com/DumboDhruvi/Automated-Answer-Checker/actions/workflows/ci.yml)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.35%2B-FF4B4B.svg)](https://streamlit.io/)
[![Release](https://img.shields.io/github/v/release/DumboDhruvi/Automated-Answer-Checker)](https://github.com/DumboDhruvi/Automated-Answer-Checker/releases)

An interactive **Streamlit** web application and Python evaluation toolkit for automated exam answer checking. Supports **offline lexical grading out of the box**, optional **SentenceTransformer** semantic similarity, and **OCR.Space** scanned PDF extraction.

---

## Features

- **Offline Demo & Text Grading:** Grade plain-text student submissions against JSON answer keys with zero external API keys or GPU models required.
- **Optional Semantic Embeddings:** Seamlessly uses `SentenceTransformer("all-MiniLM-L6-v2")` when installed and falls back gracefully to pure-stdlib cosine similarity when offline.
- **Batch PDF Grading (OCR):** Extract answers from scanned PDFs via OCR.Space using your `OCR_SPACE_API_KEY` env var or password-masked sidebar input.
- **Accurate Scoring & Reports:** Computes exact `Max Marks` from the answer key JSON, displays per-question similarity scores and bar charts, and exports CSV reports.
- **Sample Data Included:** Sample answer key and PDF test sheet available in `Test/`.

---

## Project Structure

```text
app.py                          # Streamlit dashboard (Offline Demo + PDF OCR tabs)
main.py                         # Grading orchestration helpers & sample data
AnswerToMarks.py                # Grader (SentenceTransformer + offline lexical fallback)
ocr.py                          # OCR.Space PDF text extraction (UI-decoupled)
pdf_to_answer_dict.py           # Regex parser for raw OCR / pasted answer text
Test/                           # Sample JSON answer key & PDF test sheet
tests/
  test_core.py                  # Offline unit tests for parser, grader, and OCR guards
  test_app.py                   # Streamlit AppTest smoke test
.github/workflows/ci.yml        # GitHub Actions CI (ruff + pytest)
```

---

## Quickstart

```bash
git clone https://github.com/DumboDhruvi/Automated-Answer-Checker.git
cd Automated-Answer-Checker

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

streamlit run app.py
```

---

## Configuration

Copy `.env.example` to `.env` if you want to use scanned PDF OCR:

| Variable | Required | Description |
| --- | --- | --- |
| `OCR_SPACE_API_KEY` | PDF OCR tab only | OCR.Space API key (never hardcoded; also editable in sidebar) |

---

## Answer Key Format

```json
{
  "answer1": {
    "answer": "Machine Learning is a field of Artificial Intelligence that enables computers to learn patterns from data.",
    "Max Marks": 10
  },
  "answer2": {
    "answer": "Overfitting occurs when a model learns noise instead of the underlying pattern.",
    "Max Marks": 10
  }
}
```

---

## Quality Checks

```bash
pip install pytest ruff
ruff check .
pytest --tb=short
```

---

## License

Licensed under the **Apache License 2.0** — see [LICENSE](LICENSE) for details.
