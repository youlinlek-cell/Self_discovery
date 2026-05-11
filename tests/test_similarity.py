"""Tests for cosine similarity and nearest neighbor search."""
import numpy as np
import pytest
from Self_discovery.engine.models import SpiritVector, User
from Self_discovery.engine.similarity import (
    cosine_similarity,
    compute_similarity_matrix,
    find_nearest_neighbors,
    compute_2d_coordinates,
)
from Self_discovery.engine.vector import create_zero_vector


def make_vector(arr: np.ndarray) -> SpiritVector:
    """Helper to create a SpiritVector from a 128-d array."""
    return SpiritVector.from_array(arr)


def test_cosine_similarity_identical():
    v = np.random.default_rng(0).uniform(-1, 1, 128)
    sv = make_vector(v)
    sim = cosine_similarity(sv, sv)
    assert pytest.approx(sim, abs=1e-6) == 1.0


def test_cosine_similarity_orthogonal():
    a = make_vector(np.array([1.0] * 64 + [0.0] * 64))
    b = make_vector(np.array([0.0] * 64 + [1.0] * 64))
    sim = cosine_similarity(a, b)
    assert pytest.approx(sim, abs=1e-6) == 0.0


def test_cosine_similarity_opposite():
    a = make_vector(np.ones(128))
    b = make_vector(-np.ones(128))
    sim = cosine_similarity(a, b)
    assert pytest.approx(sim, abs=1e-6) == -1.0


def test_cosine_similarity_zero_vector():
    a = create_zero_vector()
    b = make_vector(np.ones(128))
    sim = cosine_similarity(a, b)
    assert sim == 0.0


def test_cosine_similarity_both_zero():
    a = create_zero_vector()
    b = create_zero_vector()
    sim = cosine_similarity(a, b)
    assert sim == 0.0


def test_cosine_similarity_range():
    rng = np.random.default_rng(42)
    for _ in range(100):
        a = make_vector(rng.uniform(-1, 1, 128))
        b = make_vector(rng.uniform(-1, 1, 128))
        sim = cosine_similarity(a, b)
        assert -1.0 - 1e-6 <= sim <= 1.0 + 1e-6


def test_compute_similarity_matrix_shape():
    users = [
        User(id=f"u{i}", name=f"用户{i}",
             spirit_vector=make_vector(np.random.default_rng(i).uniform(-1, 1, 128)))
        for i in range(5)
    ]
    matrix = compute_similarity_matrix(users)
    assert matrix.shape == (5, 5)
    for i in range(5):
        assert pytest.approx(matrix[i, i], abs=1e-6) == 1.0
    np.testing.assert_allclose(matrix, matrix.T, atol=1e-6)


def test_find_nearest_neighbors_returns_self_excluded():
    rng = np.random.default_rng(99)
    users = [
        User(id=f"u{i}", name=f"用户{i}",
             spirit_vector=make_vector(rng.uniform(-1, 1, 128)))
        for i in range(10)
    ]
    target = users[0]
    neighbors = find_nearest_neighbors(target, users, k=3)
    assert len(neighbors) == 3
    neighbor_ids = [n[0].id for n in neighbors]
    assert target.id not in neighbor_ids


def test_find_nearest_neighbors_returns_sorted():
    rng = np.random.default_rng(42)
    users = [
        User(id=f"u{i}", name=f"用户{i}",
             spirit_vector=make_vector(rng.uniform(-1, 1, 128)))
        for i in range(10)
    ]
    target = users[0]
    neighbors = find_nearest_neighbors(target, users, k=5)
    similarities = [n[1] for n in neighbors]
    for i in range(len(similarities) - 1):
        assert similarities[i] >= similarities[i + 1]


def test_find_nearest_neighbors_missing_vector():
    """Users without a spirit vector should be skipped."""
    rng = np.random.default_rng(7)
    users_with_vectors = [
        User(id=f"u{i}", name=f"用户{i}",
             spirit_vector=make_vector(rng.uniform(-1, 1, 128)))
        for i in range(5)
    ]
    no_vector_user = User(id="u_ghost", name="幽灵")
    all_users = users_with_vectors + [no_vector_user]

    target = users_with_vectors[0]
    neighbors = find_nearest_neighbors(target, all_users, k=4)
    assert len(neighbors) == 4
    ids = [n[0].id for n in neighbors]
    assert "u_ghost" not in ids


def test_compute_2d_coordinates_shape():
    rng = np.random.default_rng(123)
    users = [
        User(id=f"u{i}", name=f"用户{i}",
             spirit_vector=make_vector(rng.uniform(-1, 1, 128)))
        for i in range(20)
    ]
    coords = compute_2d_coordinates(users)
    assert coords.shape == (20, 2)
    assert np.all(np.isfinite(coords))


def test_compute_2d_coordinates_preserves_neighborhood():
    """Nearby users in 128D should be roughly nearby in 2D."""
    rng = np.random.default_rng(55)
    cluster_a = rng.normal(loc=0.5, scale=0.1, size=(10, 128))
    cluster_b = rng.normal(loc=-0.5, scale=0.1, size=(10, 128))

    users = []
    for i, arr in enumerate(np.vstack([cluster_a, cluster_b])):
        users.append(User(
            id=f"u{i}", name=f"用户{i}",
            spirit_vector=make_vector(np.clip(arr, -1, 1))
        ))

    coords = compute_2d_coordinates(users)
    centroid_a = coords[:5].mean(axis=0)
    centroid_b = coords[10:15].mean(axis=0)
    dist_between = np.linalg.norm(centroid_a - centroid_b)
    intra_a = np.mean([np.linalg.norm(coords[i] - centroid_a) for i in range(5)])
    intra_b = np.mean([np.linalg.norm(coords[i] - centroid_b) for i in range(10, 15)])
    assert dist_between > intra_a
    assert dist_between > intra_b
