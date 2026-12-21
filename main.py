"""Orchestration helpers for grading PDF and plain-text exam submissions."""

from __future__ import annotations

import json
from typing import Any, BinaryIO

from AnswerToMarks import Grader
from pdf_to_answer_dict import pdf_dict, pdf_dict_streamlit, raw_to_dict

SAMPLE_ANSWER_KEY: dict[str, dict[str, Any]] = {
    "answer1": {
        "answer": (
            "Machine Learning is a field of Artificial Intelligence that enables computers "
            "to learn patterns from data without being explicitly programmed."
        ),
        "Max Marks": 10,
    },
    "answer2": {
        "answer": (
            "Overfitting occurs when a machine learning model learns the noise in the "
            "training data instead of the actual pattern, leading to poor generalization "
            "on new data."
        ),
        "Max Marks": 10,
    },
}

SAMPLE_STUDENT_TEXT = (
    "Question 1 Answer: Machine learning is a subfield of artificial intelligence that "
    "allows computers to learn patterns from data without explicit programming.\n"
    "Question 2 Answer: Overfitting happens when a model memorizes noise in training data "
    "rather than learning general patterns, causing poor performance on new data."
)


def grade_text_answers(
    student_text: str,
    answer_key: dict[str, dict[str, Any]],
    *,
    use_semantic_model: bool = False,
) -> tuple[dict[str, dict[str, Any]], str]:
    """Parse raw student text and return ``(detailed_scores, grader_mode)``."""
    student_answers = raw_to_dict(student_text)
    grader = Grader(use_semantic_model=use_semantic_model)
    return grader.grade_answer_detailed(student_answers, answer_key), grader.mode


def main(
    pdf_path: str,
    answer_key_path: str,
    api_key: str | None = None,
    *,
    use_semantic_model: bool = True,
) -> dict[str, int]:
    """Extract answers from a scanned PDF file path and grade against a JSON answer key."""
    student_answers = pdf_dict(pdf_path, api_key)
    with open(answer_key_path, encoding="utf-8") as file:
        answer_key = json.load(file)
    grader = Grader(use_semantic_model=use_semantic_model)
    return grader.grade_answer(student_answers, answer_key)


def main_st(
    pdf_file: BinaryIO,
    answer_key_file: BinaryIO,
    api_key: str | None = None,
    *,
    use_semantic_model: bool = True,
) -> dict[str, int]:
    """Extract answers from an uploaded PDF stream and grade against an uploaded JSON key."""
    student_answers = pdf_dict_streamlit(pdf_file, api_key)
    answer_key_file.seek(0)
    answer_key = json.load(answer_key_file)
    grader = Grader(use_semantic_model=use_semantic_model)
    return grader.grade_answer(student_answers, answer_key)
