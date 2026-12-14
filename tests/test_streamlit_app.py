"""
Tests for the Streamlit web interface (app_streamlit.py),
using Streamlit's built-in headless AppTest runner.
"""

import os

from streamlit.testing.v1 import AppTest

APP_PATH = os.path.join(os.path.dirname(__file__), "..", "app_streamlit.py")


def _new_app():
    return AppTest.from_file(APP_PATH, default_timeout=30)


def _submit(at, text):
    """Type text into the search box and press the arrow (form submit) button."""
    at.text_input(key="query_input").set_value(text)
    at.button[0].click()
    return at.run()


def test_app_starts_without_exception():
    at = _new_app().run()
    assert not at.exception


def test_app_starts_on_input_screen():
    at = _new_app().run()
    assert at.session_state["stage"] == "input"


def test_search_box_is_present():
    at = _new_app().run()
    assert len(at.text_input) == 1


def test_valid_symptoms_show_results_screen():
    at = _submit(_new_app().run(), "itching, skin rash, nodal skin eruptions")
    assert not at.exception
    assert at.session_state["stage"] == "results"
    assert len(at.session_state["results"]) == 3


def test_synonyms_work_through_the_interface():
    at = _submit(_new_app().run(), "yellow skin, nausea, loss of appetite, fatigue")
    assert not at.exception
    assert at.session_state["stage"] == "results"


def test_fewer_than_three_symptoms_is_blocked():
    at = _submit(_new_app().run(), "fever, headache")
    assert not at.exception
    assert at.session_state["stage"] == "input"
    assert at.session_state["gate_message"] != ""


def test_gibberish_does_not_crash_the_app():
    at = _submit(_new_app().run(), "xyz123, qqqqq, zzzzz")
    assert not at.exception
    assert at.session_state["stage"] == "input"


def test_empty_submission_does_not_crash_the_app():
    at = _submit(_new_app().run(), "")
    assert not at.exception
    assert at.session_state["stage"] == "input"


def test_search_again_button_returns_to_input_screen():
    at = _submit(_new_app().run(), "itching, skin rash, nodal skin eruptions")
    assert at.session_state["stage"] == "results"
    at.button[0].click()          # the "← Search again" button
    at.run()
    assert not at.exception
    assert at.session_state["stage"] == "input"
    assert at.session_state["query_text"] == ""