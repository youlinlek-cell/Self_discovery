"""Tests for MBTI question bank — validates data integrity."""
import pytest
from Self_discovery.engine.mbti_data import (
    get_questions,
    get_questions_by_dimension,
    MBTI_DIMENSIONS,
    LIKERT_OPTIONS,
    score_to_percentile,
    MBTIQuestion,
    MBTIAnswer,
)


def test_all_dimensions_have_questions():
    questions = get_questions()
    for dim in MBTI_DIMENSIONS:
        dim_questions = [q for q in questions if q.dimension == dim]
        assert len(dim_questions) >= 10, f"Dimension {dim} has too few questions: {len(dim_questions)}"


def test_question_ids_are_unique():
    questions = get_questions()
    ids = [q.id for q in questions]
    assert len(ids) == len(set(ids)), "Duplicate question IDs found"


def test_all_questions_have_ids_and_text():
    questions = get_questions()
    for q in questions:
        assert q.id > 0
        assert len(q.text) > 5
        assert q.dimension in MBTI_DIMENSIONS


def test_likert_options_range():
    for score, _label in LIKERT_OPTIONS:
        assert -3 <= score <= 3


def test_score_to_percentile_max():
    result = score_to_percentile(raw_score=45, total_questions=15)
    assert pytest.approx(result) == 1.0


def test_score_to_percentile_min():
    result = score_to_percentile(raw_score=-45, total_questions=15)
    assert pytest.approx(result) == -1.0


def test_score_to_percentile_neutral():
    result = score_to_percentile(raw_score=0, total_questions=15)
    assert pytest.approx(result) == 0.0


def test_score_to_percentile_zero_questions():
    result = score_to_percentile(raw_score=0, total_questions=0)
    assert result == 0.0


def test_get_questions_by_dimension():
    ei_qs = get_questions_by_dimension("EI")
    assert len(ei_qs) == 15
    for q in ei_qs:
        assert q.dimension == "EI"


def test_mbti_answer_dataclass():
    answer = MBTIAnswer(question_id=3, score=2)
    assert answer.question_id == 3
    assert answer.score == 2


def test_mbti_question_is_frozen():
    q = get_questions()[0]
    with pytest.raises(Exception):
        q.text = "modified"  # type: ignore
