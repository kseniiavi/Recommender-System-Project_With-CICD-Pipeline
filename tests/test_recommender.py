"""
Tests for the recommendation engine (step4_recommender.py).

Mirrors the three classic recommender tests:
  - returns the requested number of items
  - results are sensible / correctly ordered
  - bad input is handled gracefully
"""

import pytest

from step4_recommender import all_diseases, all_symptoms, recommend


# ── Output shape ──────────────────────────────────────────────────────────────
def test_returns_requested_number_of_items():
    result = recommend(["itching", "skin_rash", "nodal_skin_eruptions"], top_n=3)
    assert len(result) == 3


@pytest.mark.parametrize("n", [1, 2, 5, 10])
def test_top_n_is_respected(n):
    result = recommend(["cough", "breathlessness", "chest_pain"], top_n=n)
    assert len(result) == n


def test_result_has_all_expected_fields():
    result = recommend(["cough", "breathlessness", "chest_pain"], top_n=1)[0]
    for field in ["rank", "disease", "similarity", "specialty", "confidence"]:
        assert field in result


# ── Ranking logic ─────────────────────────────────────────────────────────────
def test_results_are_sorted_best_first():
    result = recommend(["headache", "dizziness", "loss_of_balance"], top_n=5)
    scores = [r["similarity"] for r in result]
    assert scores == sorted(scores, reverse=True)


def test_ranks_are_sequential():
    result = recommend(["headache", "dizziness", "loss_of_balance"], top_n=4)
    assert [r["rank"] for r in result] == [1, 2, 3, 4]


def test_diseases_are_not_repeated():
    result = recommend(["fatigue", "nausea", "vomiting"], top_n=5)
    diseases = [r["disease"] for r in result]
    assert len(diseases) == len(set(diseases))


def test_similarity_scores_are_between_0_and_1():
    result = recommend(["fatigue", "nausea", "vomiting"], top_n=10)
    for r in result:
        assert 0.0 <= r["similarity"] <= 1.0


def test_every_result_is_a_known_disease():
    result = recommend(["fatigue", "nausea", "vomiting"], top_n=5)
    for r in result:
        assert r["disease"] in all_diseases


def test_every_result_has_a_specialty():
    result = recommend(["fatigue", "nausea", "vomiting"], top_n=5)
    for r in result:
        assert r["specialty"]
        assert r["specialty"] != "Not mapped"


# ── Domain sanity checks (does the medicine make sense?) ──────────────────────
def test_skin_symptoms_point_to_dermatologist():
    result = recommend(["itching", "skin_rash", "nodal_skin_eruptions"], top_n=1)
    assert result[0]["specialty"].lower() == "dermatologist"


def test_jaundice_symptoms_point_to_liver_or_gi_specialist():
    result = recommend(
        ["yellowish_skin", "nausea", "loss_of_appetite", "abdominal_pain"], top_n=3
    )
    specialties = {r["specialty"].lower() for r in result}
    assert specialties & {"hepatologist", "gastroenterologist"}


def test_same_input_gives_same_output():
    symptoms = ["cough", "breathlessness", "chest_pain"]
    assert recommend(symptoms, top_n=3) == recommend(symptoms, top_n=3)


def test_symptom_order_does_not_matter():
    a = recommend(["cough", "breathlessness", "chest_pain"], top_n=3)
    b = recommend(["chest_pain", "cough", "breathlessness"], top_n=3)
    assert a == b


# ── Bad input ─────────────────────────────────────────────────────────────────
def test_unknown_symptoms_return_error_not_crash():
    result = recommend(["not_a_real_symptom", "also_fake"])
    assert "error" in result[0]


def test_empty_list_returns_error_not_crash():
    result = recommend([])
    assert "error" in result[0]


def test_mix_of_valid_and_invalid_symptoms_still_works():
    result = recommend(["fever_typo", "cough", "breathlessness", "chest_pain"], top_n=3)
    assert len(result) == 3
    assert "error" not in result[0]


# ── Data integrity ────────────────────────────────────────────────────────────
def test_profile_matrix_has_expected_dimensions():
    assert len(all_diseases) == 41
    assert len(all_symptoms) == 131