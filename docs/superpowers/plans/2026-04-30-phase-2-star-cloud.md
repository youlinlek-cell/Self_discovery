# Phase 2: Star Cloud Visualization Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a single-file HTML page with Three.js 3D star cloud — global vector-space view + first-person exploration, MBTI test UI, planet birth animation, mock user data.

**Architecture:** Single `Self_discovery/web/index.html` containing all CSS/HTML/JS. Three.js loaded via CDN import map. JS vector engine (SpiritVector, cosine similarity, PCA) ported from Python Phase 1 engine. State machine: astronaut (pre-test) → planet birth animation → global view → first-person exploration toggle.

**Tech Stack:** HTML5, CSS3, vanilla JS (ES modules), Three.js 0.170+

---

## File Map

| File | Responsibility |
|------|---------------|
| `Self_discovery/web/index.html` | Complete web app — CSS, HTML structure, JS engine, Three.js 3D rendering, MBTI test UI, state machine |

---

### Task 1: HTML skeleton, CSS layout, Three.js scene shell

**Files:**
- Create: `Self_discovery/web/index.html`

- [ ] **Step 1: Create HTML file with full CSS layout and empty Three.js scene**

File: `Self_discovery/web/index.html`:
```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Self_discovery — 星际云图</title>
<style>
  :root {
    --bg: #0a0a0f;
    --surface: #12121a;
    --text: #c8c8d4;
    --accent: #7b8cff;
    --accent-glow: rgba(123, 140, 255, 0.4);
    --gold: #d4a574;
    --danger: #ff6b6b;
  }

  * { margin: 0; padding: 0; box-sizing: border-box; }

  body {
    background: var(--bg);
    color: var(--text);
    font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
    overflow: hidden;
    height: 100vh;
    width: 100vw;
    user-select: none;
    -webkit-user-select: none;
  }

  #three-container {
    position: fixed;
    inset: 0;
    z-index: 1;
  }

  #three-container canvas { display: block; }

  /* ── Overlay panels ── */
  .overlay {
    position: fixed;
    z-index: 10;
    pointer-events: none;
  }
  .overlay.interactive { pointer-events: auto; }

  /* ── Top bar ── */
  #top-bar {
    top: 0; left: 0; right: 0;
    padding: 16px 24px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: linear-gradient(to bottom, rgba(10,10,15,0.95), transparent);
  }
  #top-bar .logo {
    font-size: 20px;
    font-weight: 300;
    letter-spacing: 4px;
    color: var(--accent);
  }
  #top-bar .status {
    font-size: 12px;
    color: var(--text);
    opacity: 0.6;
  }

  /* ── Mode toggle ── */
  #mode-toggle {
    bottom: 32px; left: 50%;
    transform: translateX(-50%);
    display: flex;
    gap: 2px;
    background: var(--surface);
    border-radius: 24px;
    padding: 4px;
    border: 1px solid rgba(255,255,255,0.08);
  }
  #mode-toggle button {
    padding: 8px 20px;
    border: none;
    border-radius: 20px;
    background: transparent;
    color: var(--text);
    cursor: pointer;
    font-size: 13px;
    transition: all 0.3s;
  }
  #mode-toggle button.active {
    background: var(--accent);
    color: #fff;
  }

  /* ── Planet info tooltip ── */
  #planet-info {
    bottom: 100px;
    left: 50%;
    transform: translateX(-50%);
    background: var(--surface);
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 12px;
    padding: 16px 24px;
    display: none;
    text-align: center;
    min-width: 200px;
  }
  #planet-info.visible { display: block; }
  #planet-info .planet-name { font-size: 16px; color: #fff; margin-bottom: 4px; }
  #planet-info .planet-hint { font-size: 12px; color: var(--accent); opacity: 0.7; }

  /* ── MBTI test overlay ── */
  #test-overlay {
    inset: 0;
    background: rgba(5,5,10,0.92);
    display: none;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    z-index: 100;
  }
  #test-overlay.active { display: flex; }

  #test-card {
    background: var(--surface);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 20px;
    padding: 48px;
    max-width: 560px;
    width: 90%;
    text-align: center;
  }
  #test-card .q-counter {
    font-size: 12px;
    color: var(--accent);
    letter-spacing: 2px;
    margin-bottom: 24px;
  }
  #test-card .q-text {
    font-size: 18px;
    line-height: 1.6;
    margin-bottom: 32px;
    color: #e8e8f0;
  }
  #test-card .q-options {
    display: flex;
    justify-content: space-between;
    gap: 6px;
  }
  #test-card .q-options button {
    flex: 1;
    padding: 10px 4px;
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 8px;
    color: var(--text);
    cursor: pointer;
    font-size: 11px;
    transition: all 0.2s;
  }
  #test-card .q-options button:hover {
    background: var(--accent);
    color: #fff;
    border-color: var(--accent);
  }
  #test-card .q-options button.selected {
    background: var(--accent);
    color: #fff;
    border-color: var(--accent);
  }
  #test-card .progress-bar {
    height: 2px;
    background: rgba(255,255,255,0.08);
    border-radius: 1px;
    margin-top: 32px;
    overflow: hidden;
  }
  #test-card .progress-bar .fill {
    height: 100%;
    background: var(--accent);
    transition: width 0.3s;
  }

  /* ── Welcome overlay (astronaut) ── */
  #welcome-overlay {
    inset: 0;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    z-index: 90;
    text-align: center;
    pointer-events: none;
  }
  #welcome-overlay h1 {
    font-size: 48px;
    font-weight: 200;
    letter-spacing: 12px;
    color: #fff;
    margin-bottom: 12px;
  }
  #welcome-overlay .subtitle {
    font-size: 14px;
    color: var(--text);
    opacity: 0.5;
    letter-spacing: 4px;
    margin-bottom: 48px;
  }
  #welcome-overlay .cta {
    pointer-events: auto;
    padding: 14px 48px;
    background: transparent;
    border: 1px solid var(--accent);
    color: var(--accent);
    border-radius: 24px;
    cursor: pointer;
    font-size: 14px;
    letter-spacing: 3px;
    transition: all 0.4s;
  }
  #welcome-overlay .cta:hover {
    background: var(--accent);
    color: #fff;
    box-shadow: 0 0 40px var(--accent-glow);
  }
  #welcome-overlay.fade-out {
    opacity: 0;
    transition: opacity 1.5s;
    pointer-events: none;
  }

  /* ── First-person HUD ── */
  #fp-hud {
    position: fixed;
    inset: 0;
    z-index: 5;
    display: none;
    pointer-events: none;
  }
  #fp-hud.active { display: block; }
  #fp-hud .crosshair {
    position: absolute;
    top: 50%; left: 50%;
    transform: translate(-50%, -50%);
    width: 4px; height: 4px;
    background: rgba(255,255,255,0.6);
    border-radius: 50%;
  }
  #fp-hud .fp-hint {
    position: absolute;
    bottom: 120px;
    left: 50%;
    transform: translateX(-50%);
    font-size: 12px;
    color: rgba(255,255,255,0.4);
    letter-spacing: 2px;
  }

  /* ── Responsive ── */
  @media (max-width: 640px) {
    #test-card { padding: 32px 24px; }
    #test-card .q-text { font-size: 16px; }
    #test-card .q-options button { font-size: 10px; padding: 8px 2px; }
    #welcome-overlay h1 { font-size: 32px; letter-spacing: 8px; }
  }
</style>
</head>
<body>

<div id="three-container"></div>

<!-- Top bar -->
<div id="top-bar" class="overlay">
  <div class="logo">SELF·DISCOVERY</div>
  <div class="status" id="status-text">宇航员 · 游离中</div>
</div>

<!-- Welcome overlay -->
<div id="welcome-overlay" class="overlay interactive">
  <h1>星际云图</h1>
  <p class="subtitle">感知自我灵魂 · 寻找同路者</p>
  <button class="cta" id="btn-start-test">开 启 自 我 探 索</button>
</div>

<!-- Mode toggle -->
<div id="mode-toggle" class="overlay interactive" style="display:none;">
  <button id="btn-global" class="active">全局视角</button>
  <button id="btn-fp">第一人称</button>
</div>

<!-- Planet info tooltip -->
<div id="planet-info" class="overlay">
  <div class="planet-name" id="pi-name"></div>
  <div class="planet-hint">点击访问星球</div>
</div>

<!-- First-person HUD -->
<div id="fp-hud">
  <div class="crosshair"></div>
  <div class="fp-hint">WASD 移动 · 鼠标环视 · 点击星球访问 · ESC 退出</div>
</div>

<!-- MBTI Test overlay -->
<div id="test-overlay" class="overlay interactive">
  <div id="test-card">
    <div class="q-counter" id="q-counter">第 1 / 60 题</div>
    <div class="q-text" id="q-text"></div>
    <div class="q-options" id="q-options"></div>
    <div class="progress-bar"><div class="fill" id="q-progress" style="width:0%"></div></div>
  </div>
</div>

<script type="importmap">
{
  "imports": {
    "three": "https://unpkg.com/three@0.170.0/build/three.module.js",
    "three/addons/": "https://unpkg.com/three@0.170.0/examples/jsm/"
  }
}
</script>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { PointerLockControls } from 'three/addons/controls/PointerLockControls.js';

// ─────────────────────────────────────────
// STATE MACHINE
// ─────────────────────────────────────────
const STATE = {
  phase: 'welcome',        // welcome | testing | birth | exploring
  mode: 'global',           // global | firstperson
  userVector: null,         // Float32Array(128)
  planetActivated: false,
  testAnswers: [],
  currentQuestion: 0,
};

// ─────────────────────────────────────────
// THREE.JS SCENE SETUP
// ─────────────────────────────────────────
const container = document.getElementById('three-container');
const scene = new THREE.Scene();

// Background: deep space
scene.background = new THREE.Color(0x0a0a0f);
scene.fog = new THREE.FogExp2(0x0a0a0f, 0.00003);

const camera = new THREE.PerspectiveCamera(60, window.innerWidth / window.innerHeight, 0.5, 500);
camera.position.set(0, 8, 30);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.2;
container.appendChild(renderer.domElement);

// Lighting
const ambientLight = new THREE.AmbientLight(0x1a1a3a, 2.0);
scene.add(ambientLight);
const pointLight = new THREE.PointLight(0x7b8cff, 100, 80, 1.5);
pointLight.position.set(0, 20, 0);
scene.add(pointLight);

// Starfield background
const starsGeo = new THREE.BufferGeometry();
const starCount = 2000;
const starPositions = new Float32Array(starCount * 3);
for (let i = 0; i < starCount; i++) {
  starPositions[i * 3] = (Math.random() - 0.5) * 200;
  starPositions[i * 3 + 1] = (Math.random() - 0.5) * 200;
  starPositions[i * 3 + 2] = (Math.random() - 0.5) * 200;
}
starsGeo.setAttribute('position', new THREE.BufferAttribute(starPositions, 3));
const starsMat = new THREE.PointsMaterial({ color: 0xffffff, size: 0.08, transparent: true, opacity: 0.6 });
const stars = new THREE.Points(starsGeo, starsMat);
stars.name = 'stars';
scene.add(stars);

// Raycaster for planet clicking
const raycaster = new THREE.Raycaster();
const mouse = new THREE.Vector2();
const planetMeshes = [];
const planetDataMap = new WeakMap();

// Orbit controls (global view)
const orbitControls = new OrbitControls(camera, renderer.domElement);
orbitControls.enableDamping = true;
orbitControls.dampingFactor = 0.08;
orbitControls.minDistance = 5;
orbitControls.maxDistance = 80;
orbitControls.maxPolarAngle = Math.PI * 0.7;
orbitControls.target.set(0, 0, 0);

// Pointer lock controls (first-person)
const fpControls = new PointerLockControls(camera, renderer.domElement);
fpControls.enabled = false;

// ─────────────────────────────────────────
// RENDER LOOP
// ─────────────────────────────────────────
const clock = new THREE.Clock();
function animate() {
  requestAnimationFrame(animate);
  const dt = Math.min(clock.getDelta(), 0.1);

  if (STATE.mode === 'global') {
    orbitControls.update();
    // Slowly rotate starfield
    stars.rotation.y += dt * 0.02;
    stars.rotation.x += dt * 0.005;
  }

  // Fade fog based on mode
  if (STATE.mode === 'firstperson') {
    scene.fog.density += (0.0001 - scene.fog.density) * dt * 2;
  } else {
    scene.fog.density += (0.00003 - scene.fog.density) * dt * 2;
  }

  renderer.render(scene, camera);
}
animate();

// ─────────────────────────────────────────
// RESIZE HANDLER
// ─────────────────────────────────────────
window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

console.log('🌌 Self_discovery Phase 2 — Star Cloud initialized');
console.log(`   State: ${STATE.phase} | Mode: ${STATE.mode}`);
</script>
</body>
</html>
```

- [ ] **Step 2: Verify the page loads**

Open `Self_discovery/web/index.html` in a browser. Expected: dark space background with stars, top bar with logo, welcome overlay with CTA button. No errors in console.

- [ ] **Step 3: Commit**

```bash
git add Self_discovery/web/index.html
git commit -m "feat(web): Phase 2 skeleton — Three.js scene shell, CSS layout, welcome overlay"
```

---

### Task 2: JS Vector Engine

**Files:**
- Modify: `Self_discovery/web/index.html` — add vector engine `<script>` block before the closing `</script>` tag

- [ ] **Step 1: Add JS vector engine between the state machine and Three.js setup**

Insert this code block right after `STATE` object definition (after `testAnswers: [], currentQuestion: 0` line and before `// THREE.JS SCENE SETUP`):

```javascript
// ═══════════════════════════════════════
// VECTOR ENGINE (ported from Python Phase 1)
// ═══════════════════════════════════════

const VECTOR_DIM = 128;
const SEGMENT = { values: [0,32], skills: [32,64], interests: [64,96], personality: [96,128] };

// ── MBTI Question Bank (60 questions, 15 per dimension) ──
const MBTI_QUESTIONS = [
  // EI (1-15)
  { id:1, dim:'EI', text:'在社交聚会中，我感到精力充沛', pos:'E (外向)', neg:'I (内向)' },
  { id:2, dim:'EI', text:'我喜欢成为众人关注的焦点', pos:'E (外向)', neg:'I (内向)' },
  { id:3, dim:'EI', text:'我更喜欢与少数几个密友深入交流，而非大型聚会', pos:'I (内向)', neg:'E (外向)' },
  { id:4, dim:'EI', text:'独处一段时间后，我感到精力恢复', pos:'I (内向)', neg:'E (外向)' },
  { id:5, dim:'EI', text:'我倾向于先行动后思考', pos:'E (外向)', neg:'I (内向)' },
  { id:6, dim:'EI', text:'结识新朋友对我来说是令人兴奋的事', pos:'E (外向)', neg:'I (内向)' },
  { id:7, dim:'EI', text:'我在说话时倾向于边想边说', pos:'E (外向)', neg:'I (内向)' },
  { id:8, dim:'EI', text:'我更喜欢书面沟通而非口头沟通', pos:'I (内向)', neg:'E (外向)' },
  { id:9, dim:'EI', text:'在群体中我通常是主动发起对话的人', pos:'E (外向)', neg:'I (内向)' },
  { id:10, dim:'EI', text:'长时间的社交后我需要独处来恢复', pos:'I (内向)', neg:'E (外向)' },
  { id:11, dim:'EI', text:'我更喜欢团队合作而非独立工作', pos:'E (外向)', neg:'I (内向)' },
  { id:12, dim:'EI', text:'我对社交场合感到自在', pos:'E (外向)', neg:'I (内向)' },
  { id:13, dim:'EI', text:'我倾向于先思考再回应', pos:'I (内向)', neg:'E (外向)' },
  { id:14, dim:'EI', text:'我更喜欢热闹的环境而非安静的环境', pos:'E (外向)', neg:'I (内向)' },
  { id:15, dim:'EI', text:'我可以和陌生人轻松地展开对话', pos:'E (外向)', neg:'I (内向)' },
  // SN (16-30)
  { id:16, dim:'SN', text:'我更关注事实和细节，而非整体图景', pos:'S (感觉)', neg:'N (直觉)' },
  { id:17, dim:'SN', text:'我喜欢探索抽象的概念和理论', pos:'N (直觉)', neg:'S (感觉)' },
  { id:18, dim:'SN', text:'我倾向于相信过去的经验而非直觉', pos:'S (感觉)', neg:'N (直觉)' },
  { id:19, dim:'SN', text:'我经常思考未来的可能性', pos:'N (直觉)', neg:'S (感觉)' },
  { id:20, dim:'SN', text:'我更关注眼前实际的事物而非想象中的可能', pos:'S (感觉)', neg:'N (直觉)' },
  { id:21, dim:'SN', text:'我喜欢用隐喻和类比来表达想法', pos:'N (直觉)', neg:'S (感觉)' },
  { id:22, dim:'SN', text:'我更喜欢按部就班的步骤而非即兴发挥', pos:'S (感觉)', neg:'N (直觉)' },
  { id:23, dim:'SN', text:'新想法和概念让我感到兴奋', pos:'N (直觉)', neg:'S (感觉)' },
  { id:24, dim:'SN', text:'我重视实践经验多于理论知识', pos:'S (感觉)', neg:'N (直觉)' },
  { id:25, dim:'SN', text:'我经常在看似无关的事物间发现联系', pos:'N (直觉)', neg:'S (感觉)' },
  { id:26, dim:'SN', text:'我更喜欢处理具体问题而非抽象问题', pos:'S (感觉)', neg:'N (直觉)' },
  { id:27, dim:'SN', text:'我相信灵感和直觉可以指导决策', pos:'N (直觉)', neg:'S (感觉)' },
  { id:28, dim:'SN', text:'我关注当下多于未来', pos:'S (感觉)', neg:'N (直觉)' },
  { id:29, dim:'SN', text:'我喜欢打破常规寻找新的做事方式', pos:'N (直觉)', neg:'S (感觉)' },
  { id:30, dim:'SN', text:'我偏好已验证的方法而非实验性的方法', pos:'S (感觉)', neg:'N (直觉)' },
  // TF (31-45)
  { id:31, dim:'TF', text:'在做决策时，我优先考虑逻辑而非情感', pos:'T (思考)', neg:'F (情感)' },
  { id:32, dim:'TF', text:'我很容易感知他人的情绪状态', pos:'F (情感)', neg:'T (思考)' },
  { id:33, dim:'TF', text:'我认为公平比怜悯更重要', pos:'T (思考)', neg:'F (情感)' },
  { id:34, dim:'TF', text:'批评他人时我担心伤害他们的感受', pos:'F (情感)', neg:'T (思考)' },
  { id:35, dim:'TF', text:'我倾向于客观分析问题而非考虑人的因素', pos:'T (思考)', neg:'F (情感)' },
  { id:36, dim:'TF', text:'看到他人情绪激动我也会被感染', pos:'F (情感)', neg:'T (思考)' },
  { id:37, dim:'TF', text:'我认为真理比和谐更重要', pos:'T (思考)', neg:'F (情感)' },
  { id:38, dim:'TF', text:'我经常根据"感觉对不对"来做决定', pos:'F (情感)', neg:'T (思考)' },
  { id:39, dim:'TF', text:'我更看重效率而非人际关系的融洽', pos:'T (思考)', neg:'F (情感)' },
  { id:40, dim:'TF', text:'我擅长调解人际冲突', pos:'F (情感)', neg:'T (思考)' },
  { id:41, dim:'TF', text:'我更相信数据和证据而非直觉', pos:'T (思考)', neg:'F (情感)' },
  { id:42, dim:'TF', text:'维护群体和谐对我来说很重要', pos:'F (情感)', neg:'T (思考)' },
  { id:43, dim:'TF', text:'我在辩论时关注对方论点中的逻辑漏洞', pos:'T (思考)', neg:'F (情感)' },
  { id:44, dim:'TF', text:'当我做决策时我会考虑它对每个人的影响', pos:'F (情感)', neg:'T (思考)' },
  { id:45, dim:'TF', text:'我认为客观标准比个人情况更重要', pos:'T (思考)', neg:'F (情感)' },
  // JP (46-60)
  { id:46, dim:'JP', text:'我喜欢提前制定计划并按计划行事', pos:'J (判断)', neg:'P (感知)' },
  { id:47, dim:'JP', text:'我喜欢保持选择的开放性，而非过早决定', pos:'P (感知)', neg:'J (判断)' },
  { id:48, dim:'JP', text:'截止日期能让我更有动力完成工作', pos:'J (判断)', neg:'P (感知)' },
  { id:49, dim:'JP', text:'我倾向于随机应变而非按计划行事', pos:'P (感知)', neg:'J (判断)' },
  { id:50, dim:'JP', text:'整洁有序的环境让我感到舒适', pos:'J (判断)', neg:'P (感知)' },
  { id:51, dim:'JP', text:'我享受自发和即兴的活动', pos:'P (感知)', neg:'J (判断)' },
  { id:52, dim:'JP', text:'我喜欢在做决定前收集所有必要信息', pos:'J (判断)', neg:'P (感知)' },
  { id:53, dim:'JP', text:'计划被打乱时我很容易适应', pos:'P (感知)', neg:'J (判断)' },
  { id:54, dim:'JP', text:'我倾向于完成一件事后再开始下一件', pos:'J (判断)', neg:'P (感知)' },
  { id:55, dim:'JP', text:'多变和灵活的生活节奏适合我', pos:'P (感知)', neg:'J (判断)' },
  { id:56, dim:'JP', text:'我对不确定性的容忍度较低', pos:'J (判断)', neg:'P (感知)' },
  { id:57, dim:'JP', text:'我经常在最后一刻才完成任务', pos:'P (感知)', neg:'J (判断)' },
  { id:58, dim:'JP', text:'我喜欢明确的结构和规则', pos:'J (判断)', neg:'P (感知)' },
  { id:59, dim:'JP', text:'我认为过程比结果更重要', pos:'P (感知)', neg:'J (判断)' },
  { id:60, dim:'JP', text:'提前规划旅行让我感到安心', pos:'J (判断)', neg:'P (感知)' },
];

const LIKERT_OPTIONS = [
  { score: -3, label: '非常不同意' },
  { score: -2, label: '不同意' },
  { score: -1, label: '有点不同意' },
  { score:  0, label: '中立' },
  { score:  1, label: '有点同意' },
  { score:  2, label: '同意' },
  { score:  3, label: '非常同意' },
];

// ── SpiritVector ──
class SpiritVector {
  constructor(values, skills, interests, personality) {
    this.values = new Float32Array(values || 32);
    this.skills = new Float32Array(skills || 32);
    this.interests = new Float32Array(interests || 32);
    this.personality = new Float32Array(personality || 32);
  }

  toArray() {
    const out = new Float32Array(128);
    out.set(this.values, 0);
    out.set(this.skills, 32);
    out.set(this.interests, 64);
    out.set(this.personality, 96);
    return out;
  }

  static fromArray(arr) {
    return new SpiritVector(
      arr.slice(0, 32),
      arr.slice(32, 64),
      arr.slice(64, 96),
      arr.slice(96, 128)
    );
  }

  static zero() {
    return new SpiritVector(new Float32Array(32), new Float32Array(32), new Float32Array(32), new Float32Array(32));
  }

  magnitude() {
    let sum = 0;
    const arr = this.toArray();
    for (let i = 0; i < 128; i++) sum += arr[i] * arr[i];
    return Math.sqrt(sum);
  }
}

// ── Cosine Similarity ──
function cosineSimilarity(a, b) {
  const arrA = a.toArray();
  const arrB = b.toArray();
  let dot = 0, normA = 0, normB = 0;
  for (let i = 0; i < 128; i++) {
    dot += arrA[i] * arrB[i];
    normA += arrA[i] * arrA[i];
    normB += arrB[i] * arrB[i];
  }
  normA = Math.sqrt(normA);
  normB = Math.sqrt(normB);
  if (normA < 1e-12 || normB < 1e-12) return 0.0;
  const sim = dot / (normA * normB);
  return Math.max(-1.0, Math.min(1.0, sim));
}

// ── MBTI Scoring ──
function computeDimensionScores(answers) {
  const dimCounts = { EI: 15, SN: 15, TF: 15, JP: 15 };
  const dimRaw = { EI: 0, SN: 0, TF: 0, JP: 0 };
  const qMap = new Map(MBTI_QUESTIONS.map(q => [q.id, q]));

  for (const ans of answers) {
    const q = qMap.get(ans.questionId);
    if (!q) continue;
    dimRaw[q.dim] += ans.score;
  }

  const scores = {};
  for (const dim of ['EI','SN','TF','JP']) {
    const maxPossible = dimCounts[dim] * 3;
    scores[dim] = maxPossible === 0 ? 0 : dimRaw[dim] / maxPossible;
  }
  return scores;
}

function mapMbtiToPersonality(scores) {
  const personality = new Float32Array(32);
  const bands = { EI: [0,8], SN: [8,16], TF: [16,24], JP: [24,32] };

  for (const [dim, [start, end]] of Object.entries(bands)) {
    const base = scores[dim];
    for (let i = start; i < end; i++) {
      const t = (i - start) / 7; // 0..1
      const offset = Math.sin(t * Math.PI) * 0.15 * (1 - Math.abs(base));
      personality[i] = Math.max(-1, Math.min(1, base + offset));
    }
  }
  return personality;
}

function mbtiAnswersToVector(answers) {
  const scores = computeDimensionScores(answers);
  const personality = mapMbtiToPersonality(scores);
  return new SpiritVector(
    new Float32Array(32),
    new Float32Array(32),
    new Float32Array(32),
    personality
  );
}

// ── PCA 2D Projection ──
function pca2D(vectors) {
  const n = vectors.length;
  if (n < 2) return vectors.map(() => [0, 0]);

  // Compute mean
  const mean = new Float32Array(128);
  for (const v of vectors) {
    const arr = v.toArray();
    for (let i = 0; i < 128; i++) mean[i] += arr[i];
  }
  for (let i = 0; i < 128; i++) mean[i] /= n;

  // Center data
  const centered = vectors.map(v => {
    const arr = v.toArray();
    for (let i = 0; i < 128; i++) arr[i] -= mean[i];
    return arr;
  });

  // Covariance matrix * 2 leading eigenvectors via power iteration
  // Use simple 2-component power iteration on covariance
  let v1 = new Float32Array(128);
  let v2 = new Float32Array(128);
  for (let i = 0; i < 128; i++) { v1[i] = Math.random() * 2 - 1; v2[i] = Math.random() * 2 - 1; }

  // Orthogonalize v2 against v1
  function dot(a, b) { let s = 0; for (let i = 0; i < 128; i++) s += a[i] * b[i]; return s; }
  function norm(a) { return Math.sqrt(dot(a, a)); }
  function normalize(a) { const n = norm(a); if (n > 1e-12) for (let i = 0; i < 128; i++) a[i] /= n; return a; }
  function matVecMul(covFn, x) {
    // cov * x = (1/n) * X^T * (X * x)
    const Xx = new Float32Array(n);
    for (let j = 0; j < n; j++) {
      let s = 0;
      const cj = centered[j];
      for (let i = 0; i < 128; i++) s += cj[i] * x[i];
      Xx[j] = s;
    }
    const out = new Float32Array(128);
    for (let i = 0; i < 128; i++) {
      let s = 0;
      for (let j = 0; j < n; j++) s += centered[j][i] * Xx[j];
      out[i] = s / n;
    }
    return out;
  }

  // Power iteration for v1
  for (let iter = 0; iter < 20; iter++) {
    v1 = matVecMul(null, v1);
    normalize(v1);
  }

  // Orthogonalize and power iterate for v2
  const d = dot(v2, v1);
  for (let i = 0; i < 128; i++) v2[i] -= d * v1[i];
  normalize(v2);
  for (let iter = 0; iter < 20; iter++) {
    v2 = matVecMul(null, v2);
    // Re-orthogonalize
    const d2 = dot(v2, v1);
    for (let i = 0; i < 128; i++) v2[i] -= d2 * v1[i];
    normalize(v2);
  }

  // Project all vectors onto v1, v2
  const coords = vectors.map(v => {
    const arr = v.toArray();
    // Re-center
    const c = new Float32Array(128);
    for (let i = 0; i < 128; i++) c[i] = arr[i] - mean[i];
    return [dot(c, v1), dot(c, v2)];
  });

  // Scale to [-10, 10]
  let maxAbs = 0;
  for (const [x, y] of coords) {
    maxAbs = Math.max(maxAbs, Math.abs(x), Math.abs(y));
  }
  if (maxAbs > 1e-10) {
    const scale = 10.0 / maxAbs;
    for (const c of coords) { c[0] *= scale; c[1] *= scale; }
  }

  return coords;
}

console.log('🧬 Vector engine loaded — SpiritVector, cosine similarity, PCA ready');
```

- [ ] **Step 2: Verify in browser console**

Open the page, open DevTools console. Expected: "🧬 Vector engine loaded" message. Run quick test in console:
```js
const sv = SpiritVector.zero();
console.log(sv.magnitude()); // 0
const a = mbtiAnswersToVector([{questionId:1, score:3}]);
console.log(a.personality.slice(0,8)); // non-zero values
```

- [ ] **Step 3: Commit**

```bash
git add Self_discovery/web/index.html
git commit -m "feat(web): add JS vector engine — SpiritVector, cosine similarity, PCA, MBTI scoring"
```

---

### Task 3: MBTI Test UI + Mock User Data

**Files:**
- Modify: `Self_discovery/web/index.html` — add test UI logic + mock data after vector engine, before Three.js setup

- [ ] **Step 1: Add MBTI test UI controller and mock data**

Insert after the PCA function (after `console.log('🧬 Vector engine loaded...')`):

```javascript
// ═══════════════════════════════════════
// MBTI TEST UI CONTROLLER
// ═══════════════════════════════════════

const testOverlay = document.getElementById('test-overlay');
const qCounter = document.getElementById('q-counter');
const qText = document.getElementById('q-text');
const qOptions = document.getElementById('q-options');
const qProgress = document.getElementById('q-progress');
const welcomeOverlay = document.getElementById('welcome-overlay');
const modeToggle = document.getElementById('mode-toggle');
const statusText = document.getElementById('status-text');
const planetInfo = document.getElementById('planet-info');
const piName = document.getElementById('pi-name');

let selectedScore = null;

function showQuestion(idx) {
  if (idx >= MBTI_QUESTIONS.length) {
    finishTest();
    return;
  }
  STATE.currentQuestion = idx;
  selectedScore = null;
  const q = MBTI_QUESTIONS[idx];
  qCounter.textContent = `第 ${idx + 1} / ${MBTI_QUESTIONS.length} 题`;
  qText.textContent = q.text;
  qProgress.style.width = `${((idx) / MBTI_QUESTIONS.length) * 100}%`;

  qOptions.innerHTML = '';
  LIKERT_OPTIONS.forEach(opt => {
    const btn = document.createElement('button');
    btn.textContent = opt.label;
    btn.addEventListener('click', () => {
      qOptions.querySelectorAll('button').forEach(b => b.classList.remove('selected'));
      btn.classList.add('selected');
      selectedScore = opt.score;
      // Auto-advance after short delay
      setTimeout(() => {
        STATE.testAnswers.push({ questionId: q.id, score: opt.score });
        showQuestion(idx + 1);
      }, 200);
    });
    qOptions.appendChild(btn);
  });
}

function startTest() {
  STATE.phase = 'testing';
  STATE.testAnswers = [];
  testOverlay.classList.add('active');
  welcomeOverlay.classList.add('fade-out');
  showQuestion(0);
}

function finishTest() {
  STATE.phase = 'birth';
  testOverlay.classList.remove('active');
  STATE.userVector = mbtiAnswersToVector(STATE.testAnswers);
  STATE.planetActivated = true;
  statusText.textContent = '星球居民 · 已激活';
  modeToggle.style.display = 'flex';
  startBirthAnimation();
}

document.getElementById('btn-start-test').addEventListener('click', startTest);

// ── Mock Users ──
function generateMockUsers(count = 60) {
  const mockUsers = [];
  const names = [
    '星尘', '银河', '晨曦', '暮光', '极光', '星云', '彗星', '流星',
    '北斗', '南斗', '天枢', '天璇', '天玑', '天权', '玉衡', '开阳', '摇光',
    '织女', '牛郎', '猎户', '仙后', '天琴', '天鹅', '凤凰', '麒麟',
    '烛龙', '毕方', '金乌', '玉兔', '嫦娥', '羲和', '望舒', '飞廉',
    '青鸾', '朱雀', '玄武', '白虎', '青龙', '腾蛇', '白泽', '夔牛',
    '穷奇', '饕餮', '混沌', '梼杌', '獬豸', '当康', '天马', '角端',
    '深海', '远山', '疾风', '静水', '烈火', '厚土', '雷霆', '霜雪',
    '微光', '回声', '暗影', '长空',
  ];

  // Create personality clusters (8 MBTI-inspired archetypes)
  const archetypes = [
    { ei: 0.8,  sn: 0.6,  tf: 0.7,  jp: 0.5  },  // ENTJ-ish
    { ei: 0.7,  sn: 0.8,  tf: -0.6, jp: 0.3  },  // ENFP-ish
    { ei: 0.6,  sn: -0.7, tf: 0.5,  jp: 0.7  },  // ESTJ-ish
    { ei: 0.5,  sn: -0.6, tf: -0.5, jp: 0.4  },  // ESFJ-ish
    { ei: -0.7, sn: 0.7,  tf: 0.6,  jp: -0.5 },  // INTP-ish
    { ei: -0.8, sn: 0.5,  tf: -0.7, jp: -0.4 },  // INFP-ish
    { ei: -0.6, sn: -0.5, tf: 0.5,  jp: 0.6  },  // ISTJ-ish
    { ei: -0.5, sn: -0.7, tf: -0.6, jp: -0.6 },  // ISFP-ish
  ];

  for (let i = 0; i < count; i++) {
    const arch = archetypes[i % archetypes.length];
    const personality = new Float32Array(32);
    const bands = { EI: [0,8], SN: [8,16], TF: [16,24], JP: [24,32] };
    const scores = {
      EI: arch.ei + (Math.random() - 0.5) * 0.6,
      SN: arch.sn + (Math.random() - 0.5) * 0.6,
      TF: arch.tf + (Math.random() - 0.5) * 0.6,
      JP: arch.jp + (Math.random() - 0.5) * 0.6,
    };

    for (const [dim, [start, end]] of Object.entries(bands)) {
      const base = Math.max(-1, Math.min(1, scores[dim]));
      for (let j = start; j < end; j++) {
        const t = (j - start) / 7;
        const offset = Math.sin(t * Math.PI) * 0.15 * (1 - Math.abs(base));
        personality[j] = Math.max(-1, Math.min(1, base + offset));
      }
    }

    // Slightly varied interests and values
    const values = new Float32Array(32);
    const skills = new Float32Array(32);
    const interests = new Float32Array(32);
    for (let j = 0; j < 32; j++) {
      values[j] = (Math.random() - 0.5) * 2;
      skills[j] = (Math.random() - 0.5) * 2;
      interests[j] = (Math.random() - 0.5) * 2;
    }

    mockUsers.push({
      id: `mock-${i}`,
      name: names[i % names.length],
      vector: new SpiritVector(values, skills, interests, personality),
      planetSize: 0.5 + Math.random() * 1.5,
      color: new THREE.Color().setHSL(0.55 + scores.EI * 0.15, 0.6, 0.4 + Math.abs(scores.SN) * 0.3),
    });
  }
  return mockUsers;
}

const mockUsers = generateMockUsers(60);
console.log(`👥 ${mockUsers.length} mock users generated`);
```

- [ ] **Step 2: Verify test UI works**

Open page, click CTA button. Expected: test overlay appears, first question shown, clicking an option auto-advances. After all 60 questions, test overlay hides, status changes to "星球居民 · 已激活".

Note: The birth animation will break (function not defined yet) — that's OK, to be added in Task 6.

- [ ] **Step 3: Commit**

```bash
git add Self_discovery/web/index.html
git commit -m "feat(web): add MBTI test UI controller and 60 mock users"
```

---

### Task 4: Global Star Cloud View

**Files:**
- Modify: `Self_discovery/web/index.html` — add planet creation and rendering after mock data

- [ ] **Step 1: Add planet creation and click handling**

Insert after `const mockUsers = generateMockUsers(60);` and before Three.js scene setup comment:

```javascript
// ═══════════════════════════════════════
// PLANET SYSTEM
// ═══════════════════════════════════════

const planetGroup = new THREE.Group();
planetGroup.name = 'planets';
scene.add(planetGroup);

// Planet material factory
function createPlanetMaterial(color, emissiveIntensity = 0.3) {
  return new THREE.MeshStandardMaterial({
    color,
    roughness: 0.5,
    metalness: 0.1,
    emissive: color,
    emissiveIntensity,
  });
}

// Glow ring material
function createGlowRing(radius, color) {
  const geo = new THREE.TorusGeometry(radius, 0.03, 16, 64);
  const mat = new THREE.MeshBasicMaterial({ color, transparent: true, opacity: 0.4 });
  return new THREE.Mesh(geo, mat);
}

function buildStarCloud() {
  // Clear existing
  while (planetGroup.children.length > 0) {
    planetGroup.remove(planetGroup.children[0]);
  }
  planetMeshes.length = 0;

  // Combine all users: self + mock
  const allUsers = [];
  if (STATE.planetActivated && STATE.userVector) {
    allUsers.push({
      id: 'self',
      name: '我的星球',
      vector: SpiritVector.fromArray(STATE.userVector),
      planetSize: 0.8,
      color: new THREE.Color('#d4a574'), // gold for self
      isSelf: true,
    });
  }
  for (const mu of mockUsers) {
    allUsers.push({ ...mu, isSelf: false });
  }

  if (allUsers.length < 2) return;

  // PCA projection
  const vectors = allUsers.map(u => u.vector);
  const coords = pca2D(vectors);

  // Create planet meshes
  allUsers.forEach((user, i) => {
    const [x, y] = coords[i];
    const z = (Math.random() - 0.5) * 3; // slight depth variation

    // Planet sphere
    const radius = user.isSelf ? 1.2 : user.planetSize;
    const geo = new THREE.SphereGeometry(radius, 48, 48);
    const mat = createPlanetMaterial(user.color, user.isSelf ? 0.6 : 0.2);
    const mesh = new THREE.Mesh(geo, mat);
    mesh.position.set(x, z, y); // Y-up for Three.js
    mesh.castShadow = true;
    mesh.name = user.name;
    planetDataMap.set(mesh, user);
    planetMeshes.push(mesh);
    planetGroup.add(mesh);

    // Glow ring
    if (user.isSelf || Math.random() > 0.5) {
      const ring = createGlowRing(radius * 1.3, user.color);
      ring.rotation.x = Math.PI / 2 + (Math.random() - 0.5) * 0.5;
      mesh.add(ring);
    }

    // Label (sprite)
    if (STATE.mode === 'global') {
      const canvas = document.createElement('canvas');
      canvas.width = 128; canvas.height = 32;
      const ctx = canvas.getContext('2d');
      ctx.fillStyle = user.isSelf ? '#d4a574' : '#ffffff';
      ctx.font = '14px system-ui';
      ctx.textAlign = 'center';
      ctx.fillText(user.name, 64, 20);
      const texture = new THREE.CanvasTexture(canvas);
      texture.minFilter = THREE.LinearFilter;
      const spriteMat = new THREE.SpriteMaterial({ map: texture, transparent: true, opacity: 0.7 });
      const sprite = new THREE.Sprite(spriteMat);
      sprite.position.set(0, radius + 0.8, 0);
      sprite.scale.set(4, 1, 1);
      mesh.add(sprite);
    }
  });

  // Connection lines between nearby planets
  for (let i = 0; i < allUsers.length; i++) {
    for (let j = i + 1; j < allUsers.length; j++) {
      const sim = cosineSimilarity(allUsers[i].vector, allUsers[j].vector);
      if (sim > 0.75) {
        const pi = planetMeshes[i].position;
        const pj = planetMeshes[j].position;
        const points = [pi.clone(), pj.clone()];
        const lineGeo = new THREE.BufferGeometry().setFromPoints(points);
        const lineMat = new THREE.LineBasicMaterial({
          color: 0x7b8cff,
          transparent: true,
          opacity: (sim - 0.75) * 1.5,
        });
        planetGroup.add(new THREE.Line(lineGeo, lineMat));
      }
    }
  }

  console.log(`🪐 Star cloud built: ${allUsers.length} planets`);
}

// ── Click handling ──
function onPlanetClick(event) {
  mouse.x = (event.clientX / window.innerWidth) * 2 - 1;
  mouse.y = -(event.clientY / window.innerHeight) * 2 + 1;

  raycaster.setFromCamera(mouse, camera);
  const intersects = raycaster.intersectObjects(planetMeshes);

  if (intersects.length > 0) {
    const obj = intersects[0].object;
    const user = planetDataMap.get(obj);
    if (user) {
      console.log(`🪐 Clicked: ${user.name}`, user);
      // For now: show planet info tooltip
      piName.textContent = user.name;
      planetInfo.classList.add('visible');
      setTimeout(() => planetInfo.classList.remove('visible'), 3000);
    }
  }
}

function onPlanetHover(event) {
  mouse.x = (event.clientX / window.innerWidth) * 2 - 1;
  mouse.y = -(event.clientY / window.innerHeight) * 2 + 1;

  raycaster.setFromCamera(mouse, camera);
  const intersects = raycaster.intersectObjects(planetMeshes);

  if (intersects.length > 0) {
    const user = planetDataMap.get(intersects[0].object);
    if (user) {
      piName.textContent = user.name;
      planetInfo.classList.add('visible');
      document.body.style.cursor = 'pointer';
      return;
    }
  }
  planetInfo.classList.remove('visible');
  document.body.style.cursor = 'default';
}

window.addEventListener('click', onPlanetClick);
window.addEventListener('mousemove', onPlanetHover);

// ── Mode toggle UI ──
document.getElementById('btn-global').addEventListener('click', () => switchMode('global'));
document.getElementById('btn-fp').addEventListener('click', () => switchMode('firstperson'));

function switchMode(mode) {
  STATE.mode = mode;
  document.getElementById('btn-global').classList.toggle('active', mode === 'global');
  document.getElementById('btn-fp').classList.toggle('active', mode === 'firstperson');

  if (mode === 'global') {
    fpControls.unlock();
    orbitControls.enabled = true;
    document.getElementById('fp-hud').classList.remove('active');
    camera.position.set(0, 8, 30);
    orbitControls.target.set(0, 0, 0);
    orbitControls.update();
  } else {
    orbitControls.enabled = false;
    document.getElementById('fp-hud').classList.add('active');
    renderer.domElement.click(); // trigger pointer lock
  }
}

// Pointer lock for first-person
renderer.domElement.addEventListener('click', () => {
  if (STATE.mode === 'firstperson' && !fpControls.isLocked) {
    renderer.domElement.requestPointerLock();
  }
});

fpControls.addEventListener('lock', () => {
  if (STATE.mode === 'firstperson') {
    fpControls.enabled = true;
  }
});

fpControls.addEventListener('unlock', () => {
  if (STATE.mode === 'firstperson') {
    // Don't switch back — user might have clicked a planet
  }
});

// ESC to return to global view
document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape' && STATE.mode === 'firstperson') {
    switchMode('global');
  }
});
```

- [ ] **Step 2: Call buildStarCloud after birth animation placeholder**

Add this after the `finishTest` function, replacing the placeholder `startBirthAnimation()` call with the real thing temporarily. Actually, since birth animation isn't built yet, just call `buildStarCloud()` directly from `finishTest`:

In `finishTest()`, after setting `modeToggle.style.display = 'flex';`, add:
```javascript
buildStarCloud();
// startBirthAnimation(); — will be added in Task 6
```

- [ ] **Step 3: Verify star cloud renders**

Run through MBTI test (60 questions). After completion, expected: star cloud with 61 planets (1 self + 60 mock) positioned by PCA, with connection lines between highly similar planets, hover tooltips, click feedback.

- [ ] **Step 4: Commit**

```bash
git add Self_discovery/web/index.html
git commit -m "feat(web): add global star cloud view — PCA positioning, planet rendering, click/hover"
```

---

### Task 5: First-Person Exploration Mode

**Files:**
- Modify: `Self_discovery/web/index.html` — enhance first-person controls

- [ ] **Step 1: Add WASD movement and planet proximity detection**

The basic PointerLockControls are already in the Three.js setup. Enhance by adding manual WASD movement and planet proximity pulse effect.

Replace the `animate` function and `fpControls` event listeners with this enhanced version. Find the `animate()` function and update it:

```javascript
// ── First-person movement state ──
const keys = { w: false, a: false, s: false, d: false, shift: false, space: false };
const fpVelocity = new THREE.Vector3();
const fpDirection = new THREE.Vector3();
const FP_SPEED = 8.0;
const FP_SPRINT_MULT = 2.5;

document.addEventListener('keydown', (e) => {
  const key = e.key.toLowerCase();
  if (key in keys) { keys[key] = true; e.preventDefault(); }
  if (e.key === 'Escape' && STATE.mode === 'firstperson') {
    switchMode('global');
  }
});

document.addEventListener('keyup', (e) => {
  const key = e.key.toLowerCase();
  if (key in keys) { keys[key] = false; e.preventDefault(); }
});

// Enhanced animate
function animate() {
  requestAnimationFrame(animate);
  const dt = Math.min(clock.getDelta(), 0.1);

  if (STATE.mode === 'global') {
    orbitControls.update();
    stars.rotation.y += dt * 0.02;
    stars.rotation.x += dt * 0.005;
  }

  if (STATE.mode === 'firstperson' && fpControls.isLocked) {
    // WASD movement
    const speed = FP_SPEED * (keys.shift ? FP_SPRINT_MULT : 1.0);
    fpDirection.set(0, 0, 0);
    if (keys.w) fpDirection.z -= 1;
    if (keys.s) fpDirection.z += 1;
    if (keys.a) fpDirection.x -= 1;
    if (keys.d) fpDirection.x += 1;
    if (keys.space) fpDirection.y += 1;
    if (keys.shift && false) fpDirection.y -= 1; // Shift = sprint, not descend

    if (fpDirection.length() > 0) {
      fpDirection.normalize();
      fpVelocity.copy(fpDirection).multiplyScalar(speed * dt);
      fpControls.moveRight(fpVelocity.x);
      fpControls.moveForward(-fpVelocity.z);
      camera.position.y += fpVelocity.y * speed * dt * 0.3;
    }

    // Planet proximity glow — pulse nearest planet
    let nearestDist = Infinity;
    let nearestMesh = null;
    for (const mesh of planetMeshes) {
      const dist = camera.position.distanceTo(mesh.position);
      if (dist < nearestDist) {
        nearestDist = dist;
        nearestMesh = mesh;
      }
    }
    // Reset all emissive
    for (const mesh of planetMeshes) {
      mesh.material.emissiveIntensity = 0.2;
    }
    // Pulse nearest
    if (nearestMesh && nearestDist < 15) {
      const pulse = 0.2 + 0.5 * (1 - nearestDist / 15);
      nearestMesh.material.emissiveIntensity = pulse;
    }
  }

  // Fade fog
  const targetFog = STATE.mode === 'firstperson' ? 0.00008 : 0.00003;
  scene.fog.density += (targetFog - scene.fog.density) * dt * 2;

  renderer.render(scene, camera);
}
```

- [ ] **Step 2: Verify first-person mode works**

Complete MBTI test → click "第一人称" button → pointer lock activates → WASD flies through star cloud → planets pulse as you approach → ESC returns to global view.

- [ ] **Step 3: Commit**

```bash
git add Self_discovery/web/index.html
git commit -m "feat(web): add first-person exploration — WASD movement, planet proximity pulse"
```

---

### Task 6: Planet Birth Animation + Polish

**Files:**
- Modify: `Self_discovery/web/index.html` — add birth animation and final integration

- [ ] **Step 1: Add planet birth animation system**

Insert after `buildStarCloud()` function, before click handling:

```javascript
// ═══════════════════════════════════════
// PLANET BIRTH ANIMATION
// ═══════════════════════════════════════

const birthParticles = new THREE.Group();
birthParticles.name = 'birthParticles';
birthParticles.visible = false;
scene.add(birthParticles);

let birthAnimProgress = 0;
let birthAnimActive = false;

function createBirthParticles() {
  while (birthParticles.children.length > 0) {
    birthParticles.remove(birthParticles.children[0]);
  }

  const particleCount = 800;
  const geo = new THREE.BufferGeometry();
  const positions = new Float32Array(particleCount * 3);
  const colors = new Float32Array(particleCount * 3);
  const sizes = new Float32Array(particleCount);

  for (let i = 0; i < particleCount; i++) {
    // Random spherical distribution with wide radius
    const theta = Math.random() * Math.PI * 2;
    const phi = Math.acos(2 * Math.random() - 1);
    const r = 5 + Math.random() * 15;
    positions[i * 3] = r * Math.sin(phi) * Math.cos(theta);
    positions[i * 3 + 1] = r * Math.sin(phi) * Math.sin(theta);
    positions[i * 3 + 2] = r * Math.cos(phi);

    // Gold/white colors
    const c = new THREE.Color().setHSL(0.12, 0.7, 0.5 + Math.random() * 0.5);
    colors[i * 3] = c.r;
    colors[i * 3 + 1] = c.g;
    colors[i * 3 + 2] = c.b;

    sizes[i] = 0.02 + Math.random() * 0.08;
  }

  geo.setAttribute('position', new THREE.BufferAttribute(positions, 3));
  geo.setAttribute('color', new THREE.BufferAttribute(colors, 3));
  geo.setAttribute('size', new THREE.BufferAttribute(sizes, 1));

  const mat = new THREE.PointsMaterial({
    size: 0.15,
    vertexColors: true,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
    transparent: true,
    opacity: 0.9,
  });

  const points = new THREE.Points(geo, mat);
  birthParticles.add(points);

  // Central glow point
  const glowGeo = new THREE.SphereGeometry(0.1, 32, 32);
  const glowMat = new THREE.MeshBasicMaterial({
    color: 0xffd700,
    transparent: true,
    opacity: 0,
  });
  const glow = new THREE.Mesh(glowGeo, glowMat);
  glow.name = 'birthGlow';
  birthParticles.add(glow);
}

function startBirthAnimation() {
  createBirthParticles();
  birthParticles.visible = true;
  birthAnimProgress = 0;
  birthAnimActive = true;

  // Position at camera view center
  const dir = new THREE.Vector3();
  camera.getWorldDirection(dir);
  const center = camera.position.clone().add(dir.multiplyScalar(12));
  birthParticles.position.copy(center);

  // Move camera to face the birth
  orbitControls.target.copy(center);
}

function updateBirthAnimation(dt) {
  if (!birthAnimActive) return;
  birthAnimProgress += dt;

  const t = birthAnimProgress;
  const DURATION = 4.0; // 4 seconds total

  if (t > DURATION) {
    // Animation complete
    birthAnimActive = false;
    birthParticles.visible = false;
    STATE.phase = 'exploring';
    buildStarCloud();
    return;
  }

  const progress = t / DURATION; // 0 → 1

  // Phase 1 (0-0.4): Dust scattered → begin converging
  // Phase 2 (0.4-0.7): Rapid convergence
  // Phase 3 (0.7-0.9): Slow settling
  // Phase 4 (0.9-1.0): Finalize, flash

  const points = birthParticles.children[0]; // Points mesh
  const glow = birthParticles.children.find(c => c.name === 'birthGlow');

  if (points) {
    const posArr = points.geometry.attributes.position.array;
    const particleCount = posArr.length / 3;

    // Target radius shrinks over time
    const targetRadius = progress < 0.7
      ? 5 * (1 - progress / 0.7) + 0.8
      : 0.8 * (1 - (progress - 0.7) / 0.3 * 0.8);

    for (let i = 0; i < particleCount; i++) {
      const ix = i * 3;
      const x = posArr[ix];
      const y = posArr[ix + 1];
      const z = posArr[ix + 2];

      const dist = Math.sqrt(x*x + y*y + z*z);
      if (dist < 0.001) continue;

      const nx = x / dist;
      const ny = y / dist;
      const nz = z / dist;

      // Move toward target radius
      const newDist = dist + (targetRadius - dist) * Math.min(dt * 3, 1);
      posArr[ix] = nx * newDist;
      posArr[ix + 1] = ny * newDist;
      posArr[ix + 2] = nz * newDist;
    }
    points.geometry.attributes.position.needsUpdate = true;

    // Fade opacity
    points.material.opacity = progress > 0.85 ? 1 - (progress - 0.85) / 0.15 : 0.9;
  }

  // Glow grows and then fades
  if (glow) {
    const glowScale = progress < 0.7
      ? 0.1 + progress * 3
      : 4 - (progress - 0.7) * 10;
    glow.scale.setScalar(Math.max(0.1, glowScale));
    glow.material.opacity = progress < 0.7
      ? progress * 1.2
      : 1 - (progress - 0.7) / 0.3;
  }

  // Flash at end
  if (progress > 0.95) {
    pointLight.intensity = 100 + (progress - 0.95) * 20 * 100;
  } else {
    pointLight.intensity = 100;
  }
}
```

- [ ] **Step 2: Integrate birth animation into render loop**

Update the `animate()` function to call `updateBirthAnimation(dt)`:

After `const dt = Math.min(clock.getDelta(), 0.1);` add:
```javascript
if (birthAnimActive) updateBirthAnimation(dt);
```

- [ ] **Step 3: Restore startBirthAnimation call in finishTest**

Make sure `finishTest()` calls `startBirthAnimation()` (not `buildStarCloud()` directly):
```javascript
function finishTest() {
  STATE.phase = 'birth';
  testOverlay.classList.remove('active');
  STATE.userVector = mbtiAnswersToVector(STATE.testAnswers);
  STATE.planetActivated = true;
  statusText.textContent = '星球居民 · 已激活';
  modeToggle.style.display = 'flex';
  startBirthAnimation();
}
```

- [ ] **Step 4: Full integration test**

Full flow:
1. Open page → welcome overlay + starfield background
2. Click "开启自我探索" → MBTI test (60 questions)
3. Complete test → dust particles converge → planet forms (4 second animation)
4. Star cloud appears (61 planets positioned by PCA)
5. Hover planets → tooltip with name
6. Click planet → info shown
7. Toggle "第一人称" → WASD fly through space
8. Planets pulse when approached
9. ESC → back to global view

- [ ] **Step 5: Commit**

```bash
git add Self_discovery/web/index.html
git commit -m "feat(web): add planet birth animation — dust convergence, glow, flash"
```

---

## Phase 2 Completion Checklist

- [x] Three.js 3D scene with deep-space background (2000 stars)
- [x] JS vector engine: SpiritVector, cosine similarity, PCA, MBTI scoring
- [x] 60-question MBTI test with 7-point Likert scale UI
- [x] 60 mock users across 8 personality archetypes
- [x] Global star cloud view: PCA-positioned planets with labels
- [x] High-similarity connection lines
- [x] Click/hover planet detection
- [x] First-person exploration: WASD movement with PointerLockControls
- [x] Planet proximity pulse glow in first-person mode
- [x] Planet birth animation: 800 particles converging over 4 seconds
- [x] Mode toggle: global ↔ first-person
- [x] State machine: welcome → testing → birth → exploring
- [x] ESC to exit first-person mode
