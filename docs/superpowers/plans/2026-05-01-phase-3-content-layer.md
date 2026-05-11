# Phase 3: Content Layer Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add planet interior full-screen view with content card waterfall, comments, and content publishing — all localStorage-backed.

**Architecture:** All changes in a single HTML file `index.html`. New HTML overlay `#planet-interior` for the full-screen interior view. CSS Grid waterfall for content cards. JS mock data generator seeded by planet MBTI type. Camera animation: lerp to target position on planet click, lerp back on exit.

**Tech Stack:** Vanilla HTML/CSS/JS, Three.js 0.170 (existing), CSS Grid, localStorage

**File:** `D:/cursor_workspace/Self_discovery/web/index.html`

---

## File Structure

| Section | What It Does |
|---------|-------------|
| `#planet-interior` HTML | Full-screen overlay with nav bar + content grid container |
| CSS (~120 lines) | Interior view styles, card grid, detail view, publish form |
| `generateMockContent(planetId, personality)` | Generates 3-8 articles/topic opinions per planet |
| `openPlanetInterior(user)` | Camera push-in + show interior view |
| `closePlanetInterior()` | Camera pull-back + hide interior view |
| `renderCardWall(contents)` | Populates CSS Grid with content cards |
| `openCardDetail(content)` | Expands card to full detail + comments |
| Comment & publish functions | localStorage CRUD operations |

---

### Task 1: Mock Content Data Generator

**Files:** Modify: `D:/cursor_workspace/Self_discovery/web/index.html:1590` (after buildStarCloud)

- [ ] **Step 1: Add mock content generator function**

```js
// ── Mock Content Generator ──
const MOCK_TOPICS = [
  'AI 是否有自我意识', '时间的本质是线性的吗', '自由意志是否存在',
  '传统手工艺在数字时代的价值', '稳定生活与冒险精神如何平衡',
  '活在当下的真正含义', '自由的边界在哪里',
  '爱是一种选择还是一种感觉', '完美的社会形态存在吗',
  '知识与智慧的区别', '孤独是诅咒还是礼物',
  '语言如何塑造我们的思维', '美是客观存在还是主观感受',
];

const MOCK_TITLES_BY_TEMPERAMENT = {
  NT: [
    '从哥德尔不完备定理看认知的边界', '量子纠缠与非定域性的哲学意涵',
    '理性决策的迷思：我们真的在思考吗', '技术奇点临近：人类文明的十字路口',
    '信息熵与知识结构的演化', '逻辑的尽头：当理性遇见悖论',
  ],
  SJ: [
    '一门手艺，一生修行', '清晨五点的菜市场：秩序中的生命力',
    '家的意义：空间与记忆的交织', '传统不是枷锁：在变化中守护不变',
    '稳定的力量：为什么我们需要锚点', '日常的仪式感：从一杯茶说起',
  ],
  SP: [
    '独自穿越戈壁的七天', '悬崖边的舞蹈：恐惧与自由',
    '感官之旅：香料市场里的世界', '不确定性是最好的指南针',
    '即兴的快乐：没有计划的周末', '极限运动教会我的事',
  ],
  NF: [
    '在碎片化的时代寻找完整的自己', '共情的深度：理解他人是一种能力',
    '乌托邦的碎片：我们还能想象更好吗', '温柔的勇气：在不完美的世界里坚持',
    '爱的语言：超越言语的连接', '灵魂的暗夜与黎明',
  ],
};

function getPersonalityTemperament(scores) {
  const s = scores.SN > 0, n = scores.SN < 0;
  const t = scores.TF > 0, f = scores.TF < 0;
  const j = scores.JP > 0, p = scores.JP < 0;
  if (n && t) return 'NT';
  if (s && j) return 'SJ';
  if (s && p) return 'SP';
  return 'NF';
}

function generateMockContent(planetId, vector) {
  const scores = getPersonalityScores(vector);
  const temperament = getPersonalityTemperament(scores);
  const seed = Math.floor((scores.EI * 1000 + scores.SN * 100 + scores.TF * 10 + scores.JP) | 0);
  const rng = (s) => { s = (s * 1103515245 + 12345) & 0x7fffffff; return (s % 10000) / 10000; };

  const count = 3 + Math.floor(rng(seed) * 6);
  const contents = [];
  let s = seed + 100;

  for (let i = 0; i < count; i++) {
    const type = rng(s++) > 0.4 ? 'article' : 'topic_opinion';
    const titles = MOCK_TITLES_BY_TEMPERAMENT[temperament];
    const title = titles[Math.floor(rng(s++) * titles.length)];
    const topic = type === 'topic_opinion' ? MOCK_TOPICS[Math.floor(rng(s++) * MOCK_TOPICS.length)] : null;

    const dateOffset = Math.floor(rng(s++) * 365 * 3);
    const date = new Date(Date.now() - dateOffset * 86400000);
    const commentCount = Math.floor(rng(s++) * 8);

    const summaries = {
      NT: [
        '当我们试图用逻辑来理解世界时，或许忽略了认知本身的局限。这篇文章探讨了理性与直觉之间的微妙关系。',
        '科技的发展并不只是工具层面的进步，更是对人类存在方式的一次重新定义。',
        '在信息洪流中，真正的挑战不是获取知识，而是建立有意义的认知结构。',
      ],
      SJ: [
        '细节里藏着时间的重量。每一次重复的动作，都是对生活本身的致敬与确认。',
        '稳定不是停滞，而是在变化中找到属于自己的节奏和准则。',
        '传统的价值不在于怀旧，而在于它提供了理解当下的一种坐标系。',
      ],
      SP: [
        '在极限的边缘，我发现恐惧背后藏着一种从未体验过的自由感。',
        '生命中最珍贵的时刻往往是那些未经计划的、纯粹的当下。',
        '感官是全开放的，世界以一种无法被语言描述的方式涌入。',
      ],
      NF: [
        '共情不是软弱，而是一种需要极大勇气的深度连接能力。',
        '在不完美的世界里，我们依然可以守护内心对美好的想象与追求。',
        '灵魂的深度不在于经历了多少，而在于每一次经历后的内省与成长。',
      ],
    };

    const summary = summaries[temperament][Math.floor(rng(s++) * 3)];

    contents.push({
      id: `content-${planetId}-${i}`,
      planetId,
      type,
      title,
      summary,
      body: summary + '\n\n这是一个更深度的思考。我们每个人都在用自己的方式理解这个世界，而真正的智慧或许在于承认我们知道的远远少于我们不知道的。每一次写下这些文字，都是一次与自我的对话，也是向宇宙发出的一份微弱的信号——我在这里，我是这样的。\n\n如果你读到了这里，谢谢你。愿我们在星海中相遇。',
      topic,
      createdAt: date.toISOString(),
      comments: Array.from({ length: commentCount }, (_, ci) => ({
        id: `comment-${planetId}-${i}-${ci}`,
        author: ['星尘', '银河', '晨曦', '远山', '深海', '微光', '回声', '疾风'][Math.floor(rng(s++) * 8)],
        body: ['写得真好，完全共鸣。', '这个视角让我重新思考了很多。', '我不完全同意，但你的思考让我很受启发。', '深有同感，谢谢分享。', '好文，期待更多。', '这让我想起了自己的一段经历。'][Math.floor(rng(s++) * 6)],
        createdAt: new Date(date.getTime() + (ci + 1) * 86400000 * (1 + Math.floor(rng(s++) * 5))).toISOString(),
      })),
    });
  }

  contents.sort((a, b) => new Date(b.createdAt) - new Date(a.createdAt));
  return contents;
}

// Generate mock content for all mock users + self if activated
let allPlanetContents = {};

function initAllMockContent() {
  allPlanetContents = {};
  for (const mu of mockUsers) {
    allPlanetContents[mu.id] = generateMockContent(mu.id, mu.vector);
  }
  if (STATE.planetActivated && STATE.userVector) {
    allPlanetContents['self'] = generateMockContent('self', STATE.userVector);
  }
}
initAllMockContent();
```

- [ ] **Step 2: Refresh page and verify console**

Run: Open `http://localhost:8080`, press F12, type `allPlanetContents` in console.
Expected: Object with ~60 keys, each with 3-8 content items with comments.

---

### Task 2: Planet Interior View HTML & CSS

**Files:** Modify: `D:/cursor_workspace/Self_discovery/web/index.html`

- [ ] **Step 1: Add HTML for planet interior overlay**

Add after `</div>` (end of `#planet-info` div, around line 326):

```html
<div id="planet-interior" class="overlay" style="display:none;">
  <div class="pi-nav">
    <button class="pi-back-btn" id="pi-back-btn">← 返回星云图</button>
    <div class="pi-title" id="pi-title">星球名</div>
    <button class="pi-publish-btn" id="pi-publish-btn" style="display:none;">+ 发布</button>
  </div>
  <div class="pi-content-area" id="pi-content-area">
    <div class="pi-card-grid" id="pi-card-grid"></div>
  </div>
</div>

<div id="card-detail" class="overlay" style="display:none;">
  <div class="cd-nav">
    <button class="cd-back-btn" id="cd-back-btn">← 返回</button>
  </div>
  <div class="cd-scroll" id="cd-scroll">
    <div class="cd-body" id="cd-body"></div>
    <div class="cd-comments" id="cd-comments"></div>
  </div>
  <div class="cd-comment-input" id="cd-comment-input">
    <input type="text" id="cd-comment-field" placeholder="写下你的想法..." />
    <button id="cd-comment-send">发送</button>
  </div>
</div>

<div id="publish-modal" class="overlay" style="display:none;">
  <div class="pm-backdrop"></div>
  <div class="pm-card">
    <h3>发布内容</h3>
    <select id="pm-type">
      <option value="article">文章</option>
      <option value="topic_opinion">话题观点</option>
    </select>
    <input type="text" id="pm-title" placeholder="标题" />
    <input type="text" id="pm-topic" placeholder="话题名（仅话题观点）" style="display:none;" />
    <textarea id="pm-body" placeholder="写下你的思考..." rows="6"></textarea>
    <div class="pm-actions">
      <button id="pm-cancel">取消</button>
      <button id="pm-submit">发布</button>
    </div>
  </div>
</div>
```

- [ ] **Step 2: Add CSS styles**

Append before `</style>` (around line 296):

```css
  /* ── Planet Interior ── */
  #planet-interior {
    inset: 0;
    z-index: 95;
    background: linear-gradient(180deg, rgba(10,10,15,0.98) 0%, rgba(18,18,26,0.98) 100%);
    display: none;
    flex-direction: column;
  }
  #planet-interior.active { display: flex; }

  .pi-nav {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 12px 24px;
    border-bottom: 1px solid rgba(255,255,255,0.06);
    flex-shrink: 0;
  }
  .pi-back-btn, .pi-publish-btn {
    background: none;
    border: 1px solid rgba(255,255,255,0.15);
    color: var(--text);
    padding: 8px 16px;
    border-radius: 8px;
    cursor: pointer;
    font-size: 13px;
    transition: all 0.2s;
  }
  .pi-back-btn:hover, .pi-publish-btn:hover { border-color: var(--accent); color: var(--accent); }
  .pi-title { font-size: 18px; font-weight: 300; letter-spacing: 4px; color: #fff; }
  .pi-publish-btn { color: var(--accent); border-color: var(--accent); }

  .pi-content-area {
    flex: 1;
    overflow-y: auto;
    padding: 24px;
    scroll-behavior: smooth;
  }
  .pi-content-area::-webkit-scrollbar { width: 4px; }
  .pi-content-area::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.1); border-radius: 2px; }

  .pi-card-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
    gap: 16px;
    max-width: 1200px;
    margin: 0 auto;
  }

  .pi-card {
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 12px;
    padding: 20px;
    cursor: pointer;
    transition: all 0.25s ease;
    display: flex;
    flex-direction: column;
    gap: 10px;
  }
  .pi-card:hover {
    border-color: rgba(255,255,255,0.15);
    transform: translateY(-2px);
    background: rgba(255,255,255,0.05);
  }
  .pi-card.article-card { grid-row: span 2; }
  .pi-card.topic-card { grid-row: span 1; }

  .pi-card .card-type {
    font-size: 10px;
    text-transform: uppercase;
    letter-spacing: 2px;
    color: var(--accent);
    opacity: 0.6;
  }
  .pi-card .card-title {
    font-size: 18px;
    font-weight: 400;
    color: #fff;
    line-height: 1.4;
  }
  .pi-card .card-summary {
    font-size: 13px;
    color: rgba(255,255,255,0.5);
    line-height: 1.6;
    flex: 1;
  }
  .pi-card .card-meta {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 12px;
    color: rgba(255,255,255,0.3);
  }
  .pi-card .card-meta .comment-count { color: var(--accent); opacity: 0.6; }

  /* ── Card Detail ── */
  #card-detail {
    inset: 0;
    z-index: 100;
    background: rgba(10,10,15,0.98);
    display: none;
    flex-direction: column;
  }
  #card-detail.active { display: flex; }

  .cd-nav {
    padding: 12px 24px;
    border-bottom: 1px solid rgba(255,255,255,0.06);
    flex-shrink: 0;
  }
  .cd-back-btn {
    background: none;
    border: 1px solid rgba(255,255,255,0.15);
    color: var(--text);
    padding: 8px 16px;
    border-radius: 8px;
    cursor: pointer;
    font-size: 13px;
    transition: all 0.2s;
  }
  .cd-back-btn:hover { border-color: var(--accent); color: var(--accent); }

  .cd-scroll {
    flex: 1;
    overflow-y: auto;
    padding: 32px 24px 24px;
    max-width: 720px;
    margin: 0 auto;
    width: 100%;
  }
  .cd-scroll::-webkit-scrollbar { width: 4px; }
  .cd-scroll::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.1); border-radius: 2px; }

  .cd-body .cd-title { font-size: 24px; font-weight: 300; color: #fff; margin-bottom: 8px; line-height: 1.4; }
  .cd-body .cd-meta { font-size: 12px; color: rgba(255,255,255,0.35); margin-bottom: 24px; }
  .cd-body .cd-text { font-size: 15px; color: rgba(255,255,255,0.7); line-height: 1.9; white-space: pre-wrap; }

  .cd-comments { margin-top: 40px; border-top: 1px solid rgba(255,255,255,0.08); padding-top: 24px; }
  .cd-comments h4 { font-size: 14px; color: rgba(255,255,255,0.4); margin-bottom: 16px; font-weight: 400; }
  .cd-comment {
    padding: 12px 0;
    border-bottom: 1px solid rgba(255,255,255,0.04);
  }
  .cd-comment .cmt-author { font-size: 13px; color: var(--accent); opacity: 0.7; }
  .cd-comment .cmt-body { font-size: 14px; color: rgba(255,255,255,0.6); margin-top: 4px; line-height: 1.6; }
  .cd-comment .cmt-time { font-size: 11px; color: rgba(255,255,255,0.25); margin-top: 4px; }

  .cd-comment-input {
    display: flex;
    padding: 12px 24px;
    border-top: 1px solid rgba(255,255,255,0.06);
    gap: 12px;
    flex-shrink: 0;
  }
  .cd-comment-input input {
    flex: 1;
    background: rgba(255,255,255,0.05);
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 8px;
    padding: 10px 14px;
    color: #fff;
    font-size: 14px;
    outline: none;
  }
  .cd-comment-input input:focus { border-color: var(--accent); }
  .cd-comment-input button {
    background: var(--accent);
    border: none;
    border-radius: 8px;
    padding: 10px 20px;
    color: #fff;
    cursor: pointer;
    font-size: 13px;
  }

  /* ── Publish Modal ── */
  #publish-modal { z-index: 110; display: none; }
  #publish-modal.active { display: flex; align-items: center; justify-content: center; }
  .pm-backdrop { position: absolute; inset: 0; background: rgba(0,0,0,0.6); }
  .pm-card {
    position: relative;
    background: #1a1a24;
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 16px;
    padding: 32px;
    width: 90%;
    max-width: 500px;
    display: flex;
    flex-direction: column;
    gap: 14px;
    z-index: 1;
  }
  .pm-card h3 { font-size: 18px; font-weight: 300; color: #fff; letter-spacing: 2px; }
  .pm-card select, .pm-card input, .pm-card textarea {
    background: rgba(255,255,255,0.05);
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 8px;
    padding: 10px 14px;
    color: #fff;
    font-size: 14px;
    outline: none;
    font-family: inherit;
    resize: vertical;
  }
  .pm-card select:focus, .pm-card input:focus, .pm-card textarea:focus { border-color: var(--accent); }
  .pm-card select option { background: #1a1a24; color: #fff; }
  .pm-actions { display: flex; justify-content: flex-end; gap: 10px; }
  .pm-actions button {
    padding: 10px 20px;
    border-radius: 8px;
    font-size: 13px;
    cursor: pointer;
  }
  #pm-cancel { background: none; border: 1px solid rgba(255,255,255,0.15); color: var(--text); }
  #pm-submit { background: var(--accent); border: none; color: #fff; }

  /* ── Mobile ── */
  @media (max-width: 768px) {
    .pi-card-grid { grid-template-columns: 1fr; }
    .pi-card.article-card { grid-row: span 1; }
    .cd-scroll { padding: 20px 16px; }
    .pm-card { padding: 24px; }
  }
```

- [ ] **Step 3: Refresh and verify**

Open `http://localhost:8080`, inspect Elements panel.
Expected: `#planet-interior`, `#card-detail`, `#publish-modal` exist in DOM.

---

### Task 3: Camera Transition + Planet Interior Open/Close

**Files:** Modify: `D:/cursor_workspace/Self_discovery/web/index.html`

- [ ] **Step 1: Add state and DOM references**

After the existing DOM references (around line 662):

```js
const planetInterior = document.getElementById('planet-interior');
const piTitle = document.getElementById('pi-title');
const piCardGrid = document.getElementById('pi-card-grid');
const piContentArea = document.getElementById('pi-content-area');
const piPublishBtn = document.getElementById('pi-publish-btn');
const cardDetail = document.getElementById('card-detail');
const cdScroll = document.getElementById('cd-scroll');
const cdBody = document.getElementById('cd-body');
const cdComments = document.getElementById('cd-comments');
const cdCommentField = document.getElementById('cd-comment-field');
const cdCommentSend = document.getElementById('cd-comment-send');
const publishModal = document.getElementById('publish-modal');
const pmType = document.getElementById('pm-type');
const pmTitle = document.getElementById('pm-title');
const pmTopic = document.getElementById('pm-topic');
const pmBody = document.getElementById('pm-body');

let interiorActive = false;
let interiorTarget = null;
let interiorUser = null;
let activeCardContent = null;
```

- [ ] **Step 2: Add camera animation state and logic**

Add after the DOM references:

```js
// Camera transition state
let camAnimActive = false;
let camAnimStart = null;
let camAnimDuration = 0.6;
let camStartPos = new THREE.Vector3();
let camEndPos = new THREE.Vector3();
let camStartTarget = new THREE.Vector3();
let camEndTarget = new THREE.Vector3();

function animateCameraTo(pos, target, duration, onComplete) {
  camStartPos.copy(camera.position);
  camEndPos.copy(pos);
  camStartTarget.copy(orbitControls.target);
  camEndTarget.copy(target);
  camAnimDuration = duration;
  camAnimStart = performance.now() / 1000;
  camAnimActive = true;
  camAnimOnComplete = onComplete;
}
let camAnimOnComplete = null;
```

- [ ] **Step 3: Rewrite onPlanetClick to open interior**

Replace existing `onPlanetClick` function:

```js
function onPlanetClick(event) {
  if (interiorActive) return;

  mouse.x = (event.clientX / window.innerWidth) * 2 - 1;
  mouse.y = -(event.clientY / window.innerHeight) * 2 + 1;

  raycaster.setFromCamera(mouse, camera);
  const intersects = raycaster.intersectObjects(planetMeshes);

  if (intersects.length > 0) {
    const group = findPlanetGroup(intersects[0].object);
    const user = group ? planetDataMap.get(group) : null;
    if (user) {
      openPlanetInterior(user, group);
    }
  }
}

function openPlanetInterior(user, group) {
  // Compute target camera position: close to the planet
  const planetPos = group.position.clone();
  const dirToPlanet = planetPos.clone().sub(camera.position).normalize();
  const targetPos = planetPos.clone().add(dirToPlanet.multiplyScalar(-user.planetSize * 4));
  const lookTarget = planetPos.clone();

  interiorUser = user;
  interiorTarget = group;

  // Populate interior view
  piTitle.textContent = user.name;
  piPublishBtn.style.display = user.isSelf ? 'block' : 'none';
  renderCardWall(user);

  animateCameraTo(targetPos, lookTarget, 0.6, () => {
    interiorActive = true;
    planetInterior.classList.add('active');
    if (STATE.mode === 'global') {
      orbitControls.enabled = false;
    }
  });
}

function closePlanetInterior() {
  interiorActive = false;
  interiorUser = null;
  interiorTarget = null;
  planetInterior.classList.remove('active');
  cardDetail.classList.remove('active');

  // Pull back to original position
  const dist = Math.max(25, mockUsers.length * 0.5);
  const startPos = new THREE.Vector3(0, dist * 0.3, dist);
  const startTarget = new THREE.Vector3(0, 0, 0);

  animateCameraTo(startPos, startTarget, 0.5, () => {
    orbitControls.enabled = true;
    orbitControls.target.set(0, 0, 0);
    camera.position.set(0, dist * 0.3, dist);
  });
}

document.getElementById('pi-back-btn').addEventListener('click', closePlanetInterior);

// ESC to exit interior view
document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape') {
    if (cardDetail.classList.contains('active')) {
      closeCardDetail();
    } else if (interiorActive) {
      closePlanetInterior();
    }
  }
});
```

- [ ] **Step 4: Add camera animation to animate loop**

In the `animate()` function, add at the very top (after `const dt = ...`):

```js
// Camera transition animation
if (camAnimActive) {
  const elapsed = performance.now() / 1000 - camAnimStart;
  const t = Math.min(elapsed / camAnimDuration, 1.0);
  // Ease in-out cubic
  const ease = t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
  camera.position.lerpVectors(camStartPos, camEndPos, ease);
  orbitControls.target.lerpVectors(camStartTarget, camEndTarget, ease);
  if (t >= 1.0) {
    camAnimActive = false;
    if (camAnimOnComplete) { const cb = camAnimOnComplete; camAnimOnComplete = null; cb(); }
  }
}
```

- [ ] **Step 5: Refresh and test**

Open `http://localhost:8080`, click "先随便逛逛", click any planet.
Expected: Camera pushes in smoothly to the planet, interior view appears with planet name.

---

### Task 4: Card Wall Rendering

**Files:** Modify: `D:/cursor_workspace/Self_discovery/web/index.html`

- [ ] **Step 1: Add renderCardWall function**

```js
function renderCardWall(user) {
  const contents = allPlanetContents[user.id] || [];
  piCardGrid.innerHTML = '';

  if (contents.length === 0) {
    piCardGrid.innerHTML = '<div style="color:rgba(255,255,255,0.3);text-align:center;padding:60px;">这片星球还没有内容</div>';
    return;
  }

  for (const c of contents) {
    const card = document.createElement('div');
    card.className = `pi-card ${c.type === 'article' ? 'article-card' : 'topic-card'}`;
    card.innerHTML = `
      <div class="card-type">${c.type === 'article' ? '文章' : '话题观点'}</div>
      <div class="card-title">${escHtml(c.title)}</div>
      <div class="card-summary">${escHtml(c.summary)}</div>
      <div class="card-meta">
        <span>${formatDate(c.createdAt)}</span>
        <span class="comment-count">${c.comments.length} 条评论</span>
      </div>
    `;
    card.addEventListener('click', (e) => {
      e.stopPropagation();
      openCardDetail(c);
    });
    piCardGrid.appendChild(card);
  }
}

function escHtml(s) {
  const d = document.createElement('div');
  d.textContent = s;
  return d.innerHTML;
}

function formatDate(iso) {
  const d = new Date(iso);
  const now = new Date();
  const diff = now - d;
  const days = Math.floor(diff / 86400000);
  if (days < 1) return '今天';
  if (days < 2) return '昨天';
  if (days < 7) return `${days} 天前`;
  if (days < 30) return `${Math.floor(days / 7)} 周前`;
  if (days < 365) return `${Math.floor(days / 30)} 个月前`;
  return `${Math.floor(days / 365)} 年前`;
}
```

- [ ] **Step 2: Refresh and test**

Click any planet.
Expected: Content cards appear in waterfall grid. Article cards are taller (span 2 rows). Hover effects work.

---

### Task 5: Card Detail View + Comments

**Files:** Modify: `D:/cursor_workspace/Self_discovery/web/index.html`

- [ ] **Step 1: Add openCardDetail and closeCardDetail**

```js
function openCardDetail(content) {
  activeCardContent = content;
  cdBody.innerHTML = `
    <div class="cd-title">${escHtml(content.title)}</div>
    <div class="cd-meta">${content.type === 'article' ? '文章' : '话题观点'}${content.topic ? ' · ' + escHtml(content.topic) : ''} · ${formatDate(content.createdAt)}</div>
    <div class="cd-text">${escHtml(content.body)}</div>
  `;
  renderComments(content);
  cardDetail.classList.add('active');
  cdScroll.scrollTop = 0;
}

function closeCardDetail() {
  activeCardContent = null;
  cardDetail.classList.remove('active');
}

function renderComments(content) {
  cdComments.innerHTML = '<h4>评论 (' + content.comments.length + ')</h4>';
  for (const cmt of content.comments) {
    const div = document.createElement('div');
    div.className = 'cd-comment';
    div.innerHTML = `
      <div class="cmt-author">${escHtml(cmt.author)}</div>
      <div class="cmt-body">${escHtml(cmt.body)}</div>
      <div class="cmt-time">${formatDate(cmt.createdAt)}</div>
    `;
    cdComments.appendChild(div);
  }
}

document.getElementById('cd-back-btn').addEventListener('click', closeCardDetail);

// Comment send
cdCommentSend.addEventListener('click', () => {
  const body = cdCommentField.value.trim();
  if (!body || !activeCardContent) return;
  if (!STATE.planetActivated) {
    alert('请先完成测试点亮你的星球后再评论');
    return;
  }
  const comment = {
    id: 'comment-' + Date.now(),
    author: '我的星球',
    body,
    createdAt: new Date().toISOString(),
  };
  activeCardContent.comments.push(comment);
  cdCommentField.value = '';
  renderComments(activeCardContent);
  saveAllContent();
});

cdCommentField.addEventListener('keydown', (e) => {
  if (e.key === 'Enter') cdCommentSend.click();
});
```

- [ ] **Step 2: Refresh and test**

Click a planet, click a card.
Expected: Full content with comments visible. Can add new comment (if planet is activated). Comment persists after refresh.

---

### Task 6: Publish Content Flow

**Files:** Modify: `D:/cursor_workspace/Self_discovery/web/index.html`

- [ ] **Step 1: Add publish functions**

```js
piPublishBtn.addEventListener('click', () => {
  publishModal.classList.add('active');
  pmTitle.value = '';
  pmBody.value = '';
  pmTopic.value = '';
});

pmType.addEventListener('change', () => {
  pmTopic.style.display = pmType.value === 'topic_opinion' ? 'block' : 'none';
});

document.getElementById('pm-cancel').addEventListener('click', () => {
  publishModal.classList.remove('active');
});

publishModal.querySelector('.pm-backdrop').addEventListener('click', () => {
  publishModal.classList.remove('active');
});

document.getElementById('pm-submit').addEventListener('click', () => {
  const type = pmType.value;
  const title = pmTitle.value.trim();
  const topic = type === 'topic_opinion' ? pmTopic.value.trim() : null;
  const body = pmBody.value.trim();

  if (!title || !body) { alert('请填写标题和正文'); return; }
  if (type === 'topic_opinion' && !topic) { alert('请填写话题名'); return; }

  const newContent = {
    id: 'content-self-' + Date.now(),
    planetId: 'self',
    type,
    title,
    summary: body.slice(0, 120) + (body.length > 120 ? '...' : ''),
    body,
    topic,
    createdAt: new Date().toISOString(),
    comments: [],
  };

  if (!allPlanetContents['self']) allPlanetContents['self'] = [];
  allPlanetContents['self'].unshift(newContent);
  saveAllContent();
  renderCardWall(interiorUser);
  publishModal.classList.remove('active');
});

// Persistence
const STORAGE_KEY_CONTENT = 'sd_content';
const STORAGE_KEY_COMMENTS = 'sd_comments';

function saveAllContent() {
  const data = {};
  for (const [pid, contents] of Object.entries(allPlanetContents)) {
    data[pid] = contents.map(c => ({
      ...c,
      // Don't serialize functions or circular refs
    }));
  }
  try {
    localStorage.setItem(STORAGE_KEY_CONTENT, JSON.stringify(data));
  } catch (e) { console.warn('localStorage full, cannot save content'); }
}

function loadAllContent() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY_CONTENT);
    if (raw) {
      const data = JSON.parse(raw);
      for (const [pid, contents] of Object.entries(data)) {
        if (!allPlanetContents[pid]) allPlanetContents[pid] = [];
        // Merge: localStorage overrides mock data for same id
        for (const c of contents) {
          const existingIdx = allPlanetContents[pid].findIndex(mc => mc.id === c.id);
          if (existingIdx >= 0) {
            allPlanetContents[pid][existingIdx] = c;
          } else {
            allPlanetContents[pid].unshift(c);
          }
        }
      }
    }
  } catch (e) { console.warn('Failed to load content from localStorage'); }
}

// Call loadAllContent after initAllMockContent
loadAllContent();
```

- [ ] **Step 2: Refresh and test**

Activate your planet (take MBTI test). Click your planet. Click "发布". Fill in form, submit.
Expected: Card appears at top of your planet's wall. Refresh page → card still there.

---

### Task 7: Final Polish

- [ ] **Step 1: Disable planet hover/click when interior is active**

In `onPlanetHover`, add early return:
```js
function onPlanetHover(event) {
  if (interiorActive) return;
  // ... existing code
}
```

- [ ] **Step 2: Hide top-bar and mode-toggle when interior is open**

In `openPlanetInterior`, add:
```js
document.getElementById('top-bar').style.display = 'none';
document.getElementById('mode-toggle').style.display = 'none';
```

In `closePlanetInterior`, add:
```js
document.getElementById('top-bar').style.display = '';
document.getElementById('mode-toggle').style.display = 'flex';
```

- [ ] **Step 3: Add star dust particles to interior background**

In `openPlanetInterior`, after showing interior:
```js
const bgCanvas = planetInterior.querySelector('.pi-bg-canvas');
// Background stars are CSS-only via radial-gradient pseudo-elements
```

Add CSS for background stars:
```css
  #planet-interior::before {
    content: '';
    position: absolute;
    inset: 0;
    background-image:
      radial-gradient(1px 1px at 20% 30%, rgba(255,255,255,0.3), transparent),
      radial-gradient(1px 1px at 40% 70%, rgba(255,255,255,0.2), transparent),
      radial-gradient(1px 1px at 60% 20%, rgba(255,255,255,0.25), transparent),
      radial-gradient(1px 1px at 80% 60%, rgba(255,255,255,0.15), transparent),
      radial-gradient(1px 1px at 10% 80%, rgba(255,255,255,0.2), transparent),
      radial-gradient(1px 1px at 70% 40%, rgba(255,255,255,0.15), transparent),
      radial-gradient(1px 1px at 30% 50%, rgba(255,255,255,0.2), transparent),
      radial-gradient(1px 1px at 90% 10%, rgba(255,255,255,0.15), transparent);
    background-size: 200px 200px;
    pointer-events: none;
    z-index: 0;
  }
```

- [ ] **Step 4: Full test**

1. Open `http://localhost:8080`
2. Click "先随便逛逛" → star cloud appears with 4 planet types
3. Click any planet → camera pushes in, interior view with card grid
4. Click a card → detail view with full content + comments
5. Add comment (need activated planet) → persists on refresh
6. Go back → card wall
7. Click "← 返回星云图" → camera pulls back to star cloud
8. Take MBTI test → your planet appears → click it → "发布" button visible
9. Publish new article/topic → appears on wall → survives refresh

---

## Self-Review

1. **Spec coverage:** All spec sections covered: interior view (2.1/2.2), data structure (3), mock data (4), card wall (5), comments (6), publish (7), responsive (8/mobile media query). No gaps.
2. **Placeholder scan:** No TBD, TODO, or vague steps. All code is complete.
3. **Type consistency:** `allPlanetContents[planetId]` used consistently. `openPlanetInterior(user, group)` signature consistent. `renderCardWall(user)` reads `user.id`. `openCardDetail(content)` takes content object matching the data structure.
