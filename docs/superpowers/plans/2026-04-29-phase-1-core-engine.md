# Phase 1: Core Engine Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the Self_discovery core vector engine — SpiritVector model, MBTI-to-vector mapping, cosine similarity, and nearest-neighbor search. All pure logic, independently testable.

**Architecture:** Python + numpy. Five focused modules: `models` (data structures), `vector` (vector ops), `mbti_data` (questions/answers), `mbti_mapping` (scoring → vector), `similarity` (cosine + neighbors). Each module has its own test file. MBTI logic is encapsulated behind a clean interface tagged `@PLACEHOLDER`.

**Tech Stack:** Python 3.10+, numpy

---

## File Map

| File | Responsibility |
|------|---------------|
| `Self_discovery/engine/__init__.py` | Package init, re-exports |
| `Self_discovery/engine/models.py` | SpiritVector, User dataclasses |
| `Self_discovery/engine/vector.py` | Create, normalize, weighted update |
| `Self_discovery/engine/mbti_data.py` | MBTI questions + answer options (@PLACEHOLDER) |
| `Self_discovery/engine/mbti_mapping.py` | Answer scores → spirit vector (@PLACEHOLDER) |
| `Self_discovery/engine/similarity.py` | Cosine similarity, top-k neighbors |
| `Self_discovery/tests/__init__.py` | Test package init |
| `Self_discovery/tests/test_vector.py` | Vector operation tests |
| `Self_discovery/tests/test_mbti_mapping.py` | MBTI mapping tests |
| `Self_discovery/tests/test_similarity.py` | Similarity + neighbor tests |

---

### Task 1: Project scaffold and data models

**Files:**
- Create: `Self_discovery/engine/__init__.py`
- Create: `Self_discovery/engine/models.py`
- Create: `Self_discovery/tests/__init__.py`

- [ ] **Step 1: Create package init**

`Self_discovery/engine/__init__.py`:
```python
"""Self_discovery core engine — Spirit Vector matching platform."""

from Self_discovery.engine.models import SpiritVector, User
from Self_discovery.engine.vector import (
    create_zero_vector,
    normalize_vector,
    update_vector,
)
from Self_discovery.engine.mbti_mapping import mbti_answers_to_vector
from Self_discovery.engine.similarity import cosine_similarity, find_nearest_neighbors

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
```

`Self_discovery/tests/__init__.py`:
```python
"""Tests for Self_discovery core engine."""
```

- [ ] **Step 2: Write data models test (failing)**

`Self_discovery/tests/test_models.py`:
```python
import numpy as np
from Self_discovery.engine.models import SpiritVector, User, PlanetState


def test_spirit_vector_to_array_and_back():
    sv = SpiritVector(
        values=np.ones(32),
        skills=np.full(32, 0.5),
        interests=np.zeros(32),
        personality=np.linspace(-1, 1, 32),
    )
    arr = sv.to_array()
    assert arr.shape == (128,)
    assert arr.dtype == np.float64

    restored = SpiritVector.from_array(arr)
    np.testing.assert_array_equal(restored.values, sv.values)
    np.testing.assert_array_equal(restored.skills, sv.skills)
    np.testing.assert_array_equal(restored.interests, sv.interests)
    np.testing.assert_array_equal(restored.personality, sv.personality)


def test_user_defaults():
    user = User(id="u1", name="测试用户")
    assert user.spirit_vector is None
    assert user.planet_state == PlanetState.DARK_STAR
    assert user.planet_activated is False


def test_user_with_vector():
    sv = SpiritVector(
        values=np.ones(32),
        skills=np.zeros(32),
        interests=np.full(32, -0.3),
        personality=np.zeros(32),
    )
    user = User(id="u1", name="测试用户", spirit_vector=sv, planet_state=PlanetState.ACTIVE)
    assert user.spirit_vector is not None
    assert user.planet_state == PlanetState.ACTIVE
    assert user.planet_activated is True
```

- [ ] **Step 3: Run test to verify it fails**

Run: `python -m pytest Self_discovery/tests/test_models.py -v`
Expected: FAIL — module not found

- [ ] **Step 4: Write data models**

`Self_discovery/engine/models.py`:
```python
"""Core data models for Self_discovery."""

from dataclasses import dataclass, field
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
```

- [ ] **Step 5: Run test to verify it passes**

Run: `python -m pytest Self_discovery/tests/test_models.py -v`
Expected: 2 PASS

- [ ] **Step 6: Commit**

```bash
git add Self_discovery/engine/__init__.py Self_discovery/engine/models.py Self_discovery/tests/__init__.py Self_discovery/tests/test_models.py
git commit -m "feat(engine): add SpiritVector and User data models"
```

---

### Task 2: Vector operations

**Files:**
- Create: `Self_discovery/engine/vector.py`
- Create: `Self_discovery/tests/test_vector.py`

- [ ] **Step 1: Write vector tests (failing)**

`Self_discovery/tests/test_vector.py`:
```python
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
    # Values should be in [-1, 1]
    assert np.all(arr >= -1.0)
    assert np.all(arr <= 1.0)
    # Not all zeros (random seed 42)
    assert not np.allclose(arr, 0)


def test_create_random_vector_deterministic():
    a = create_random_vector(seed=7)
    b = create_random_vector(seed=7)
    np.testing.assert_array_equal(a.to_array(), b.to_array())


def test_normalize_vector_zero():
    sv = create_zero_vector()
    normed = normalize_vector(sv)
    # Zero vector stays zero (avoid div by zero)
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
    # Original should be a positive scalar multiple of normalized
    ratio = arr / normed_arr
    # All non-zero components should have the same ratio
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
    # weight=0.3 means 30% new, 70% old
    updated = update_vector(old_sv, new_data, weight=0.3)

    expected_values = 0.3 * 0.8 + 0.7 * 0.0  # = 0.24
    np.testing.assert_allclose(updated.values, np.full(32, expected_values))
    np.testing.assert_allclose(updated.personality, np.full(32, -0.09))
    # interests stayed at 0 (both old and new are 0)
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
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `python -m pytest Self_discovery/tests/test_vector.py -v`
Expected: FAIL — module/function not found

- [ ] **Step 3: Write vector operations**

`Self_discovery/engine/vector.py`:
```python
"""Vector operations for SpiritVector creation, normalization, and evolution."""

import numpy as np
from Self_discovery.engine.models import SpiritVector, VECTOR_TOTAL_DIM, VECTOR_SEGMENTS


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
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `python -m pytest Self_discovery/tests/test_vector.py -v`
Expected: 9 PASS

- [ ] **Step 5: Commit**

```bash
git add Self_discovery/engine/vector.py Self_discovery/tests/test_vector.py
git commit -m "feat(engine): add vector operations — create, normalize, update"
```

---

### Task 3: MBTI question bank

**Files:**
- Create: `Self_discovery/engine/mbti_data.py`

> **Note:** This module is tagged `@PLACEHOLDER` — the MBTI test is a stand-in. The interface (`get_questions()`, `MBTIQuestion`, `MBTIAnswer`) is stable; only the question content and mapping logic need replacement when a custom test is designed.

- [ ] **Step 1: Write MBTI data module**

`Self_discovery/engine/mbti_data.py`:
```python
"""
@PLACEHOLDER — MBTI question bank.
Replace this entire module when a custom psychological test is designed.

Stable interface (do NOT change when replacing):
  - MBTIQuestion dataclass
  - MBTIAnswer dataclass
  - MBTI_DIMENSIONS dict
  - get_questions() -> list[MBTIQuestion]
  - score_to_percentile(raw_score: int, total: int) -> float
"""

from dataclasses import dataclass
from typing import Literal

# ── MBTI dimension keys ──────────────────────────────────────────
MBTI_DIMENSIONS = {
    "EI": "Extraversion (E) vs Introversion (I)",
    "SN": "Sensing (S) vs Intuition (N)",
    "TF": "Thinking (T) vs Feeling (F)",
    "JP": "Judging (J) vs Perceiving (P)",
}

DimensionKey = Literal["EI", "SN", "TF", "JP"]


@dataclass(frozen=True)
class MBTIQuestion:
    """A single MBTI question.

    dimension: which MBTI axis this question measures (EI/SN/TF/JP)
    text: the question text
    positive_pole: what a "strongly agree" means (e.g. 'E' for EI questions)
    negative_pole: what a "strongly disagree" means (e.g. 'I' for EI questions)
    """
    id: int
    dimension: DimensionKey
    text: str
    positive_pole: str  # the trait associated with "strongly agree"
    negative_pole: str  # the trait associated with "strongly disagree"


@dataclass(frozen=True)
class MBTIAnswer:
    """A user's answer to one MBTI question.

    score: -3 (strongly disagree) to +3 (strongly agree)
    """
    question_id: int
    score: int  # range [-3, 3]


# ── Likert scale labels ───────────────────────────────────────────
LIKERT_OPTIONS: list[tuple[int, str]] = [
    (-3, "非常不同意"),
    (-2, "不同意"),
    (-1, "有点不同意"),
    (0, "中立"),
    (1, "有点同意"),
    (2, "同意"),
    (3, "非常同意"),
]


def score_to_percentile(raw_score: int, total_questions: int) -> float:
    """Convert a raw dimension score to a percentile in [-1, 1].

    Each question contributes [-3, 3]. The raw score is summed across
    all questions for a dimension, then normalized.

    Returns a value in [-1, 1]:
      - Positive = leaning toward the first pole (e.g. E, S, T, J)
      - Negative = leaning toward the second pole (e.g. I, N, F, P)
    """
    max_possible = total_questions * 3
    if max_possible == 0:
        return 0.0
    return raw_score / max_possible  # clips to [-1, 1]


# ── Question bank (60 questions, 15 per dimension) ─────────────────
# fmt: off
_MBTI_QUESTIONS: list[MBTIQuestion] = [
    # ── EI: Extraversion vs Introversion (15 questions) ──────────
    MBTIQuestion(1, "EI", "在社交聚会中，我感到精力充沛", "E (外向)", "I (内向)"),
    MBTIQuestion(2, "EI", "我喜欢成为众人关注的焦点", "E (外向)", "I (内向)"),
    MBTIQuestion(3, "EI", "我更喜欢与少数几个密友深入交流，而非大型聚会", "I (内向)", "E (外向)"),
    MBTIQuestion(4, "EI", "独处一段时间后，我感到精力恢复", "I (内向)", "E (外向)"),
    MBTIQuestion(5, "EI", "我倾向于先行动后思考", "E (外向)", "I (内向)"),
    MBTIQuestion(6, "EI", "结识新朋友对我来说是令人兴奋的事", "E (外向)", "I (内向)"),
    MBTIQuestion(7, "EI", "我在说话时倾向于边想边说", "E (外向)", "I (内向)"),
    MBTIQuestion(8, "EI", "我更喜欢书面沟通而非口头沟通", "I (内向)", "E (外向)"),
    MBTIQuestion(9, "EI", "在群体中我通常是主动发起对话的人", "E (外向)", "I (内向)"),
    MBTIQuestion(10, "EI", "长时间的社交后我需要独处来恢复", "I (内向)", "E (外向)"),
    MBTIQuestion(11, "EI", "我更喜欢团队合作而非独立工作", "E (外向)", "I (内向)"),
    MBTIQuestion(12, "EI", "我对社交场合感到自在", "E (外向)", "I (内向)"),
    MBTIQuestion(13, "EI", "我倾向于先思考再回应", "I (内向)", "E (外向)"),
    MBTIQuestion(14, "EI", "我更喜欢热闹的环境而非安静的环境", "E (外向)", "I (内向)"),
    MBTIQuestion(15, "EI", "我可以和陌生人轻松地展开对话", "E (外向)", "I (内向)"),

    # ── SN: Sensing vs Intuition (15 questions) ──────────────────
    MBTIQuestion(16, "SN", "我更关注事实和细节，而非整体图景", "S (感觉)", "N (直觉)"),
    MBTIQuestion(17, "SN", "我喜欢探索抽象的概念和理论", "N (直觉)", "S (感觉)"),
    MBTIQuestion(18, "SN", "我倾向于相信过去的经验而非直觉", "S (感觉)", "N (直觉)"),
    MBTIQuestion(19, "SN", "我经常思考未来的可能性", "N (直觉)", "S (感觉)"),
    MBTIQuestion(20, "SN", "我更关注眼前实际的事物而非想象中的可能", "S (感觉)", "N (直觉)"),
    MBTIQuestion(21, "SN", "我喜欢用隐喻和类比来表达想法", "N (直觉)", "S (感觉)"),
    MBTIQuestion(22, "SN", "我更喜欢按部就班的步骤而非即兴发挥", "S (感觉)", "N (直觉)"),
    MBTIQuestion(23, "SN", "新想法和概念让我感到兴奋", "N (直觉)", "S (感觉)"),
    MBTIQuestion(24, "SN", "我重视实践经验多于理论知识", "S (感觉)", "N (直觉)"),
    MBTIQuestion(25, "SN", "我经常在看似无关的事物间发现联系", "N (直觉)", "S (感觉)"),
    MBTIQuestion(26, "SN", "我更喜欢处理具体问题而非抽象问题", "S (感觉)", "N (直觉)"),
    MBTIQuestion(27, "SN", "我相信灵感和直觉可以指导决策", "N (直觉)", "S (感觉)"),
    MBTIQuestion(28, "SN", "我关注当下多于未来", "S (感觉)", "N (直觉)"),
    MBTIQuestion(29, "SN", "我喜欢打破常规寻找新的做事方式", "N (直觉)", "S (感觉)"),
    MBTIQuestion(30, "SN", "我偏好已验证的方法而非实验性的方法", "S (感觉)", "N (直觉)"),

    # ── TF: Thinking vs Feeling (15 questions) ───────────────────
    MBTIQuestion(31, "TF", "在做决策时，我优先考虑逻辑而非情感", "T (思考)", "F (情感)"),
    MBTIQuestion(32, "TF", "我很容易感知他人的情绪状态", "F (情感)", "T (思考)"),
    MBTIQuestion(33, "TF", "我认为公平比怜悯更重要", "T (思考)", "F (情感)"),
    MBTIQuestion(34, "TF", "批评他人时我担心伤害他们的感受", "F (情感)", "T (思考)"),
    MBTIQuestion(35, "TF", "我倾向于客观分析问题而非考虑人的因素", "T (思考)", "F (情感)"),
    MBTIQuestion(36, "TF", "看到他人情绪激动我也会被感染", "F (情感)", "T (思考)"),
    MBTIQuestion(37, "TF", "我认为真理比和谐更重要", "T (思考)", "F (情感)"),
    MBTIQuestion(38, "TF", "我经常根据'感觉对不对'来做决定", "F (情感)", "T (思考)"),
    MBTIQuestion(39, "TF", "我更看重效率而非人际关系的融洽", "T (思考)", "F (情感)"),
    MBTIQuestion(40, "TF", "我擅长调解人际冲突", "F (情感)", "T (思考)"),
    MBTIQuestion(41, "TF", "我更相信数据和证据而非直觉", "T (思考)", "F (情感)"),
    MBTIQuestion(42, "TF", "维护群体和谐对我来说很重要", "F (情感)", "T (思考)"),
    MBTIQuestion(43, "TF", "我在辩论时关注对方论点中的逻辑漏洞", "T (思考)", "F (情感)"),
    MBTIQuestion(44, "TF", "当我做决策时我会考虑它对每个人的影响", "F (情感)", "T (思考)"),
    MBTIQuestion(45, "TF", "我认为客观标准比个人情况更重要", "T (思考)", "F (情感)"),

    # ── JP: Judging vs Perceiving (15 questions) ─────────────────
    MBTIQuestion(46, "JP", "我喜欢提前制定计划并按计划行事", "J (判断)", "P (感知)"),
    MBTIQuestion(47, "JP", "我喜欢保持选择的开放性，而非过早决定", "P (感知)", "J (判断)"),
    MBTIQuestion(48, "JP", "截止日期能让我更有动力完成工作", "J (判断)", "P (感知)"),
    MBTIQuestion(49, "JP", "我倾向于随机应变而非按计划行事", "P (感知)", "J (判断)"),
    MBTIQuestion(50, "JP", "整洁有序的环境让我感到舒适", "J (判断)", "P (感知)"),
    MBTIQuestion(51, "JP", "我享受自发和即兴的活动", "P (感知)", "J (判断)"),
    MBTIQuestion(52, "JP", "我喜欢在做决定前收集所有必要信息", "J (判断)", "P (感知)"),
    MBTIQuestion(53, "JP", "计划被打乱时我很容易适应", "P (感知)", "J (判断)"),
    MBTIQuestion(54, "JP", "我倾向于完成一件事后再开始下一件", "J (判断)", "P (感知)"),
    MBTIQuestion(55, "JP", "多变和灵活的生活节奏适合我", "P (感知)", "J (判断)"),
    MBTIQuestion(56, "JP", "我对不确定性的容忍度较低", "J (判断)", "P (感知)"),
    MBTIQuestion(57, "JP", "我经常在最后一刻才完成任务", "P (感知)", "J (判断)"),
    MBTIQuestion(58, "JP", "我喜欢明确的结构和规则", "J (判断)", "P (感知)"),
    MBTIQuestion(59, "JP", "我认为过程比结果更重要", "P (感知)", "J (判断)"),
    MBTIQuestion(60, "JP", "提前规划旅行让我感到安心", "J (判断)", "P (感知)"),
]
# fmt: on


def get_questions() -> list[MBTIQuestion]:
    """Return the full MBTI question bank. @PLACEHOLDER — replace with custom test."""
    return list(_MBTI_QUESTIONS)


def get_questions_by_dimension(dimension: DimensionKey) -> list[MBTIQuestion]:
    """Return questions filtered by MBTI dimension."""
    return [q for q in _MBTI_QUESTIONS if q.dimension == dimension]
```

- [ ] **Step 2: Write data validation test**

`Self_discovery/tests/test_mbti_data.py`:
```python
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
    # All answers at +3
    result = score_to_percentile(raw_score=45, total_questions=15)
    assert pytest.approx(result) == 1.0


def test_score_to_percentile_min():
    # All answers at -3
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
```

- [ ] **Step 3: Run tests to verify they pass**

Run: `python -m pytest Self_discovery/tests/test_mbti_data.py -v`
Expected: 10 PASS

- [ ] **Step 4: Commit**

```bash
git add Self_discovery/engine/mbti_data.py Self_discovery/tests/test_mbti_data.py
git commit -m "feat(engine): add MBTI question bank — 60 questions, 15 per dimension (@PLACEHOLDER)"
```

---

### Task 4: MBTI answers → SpiritVector mapping

**Files:**
- Create: `Self_discovery/engine/mbti_mapping.py`

> **Note:** This module is tagged `@PLACEHOLDER`. The interface `mbti_answers_to_vector(answers) -> SpiritVector` is stable; only the internal mapping logic needs replacement.

- [ ] **Step 1: Write mapping tests (failing)**

Add to `Self_discovery/tests/test_mbti_mapping.py`:
```python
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
    # Answer all EI questions with +3 (strongly Extrovert)
    answers = [MBTIAnswer(question_id=q.id, score=3 if q.dimension == "EI" else 0)
               for q in get_questions()]
    scores = compute_dimension_scores(answers)
    # EI: 15 questions * 3 = 45, normalized = 1.0
    assert pytest.approx(scores["EI"]) == 1.0


def test_compute_dimension_scores_all_min_ei():
    # Answer all EI questions with -3 (strongly Introvert)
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
    """MBTI should only populate the personality segment (indices 96:128).
    Values, skills, interests should remain zero."""
    questions = get_questions()
    answers = [MBTIAnswer(question_id=q.id, score=3) for q in questions]
    sv = mbti_answers_to_vector(answers)

    np.testing.assert_array_equal(sv.values, np.zeros(32))
    np.testing.assert_array_equal(sv.skills, np.zeros(32))
    np.testing.assert_array_equal(sv.interests, np.zeros(32))
    # Personality should NOT be all zeros (answers were given)
    assert not np.allclose(sv.personality, np.zeros(32))


def test_mbti_answers_to_vector_with_empty_answers():
    sv = mbti_answers_to_vector([])
    arr = sv.to_array()
    np.testing.assert_array_equal(arr, np.zeros(VECTOR_TOTAL_DIM))
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `python -m pytest Self_discovery/tests/test_mbti_mapping.py -v`
Expected: FAIL — module/function not found

- [ ] **Step 3: Write MBTI mapping logic**

`Self_discovery/engine/mbti_mapping.py`:
```python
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

    A small random seed derived from the score pattern ensures deterministic
    variation within each band (so not all 8 values are identical).
    """
    personality = np.zeros(32)

    # Map each dimension to its 8-slot band, with slight structured variation
    dimension_bands = {
        "EI": (0, 8),
        "SN": (8, 16),
        "TF": (16, 24),
        "JP": (24, 32),
    }

    for dim, (start, end) in dimension_bands.items():
        base = scores[dim]
        # Create a deterministic variation pattern within the band
        # using sinusoidal offsets so the 8 values spread around the base
        offsets = np.sin(np.linspace(0, np.pi, 8) * (abs(base) + 1)) * 0.15 * (1 - abs(base))
        band_values = np.full(8, base) + offsets
        # Clamp to [-1, 1]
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
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `python -m pytest Self_discovery/tests/test_mbti_mapping.py -v`
Expected: 10 PASS

- [ ] **Step 5: Commit**

```bash
git add Self_discovery/engine/mbti_mapping.py Self_discovery/tests/test_mbti_mapping.py
git commit -m "feat(engine): add MBTI answers → SpiritVector mapping (@PLACEHOLDER)"
```

---

### Task 5: Cosine similarity and nearest neighbors

**Files:**
- Create: `Self_discovery/engine/similarity.py`
- Create: `Self_discovery/tests/test_similarity.py`

- [ ] **Step 1: Write similarity tests (failing)**

`Self_discovery/tests/test_similarity.py`:
```python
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
    # Zero vector: cosine similarity is undefined, return 0.0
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
    # Diagonal should be 1.0 (self-similarity)
    for i in range(5):
        assert pytest.approx(matrix[i, i], abs=1e-6) == 1.0
    # Symmetric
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
    # Target user should not be in neighbors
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
    # Should be sorted descending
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
    # Add a user with no vector
    no_vector_user = User(id="u_ghost", name="幽灵")
    all_users = users_with_vectors + [no_vector_user]

    target = users_with_vectors[0]
    neighbors = find_nearest_neighbors(target, all_users, k=4)
    assert len(neighbors) == 4
    # Ghost should not appear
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
    # Values should be finite
    assert np.all(np.isfinite(coords))


def test_compute_2d_coordinates_preserves_neighborhood():
    """Nearby users in 128D should be roughly nearby in 2D (not exact)."""
    # Create two clusters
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
    # Users 0-4 belong to cluster A, users 10-14 to cluster B
    centroid_a = coords[:5].mean(axis=0)
    centroid_b = coords[10:15].mean(axis=0)
    # Clusters should be separated
    dist_between = np.linalg.norm(centroid_a - centroid_b)
    # Intra-cluster distances should be smaller
    intra_a = np.mean([np.linalg.norm(coords[i] - centroid_a) for i in range(5)])
    intra_b = np.mean([np.linalg.norm(coords[i] - centroid_b) for i in range(10, 15)])
    assert dist_between > intra_a
    assert dist_between > intra_b
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `python -m pytest Self_discovery/tests/test_similarity.py -v`
Expected: FAIL — module/function not found

- [ ] **Step 3: Write similarity module**

`Self_discovery/engine/similarity.py`:
```python
"""Cosine similarity, similarity matrix, and nearest neighbor search."""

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
    # Clamp to [-1, 1] to handle floating-point edge cases
    return float(np.clip(sim, -1.0, 1.0))


def compute_similarity_matrix(users: list[User]) -> np.ndarray:
    """Compute N×N pairwise cosine similarity matrix.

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

    Uses PCA (Principal Component Analysis) for dimensionality reduction.
    This is a simple, deterministic method suitable for Phase 1.

    Users without a spirit_vector are placed at origin.
    Returns (N, 2) array of coordinates.
    """
    valid_indices = [i for i, u in enumerate(users) if u.spirit_vector is not None]
    n = len(users)
    coords = np.zeros((n, 2))

    if len(valid_indices) < 2:
        return coords

    # Stack valid vectors into a matrix
    data = np.vstack([users[i].spirit_vector.to_array() for i in valid_indices])

    # Center the data
    mean = data.mean(axis=0)
    centered = data - mean

    # SVD for PCA (works even with small sample sizes)
    # U @ S @ Vt = centered
    U, S, Vt = np.linalg.svd(centered, full_matrices=False)

    # First 2 principal components
    projected = (U[:, :2] * S[:2])  # shape (m, 2)

    # Scale to a reasonable visualization range
    if projected.shape[0] > 1:
        max_abs = np.max(np.abs(projected))
        if max_abs > 1e-10:
            projected = projected / max_abs * 10.0  # scale to [-10, 10]

    # Place back into full array
    for idx, vi in enumerate(valid_indices):
        coords[vi] = projected[idx]

    return coords
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `python -m pytest Self_discovery/tests/test_similarity.py -v`
Expected: 11 PASS

- [ ] **Step 5: Commit**

```bash
git add Self_discovery/engine/similarity.py Self_discovery/tests/test_similarity.py
git commit -m "feat(engine): add cosine similarity, neighbor search, and 2D PCA projection"
```

---

### Task 6: Run all tests and final commit

- [ ] **Step 1: Run full test suite**

Run: `python -m pytest Self_discovery/tests/ -v`
Expected: ALL PASS (2 models + 9 vector + 10 data + 10 mapping + 11 similarity = 42 tests)

- [ ] **Step 2: Final commit**

```bash
git add Self_discovery/
git commit -m "feat(engine): Phase 1 complete — SpiritVector engine with MBTI mapping, similarity, and 2D projection"
```

---

## Phase 1 Completion Checklist

- [x] SpiritVector data model (128-dim: values/skills/interests/personality)
- [x] User data model with planet states (DARK_STAR, ACTIVE, EVOLVING)
- [x] Vector operations (create zero, random, normalize, weighted update)
- [x] MBTI question bank (60 questions, 4 dimensions × 15 each)
- [x] MBTI answer scoring and dimension aggregation
- [x] MBTI → personality segment mapping
- [x] Cosine similarity between two vectors
- [x] Pairwise similarity matrix
- [x] Top-k nearest neighbor search
- [x] 2D PCA projection for visualization
- [x] Zero-vector edge case handling
- [x] Missing vector graceful degradation
- [x] All modules tagged with `@PLACEHOLDER` where appropriate
