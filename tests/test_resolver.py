"""
Tests for the symptom resolution layer (resolver.py + synonyms.py).
"""

import pytest

from resolver import (
    VALID_SYMPTOMS,
    get_all_completion_candidates,
    resolve_all,
    resolve_symptom,
)
from synonyms import SYNONYMS


# ── Single symptom resolution ─────────────────────────────────────────────────
@pytest.mark.parametrize("raw", ["skin_rash", "skin rash", "Skin Rash", "  SKIN RASH  "])
def test_exact_match_ignores_case_spaces_and_underscores(raw):
    symptom, method = resolve_symptom(raw)
    assert symptom == "skin_rash"
    assert method == "exact"


@pytest.mark.parametrize(
    "raw, expected",
    [
        ("fever", "high_fever"),
        ("yellow skin", "yellowish_skin"),
        ("sore throat", "throat_irritation"),
        ("stomachache", "abdominal_pain"),
    ],
)
def test_synonyms_resolve_to_dataset_symptom(raw, expected):
    symptom, method = resolve_symptom(raw)
    assert symptom == expected
    assert method == "synonym"


@pytest.mark.parametrize(
    "raw, expected",
    [
        ("nauseus", "nausea"),
        ("breathlesness", "breathlessness"),
        ("vomitin", "vomiting"),
    ],
)
def test_typos_resolved_by_fuzzy_matching(raw, expected):
    symptom, method = resolve_symptom(raw)
    assert symptom == expected
    assert method == "fuzzy"


@pytest.mark.parametrize("raw", ["xyz123", "qqqqqq", "", "   "])
def test_nonsense_input_fails_gracefully(raw):
    symptom, method = resolve_symptom(raw)
    assert symptom is None
    assert method == "failed"


def test_resolved_symptom_is_always_a_valid_dataset_symptom():
    for raw in ["fever", "yellow skin", "nauseus", "skin rash", "headache"]:
        symptom, _ = resolve_symptom(raw)
        assert symptom in VALID_SYMPTOMS


# ── resolve_all (multiple symptoms) ───────────────────────────────────────────
def test_resolve_all_splits_resolved_and_failed():
    result = resolve_all(["fever", "headache", "xyz123"])
    assert len(result["resolved"]) == 2
    assert result["failed"] == ["xyz123"]


def test_resolve_all_removes_duplicates():
    # "fever" and "high fever" both resolve to high_fever
    result = resolve_all(["fever", "high fever"])
    assert len(result["resolved"]) == 1


def test_resolve_all_ignores_blank_entries():
    result = resolve_all(["fever", "", "  ", "headache"])
    assert len(result["resolved"]) == 2
    assert result["failed"] == []


def test_resolve_all_gives_suggestions_for_failed_input():
    result = resolve_all(["headach3x"])
    # either it was fuzzy-resolved, or it failed and suggestions exist
    assert result["resolved"] or "headach3x" in result["suggestions"]


# ── Autocomplete candidates ───────────────────────────────────────────────────
def test_candidates_never_contain_underscores():
    for candidate in get_all_completion_candidates():
        assert "_" not in candidate, f"underscore found in: {candidate}"


def test_candidates_include_symptoms_and_synonyms():
    candidates = get_all_completion_candidates()
    assert "skin rash" in candidates       # a symptom, underscores removed
    assert "sore throat" in candidates     # a synonym


# ── Synonym dictionary integrity ──────────────────────────────────────────────
def test_every_synonym_points_to_a_real_symptom():
    """A typo in synonyms.py would silently break user input — catch it here."""
    broken = {k: v for k, v in SYNONYMS.items() if v not in VALID_SYMPTOMS}
    assert not broken, f"Synonyms pointing to non-existent symptoms: {broken}"


def test_synonym_keys_are_lowercase():
    bad = [k for k in SYNONYMS if k != k.lower()]
    assert not bad, f"Non-lowercase synonym keys: {bad}"