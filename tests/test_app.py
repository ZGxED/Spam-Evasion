"""Smoke test for the final UI (streamlit's headless AppTest)."""
from pathlib import Path

import pytest

APP = str(Path(__file__).resolve().parent.parent / "demo" / "app.py")


def test_app_runs_and_attack_flips_the_verdict():
    from streamlit.testing.v1 import AppTest

    at = AppTest.from_file(APP, default_timeout=240).run()
    assert not at.exception
    assert at.session_state["verdicts"][0] == "SPAM"      # example 1 is caught when clean
    at.radio(key="attack").set_value("combined").run()
    assert not at.exception
    v = at.session_state["verdicts"]
    assert v[1] == "HAM"                                  # undefended NB is fooled by the attack
    assert v[2] == "SPAM"                                 # D1 + D2 (the default) catches it again
