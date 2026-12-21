"""Answer grading engine with optional SentenceTransformer and offline lexical fallback."""

from __future__ import annotations

import math
import re
from collections import Counter
from typing import Any

TOKEN_PATTERN = re.compile(r"[a-z0-9]+")


def lexical_cosine_similarity(text_a: str, text_b: str) -> float:
    """Compute normalized token cosine similarity in [0.0, 1.0] using pure stdlib."""
    tokens_a = TOKEN_PATTERN.findall(text_a.lower())
    tokens_b = TOKEN_PATTERN.findall(text_b.lower())
    if not tokens_a or not tokens_b:
        return 0.0

    counts_a = Counter(tokens_a)
    counts_b = Counter(tokens_b)
    shared = set(counts_a) & set(counts_b)
    dot = sum(counts_a[tok] * counts_b[tok] for tok in shared)
    norm_a = math.sqrt(sum(v * v for v in counts_a.values()))
    norm_b = math.sqrt(sum(v * v for v in counts_b.values()))
    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0
    return max(0.0, min(1.0, dot / (norm_a * norm_b)))


def calculate_max_marks(answer_key_json: dict[str, dict[str, Any]]) -> int:
    """Sum total maximum marks across all questions defined in the answer key."""
    return int(sum(float(item.get("Max Marks", 0)) for item in answer_key_json.values()))


class Grader:
    """Grade textual answers against an answer key using semantic or lexical similarity."""

    def __init__(
        self,
        *,
        use_semantic_model: bool = True,
        model_name: str = "all-MiniLM-L6-v2",
        min_similarity: float = 0.1,
    ) -> None:
        self.model_name = model_name
        self.min_similarity = min_similarity
        self.model: Any = None
        self._util: Any = None
        self.mode = "offline-lexical"

        if use_semantic_model:
            try:
                from sentence_transformers import (  # type: ignore[import-not-found]
                    SentenceTransformer,
                    util,
                )

                self.model = SentenceTransformer(model_name)
                self._util = util
                self.mode = f"semantic:{model_name}"
            except Exception:
                self.model = None
                self._util = None
                self.mode = "offline-lexical"

    def find_similarity(self, student_answer: str, correct_answer: str) -> float:
        """Compute similarity in [0.0, 1.0] between student and reference answers."""
        if self.model is not None and self._util is not None:
            emb_a = self.model.encode(student_answer, convert_to_tensor=True)
            emb_b = self.model.encode(correct_answer, convert_to_tensor=True)
            return float(max(0.0, min(1.0, self._util.pytorch_cos_sim(emb_a, emb_b).item())))
        return lexical_cosine_similarity(student_answer, correct_answer)

    def grade_answer_detailed(
        self,
        input_json: dict[str, str],
        answer_key_json: dict[str, dict[str, Any]],
    ) -> dict[str, dict[str, Any]]:
        """Grade answers and return per-question score, max marks, and similarity."""
        details: dict[str, dict[str, Any]] = {}
        for key, spec in answer_key_json.items():
            student_answer = input_json.get(key, "").strip()
            correct_answer = str(spec.get("answer", ""))
            max_marks = float(spec.get("Max Marks", 0))

            similarity = self.find_similarity(student_answer, correct_answer)
            score = math.ceil(max_marks * similarity) if similarity > self.min_similarity else 0
            score = min(score, int(max_marks))

            details[key] = {
                "score": score,
                "max_marks": int(max_marks),
                "similarity": round(similarity, 4),
                "student_answer": student_answer,
                "expected_answer": correct_answer,
            }
        return details

    def grade_answer(
        self,
        input_json: dict[str, str],
        answer_key_json: dict[str, dict[str, Any]],
    ) -> dict[str, int]:
        """Backward-compatible wrapper returning ``{question_key: score}``."""
        detailed = self.grade_answer_detailed(input_json, answer_key_json)
        return {key: int(item["score"]) for key, item in detailed.items()}
