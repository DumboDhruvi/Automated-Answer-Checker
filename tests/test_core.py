"""Offline unit tests for AnswerToMarks, pdf_to_answer_dict, ocr, and main."""

from __future__ import annotations

import pytest

from AnswerToMarks import Grader, calculate_max_marks, lexical_cosine_similarity
from main import SAMPLE_ANSWER_KEY, SAMPLE_STUDENT_TEXT, grade_text_answers
from ocr import _ensure_api_key
from pdf_to_answer_dict import raw_to_dict


def test_raw_to_dict_parses_variations_and_prefixes() -> None:
    text = (
        "Question number 1 ANSWER: Machine learning enables pattern discovery.\n"
        "Ques. 2 ansr: Overfitting memorizes noise in training data."
    )
    parsed = raw_to_dict(text)
    assert parsed["answer1"] == "Machine learning enables pattern discovery."
    assert parsed["answer2"] == "Overfitting memorizes noise in training data."


def test_lexical_cosine_similarity_bounds() -> None:
    assert lexical_cosine_similarity("", "hello") == 0.0
    assert lexical_cosine_similarity("machine learning", "machine learning") == pytest.approx(1.0)
    partial = lexical_cosine_similarity("machine learning model", "machine vision system")
    assert 0.0 < partial < 1.0


def test_grader_offline_detailed_and_max_marks() -> None:
    grader = Grader(use_semantic_model=False)
    assert grader.mode == "offline-lexical"
    assert calculate_max_marks(SAMPLE_ANSWER_KEY) == 20

    details, mode = grade_text_answers(
        SAMPLE_STUDENT_TEXT, SAMPLE_ANSWER_KEY, use_semantic_model=False
    )
    assert mode == "offline-lexical"
    assert set(details.keys()) == {"answer1", "answer2"}
    assert details["answer1"]["score"] > 0
    assert details["answer2"]["score"] <= details["answer2"]["max_marks"]


def test_ensure_api_key_missing_raises(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("OCR_SPACE_API_KEY", raising=False)
    with pytest.raises(ValueError, match="OCR_SPACE_API_KEY"):
        _ensure_api_key(None)
    assert _ensure_api_key("test-key-123") == "test-key-123"
