"""Core data models for Self_discovery."""

from dataclasses import dataclass
from enum import Enum, auto
from typing import Optional
import numpy as np


VECTOR_TOTAL_DIM = 128
VECTOR_SEGMENTS = {
    "values": (0, 32),
    "skills": (32, 64),
    "interests": (64, 96),
    "personality": (96, 128),
}


class PlanetState(Enum):
    DARK_STAR = auto()    # 暗星 — no test completed
    ACTIVE = auto()       # 活跃 — test done, planet alive
    EVOLVING = auto()     # 进化中 — about to rebirth


@dataclass
class SpiritVector:
    """128-dimensional spirit vector representing a user's inner coordinates.

    Segments:
      - values[0:32]:      世界观、人生观、道德观
      - skills[32:64]:     擅长领域、专业背景
      - interests[64:96]:  爱好、内容消费习惯
      - personality[96:128]: 沟通风格、决策方式、MBTI
    """
    values: np.ndarray       # shape (32,)
    skills: np.ndarray       # shape (32,)
    interests: np.ndarray    # shape (32,)
    personality: np.ndarray  # shape (32,)

    def to_array(self) -> np.ndarray:
        """Return concatenated (128,) vector."""
        return np.concatenate([
            self.values, self.skills, self.interests, self.personality
        ])

    @classmethod
    def from_array(cls, arr: np.ndarray) -> "SpiritVector":
        """Reconstruct from a (128,) array."""
        if arr.shape != (VECTOR_TOTAL_DIM,):
            raise ValueError(f"Expected shape ({VECTOR_TOTAL_DIM},), got {arr.shape}")
        return cls(
            values=arr[0:32].copy(),
            skills=arr[32:64].copy(),
            interests=arr[64:96].copy(),
            personality=arr[96:128].copy(),
        )

    def __repr__(self) -> str:
        mag = float(np.linalg.norm(self.to_array()))
        return f"SpiritVector(magnitude={mag:.3f})"


@dataclass
class User:
    """A user in the Self_discovery platform."""
    id: str
    name: str
    spirit_vector: Optional[SpiritVector] = None
    planet_state: PlanetState = PlanetState.DARK_STAR

    @property
    def planet_activated(self) -> bool:
        return self.planet_state != PlanetState.DARK_STAR
