# Self_discovery — 星际云图

> **感知自我灵魂，寻找同路者。** 一个以 AI 向量匹配为引擎、以星际宇宙为隐喻的深度社交平台原型。

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

---

## 这是什么？

Self_discovery 是一个理念驱动的社交平台原型。它的表面是"志同道合的交友"，底层是一套**通用 AI 向量匹配引擎**。

核心理念：
- **你不看脸，看灵魂坐标** — 用高维向量（灵向量）刻画每个用户的价值观、兴趣、性格和行为
- **向量距离 = 灵魂契合度** — 匹配度越高的用户，在星际云图中距离越近
- **行为即坐标** — 你的一切表达都在塑造你的灵向量，它随着你的成长而演化

---

## 项目结构

```
Self_discovery/
├── engine/                    # Python 核心引擎
│   ├── models.py              # 数据模型：SpiritVector(128维), User, PlanetState
│   ├── mbti_data.py           # MBTI 题库（60题，@PLACEHOLDER 可替换为定制测试）
│   ├── mbti_mapping.py        # MBTI 答案 → 灵向量映射
│   ├── vector.py              # 向量操作：创建、归一化、滑动更新
│   └── similarity.py          # 余弦相似度、最近邻搜索、PCA 二维投影
├── tests/                     # 单元测试（pytest）
│   ├── test_models.py
│   ├── test_mbti_data.py
│   ├── test_mbti_mapping.py
│   ├── test_vector.py
│   └── test_similarity.py
├── web/
│   └── index.html             # 3D 星际云图前端（Three.js）
├── docs/
│   ├── project-brief.md       # 完整项目理念文档
│   └── superpowers/           # 各阶段设计规范 & 实施计划
├── .gitignore
├── LICENSE
└── README.md
```

---

## 技术栈

| 层 | 技术 |
|---|------|
| **AI 向量引擎** | Python, NumPy, PCA/SVD, 余弦相似度 |
| **前端可视化** | Three.js (CDN), WebGL, 3D 粒子系统 |
| **测试** | pytest |

---

## 快速开始

### 1. 运行测试

```bash
# 安装依赖
pip install numpy pytest

# 运行全部测试
cd Self_discovery
python -m pytest tests/ -v
```

### 2. 启动前端

直接用浏览器打开 `web/index.html` 即可看到 3D 星际云图。

### 3. 使用引擎

```python
from engine.models import SpiritVector, User
from engine.mbti_mapping import mbti_answers_to_vector
from engine.similarity import find_nearest_neighbors, compute_2d_coordinates
from engine.vector import update_vector

# 从 MBTI 测试答案创建灵向量
sv = mbti_answers_to_vector(answers)

# 找最相似的用户
neighbors = find_nearest_neighbors(target_user, all_users, k=10)

# 计算 2D 坐标用于可视化
coords = compute_2d_coordinates(all_users)
```

---

## 核心概念

### 🧬 灵向量（Spirit Vector）

128 维向量，由四个区段组成：

| 维度 | 索引范围 | 内容 |
|------|---------|------|
| **价值观** | 0-31 | 世界观、人生观、道德观 |
| **技能/知识** | 32-63 | 专业背景、擅长领域 |
| **兴趣偏好** | 64-95 | 爱好、内容消费习惯 |
| **性格/行为** | 96-127 | MBTI、沟通风格、决策方式 |

- **初始基准**：通过心理测试（当前用 MBTI 占位，已标记 `@PLACEHOLDER`）生成
- **动态演化**：用户行为持续更新（指数移动平均，默认权重 0.1）
- **可替换**：MBTI 相关代码集中封装，方便替换为定制测试

### 🌌 星际云图（Star Cloud）

- 每个用户是一颗**星球**
- 向量匹配度越高 → 星球距离越近
- 两种视角：**全局俯瞰**（PCA 二维投影）+ **第一人称漫游**（WASD 探索）
- **不标注性别** — 完全隐去外在标签

### 🚪 星际之门（Star Gate）

三种隐私模式：
- **开放**：任何人可进入浏览
- **关闭**：完全不可见（暗星）
- **问答之门**：访客回答球主设定的问题，球主审阅后手动开放

### 🪐 星球进化

- **生长**：内容积累 → 体积增长（有上限）
- **进化**：达到临界值 → 变色 + 坍缩重生 → 新周期
- **目标**：激励持续创作，而非一次性填充后沉寂

---

## 开发阶段

| 阶段 | 内容 | 状态 |
|------|------|------|
| Phase 1 | 核心引擎：灵向量模型、MBTI 映射、相似度计算、PCA 投影 | ✅ 完成 |
| Phase 2 | 星际云图：3D 可视化、星球系统、全局/第一人称视角 | ✅ 完成 |
| Phase 3 | 内容层：用户星球中的文章、观点、话题讨论 | ✅ 完成 |
| Phase 4 | 交互层：点赞、星痕（评论）、星际对话、银河广场 | ✅ 完成 |

---

## 贡献指南

欢迎任何形式的贡献！无论是新功能、文档改进、Bug 修复，还是新的想法。

1. Fork 本项目
2. 创建你的特性分支 (`git checkout -b feature/amazing-idea`)
3. 确保测试通过 (`python -m pytest tests/ -v`)
4. 提交你的改动 (`git commit -m 'feat: add amazing idea'`)
5. 推送到分支 (`git push origin feature/amazing-idea`)
6. 发起 Pull Request

### 提交规范

本项目使用 [Conventional Commits](https://www.conventionalcommits.org/)：
- `feat:` 新功能
- `fix:` 修复
- `docs:` 文档
- `refactor:` 重构
- `test:` 测试
- `chore:` 杂项

---

## 灵感来源

- TensorFlow Embedding Projector — AI 向量可视化美学
- No Man's Sky / Elite Dangerous — 宇宙探索沉浸感
- Soul — "不看脸"的交友理念，但用价值观替代恋爱驱动

---

## 许可证

MIT License — 详见 [LICENSE](LICENSE)

---

*Built with ideas, vectors, and starlight.*
