"""
@PLACEHOLDER — MBTI-to-vector mapping.
Replace this module when a custom psychological test is designed.

Stable interface (do NOT change when replacing):
  - compute_dimension_scores(answers) -> dict[str, float]
  - map_mbti_to_personality(scores) -> np.ndarray  (32,)
  - mbti_answers_to_vector(answers) -> SpiritVector
"""

import numpy as np
from Self_discovery.engine.models import SpiritVector
from Self_discovery.engine.mbti_data import (
    MBTIAnswer,
    get_questions,
    score_to_percentile,
    DimensionKey,
)


def compute_dimension_scores(
    answers: list[MBTIAnswer],
) -> dict[DimensionKey, float]:
    """Aggregate answers into per-dimension scores in [-1, 1].

    Each dimension has its own set of questions. The raw sum of scores
    is normalized to [-1, 1] using score_to_percentile.
    """
    questions = get_questions()
    question_map = {q.id: q for q in questions}

    # Count questions per dimension
    dim_counts: dict[DimensionKey, int] = {"EI": 0, "SN": 0, "TF": 0, "JP": 0}
    for q in questions:
        dim_counts[q.dimension] += 1

    # Sum raw scores per dimension
    dim_raw: dict[DimensionKey, int] = {"EI": 0, "SN": 0, "TF": 0, "JP": 0}
    for answer in answers:
        q = question_map.get(answer.question_id)
        if q is None:
            continue
        dim_raw[q.dimension] += answer.score

    # Normalize each dimension
    return {
        dim: score_to_percentile(dim_raw[dim], dim_counts[dim])
        for dim in ("EI", "SN", "TF", "JP")
    }


def map_mbti_to_personality(scores: dict[DimensionKey, float]) -> np.ndarray:
    """Convert MBTI dimension scores to a 32-dimensional personality vector.

    Each MBTI dimension maps to 8 sub-dimensions:
      - EI score is broadcast to indices 0-7
      - SN score is broadcast to indices 8-15
      - TF score is broadcast to indices 16-23
      - JP score is broadcast to indices 24-31

    A small sinusoidal variation is added within each band so not all
    8 values are identical. The variation is deterministic based on the score.
    """
    personality = np.zeros(32)

    dimension_bands = {
        "EI": (0, 8),
        "SN": (8, 16),
        "TF": (16, 24),
        "JP": (24, 32),
    }

    for dim, (start, end) in dimension_bands.items():
        base = scores[dim]
        if base == 0.0:
            personality[start:end] = 0.0
            continue
        # Deterministic variation pattern within the band
        offsets = np.sin(np.linspace(0, np.pi, 8) * (abs(base) + 1)) * 0.15 * (1 - abs(base))
        band_values = np.full(8, base) + offsets
        band_values = np.clip(band_values, -1.0, 1.0)
        personality[start:end] = band_values

    return personality


def mbti_answers_to_vector(answers: list[MBTIAnswer]) -> SpiritVector:
    """Convert a list of MBTI answers into a baseline SpiritVector.

    Only the personality segment (indices 96:128) is populated from MBTI.
    Values, skills, and interests remain at zero — they are built up
    through user behavior over time (Phase 3).
    """
    scores = compute_dimension_scores(answers)
    personality = map_mbti_to_personality(scores)

    return SpiritVector(
        values=np.zeros(32),
        skills=np.zeros(32),
        interests=np.zeros(32),
        personality=personality,
    )
