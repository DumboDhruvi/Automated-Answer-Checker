"""Interactive Streamlit dashboard for Automated Answer Checker."""

from __future__ import annotations

import json
import os
from typing import Any

import pandas as pd
import streamlit as st

from AnswerToMarks import calculate_max_marks
from main import SAMPLE_ANSWER_KEY, SAMPLE_STUDENT_TEXT, grade_text_answers, main_st


def _render_report(
    details: dict[str, dict[str, Any]],
    mode: str,
    student_name: str,
    roll_no: str,
) -> None:
    total_score = sum(int(item["score"]) for item in details.values())
    max_marks = sum(int(item["max_marks"]) for item in details.values())
    pct = (total_score / max_marks * 100.0) if max_marks else 0.0

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Student", f"{student_name} ({roll_no})")
    m2.metric("Total Score", f"{total_score} / {max_marks}")
    m3.metric("Percentage", f"{pct:.1f}%")
    m4.metric("Grading Engine", mode)

    rows = [
        {
            "Question": key,
            "Score": item["score"],
            "Max Marks": item["max_marks"],
            "Similarity": item["similarity"],
            "Student Answer": item["student_answer"],
        }
        for key, item in details.items()
    ]
    df = pd.DataFrame(rows)
    st.dataframe(df, use_container_width=True, hide_index=True)

    if not df.empty:
        st.bar_chart(df.set_index("Question")[["Score", "Max Marks"]])

    st.download_button(
        "Download Grading Report (CSV)",
        data=df.to_csv(index=False).encode("utf-8"),
        file_name=f"grading_report_{roll_no}.csv",
        mime="text/csv",
    )


def main() -> None:
    st.set_page_config(
        page_title="Automated Answer Checker",
        page_icon="📝",
        layout="wide",
    )
    st.title("📝 Automated Answer Checker")
    st.caption(
        "AI-assisted exam answer evaluation with offline lexical grading fallback and "
        "optional OCR.Space + SentenceTransformer scoring."
    )

    with st.sidebar:
        st.header("Settings")
        ocr_api_key = st.text_input(
            "OCR.Space API Key (for PDF tab)",
            value=os.environ.get("OCR_SPACE_API_KEY", ""),
            type="password",
            help="Read from OCR_SPACE_API_KEY env var if set. Never hardcoded.",
        )
        use_semantic = st.toggle(
            "Use SentenceTransformer (if installed)",
            value=False,
            help="Falls back automatically to offline lexical cosine similarity if unavailable.",
        )
        st.divider()
        st.download_button(
            "Download Sample Answer Key (JSON)",
            data=json.dumps(SAMPLE_ANSWER_KEY, indent=2).encode("utf-8"),
            file_name="sample_answer_key.json",
            mime="application/json",
            use_container_width=True,
        )

    tab_demo, tab_pdf = st.tabs(["Offline Demo & Text Grading", "Batch PDF Grading (OCR)"])

    with tab_demo:
        st.subheader("Grade Text Answers (Works 100% Offline)")
        col_a, col_b = st.columns(2)
        student_name = col_a.text_input("Student Name", value="Demo Student")
        roll_no = col_b.text_input("Roll Number", value="101")

        key_raw = st.text_area(
            "Answer Key JSON",
            value=json.dumps(SAMPLE_ANSWER_KEY, indent=2),
            height=190,
        )
        student_text = st.text_area(
            "Student Answer Sheet Text",
            value=SAMPLE_STUDENT_TEXT,
            height=140,
        )

        if st.button("Grade Text Submission", type="primary"):
            try:
                answer_key = json.loads(key_raw)
                if not isinstance(answer_key, dict) or not answer_key:
                    st.error("Answer key must be a non-empty JSON object.")
                    return
            except json.JSONDecodeError as exc:
                st.error(f"Invalid answer key JSON: {exc}")
                return

            details, mode = grade_text_answers(
                student_text,
                answer_key,
                use_semantic_model=use_semantic,
            )
            _render_report(details, mode, student_name.strip() or "Student", roll_no.strip() or "0")

    with tab_pdf:
        st.subheader("Grade Scanned PDF Answer Sheet via OCR.Space")
        key_file = st.file_uploader("Upload Answer Key (JSON)", type=["json"])
        pdf_file = st.file_uploader("Upload Student Answer Sheet (PDF)", type=["pdf"])
        p_name = st.text_input("Student Name (PDF)", value="Student")
        p_roll = st.text_input("Roll Number (PDF)", value="1")

        if st.button("Run OCR & Grade PDF"):
            if not key_file or not pdf_file:
                st.error("Please upload both an answer key JSON and a student PDF.")
            elif not ocr_api_key.strip():
                st.error("Please provide an OCR.Space API key in the sidebar or env var.")
            else:
                try:
                    key_file.seek(0)
                    key_data = json.load(key_file)
                    scores = main_st(
                        pdf_file,
                        key_file,
                        api_key=ocr_api_key.strip(),
                        use_semantic_model=use_semantic,
                    )
                    total = sum(scores.values())
                    max_m = calculate_max_marks(key_data)
                    st.success(f"{p_name} ({p_roll}) scored **{total} / {max_m}**")
                    st.json(scores)
                except Exception as exc:
                    st.error(f"PDF grading failed: {exc}")


if __name__ == "__main__":
    main()
