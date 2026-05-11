"""Self_discovery core engine — Spirit Vector matching platform."""

from Self_discovery.engine.models import SpiritVector, User

try:
    from Self_discovery.engine.vector import (
        create_zero_vector,
        normalize_vector,
        update_vector,
    )
except ImportError:
    pass

try:
    from Self_discovery.engine.mbti_mapping import mbti_answers_to_vector
except ImportError:
    pass

try:
    from Self_discovery.engine.similarity import cosine_similarity, find_nearest_neighbors
except ImportError:
    pass

__all__ = [
    "SpiritVector",
    "User",
    "create_zero_vector",
    "normalize_vector",
    "update_vector",
    "mbti_answers_to_vector",
    "cosine_similarity",
    "find_nearest_neighbors",
]
