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
