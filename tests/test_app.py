"""Smoke test for Automated Answer Checker Streamlit dashboard."""

from __future__ import annotations

from pathlib import Path

from streamlit.testing.v1 import AppTest

APP_PATH = Path(__file__).resolve().parents[1] / "app.py"


def test_app_loads_without_errors() -> None:
    at = AppTest.from_file(str(APP_PATH), default_timeout=15)
    at.run()

    assert not at.exception, f"App raised an exception: {at.exception}"
    assert len(at.title) == 1
    assert "Automated Answer Checker" in at.title[0].value
    assert len(at.tabs) == 2
