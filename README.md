# Self_discovery — Star Cloud

> **Know your soul. Find your people.** A social platform prototype that turns personal behavior into interstellar coordinates, powered by an AI vector matching engine.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

---

## What Is This?

Self_discovery is a social platform prototype that **converts personal behavior into star coordinates**.

### How It Works

```
Everything you do (comments, likes, articles, browsing...)
        ↓
    AI long-term memory continuously accumulates
        ↓
    Converted into a high-dimensional vector → your planet ignites
        ↓
    Your planet appears in the Star Cloud
        ↓
    Interact with other planets: browse, like, star-traces (comments), star-chats (DMs)
```

**Your planet is the projection of your soul.** Every article you publish, every discussion you join, every like you give, even how long you stay on a page — every action shapes your vector, and your vector determines where you sit in the Star Cloud. The closer someone is to you in values, interests, and personality, the nearer their planet appears.

> **Note: This is a concept demo.** This project presents a vision for a new form of social networking in the AI era — one where your behaviors become your coordinates. Because the system requires large-scale personal behavioral data to function fully, it would be best implemented by major platforms (X, Bilibili, WeChat, etc.) or large-model providers as an opt-in feature or plugin, **with explicit user authorization** or by allowing users to import their own behavioral data directly.

Core ideas:
- **Behavior is your coordinate** — Every action (comments, likes, articles, browsing history) continuously reshapes your Spirit Vector
- **Vector distance = soul resonance** — The higher the match between two people, the closer their planets naturally gravitate
- **No faces, no gender labels** — External identity markers are stripped away. You are defined solely by your position in vector space

---

## Project Structure

```
Self_discovery/
├── engine/                    # Python core engine
│   ├── models.py              # Data models: SpiritVector (128-dim), User, PlanetState
│   ├── mbti_data.py           # MBTI question bank (60 questions, @PLACEHOLDER, replaceable)
│   ├── mbti_mapping.py        # MBTI answers → Spirit Vector mapping
│   ├── vector.py              # Vector operations: create, normalize, moving-average update
│   └── similarity.py          # Cosine similarity, nearest-neighbor search, PCA 2D projection
├── tests/                     # Unit tests (pytest)
│   ├── test_models.py
│   ├── test_mbti_data.py
│   ├── test_mbti_mapping.py
│   ├── test_vector.py
│   └── test_similarity.py
├── web/
│   └── index.html             # 3D Star Cloud frontend (Three.js)
├── docs/
│   ├── project-brief.md       # Full project vision document
│   └── superpowers/           # Phase-by-phase design specs & implementation plans
├── .gitignore
├── LICENSE
└── README.md
```

---

## Tech Stack

| Layer | Technology |
|-------|-------------|
| **AI Vector Engine** | Python, NumPy, PCA/SVD, Cosine Similarity |
| **Frontend Visualization** | Three.js (CDN), WebGL, 3D Particle System |
| **Testing** | pytest |

---

## Quick Start

### 1. Run Tests

```bash
# Install dependencies
pip install numpy pytest

# Run all tests
cd Self_discovery
python -m pytest tests/ -v
```

### 2. Launch the Frontend

Open `web/index.html` in your browser to explore the 3D Star Cloud.

### 3. Use the Engine

```python
from engine.models import SpiritVector, User
from engine.mbti_mapping import mbti_answers_to_vector
from engine.similarity import find_nearest_neighbors, compute_2d_coordinates
from engine.vector import update_vector

# Create a Spirit Vector from MBTI test answers
sv = mbti_answers_to_vector(answers)

# Find the most similar users
neighbors = find_nearest_neighbors(target_user, all_users, k=10)

# Compute 2D coordinates for visualization
coords = compute_2d_coordinates(all_users)
```

---

## Core Concepts

### 🧬 Spirit Vector

A 128-dimensional vector divided into four segments:

| Dimension | Index Range | Content |
|-----------|-------------|---------|
| **Values** | 0-31 | Worldview, life philosophy, moral compass |
| **Skills / Knowledge** | 32-63 | Professional background, areas of expertise |
| **Interests** | 64-95 | Hobbies, content consumption habits |
| **Personality / Behavior** | 96-127 | MBTI, communication style, decision-making patterns |

- **Initial baseline**: Generated via a psychological test (currently using MBTI as a placeholder, annotated `@PLACEHOLDER`)
- **Dynamic evolution**: Continuously updated by user behavior (exponential moving average, default weight 0.1)
- **Replaceable**: MBTI logic is isolated and annotated, making it straightforward to swap in a custom test

### 🌌 Star Cloud

- Every user is a **planet**
- Higher vector match → planets appear closer together
- Two view modes: **Global overview** (PCA 2D projection) + **First-person exploration** (WASD navigation)
- **No gender labels** — all surface-level identity markers are hidden

### 🚪 Star Gate

Three privacy modes:
- **Open**: Anyone can enter and browse
- **Closed**: Completely invisible (dark star)
- **Question Gate**: Visitors must answer questions set by the planet owner, who reviews and manually grants access

### 🪐 Planet Evolution

- **Growth**: Content accumulation → planet expands in volume (capped)
- **Evolution**: Reaching threshold → color shift + collapse into a smaller form + new cycle begins
- **Goal**: Encourage continuous creation, not a one-time content dump followed by silence

---

## Development Phases

| Phase | Scope | Status |
|-------|-------|--------|
| Phase 1 | Core Engine: Spirit Vector model, MBTI mapping, similarity computation, PCA projection | ✅ Complete |
| Phase 2 | Star Cloud: 3D visualization, planet system, global / first-person views | ✅ Complete |
| Phase 3 | Content Layer: articles, opinions, topic discussions within user planets | ✅ Complete |
| Phase 4 | Interaction Layer: likes, star-traces (comments), star-chats (DMs), Galactic Plaza | ✅ Complete |

---

## Contributing

All contributions are welcome — new features, documentation improvements, bug fixes, or fresh ideas.

1. Fork this repository
2. Create your feature branch (`git checkout -b feature/amazing-idea`)
3. Make sure tests pass (`python -m pytest tests/ -v`)
4. Commit your changes (`git commit -m 'feat: add amazing idea'`)
5. Push to the branch (`git push origin feature/amazing-idea`)
6. Open a Pull Request

### Commit Convention

This project follows [Conventional Commits](https://www.conventionalcommits.org/):
- `feat:` new feature
- `fix:` bug fix
- `docs:` documentation
- `refactor:` code refactoring
- `test:` testing
- `chore:` maintenance

---

## Inspiration

- TensorFlow Embedding Projector — the aesthetic of AI vector visualization
- No Man's Sky / Elite Dangerous — the immersion of cosmic exploration

---

## License

MIT License — see [LICENSE](LICENSE)

---

*Built with ideas, vectors, and starlight.*
