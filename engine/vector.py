"""Vector operations for SpiritVector creation, normalization, and evolution."""

import numpy as np
from Self_discovery.engine.models import SpiritVector, VECTOR_TOTAL_DIM


def create_zero_vector() -> SpiritVector:
    """Return a SpiritVector with all dimensions set to 0."""
    return SpiritVector(
        values=np.zeros(32),
        skills=np.zeros(32),
        interests=np.zeros(32),
        personality=np.zeros(32),
    )


def create_random_vector(seed: int | None = None) -> SpiritVector:
    """Return a SpiritVector with random values in [-1, 1] for testing."""
    rng = np.random.default_rng(seed)
    arr = rng.uniform(-1.0, 1.0, size=VECTOR_TOTAL_DIM)
    return SpiritVector.from_array(arr)


def normalize_vector(sv: SpiritVector) -> SpiritVector:
    """Return a unit-length copy of the vector. Zero vector stays zero."""
    arr = sv.to_array()
    norm = np.linalg.norm(arr)
    if norm < 1e-12:
        return SpiritVector(
            values=sv.values.copy(),
            skills=sv.skills.copy(),
            interests=sv.interests.copy(),
            personality=sv.personality.copy(),
        )
    normalized = arr / norm
    return SpiritVector.from_array(normalized)


def update_vector(
    current: SpiritVector,
    new_signal: SpiritVector,
    weight: float = 0.1,
) -> SpiritVector:
    """Blend new_signal into current with exponential moving average.

    weight=0.0 means keep current (no update).
    weight=1.0 means replace with new_signal entirely.
    weight=0.1 (default) means 10% new signal, 90% old — gentle drift.
    """
    if not 0.0 <= weight <= 1.0:
        raise ValueError(f"weight must be in [0, 1], got {weight}")

    current_arr = current.to_array()
    new_arr = new_signal.to_array()
    blended = (1 - weight) * current_arr + weight * new_arr
    return SpiritVector.from_array(blended)
