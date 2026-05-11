import numpy as np
import pytest
from Self_discovery.engine.models import SpiritVector, VECTOR_TOTAL_DIM
from Self_discovery.engine.vector import (
    create_zero_vector,
    create_random_vector,
    normalize_vector,
    update_vector,
)


def test_create_zero_vector():
    sv = create_zero_vector()
    arr = sv.to_array()
    assert arr.shape == (VECTOR_TOTAL_DIM,)
    np.testing.assert_array_equal(arr, np.zeros(VECTOR_TOTAL_DIM))


def test_create_random_vector_range():
    sv = create_random_vector(seed=42)
    arr = sv.to_array()
    assert arr.shape == (VECTOR_TOTAL_DIM,)
    assert np.all(arr >= -1.0)
    assert np.all(arr <= 1.0)
    assert not np.allclose(arr, 0)


def test_create_random_vector_deterministic():
    a = create_random_vector(seed=7)
    b = create_random_vector(seed=7)
    np.testing.assert_array_equal(a.to_array(), b.to_array())


def test_normalize_vector_zero():
    sv = create_zero_vector()
    normed = normalize_vector(sv)
    np.testing.assert_array_equal(normed.to_array(), np.zeros(VECTOR_TOTAL_DIM))


def test_normalize_vector_unit_length():
    sv = create_random_vector(seed=1)
    normed = normalize_vector(sv)
    magnitude = np.linalg.norm(normed.to_array())
    assert pytest.approx(magnitude, abs=1e-6) == 1.0


def test_normalize_vector_preserves_direction():
    sv = create_random_vector(seed=3)
    normed = normalize_vector(sv)
    arr = sv.to_array()
    normed_arr = normed.to_array()
    ratio = arr / normed_arr
    nonzero_mask = np.abs(normed_arr) > 1e-10
    ratios = ratio[nonzero_mask]
    if len(ratios) > 0:
        np.testing.assert_allclose(ratios, ratios[0], rtol=1e-5)


def test_update_vector_weighted_average():
    old_sv = create_zero_vector()
    new_data = SpiritVector(
        values=np.full(32, 0.8),
        skills=np.full(32, 0.5),
        interests=np.zeros(32),
        personality=np.full(32, -0.3),
    )
    updated = update_vector(old_sv, new_data, weight=0.3)
    expected_values = 0.3 * 0.8 + 0.7 * 0.0
    np.testing.assert_allclose(updated.values, np.full(32, expected_values))
    np.testing.assert_allclose(updated.personality, np.full(32, -0.09))
    np.testing.assert_array_equal(updated.interests, np.zeros(32))


def test_update_vector_weight_zero():
    sv = create_random_vector(seed=5)
    new_data = create_random_vector(seed=9)
    updated = update_vector(sv, new_data, weight=0.0)
    np.testing.assert_array_equal(updated.to_array(), sv.to_array())


def test_update_vector_weight_one():
    sv = create_random_vector(seed=5)
    new_data = create_random_vector(seed=9)
    updated = update_vector(sv, new_data, weight=1.0)
    np.testing.assert_array_equal(updated.to_array(), new_data.to_array())
