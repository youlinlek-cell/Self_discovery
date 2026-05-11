"""Tests for MBTI-to-SpiritVector mapping."""
import numpy as np
import pytest
from Self_discovery.engine.mbti_data import (
    get_questions,
    MBTIAnswer,
    LIKERT_OPTIONS,
)
from Self_discovery.engine.mbti_mapping import (
    mbti_answers_to_vector,
    compute_dimension_scores,
    map_mbti_to_personality,
)
from Self_discovery.engine.models import SpiritVector, VECTOR_TOTAL_DIM


def test_compute_dimension_scores_empty():
    scores = compute_dimension_scores([])
    assert scores == {"EI": 0, "SN": 0, "TF": 0, "JP": 0}


def test_compute_dimension_scores_all_neutral():
    questions = get_questions()
    answers = [MBTIAnswer(question_id=q.id, score=0) for q in questions]
    scores = compute_dimension_scores(answers)
    for dim_score in scores.values():
        assert dim_score == 0


def test_compute_dimension_scores_all_max_ei():
    answers = [MBTIAnswer(question_id=q.id, score=3 if q.dimension == "EI" else 0)
               for q in get_questions()]
    scores = compute_dimension_scores(answers)
    assert pytest.approx(scores["EI"]) == 1.0


def test_compute_dimension_scores_all_min_ei():
    answers = [MBTIAnswer(question_id=q.id, score=-3 if q.dimension == "EI" else 0)
               for q in get_questions()]
    scores = compute_dimension_scores(answers)
    assert pytest.approx(scores["EI"]) == -1.0


def test_map_mbti_to_personality_range():
    scores = {"EI": 1.0, "SN": -0.5, "TF": 0.3, "JP": -0.8}
    personality = map_mbti_to_personality(scores)
    assert personality.shape == (32,)
    assert np.all(personality >= -1.0)
    assert np.all(personality <= 1.0)


def test_map_mbti_to_personality_neutral_produces_zeros():
    scores = {"EI": 0.0, "SN": 0.0, "TF": 0.0, "JP": 0.0}
    personality = map_mbti_to_personality(scores)
    np.testing.assert_array_equal(personality, np.zeros(32))


def test_map_mbti_to_personality_deterministic():
    scores = {"EI": 0.7, "SN": -0.3, "TF": 0.1, "JP": -0.9}
    a = map_mbti_to_personality(scores)
    b = map_mbti_to_personality(scores)
    np.testing.assert_array_equal(a, b)


def test_mbti_answers_to_vector_returns_spirit_vector():
    questions = get_questions()
    answers = [MBTIAnswer(question_id=q.id, score=1) for q in questions]
    sv = mbti_answers_to_vector(answers)
    assert isinstance(sv, SpiritVector)
    assert sv.to_array().shape == (VECTOR_TOTAL_DIM,)


def test_mbti_answers_to_vector_personality_only():
    """MBTI should only populate the personality segment (indices 96:128)."""
    questions = get_questions()
    answers = [MBTIAnswer(question_id=q.id, score=3) for q in questions]
    sv = mbti_answers_to_vector(answers)

    np.testing.assert_array_equal(sv.values, np.zeros(32))
    np.testing.assert_array_equal(sv.skills, np.zeros(32))
    np.testing.assert_array_equal(sv.interests, np.zeros(32))
    assert not np.allclose(sv.personality, np.zeros(32))


def test_mbti_answers_to_vector_with_empty_answers():
    sv = mbti_answers_to_vector([])
    arr = sv.to_array()
    np.testing.assert_array_equal(arr, np.zeros(VECTOR_TOTAL_DIM))
