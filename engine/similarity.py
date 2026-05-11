"""Cosine similarity, similarity matrix, nearest neighbor search, and 2D projection."""

import numpy as np
from Self_discovery.engine.models import SpiritVector, User


def cosine_similarity(a: SpiritVector, b: SpiritVector) -> float:
    """Compute cosine similarity between two SpiritVectors.

    Returns a value in [-1, 1]:
      1  = identical direction
      0  = orthogonal
     -1  = opposite direction
      0  = one or both vectors are zero (undefined → return 0)
    """
    arr_a = a.to_array()
    arr_b = b.to_array()
    norm_a = np.linalg.norm(arr_a)
    norm_b = np.linalg.norm(arr_b)

    if norm_a < 1e-12 or norm_b < 1e-12:
        return 0.0

    dot = np.dot(arr_a, arr_b)
    sim = dot / (norm_a * norm_b)
    return float(np.clip(sim, -1.0, 1.0))


def compute_similarity_matrix(users: list[User]) -> np.ndarray:
    """Compute NxN pairwise cosine similarity matrix.

    Users without a spirit_vector get a row/column of zeros.
    """
    n = len(users)
    matrix = np.zeros((n, n))

    for i in range(n):
        if users[i].spirit_vector is None:
            continue
        for j in range(i, n):
            if users[j].spirit_vector is None:
                continue
            sim = cosine_similarity(users[i].spirit_vector, users[j].spirit_vector)
            matrix[i, j] = sim
            matrix[j, i] = sim

    return matrix


def find_nearest_neighbors(
    target: User,
    users: list[User],
    k: int = 10,
) -> list[tuple[User, float]]:
    """Find the k nearest neighbors to target user by cosine similarity.

    Returns list of (User, similarity_score) sorted by similarity descending.
    Users without a spirit_vector are excluded.
    The target user is excluded from results.
    """
    if target.spirit_vector is None:
        return []

    scored: list[tuple[User, float]] = []
    for other in users:
        if other.id == target.id:
            continue
        if other.spirit_vector is None:
            continue
        sim = cosine_similarity(target.spirit_vector, other.spirit_vector)
        scored.append((other, sim))

    scored.sort(key=lambda x: x[1], reverse=True)
    return scored[:k]


def compute_2d_coordinates(users: list[User]) -> np.ndarray:
    """Reduce high-dimensional vectors to 2D coordinates for visualization.

    Uses PCA via SVD. Users without a spirit_vector are placed at origin.
    Returns (N, 2) array of coordinates, scaled to [-10, 10].
    """
    valid_indices = [i for i, u in enumerate(users) if u.spirit_vector is not None]
    n = len(users)
    coords = np.zeros((n, 2))

    if len(valid_indices) < 2:
        return coords

    data = np.vstack([users[i].spirit_vector.to_array() for i in valid_indices])
    mean = data.mean(axis=0)
    centered = data - mean

    # SVD for PCA
    U, S, Vt = np.linalg.svd(centered, full_matrices=False)

    # First 2 principal components
    projected = U[:, :2] * S[:2]

    # Scale to visualization range [-10, 10]
    if projected.shape[0] > 1:
        max_abs = np.max(np.abs(projected))
        if max_abs > 1e-10:
            projected = projected / max_abs * 10.0

    for idx, vi in enumerate(valid_indices):
        coords[vi] = projected[idx]

    return coords
