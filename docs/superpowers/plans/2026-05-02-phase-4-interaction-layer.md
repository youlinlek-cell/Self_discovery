# Phase 4: 交互层 + 星系架构 — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add galaxy layer (8 galaxies by cognitive function) as top-level 3D navigation, plus likes, star traces, and topic discussions.

**Architecture:** Single-file incremental build on `web/index.html` (~3104 lines). Three 3D layers (galaxy view → galaxy star cloud → planet interior) managed via state flags. All new data in localStorage. No new dependencies.

**Tech Stack:** Three.js 0.170 (CDN import map), vanilla JS, CSS Grid, localStorage

---

### Task 1: Galaxy data definitions + MBTI-to-cognitive-function mapping

**Files:**
- Modify: `D:\cursor_workspace\Self_discovery\web\index.html`

- [ ] **Step 1: Add GALAXIES constant and mapping functions**

Insert after line 844 (after `STATE` definition):

```js
// ═══════════════════════════════════════
// GALAXY SYSTEM
// ═══════════════════════════════════════

const GALAXIES = [
  { id: 'andromeda',  name: '仙女星系', enName: 'Andromeda',  func: 'Ne', funcName: '外向直觉',
    mbti: ['ENTP','ENFP'],  color: '#b896dc', pos: [ 18, 4,  12], morph: 'diffuse' },
  { id: 'whirlpool',  name: '涡状星系', enName: 'Whirlpool',  func: 'Ni', funcName: '内向直觉',
    mbti: ['INTJ','INFJ'],  color: '#6b7fbf', pos: [-18, 6,  10], morph: 'spiral' },
  { id: 'bodes',      name: '波德星系', enName: "Bode's",     func: 'Te', funcName: '外向思考',
    mbti: ['ENTJ','ESTJ'],  color: '#d4a574', pos: [ 22, -3,  -5], morph: 'crystal' },
  { id: 'blackeye',   name: '黑眼星系', enName: 'Black Eye',  func: 'Ti', funcName: '内向思考',
    mbti: ['INTP','ISTP'],  color: '#82bebe', pos: [-22, -2,  -8], morph: 'compact' },
  { id: 'sombrero',   name: '草帽星系', enName: 'Sombrero',   func: 'Si', funcName: '内向感觉',
    mbti: ['ISTJ','ISFJ'],  color: '#8aaa76', pos: [ 10, -8, -18], morph: 'ring' },
  { id: 'pinwheel',   name: '风车星系', enName: 'Pinwheel',   func: 'Se', funcName: '外向感觉',
    mbti: ['ESTP','ESFP'],  color: '#e8844a', pos: [-10, -7,  20], morph: 'burst' },
  { id: 'pisces',     name: '双鱼星系', enName: 'Pisces',     func: 'Fe', funcName: '外向情感',
    mbti: ['ENFJ','ESFJ'],  color: '#d4808c', pos: [  5, 10,  16], morph: 'soft' },
  { id: 'rose',       name: '玫瑰星系', enName: 'Rose',       func: 'Fi', funcName: '内向情感',
    mbti: ['INFP','ISFP'],  color: '#c870a0', pos: [ -6, 11, -14], morph: 'petal' },
];

// Map MBTI → galaxy id
const MBTI_TO_GALAXY = {};
for (const g of GALAXIES) {
  for (const m of g.mbti) MBTI_TO_GALAXY[m] = g.id;
}

// Determine MBTI type from scores
function getMBTIType(scores) {
  const ei = scores.EI > 0 ? 'E' : 'I';
  const sn = scores.SN > 0 ? 'S' : 'N';
  const tf = scores.TF > 0 ? 'T' : 'F';
  const jp = scores.JP > 0 ? 'J' : 'P';
  return ei + sn + tf + jp;
}

// Get cognitive function from MBTI scores
function getCognitiveFunction(scores) {
  const mbti = getMBTIType(scores);
  const galaxyId = MBTI_TO_GALAXY[mbti];
  const galaxy = GALAXIES.find(g => g.id === galaxyId);
  return galaxy ? galaxy.func : 'Ne';
}

// Get galaxy ID for a given MBTI type
function getGalaxyIdForMBTI(mbti) {
  return MBTI_TO_GALAXY[mbti] || 'andromeda';
}
```

- [ ] **Step 2: Add galaxyId to mockUsers generation**

Modify `generateMockUsers()` (around line 1266). Replace the object inside `mockUsers.push({...})` to include `galaxyId`:

```js
// In generateMockUsers(), after computing scores, add:
const mbtiType = getMBTIType(scores);
const galaxyId = getGalaxyIdForMBTI(mbtiType);

mockUsers.push({
  id: `mock-${i}`,
  name: names[i % names.length],
  vector: new SpiritVector(values, skills, interests, personality),
  planetSize: 0.5 + Math.random() * 1.5,
  color: new THREE.Color().setHSL(0.55 + scores.EI * 0.15, 0.6, 0.4 + Math.abs(scores.SN) * 0.3),
  galaxyId,
  mbtiType,
});
```

- [ ] **Step 3: Regenerate mock users and verify in console**

Run: Open `index.html` in browser, check console.

Expected: `console.log` each galaxy's user count to verify 16 users spread across 8 galaxies (~2 per galaxy).

```js
// Temporary verification (add after mockUsers generation)
for (const g of GALAXIES) {
  const count = mockUsers.filter(u => u.galaxyId === g.id).length;
  console.log(`${g.name}: ${count} users`);
}
```

- [ ] **Step 4: Commit**

```bash
git add Self_discovery/web/index.html
git commit -m "feat: add galaxy definitions and MBTI-to-galaxy mapping"
```

---

### Task 2: Galaxy 3D view — buildGalaxyView

**Files:**
- Modify: `D:\cursor_workspace\Self_discovery\web\index.html`

- [ ] **Step 1: Add galaxy view state variables**

After `interiorActive` / `interiorUser` (around line 2299), add:

```js
let currentGalaxy = null;       // galaxy ID when in a galaxy's star cloud
let galaxyViewActive = false;   // true = showing galaxy selection layer
const galaxyNodes = [];         // THREE.Group[] for each galaxy
let galaxyHovered = null;       // currently hovered galaxy id
const galaxyGlowSprites = new Map(); // galaxyId → sprite (for hover effect)
```

- [ ] **Step 2: Add galaxy CSS for hover labels**

In `<style>`, add before `</style>`:

```css
/* ── Galaxy Labels ── */
.galaxy-label {
  position: fixed;
  pointer-events: none;
  z-index: 20;
  transform: translate(-50%, -50%);
  text-align: center;
  opacity: 0;
  transition: opacity 0.2s;
}
.galaxy-label.visible { opacity: 1; }
.galaxy-label .gl-name {
  font-size: 20px;
  font-weight: 300;
  letter-spacing: 4px;
  color: #fff;
  text-shadow: 0 0 16px rgba(150,150,255,0.5);
}
.galaxy-label .gl-mbti {
  font-size: 11px;
  color: rgba(255,255,255,0.5);
  letter-spacing: 3px;
  margin-top: 2px;
}
.galaxy-label .gl-count {
  font-size: 10px;
  color: rgba(255,255,255,0.3);
  margin-top: 1px;
}
```

Add HTML for galaxy labels (after `planet-info` div around line 764):

```html
<div id="galaxy-label" class="galaxy-label">
  <div class="gl-name"></div>
  <div class="gl-mbti"></div>
  <div class="gl-count"></div>
</div>
```

- [ ] **Step 3: Write buildGalaxyView() — creates 8 galaxy 3D clusters**

Insert after the state variables from Step 1. Place before `buildStarCloud()`:

```js
function buildGalaxyView() {
  // Clear any previous galaxy view
  for (const node of galaxyNodes) {
    planetGroup.remove(node);
    node.traverse(c => {
      if (c.material) c.material.dispose();
      if (c.geometry) c.geometry.dispose();
    });
  }
  galaxyNodes.length = 0;
  galaxyGlowSprites.clear();

  // Also clear existing planets from planetGroup
  while (planetGroup.children.length > 0) {
    const child = planetGroup.children[0];
    child.traverse(c => {
      if (c.material) {
        if (c.material.map) c.material.map.dispose();
        c.material.dispose();
      }
      if (c.geometry) c.geometry.dispose();
    });
    planetGroup.remove(child);
  }
  planetMeshes.length = 0;
  planetAnimData.clear();
  planetDataMap.clear();

  galaxyViewActive = true;
  currentGalaxy = null;
  interiorActive = false;
  planetInterior.classList.remove('active');
  cardDetail.classList.remove('active');

  const galaxyGroup = new THREE.Group();
  galaxyGroup.name = 'galaxies';

  for (const g of GALAXIES) {
    const node = new THREE.Group();
    node.name = g.name;
    node.position.set(g.pos[0], g.pos[1], g.pos[2]);
    node.userData = { galaxyId: g.id, isGalaxy: true };

    // Particle sphere (like a star cluster)
    const particleCount = 250;
    const positions = new Float32Array(particleCount * 3);
    const colors = new Float32Array(particleCount * 3);
    const baseColor = new THREE.Color(g.color);

    for (let i = 0; i < particleCount; i++) {
      // Gaussian-ish distribution for realistic cluster look
      const r = 1.8 + Math.abs(gaussianRandom() * 2.5);
      const theta = Math.random() * Math.PI * 2;
      const phi = Math.acos(2 * Math.random() - 1);

      positions[i * 3] = r * Math.sin(phi) * Math.cos(theta);
      positions[i * 3 + 1] = r * Math.sin(phi) * Math.sin(theta);
      positions[i * 3 + 2] = r * Math.cos(phi);

      // Color variation
      const hueShift = (Math.random() - 0.5) * 0.08;
      const brightness = 0.5 + Math.random() * 0.5;
      const c = baseColor.clone();
      c.offsetHSL(hueShift, 0, brightness - 0.5);
      colors[i * 3] = c.r;
      colors[i * 3 + 1] = c.g;
      colors[i * 3 + 2] = c.b;
    }

    const particlesGeo = new THREE.BufferGeometry();
    particlesGeo.setAttribute('position', new THREE.BufferAttribute(positions, 3));
    particlesGeo.setAttribute('color', new THREE.BufferAttribute(colors, 3));
    const particlesMat = new THREE.PointsMaterial({
      size: 0.18,
      vertexColors: true,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
      transparent: true,
      opacity: 0.8,
    });
    const particles = new THREE.Points(particlesGeo, particlesMat);
    node.add(particles);

    // Central glow core (sphere with emissive)
    const coreGeo = new THREE.SphereGeometry(0.5, 32, 32);
    const coreMat = new THREE.MeshStandardMaterial({
      color: new THREE.Color(g.color).multiplyScalar(1.5),
      emissive: new THREE.Color(g.color),
      emissiveIntensity: 2.0,
      roughness: 0.2,
      metalness: 0.1,
    });
    const core = new THREE.Mesh(coreGeo, coreMat);
    core.userData = { isCore: true };
    node.add(core);

    // Outer glow sprite
    const spriteCanvas = document.createElement('canvas');
    spriteCanvas.width = 128; spriteCanvas.height = 128;
    const sctx = spriteCanvas.getContext('2d');
    const gradient = sctx.createRadialGradient(64, 64, 0, 64, 64, 64);
    gradient.addColorStop(0, g.color + 'cc');
    gradient.addColorStop(0.3, g.color + '66');
    gradient.addColorStop(0.6, g.color + '11');
    gradient.addColorStop(1, 'transparent');
    sctx.fillStyle = gradient;
    sctx.fillRect(0, 0, 128, 128);
    const spriteTex = new THREE.CanvasTexture(spriteCanvas);
    const spriteMat = new THREE.SpriteMaterial({
      map: spriteTex,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
      transparent: true,
      opacity: 0.6,
    });
    const glowSprite = new THREE.Sprite(spriteMat);
    glowSprite.scale.set(8, 8, 1);
    glowSprite.userData = { isGlow: true };
    node.add(glowSprite);
    galaxyGlowSprites.set(g.id, glowSprite);

    galaxyGroup.add(node);
    galaxyNodes.push(node);
  }

  planetGroup.add(galaxyGroup);

  // Position camera far back for galaxy overview
  camera.position.set(0, 5, 45);
  orbitControls.target.set(0, 0, 0);
  orbitControls.update();

  // Update nav bar
  document.getElementById('top-bar').style.display = '';
  document.getElementById('mode-toggle').style.display = 'flex';
  statusText.textContent = STATE.planetActivated ? '星球居民 · 星系漫游' : '宇航员 · 游离中';

  console.log('🌌 Galaxy view built: 8 galaxies');
}

// Gaussian random for particle distribution
function gaussianRandom() {
  let u = 0, v = 0;
  while (u === 0) u = Math.random();
  while (v === 0) v = Math.random();
  return Math.sqrt(-2.0 * Math.log(u)) * Math.cos(2.0 * Math.PI * v);
}
```

- [ ] **Step 4: Add galaxy particles to render loop animation**

In `animate()` (around line 3015), before the planet animations block, add galaxy particle rotation:

```js
// Galaxy particle rotation
if (galaxyViewActive && galaxyNodes.length > 0) {
  for (const node of galaxyNodes) {
    const pts = node.children[0]; // first child = particles
    if (pts && pts.isPoints) {
      pts.rotation.y += dt * 0.08;
      pts.rotation.x += dt * 0.03;
    }
    // Core pulsation
    const core = node.children.find(c => c.userData?.isCore);
    if (core) {
      const pulse = 1 + 0.1 * Math.sin(elapsed * 1.5 + node.position.x * 0.3);
      core.material.emissiveIntensity = 2.0 * pulse;
    }
  }
}
```

- [ ] **Step 5: Commit**

```bash
git add Self_discovery/web/index.html
git commit -m "feat: add galaxy 3D view with 8 cluster renderings"
```

---

### Task 3: Galaxy hover/click interactions + labels

**Files:**
- Modify: `D:\cursor_workspace\Self_discovery\web\index.html`

- [ ] **Step 1: Add galaxy raycaster + hover/click handlers**

Add new raycaster for galaxies (separate from planet raycaster). After `const raycaster = new THREE.Raycaster()` (line 2935):

```js
// Galaxy interaction
let galaxyHoverTarget = null;

function getGalaxyIntersections(event) {
  const mx = (event.clientX / window.innerWidth) * 2 - 1;
  const my = -(event.clientY / window.innerHeight) * 2 + 1;
  const rc = new THREE.Raycaster();
  rc.setFromCamera(new THREE.Vector2(mx, my), camera);

  // Check against galaxy core meshes
  const cores = [];
  for (const node of galaxyNodes) {
    const core = node.children.find(c => c.isMesh && c.userData?.isCore);
    if (core) cores.push(core);
  }
  return rc.intersectObjects(cores);
}
```

- [ ] **Step 2: Add galaxy hover — glow expansion + label positioning**

Add to the existing `mousemove` handler or create a separate one. Insert after the planet click/hover block (around line 2840):

```js
// ── Galaxy hover ──
const galaxyLabel = document.getElementById('galaxy-label');
const glName = galaxyLabel.querySelector('.gl-name');
const glMbti = galaxyLabel.querySelector('.gl-mbti');
const glCount = galaxyLabel.querySelector('.gl-count');

window.addEventListener('mousemove', (e) => {
  if (!galaxyViewActive) {
    galaxyLabel.classList.remove('visible');
    return;
  }

  const hits = getGalaxyIntersections(e);
  if (hits.length > 0) {
    const core = hits[0].object;
    const node = core.parent;
    const gid = node.userData.galaxyId;
    const galaxy = GALAXIES.find(g => g.id === gid);

    if (galaxyHovered !== gid) {
      // Reset previous hover
      if (galaxyHovered) {
        const prevSprite = galaxyGlowSprites.get(galaxyHovered);
        if (prevSprite) prevSprite.scale.set(8, 8, 1);
      }
      // Expand current
      const sprite = galaxyGlowSprites.get(gid);
      if (sprite) sprite.scale.set(10.5, 10.5, 1);
      galaxyHovered = gid;
    }

    // Position label
    const screenPos = core.position.clone();
    node.localToWorld(screenPos);
    screenPos.project(camera);
    const sx = (screenPos.x * 0.5 + 0.5) * window.innerWidth;
    const sy = (-screenPos.y * 0.5 + 0.5) * window.innerHeight;
    galaxyLabel.style.left = sx + 'px';
    galaxyLabel.style.top = (sy - 60) + 'px';
    galaxyLabel.classList.add('visible');

    glName.textContent = galaxy.name;
    const mbtiStr = galaxy.mbti.join(' / ');
    const userCount = mockUsers.filter(u => u.galaxyId === gid).length +
      (STATE.planetActivated && getGalaxyIdForMBTI(getMBTIType(getPersonalityScores(STATE.userVector))) === gid ? 1 : 0);
    glMbti.textContent = mbtiStr + ' · ' + galaxy.funcName;
    glCount.textContent = userCount + ' 颗星球';
  } else {
    galaxyLabel.classList.remove('visible');
    if (galaxyHovered) {
      const prevSprite = galaxyGlowSprites.get(galaxyHovered);
      if (prevSprite) prevSprite.scale.set(8, 8, 1);
      galaxyHovered = null;
    }
  }
});
```

- [ ] **Step 3: Add galaxy click → enterGalaxy**

Modify the existing click handler or add a new one. Add after the galaxy hover code:

```js
window.addEventListener('click', (e) => {
  if (!galaxyViewActive) return;
  // Don't capture galaxy clicks when clicking on UI elements
  if (e.target.closest('#top-bar') || e.target.closest('#planet-interior') ||
      e.target.closest('#card-detail') || e.target.closest('#publish-modal') ||
      e.target.closest('#welcome-overlay') || e.target.closest('#test-overlay')) return;

  const hits = getGalaxyIntersections(e);
  if (hits.length > 0) {
    const core = hits[0].object;
    const node = core.parent;
    const gid = node.userData.galaxyId;
    enterGalaxy(gid);
  }
});
```

- [ ] **Step 4: Commit**

```bash
git add Self_discovery/web/index.html
git commit -m "feat: add galaxy hover/click with labels and glow effects"
```

---

### Task 4: Camera layer transitions — enterGalaxy / exitGalaxy

**Files:**
- Modify: `D:\cursor_workspace\Self_discovery\web\index.html`

- [ ] **Step 1: Write enterGalaxy(galaxyId)**

Insert before `buildGalaxyView()`:

```js
function enterGalaxy(galaxyId) {
  const galaxy = GALAXIES.find(g => g.id === galaxyId);
  if (!galaxy) return;

  currentGalaxy = galaxyId;
  galaxyViewActive = false;
  galaxyLabel.classList.remove('visible');
  if (galaxyHovered) {
    const sprite = galaxyGlowSprites.get(galaxyHovered);
    if (sprite) sprite.scale.set(8, 8, 1);
    galaxyHovered = null;
  }

  // Remove galaxy nodes
  for (const node of galaxyNodes) {
    node.parent.remove(node);
    node.traverse(c => {
      if (c.material) {
        if (c.material.map) c.material.map.dispose();
        c.material.dispose();
      }
      if (c.geometry) c.geometry.dispose();
    });
  }
  galaxyNodes.length = 0;
  galaxyGlowSprites.clear();

  // Animate camera to galaxy center then build star cloud
  const targetPos = new THREE.Vector3(galaxy.pos[0] * 0.4, galaxy.pos[1] * 0.4 + 3, galaxy.pos[2] * 0.4 + 8);
  const targetLook = new THREE.Vector3(galaxy.pos[0] * 0.3, galaxy.pos[1] * 0.3, galaxy.pos[2] * 0.3);

  animateCameraTo(targetPos, targetLook, 0.8, () => {
    buildGalaxyStarCloud(galaxyId);
  });

  // Update nav: show back-to-galaxies button
  document.getElementById('top-bar').style.display = '';
  document.getElementById('mode-toggle').style.display = 'flex';
}

function exitGalaxy() {
  if (interiorActive) {
    closePlanetInterior();
    return;
  }
  currentGalaxy = null;
  clearStarCloud();
  buildGalaxyView();
}

function clearStarCloud() {
  while (planetGroup.children.length > 0) {
    const child = planetGroup.children[0];
    child.traverse(c => {
      if (c.material) {
        if (c.material.map) c.material.map.dispose();
        c.material.dispose();
      }
      if (c.geometry) c.geometry.dispose();
    });
    planetGroup.remove(child);
  }
  planetMeshes.length = 0;
  planetAnimData.clear();
  planetDataMap.clear();
}
```

- [ ] **Step 2: Add ESC key layering**

Modify the existing ESC key handler (search for `keydown` listener around line 2980). In the `e.key === 'Escape'` block:

```js
if (e.key === 'Escape') {
  if (STATE.mode === 'firstperson') {
    switchMode('global');
  } else if (interiorActive) {
    closePlanetInterior();
  } else if (currentGalaxy !== null) {
    exitGalaxy();
  }
}
```

- [ ] **Step 3: Add "← 返回星系" button in top-bar for galaxy layer**

Modify the top-bar HTML (around line 737). Add a back button (hidden by default):

```html
<div id="top-bar" class="overlay">
  <button class="galaxy-back-btn" id="galaxy-back-btn" style="display:none;">← 返回星系</button>
  <div class="logo" id="top-logo">SELF·DISCOVERY</div>
  ...
</div>
```

CSS for the back button (add to `<style>`):

```css
.galaxy-back-btn {
  background: none;
  border: 1px solid rgba(255,255,255,0.15);
  color: var(--text);
  padding: 8px 16px;
  border-radius: 8px;
  cursor: pointer;
  font-size: 13px;
  transition: all 0.2s;
  pointer-events: auto;
}
.galaxy-back-btn:hover { border-color: var(--accent); color: var(--accent); }
```

In `buildGalaxyStarCloud()`, show the back button and hide the logo:

```js
document.getElementById('galaxy-back-btn').style.display = '';
document.getElementById('top-logo').style.display = 'none';
```

In `buildGalaxyView()` and `exitGalaxy()`, restore:

```js
document.getElementById('galaxy-back-btn').style.display = 'none';
document.getElementById('top-logo').style.display = '';
```

Hook up the button event (add to init code):

```js
document.getElementById('galaxy-back-btn').addEventListener('click', exitGalaxy);
```

- [ ] **Step 4: Commit**

```bash
git add Self_discovery/web/index.html
git commit -m "feat: add galaxy enter/exit camera transitions with ESC layering"
```

---

### Task 5: buildGalaxyStarCloud — refactor star cloud for galaxy filtering

**Files:**
- Modify: `D:\cursor_workspace\Self_discovery\web\index.html`

- [ ] **Step 1: Refactor buildStarCloud → buildGalaxyStarCloud(galaxyId)**

The key change: only include users belonging to `galaxyId`. Also add self if self belongs to this galaxy.

Wrap the existing `buildStarCloud()` body (lines 1987-2115) into `buildGalaxyStarCloud(galaxyId)`:

```js
function buildGalaxyStarCloud(galaxyId) {
  clearStarCloud();

  const galaxy = GALAXIES.find(g => g.id === galaxyId);
  if (!galaxy) return;

  // Combine self + mock users filtered by galaxy
  const allUsers = [];
  if (STATE.planetActivated && STATE.userVector) {
    const scores = getPersonalityScores(STATE.userVector);
    const selfMbti = getMBTIType(scores);
    const selfGalaxyId = getGalaxyIdForMBTI(selfMbti);
    if (selfGalaxyId === galaxyId) {
      allUsers.push({
        id: 'self',
        name: '我的星球',
        vector: STATE.userVector,
        planetSize: 1.3,
        planetType: getPlanetType(scores),
        isSelf: true,
        galaxyId: selfGalaxyId,
      });
    }
  }
  for (const mu of mockUsers) {
    if (mu.galaxyId !== galaxyId) continue;
    const scores = getPersonalityScores(mu.vector);
    allUsers.push({
      ...mu,
      planetType: getPlanetType(scores),
      isSelf: false,
    });
  }

  if (allUsers.length === 0) {
    console.warn('No users in galaxy ' + galaxyId);
    return;
  }

  // ── PCA projection (same as before) ──
  const vectors = allUsers.map(u => u.vector);
  const coords = pca2D(vectors);

  // Minimum distance enforcement (same as before)
  const MIN_PLANET_DIST = 3.0;
  const SPREAD = 3.0;
  for (let iter = 0; iter < 6; iter++) {
    for (let i = 0; i < coords.length; i++) {
      for (let j = i + 1; j < coords.length; j++) {
        const dx = coords[i][0] - coords[j][0];
        const dy = coords[i][1] - coords[j][1];
        const dist = Math.sqrt(dx * dx + dy * dy);
        if (dist < MIN_PLANET_DIST && dist > 0.001) {
          const push = (MIN_PLANET_DIST - dist) * 0.4;
          const nx = dx / dist, ny = dy / dist;
          coords[i][0] += nx * push;
          coords[i][1] += ny * push;
          coords[j][0] -= nx * push;
          coords[j][1] -= ny * push;
        }
      }
    }
  }

  const zOffsets = allUsers.map(() => (Math.random() - 0.5) * 6);

  // Create planet meshes (same render logic as buildStarCloud)
  allUsers.forEach((user, i) => {
    const [x, y] = coords[i];
    const z = zOffsets[i];
    const radius = user.planetSize;
    const seed = user.id ? user.id.charCodeAt(user.id.length - 1) * 137 + i * 73 : i * 73;

    const planetGroupNode = createPlanet(radius, user.planetType, seed);
    planetGroupNode.position.set(x * SPREAD, z, y * SPREAD);
    planetGroupNode.name = user.name;

    planetDataMap.set(planetGroupNode, user);
    planetMeshes.push(planetGroupNode);
    planetGroup.add(planetGroupNode);

    planetAnimData.set(planetGroupNode, {
      type: user.planetType,
      seed,
      rotSpeed: 0.03 + hash2D(i, 0, seed) * 0.12,
      lavaPhase: hash2D(i, 1, seed) * Math.PI * 2,
    });

    // Name label sprite (same as before)
    const canvas = document.createElement('canvas');
    canvas.width = 128; canvas.height = 32;
    const ctx = canvas.getContext('2d');
    ctx.fillStyle = user.isSelf ? 'rgba(255,200,100,0.9)' : 'rgba(255,255,255,0.4)';
    ctx.font = '11px system-ui';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(user.name, 64, 16);
    const texture = new THREE.CanvasTexture(canvas);
    texture.minFilter = THREE.LinearFilter;
    const spriteMat = new THREE.SpriteMaterial({ map: texture, transparent: true, opacity: 0.35, depthTest: false });
    const sprite = new THREE.Sprite(spriteMat);
    sprite.position.set(0, radius * 1.4, 0);
    sprite.scale.set(2.5, 0.6, 1);
    planetGroupNode.add(sprite);
  });

  // Add galactic plaza node
  // Stub function defined below; full implementation in Task 10
  if (typeof addGalacticPlazaNode === 'function') {
    addGalacticPlazaNode(galaxy);
  }

  // Camera
  orbitControls.target.set(0, 0, 0);
  const dist = Math.max(12, allUsers.length * 0.8);
  camera.position.set(0, dist * 0.3, dist);
  orbitControls.update();

  // Navigation
  document.getElementById('galaxy-back-btn').style.display = '';
  document.getElementById('top-logo').style.display = 'none';
  document.getElementById('mode-toggle').style.display = 'flex';
  const galaxyNameEl = document.getElementById('galaxy-name-display');
  if (galaxyNameEl) galaxyNameEl.textContent = galaxy.name + ' · ' + galaxy.funcName;

  clickCooldownUntil = performance.now() + 600;

  console.log(`🪐 Galaxy ${galaxy.name} star cloud: ${allUsers.length} planets`);
}
```

- [ ] **Step 2: Update search to work across galaxies**

Modify `getSearchablePlanets()` to include galaxy info:

```js
function getSearchablePlanets() {
  const planets = [];
  for (const mu of mockUsers) {
    const scores = getPersonalityScores(mu.vector);
    planets.push({
      id: mu.id,
      name: mu.name,
      planetType: getPlanetType(scores),
      isSelf: false,
      galaxyId: mu.galaxyId,
    });
  }
  if (STATE.planetActivated && STATE.userVector) {
    const scores = getPersonalityScores(STATE.userVector);
    planets.push({
      id: 'self',
      name: '我的星球',
      planetType: getPlanetType(scores),
      isSelf: true,
      galaxyId: getGalaxyIdForMBTI(getMBTIType(scores)),
    });
  }
  return planets;
}
```

Update `renderSearchResults()` to show galaxy name alongside planet type.

Update `navigateToPlanet()` to:
1. Exit planet interior if open
2. If not in the target planet's galaxy, exit galaxy view and rebuild for target galaxy
3. Then animate to the planet

```js
function navigateToPlanet(planet) {
  // Close interior if open
  if (interiorActive) {
    planetInterior.classList.remove('active');
    interiorActive = false;
    interiorUser = null;
  }
  cardDetail.classList.remove('active');
  activeCardContent = null;

  // Cancel any in-progress camera animation
  camAnimActive = false;

  // Check if we need to switch galaxies
  if (currentGalaxy !== planet.galaxyId) {
    currentGalaxy = planet.galaxyId;
    clearStarCloud();
    buildGalaxyStarCloud(planet.galaxyId);
  }

  // Find the planet group and navigate
  setTimeout(() => {
    for (const [group, user] of planetDataMap) {
      if (user.id === planet.id) {
        const pos = group.position.clone();
        const dir = pos.clone().sub(camera.position).normalize();
        const targetPos = pos.clone().add(dir.multiplyScalar(-4));
        animateCameraTo(targetPos, pos, 0.4, null);
        break;
      }
    }
  }, 100);

  document.getElementById('planet-info').classList.remove('active');
  planetInfoTarget = null;
}
```

- [ ] **Step 3: Add galaxy name display in top bar**

Add a span for galaxy name in the top-bar HTML (between the back button and search box):

```html
<span class="galaxy-name-display" id="galaxy-name-display" style="display:none;"></span>
```

CSS:

```css
.galaxy-name-display {
  font-size: 14px;
  font-weight: 300;
  letter-spacing: 2px;
  color: rgba(255,255,255,0.6);
  margin: 0 12px;
  pointer-events: auto;
}
```

Show it in `buildGalaxyStarCloud()`:

```js
const display = document.getElementById('galaxy-name-display');
display.style.display = '';
display.textContent = galaxy.name;
```

Hide in `exitGalaxy()` / `buildGalaxyView()`:

```js
const display = document.getElementById('galaxy-name-display');
display.style.display = 'none';
```

- [ ] **Step 4: Commit**

```bash
git add Self_discovery/web/index.html
git commit -m "feat: refactor star cloud for galaxy filtering with cross-galaxy navigation"
```

---

### Task 6: Welcome flow → galaxy selection

**Files:**
- Modify: `D:\cursor_workspace\Self_discovery\web\index.html`

- [ ] **Step 1: Update exploreAsTourist to show galaxy view**

Replace `buildStarCloud()` call in `exploreAsTourist()` (line 1205) with `buildGalaxyView()`:

```js
function exploreAsTourist() {
  console.log('🪐 exploreAsTourist called');
  STATE.phase = 'exploring';
  welcomeOverlay.classList.add('fade-out');
  setTimeout(() => { welcomeOverlay.style.display = 'none'; }, 1600);
  statusText.textContent = '宇航员 · 游离中';
  modeToggle.style.display = 'flex';
  document.getElementById('btn-activate').style.display = 'block';
  buildGalaxyView();  // was: buildStarCloud()
}
```

- [ ] **Step 2: Update post-birth to route to correct galaxy**

Find the code after MBTI test completion that triggers the birth animation and star cloud build. In the birth animation completion callback (search for `birthAnimActive = false` or `startPlanetBirth`), replace `buildStarCloud()` with:

```js
// After birth animation:
const scores = getPersonalityScores(STATE.userVector);
const mbtiType = getMBTIType(scores);
const galaxyId = getGalaxyIdForMBTI(mbtiType);
currentGalaxy = galaxyId;
buildGalaxyStarCloud(galaxyId);
```

- [ ] **Step 3: Update planet interior close to return to galaxy star cloud**

In `closePlanetInterior()` (around line 2699), change the camera return target. Instead of returning to global origin, return to the galaxy star cloud:

```js
function closePlanetInterior() {
  interiorActive = false;
  interiorUser = null;
  planetInterior.classList.remove('active');
  cardDetail.classList.remove('active');
  activeCardContent = null;

  document.getElementById('top-bar').style.display = '';
  document.getElementById('mode-toggle').style.display = 'flex';
  if (STATE.mode === 'global') orbitControls.enabled = true;

  // Return to galaxy star cloud (not global)
  if (currentGalaxy) {
    document.getElementById('galaxy-back-btn').style.display = '';
    document.getElementById('top-logo').style.display = 'none';
    const display = document.getElementById('galaxy-name-display');
    if (display) display.style.display = '';
    const dist = Math.max(12, planetMeshes.length * 0.8);
    animateCameraTo(new THREE.Vector3(0, dist * 0.3, dist), new THREE.Vector3(0, 0, 0), 0.5, null);
  } else {
    // Fallback: return to galaxy view
    buildGalaxyView();
  }
}
```

- [ ] **Step 4: Commit**

```bash
git add Self_discovery/web/index.html
git commit -m "feat: integrate welcome flow with galaxy selection + post-birth routing"
```

---

### Task 7: Likes system

**Files:**
- Modify: `D:\cursor_workspace\Self_discovery\web\index.html`

- [ ] **Step 1: Add likes data layer**

After existing localStorage constants (around line 2308):

```js
const STORAGE_KEY_LIKES = 'sd_likes';

function loadLikes() {
  try { return JSON.parse(localStorage.getItem(STORAGE_KEY_LIKES)) || {}; }
  catch { return {}; }
}
function saveLikes(likes) {
  try { localStorage.setItem(STORAGE_KEY_LIKES, JSON.stringify(likes)); } catch {}
}
let likesData = loadLikes();

function toggleLike(contentId) {
  if (!STATE.planetActivated) { alert('请先点亮星球后再点赞'); return; }
  if (!likesData[contentId]) likesData[contentId] = [];
  const idx = likesData[contentId].indexOf('self');
  if (idx >= 0) {
    likesData[contentId].splice(idx, 1);
    if (likesData[contentId].length === 0) delete likesData[contentId];
  } else {
    likesData[contentId].push('self');
  }
  saveLikes(likesData);
  return likesData[contentId] ? likesData[contentId].length : 0;
}

function getLikeCount(contentId) {
  return likesData[contentId] ? likesData[contentId].length : 0;
}

function isLikedBySelf(contentId) {
  return likesData[contentId] && likesData[contentId].includes('self');
}
```

- [ ] **Step 2: Add like button to card wall cards**

In `renderCardWall()` (around line 2531), modify the card footer. Find the `card-meta` div and add a like element:

In the card HTML (inside `renderCardWall`), find the `card-meta` div creation and modify it:

```js
// In renderCardWall, in the card innerHTML:
const likeCount = getLikeCount(content.id);
const liked = isLikedBySelf(content.id);
div.innerHTML = `
  <div class="card-type">${content.type === 'article' ? '文章' : '话题观点'}</div>
  <div class="card-title">${escHtml(content.title)}</div>
  <div class="card-summary">${escHtml(content.summary)}</div>
  <div class="card-meta">
    <span>${formatDate(content.createdAt)}</span>
    <span class="card-likes ${liked ? 'liked' : ''}" data-content-id="${content.id}">
      <span class="like-heart">${liked ? '♥' : '♡'}</span>
      <span class="like-count">${likeCount || ''}</span>
    </span>
    <span class="comment-count">💬 ${content.comments.length}</span>
  </div>
  ${user.isSelf ? '<div class="resize-handle" data-content-id="' + content.id + '"></div>' : ''}
`;
```

CSS for likes (add to `<style>`):

```css
.card-likes {
  display: inline-flex;
  align-items: center;
  gap: 3px;
  cursor: pointer;
  transition: color 0.2s;
  color: rgba(255,255,255,0.35);
  pointer-events: auto;
}
.card-likes:hover { color: #ff6b8a; }
.card-likes.liked { color: #ff6b8a; }
.card-likes .like-heart { font-size: 14px; }
.card-likes .like-count { font-size: 11px; }
```

- [ ] **Step 3: Wire up like button events in renderCardWall**

Add click handler delegation on the card grid:

```js
// After renderCardWall sets piCardGrid.innerHTML, add:
piCardGrid.querySelectorAll('.card-likes').forEach(btn => {
  btn.addEventListener('click', (e) => {
    e.stopPropagation(); // Don't open card detail
    const contentId = btn.dataset.contentId;
    const newCount = toggleLike(contentId);
    const liked = isLikedBySelf(contentId);
    btn.classList.toggle('liked', liked);
    btn.querySelector('.like-heart').textContent = liked ? '♥' : '♡';
    btn.querySelector('.like-count').textContent = newCount || '';
  });
});
```

- [ ] **Step 4: Add like button to card detail view**

In `openCardDetail()` (around line 2646), add like button next to the meta:

```js
function openCardDetail(content) {
  activeCardContent = content;
  const likeCount = getLikeCount(content.id);
  const liked = isLikedBySelf(content.id);
  cdBody.innerHTML = `
    <div class="cd-title">${escHtml(content.title)}</div>
    <div class="cd-meta">
      ${content.type === 'article' ? '文章' : '话题观点'}${content.topic ? ' · ' + escHtml(content.topic) : ''} · ${formatDate(content.createdAt)}
      <span class="cd-like-btn ${liked ? 'liked' : ''}" id="cd-like-btn">
        ${liked ? '♥' : '♡'} ${likeCount || ''}
      </span>
    </div>
    <div class="cd-text">${escHtml(content.body)}</div>
  `;
  renderComments(content);
  cardDetail.classList.add('active');
  cdScroll.scrollTop = 0;

  // Wire like button
  document.getElementById('cd-like-btn').addEventListener('click', () => {
    const newCount = toggleLike(content.id);
    const nowLiked = isLikedBySelf(content.id);
    const btn = document.getElementById('cd-like-btn');
    btn.classList.toggle('liked', nowLiked);
    btn.textContent = `${nowLiked ? '♥' : '♡'} ${newCount || ''}`;
    // Refresh card wall if visible
    if (interiorUser) renderCardWall(interiorUser);
  });
}
```

CSS:

```css
.cd-like-btn {
  margin-left: 12px;
  cursor: pointer;
  color: rgba(255,255,255,0.35);
  transition: color 0.2s;
  pointer-events: auto;
}
.cd-like-btn:hover { color: #ff6b8a; }
.cd-like-btn.liked { color: #ff6b8a; }
```

- [ ] **Step 5: Commit**

```bash
git add Self_discovery/web/index.html
git commit -m "feat: add likes system with toggle, persistence, card + detail UI"
```

---

### Task 8: Star Traces — enhanced comments

**Files:**
- Modify: `D:\cursor_workspace\Self_discovery\web\index.html`

- [ ] **Step 1: Add star trace toggle data**

```js
const STORAGE_KEY_STAR_TRACE = 'sd_star_trace_enabled';

function loadStarTraceEnabled() {
  try { return JSON.parse(localStorage.getItem(STORAGE_KEY_STAR_TRACE)) || {}; }
  catch { return {}; }
}
function saveStarTraceEnabled(data) {
  try { localStorage.setItem(STORAGE_KEY_STAR_TRACE, JSON.stringify(data)); } catch {}
}
let starTraceEnabled = loadStarTraceEnabled();

function isStarTraceEnabled(planetId) {
  if (starTraceEnabled[planetId] === undefined) return true; // default: enabled
  return starTraceEnabled[planetId];
}
function toggleStarTrace(planetId) {
  starTraceEnabled[planetId] = !isStarTraceEnabled(planetId);
  saveStarTraceEnabled(starTraceEnabled);
  return starTraceEnabled[planetId];
}
```

- [ ] **Step 2: Add star trace toggle button in planet interior nav**

In `openPlanetInterior()`, if the user is viewing their own planet, show a toggle button:

```js
// After piPublishBtn.style.display = user.isSelf ? 'block' : 'none';
let starTraceToggleHTML = '';
if (user.isSelf) {
  const enabled = isStarTraceEnabled('self');
  starTraceToggleHTML = `<button class="pi-star-trace-toggle" id="pi-star-trace-toggle" title="${enabled ? '星痕已开启' : '星痕已关闭'}">${enabled ? '✦ 星痕开启' : '✧ 星痕关闭'}</button>`;
}
```

Add to the pi-nav div dynamically, or add as a permanent element. Better approach: add a permanent `pi-star-trace-toggle` button in the HTML, show only for self.

Add to HTML (in `.pi-nav`):

```html
<button class="pi-publish-btn" id="pi-star-trace-toggle" style="display:none;" title="开关星痕">✦ 星痕</button>
```

Add click handler:

```js
document.getElementById('pi-star-trace-toggle').addEventListener('click', () => {
  const enabled = toggleStarTrace('self');
  const btn = document.getElementById('pi-star-trace-toggle');
  btn.textContent = enabled ? '✦ 星痕开启' : '✧ 星痕关闭';
  btn.style.color = enabled ? 'var(--accent)' : 'rgba(255,255,255,0.3)';
});
```

In `openPlanetInterior()`, show/hide based on isSelf:

```js
const traceBtn = document.getElementById('pi-star-trace-toggle');
traceBtn.style.display = user.isSelf ? 'block' : 'none';
if (user.isSelf) {
  const enabled = isStarTraceEnabled('self');
  traceBtn.textContent = enabled ? '✦ 星痕开启' : '✧ 星痕关闭';
  traceBtn.style.color = enabled ? 'var(--accent)' : 'rgba(255,255,255,0.3)';
}
```

- [ ] **Step 3: Enhance comment display with star trace styling**

Update `renderComments()` to check star trace status and add MBTI type indicators:

```js
function renderComments(content) {
  const planetId = content.planetId;
  const traceEnabled = isStarTraceEnabled(planetId);
  const count = content.comments.length;

  cdComments.innerHTML = '<h4>✦ 星痕 (' + count + ')' + (traceEnabled ? '' : ' <span style="font-size:11px;opacity:0.5;">—— 球主已关闭星痕</span>') + '</h4>';

  for (const cmt of content.comments) {
    const div = document.createElement('div');
    div.className = 'cd-comment';
    // Get commenter info for MBTI indicator
    let mbtiTag = '';
    if (cmt.author === '我的星球' && STATE.userVector) {
      const scores = getPersonalityScores(STATE.userVector);
      const mbti = getMBTIType(scores);
      const galId = getGalaxyIdForMBTI(mbti);
      const gal = GALAXIES.find(g => g.id === galId);
      mbtiTag = `<span class="cmt-mbti" style="color:${gal ? gal.color : '#888'};">◆ ${mbti}</span>`;
    } else if (cmt.author !== '我的星球') {
      // Find the mock user for their MBTI
      const mu = mockUsers.find(u => u.name === cmt.author);
      if (mu && mu.mbtiType) {
        const gal = GALAXIES.find(g => g.id === mu.galaxyId);
        mbtiTag = `<span class="cmt-mbti" style="color:${gal ? gal.color : '#888'};">◆ ${mu.mbtiType}</span>`;
      }
    }
    div.innerHTML = `
      <div class="cmt-header">
        <span class="cmt-author">${escHtml(cmt.author)}</span>
        ${mbtiTag}
        <span class="cmt-time">${formatDate(cmt.createdAt)}</span>
      </div>
      <div class="cmt-body">${escHtml(cmt.body)}</div>
    `;
    cdComments.appendChild(div);
  }

  // Show/hide comment input based on star trace status and viewer status
  const inputArea = document.getElementById('cd-comment-input');
  if (!traceEnabled && content.planetId !== 'self') {
    inputArea.style.display = 'none';
  } else {
    inputArea.style.display = '';
  }
}
```

CSS enhancements:

```css
.cd-comment .cmt-header {
  display: flex;
  align-items: center;
  gap: 8px;
}
.cmt-mbti {
  font-size: 10px;
  letter-spacing: 1px;
  opacity: 0.7;
}
```

Update the comment send handler to check star trace status:

```js
cdCommentSend.addEventListener('click', () => {
  const body = cdCommentField.value.trim();
  if (!body || !activeCardContent) return;
  if (!STATE.planetActivated) {
    alert('请先完成测试点亮你的星球后再留下星痕');
    return;
  }
  if (!isStarTraceEnabled(activeCardContent.planetId) && activeCardContent.planetId !== 'self') {
    alert('该星球已关闭星痕');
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
  if (interiorUser) renderCardWall(interiorUser);
});
```

- [ ] **Step 4: Commit**

```bash
git add Self_discovery/web/index.html
git commit -m "feat: add star trace system with MBTI indicators and toggle"
```

---

### Task 9: Topic discussions — data layer + mock generation

**Files:**
- Modify: `D:\cursor_workspace\Self_discovery\web\index.html`

- [ ] **Step 1: Add topic discussion data layer**

```js
const STORAGE_KEY_TOPICS = 'sd_topic_discussions';

function loadTopics() {
  try { return JSON.parse(localStorage.getItem(STORAGE_KEY_TOPICS)) || null; }
  catch { return null; }
}
function saveTopics(data) {
  try { localStorage.setItem(STORAGE_KEY_TOPICS, JSON.stringify(data)); } catch {}
}

let allTopicDiscussions = loadTopics();
```

- [ ] **Step 2: Generate mock topic discussions per galaxy**

```js
const MOCK_TOPICS_BY_FUNCTION = {
  Ne: ['探索未知：好奇心如何塑造我们的命运', '可能性思维：当所有选择都敞开时我们如何抉择'],
  Ni: ['未来预测：直觉与远见的边界', '深层模式：在混沌中看见秩序'],
  Te: ['效率的代价：当我们优化一切时失去了什么', '领导力的本质：命令还是赋能'],
  Ti: ['拆解真实：分析思维如何影响我们的感知', '系统之美：从复杂性中寻找简洁'],
  Si: ['记忆与身份：过去的经历如何定义现在的我们', '传统再审视：守护与革新之间的平衡'],
  Fe: ['共情伦理：和谐是否应该优先于真理', '社群的意义：个体与集体的共生'],
  Se: ['感官沉浸：活在当下的哲学', '冒险的回报：不确定性教会我们的事'],
  Fi: ['价值自决：在外部期望中寻找内心声音', '真实的代价：做自己有多难'],
};

const MOCK_REPLY_AUTHORS = ['星尘','银河','晨曦','暮光','极光','彗星','深海','远山'];

function generateMockTopicDiscussions() {
  const topics = [];
  let topicId = 0;

  for (const galaxy of GALAXIES) {
    const funcTopics = MOCK_TOPICS_BY_FUNCTION[galaxy.func] || [];
    const count = 2 + Math.floor(Math.random() * 2); // 2-3 per galaxy

    for (let t = 0; t < Math.min(count, funcTopics.length); t++) {
      const replies = [];
      const replyCount = 2 + Math.floor(Math.random() * 4); // 2-5 replies
      const topicPlanet = mockUsers.find(u => u.galaxyId === galaxy.id) || mockUsers[0];

      for (let r = 0; r < replyCount; r++) {
        const replyAuthor = mockUsers.find(u =>
          u.galaxyId === galaxy.id && u.name !== topicPlanet.name
        ) || mockUsers[0];
        replies.push({
          id: `topic-${topicId}-reply-${r}`,
          planetId: replyAuthor.id,
          planetName: replyAuthor.name,
          body: MOCK_REPLY_BODIES[r % MOCK_REPLY_BODIES.length],
          createdAt: new Date(Date.now() - (replyCount - r) * 86400000).toISOString(),
        });
      }

      topics.push({
        id: `topic-${topicId}`,
        galaxyId: galaxy.id,
        title: funcTopics[t],
        body: `这是关于"${funcTopics[t]}"的讨论。在这个星系中，拥有${galaxy.funcName}特质的星球居民们将在此分享他们的观点...`,
        planetId: topicPlanet.id,
        planetName: topicPlanet.name,
        planetType: getPlanetType(getPersonalityScores(topicPlanet.vector)),
        createdAt: new Date(Date.now() - (topicId + 1) * 172800000).toISOString(),
        replies,
      });
      topicId++;
    }
  }
  return topics;
}

const MOCK_REPLY_BODIES = [
  '这个观点很有意思，让我重新思考了一些习以为常的假设。',
  '我不同意这个看法，但很高兴能听到不同的声音。',
  '你的分享触及了问题的核心，感谢你的真诚。',
  '这个话题让我想起了自己的一段经历，稍后整理分享。',
  '看似简单的提问，背后却有很深的思考空间。',
];

// Init: load from localStorage or generate
if (!allTopicDiscussions) {
  allTopicDiscussions = generateMockTopicDiscussions();
  saveTopics(allTopicDiscussions);
}
```

- [ ] **Step 3: Commit**

```bash
git add Self_discovery/web/index.html
git commit -m "feat: add topic discussion data layer with per-galaxy mock generation"
```

---

### Task 10: Topic discussions — plaza node, list, detail, creation

**Files:**
- Modify: `D:\cursor_workspace\Self_discovery\web\index.html`

- [ ] **Step 1: Add galactic plaza 3D node**

`addGalacticPlazaNode(galaxy)` — a glowing ring/orb at the center of the galaxy star cloud:

```js
function addGalacticPlazaNode(galaxy) {
  const plazaGroup = new THREE.Group();
  plazaGroup.name = '星际广场';
  plazaGroup.userData = { isPlaza: true, galaxyId: galaxy.id };

  // Torus ring
  const ringGeo = new THREE.TorusGeometry(1.2, 0.08, 16, 64);
  const ringMat = new THREE.MeshStandardMaterial({
    color: new THREE.Color(galaxy.color),
    emissive: new THREE.Color(galaxy.color),
    emissiveIntensity: 1.5,
    roughness: 0.2,
    metalness: 0.3,
    transparent: true,
    opacity: 0.8,
  });
  const ring = new THREE.Mesh(ringGeo, ringMat);
  ring.rotation.x = Math.PI / 2;
  plazaGroup.add(ring);

  // Central glow sphere
  const coreGeo = new THREE.SphereGeometry(0.3, 32, 32);
  const coreMat = new THREE.MeshStandardMaterial({
    color: new THREE.Color(galaxy.color).multiplyScalar(2),
    emissive: new THREE.Color(galaxy.color),
    emissiveIntensity: 3.0,
  });
  const core = new THREE.Mesh(coreGeo, coreMat);
  plazaGroup.add(core);

  // Plaza label sprite
  const canvas = document.createElement('canvas');
  canvas.width = 256; canvas.height = 48;
  const ctx = canvas.getContext('2d');
  ctx.fillStyle = 'rgba(255,255,255,0.8)';
  ctx.font = '14px system-ui';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText('✦ 星际广场 ✦', 128, 24);
  const tex = new THREE.CanvasTexture(canvas);
  tex.minFilter = THREE.LinearFilter;
  const spriteMat = new THREE.SpriteMaterial({ map: tex, transparent: true, opacity: 0.9, depthTest: false });
  const sprite = new THREE.Sprite(spriteMat);
  sprite.position.set(0, 2.5, 0);
  sprite.scale.set(4, 0.75, 1);
  plazaGroup.add(sprite);

  plazaGroup.position.set(0, 0, 0); // Center of galaxy
  planetGroup.add(plazaGroup);
  planetMeshes.push(plazaGroup); // reuse planetMeshes for raycasting
  planetDataMap.set(plazaGroup, { isPlaza: true, galaxyId: galaxy.id });
}
```

- [ ] **Step 2: Add plaza click handling**

Modify `onPlanetClick()` to detect plaza nodes:

```js
function onPlanetClick(event) {
  if (interiorActive) return;
  if (STATE.mode !== 'global') return;
  if (performance.now() < clickCooldownUntil) return;

  mouse.x = (event.clientX / window.innerWidth) * 2 - 1;
  mouse.y = -(event.clientY / window.innerHeight) * 2 + 1;

  raycaster.setFromCamera(mouse, camera);
  const intersects = raycaster.intersectObjects(planetMeshes);

  if (intersects.length > 0) {
    const group = findPlanetGroup(intersects[0].object);
    const data = group ? planetDataMap.get(group) : null;
    if (!data) return;

    if (data.isPlaza) {
      openGalacticPlaza(data.galaxyId);
    } else {
      console.log(`🪐 Clicked: ${data.name}`);
      openPlanetInterior(data, group);
    }
  }
}
```

- [ ] **Step 3: Add galactic plaza HTML overlay**

Add after `publish-modal` HTML:

```html
<div id="plaza-overlay" class="overlay">
  <div class="plaza-nav">
    <button class="plaza-back-btn" id="plaza-back-btn">← 返回星系</button>
    <div class="plaza-title" id="plaza-title">星际广场</div>
    <button class="plaza-create-btn" id="plaza-create-btn" style="display:none;">+ 发起话题</button>
  </div>
  <div class="plaza-content" id="plaza-content">
    <div class="plaza-topic-list" id="plaza-topic-list"></div>
    <div class="plaza-topic-detail" id="plaza-topic-detail" style="display:none;"></div>
  </div>
</div>
```

CSS (add to `<style>`):

```css
#plaza-overlay {
  inset: 0;
  z-index: 90;
  background: linear-gradient(180deg, rgba(10,10,15,0.98) 0%, rgba(18,18,26,0.98) 100%);
  display: none;
  flex-direction: column;
  pointer-events: auto;
}
#plaza-overlay.active { display: flex; }

.plaza-nav {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 24px;
  border-bottom: 1px solid rgba(255,255,255,0.06);
  flex-shrink: 0;
}
.plaza-back-btn, .plaza-create-btn {
  background: none;
  border: 1px solid rgba(255,255,255,0.15);
  color: var(--text);
  padding: 8px 16px;
  border-radius: 8px;
  cursor: pointer;
  font-size: 13px;
  transition: all 0.2s;
  pointer-events: auto;
}
.plaza-back-btn:hover, .plaza-create-btn:hover { border-color: var(--accent); color: var(--accent); }
.plaza-create-btn { color: var(--accent); border-color: var(--accent); }
.plaza-title { font-size: 18px; font-weight: 300; letter-spacing: 4px; color: #fff; }

.plaza-content {
  flex: 1;
  overflow-y: auto;
  padding: 24px;
  max-width: 800px;
  margin: 0 auto;
  width: 100%;
}
.plaza-content::-webkit-scrollbar { width: 4px; }
.plaza-content::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.1); border-radius: 2px; }

.plaza-topic-card {
  background: rgba(255,255,255,0.03);
  border: 1px solid rgba(255,255,255,0.06);
  border-radius: 12px;
  padding: 20px 24px;
  margin-bottom: 12px;
  cursor: pointer;
  transition: all 0.2s;
}
.plaza-topic-card:hover { border-color: var(--accent); background: rgba(255,255,255,0.05); }
.plaza-topic-card .pt-title { font-size: 16px; color: #fff; margin-bottom: 6px; }
.plaza-topic-card .pt-meta { font-size: 12px; color: rgba(255,255,255,0.35); }

.plaza-topic-detail .ptd-title { font-size: 22px; color: #fff; margin-bottom: 8px; font-weight: 300; }
.plaza-topic-detail .ptd-meta { font-size: 12px; color: rgba(255,255,255,0.35); margin-bottom: 20px; }
.plaza-topic-detail .ptd-body { font-size: 15px; color: rgba(255,255,255,0.7); line-height: 1.9; margin-bottom: 32px; white-space: pre-wrap; }

.plaza-reply {
  padding: 14px 0;
  border-bottom: 1px solid rgba(255,255,255,0.04);
}
.plaza-reply .pr-author { font-size: 13px; color: var(--accent); opacity: 0.7; margin-bottom: 4px; }
.plaza-reply .pr-body { font-size: 14px; color: rgba(255,255,255,0.6); line-height: 1.6; }
.plaza-reply .pr-time { font-size: 11px; color: rgba(255,255,255,0.25); margin-top: 4px; }

.plaza-reply-input {
  display: flex;
  gap: 12px;
  margin-top: 24px;
  padding-top: 20px;
  border-top: 1px solid rgba(255,255,255,0.08);
}
.plaza-reply-input input {
  flex: 1;
  background: rgba(255,255,255,0.05);
  border: 1px solid rgba(255,255,255,0.1);
  border-radius: 8px;
  padding: 10px 14px;
  color: #fff;
  font-size: 14px;
  outline: none;
}
.plaza-reply-input input:focus { border-color: var(--accent); }
.plaza-reply-input button {
  background: var(--accent);
  border: none;
  border-radius: 8px;
  padding: 10px 20px;
  color: #fff;
  cursor: pointer;
  font-size: 13px;
}
```

- [ ] **Step 4: Write plaza open/close + render functions**

```js
let plazaActive = false;
let plazaGalaxyId = null;
let activePlazaTopic = null;

const plazaOverlay = document.getElementById('plaza-overlay');
const plazaTopicList = document.getElementById('plaza-topic-list');
const plazaTopicDetail = document.getElementById('plaza-topic-detail');
const plazaTitle = document.getElementById('plaza-title');
const plazaCreateBtn = document.getElementById('plaza-create-btn');

function openGalacticPlaza(galaxyId) {
  const galaxy = GALAXIES.find(g => g.id === galaxyId);
  if (!galaxy) return;

  plazaActive = true;
  plazaGalaxyId = galaxyId;
  activePlazaTopic = null;
  plazaTitle.textContent = '星际广场 · ' + galaxy.name;
  plazaCreateBtn.style.display = STATE.planetActivated ? 'block' : 'none';
  plazaTopicDetail.style.display = 'none';
  plazaTopicList.style.display = '';
  renderPlazaTopicList(galaxyId);
  plazaOverlay.classList.add('active');

  document.getElementById('top-bar').style.display = 'none';
  document.getElementById('mode-toggle').style.display = 'none';
  document.getElementById('galaxy-back-btn').style.display = 'none';
}

function closeGalacticPlaza() {
  plazaActive = false;
  plazaGalaxyId = null;
  activePlazaTopic = null;
  plazaOverlay.classList.remove('active');

  document.getElementById('top-bar').style.display = '';
  document.getElementById('mode-toggle').style.display = 'flex';
  if (currentGalaxy) {
    document.getElementById('galaxy-back-btn').style.display = '';
  }
}

document.getElementById('plaza-back-btn').addEventListener('click', closeGalacticPlaza);

function renderPlazaTopicList(galaxyId) {
  const topics = allTopicDiscussions.filter(t => t.galaxyId === galaxyId);
  plazaTopicList.innerHTML = '';
  if (topics.length === 0) {
    plazaTopicList.innerHTML = '<div style="color:rgba(255,255,255,0.3);text-align:center;padding:40px;">暂无话题讨论</div>';
    return;
  }
  for (const topic of topics) {
    const div = document.createElement('div');
    div.className = 'plaza-topic-card';
    div.innerHTML = `
      <div class="pt-title">${escHtml(topic.title)}</div>
      <div class="pt-meta">${escHtml(topic.planetName)} · ${formatDate(topic.createdAt)} · ${topic.replies.length} 条回复</div>
    `;
    div.addEventListener('click', () => openPlazaTopicDetail(topic));
    plazaTopicList.appendChild(div);
  }
}

function openPlazaTopicDetail(topic) {
  activePlazaTopic = topic;
  plazaTopicList.style.display = 'none';
  plazaTopicDetail.style.display = '';
  plazaTopicDetail.innerHTML = `
    <button class="plaza-back-btn" id="plaza-detail-back" style="margin-bottom:16px;">← 返回话题列表</button>
    <div class="ptd-title">${escHtml(topic.title)}</div>
    <div class="ptd-meta">由 ${escHtml(topic.planetName)} 发起 · ${formatDate(topic.createdAt)} · ${topic.replies.length} 条回复</div>
    <div class="ptd-body">${escHtml(topic.body)}</div>
    <h4 style="color:rgba(255,255,255,0.4);font-weight:400;margin-bottom:12px;">回复 (${topic.replies.length})</h4>
    <div id="plaza-replies-container"></div>
    <div class="plaza-reply-input" id="plaza-reply-input">
      <input type="text" id="plaza-reply-field" placeholder="写下你的回复..." />
      <button id="plaza-reply-send">发送</button>
    </div>
  `;

  // Fill replies
  const repliesContainer = document.getElementById('plaza-replies-container');
  for (const reply of topic.replies) {
    const div = document.createElement('div');
    div.className = 'plaza-reply';
    div.innerHTML = `
      <div class="pr-author">${escHtml(reply.planetName)}</div>
      <div class="pr-body">${escHtml(reply.body)}</div>
      <div class="pr-time">${formatDate(reply.createdAt)}</div>
    `;
    repliesContainer.appendChild(div);
  }

  // Wire reply send
  document.getElementById('plaza-detail-back').addEventListener('click', () => {
    activePlazaTopic = null;
    plazaTopicDetail.style.display = 'none';
    plazaTopicList.style.display = '';
    renderPlazaTopicList(plazaGalaxyId);
  });

  const replyInput = document.getElementById('plaza-reply-input');
  if (!STATE.planetActivated) {
    replyInput.innerHTML = '<div style="color:rgba(255,255,255,0.25);font-size:13px;">请先点亮星球后再参与讨论</div>';
  } else {
    document.getElementById('plaza-reply-send').addEventListener('click', () => {
      const body = document.getElementById('plaza-reply-field').value.trim();
      if (!body) return;
      topic.replies.push({
        id: 'reply-' + Date.now(),
        planetId: 'self',
        planetName: '我的星球',
        body,
        createdAt: new Date().toISOString(),
      });
      saveTopics(allTopicDiscussions);
      openPlazaTopicDetail(topic); // re-render
    });
  }
}
```

- [ ] **Step 5: Wire plaza create button**

```js
plazaCreateBtn.addEventListener('click', () => {
  const title = prompt('话题标题：');
  if (!title || !title.trim()) return;
  const body = prompt('话题正文：');
  if (!body || !body.trim()) return;

  const newTopic = {
    id: 'topic-self-' + Date.now(),
    galaxyId: plazaGalaxyId,
    title: title.trim(),
    body: body.trim(),
    planetId: 'self',
    planetName: '我的星球',
    planetType: STATE.userVector ? getPlanetType(getPersonalityScores(STATE.userVector)) : 'gas_giant',
    createdAt: new Date().toISOString(),
    replies: [],
  };

  allTopicDiscussions.unshift(newTopic);
  saveTopics(allTopicDiscussions);
  renderPlazaTopicList(plazaGalaxyId);
});
```

- [ ] **Step 6: Add ESC key for plaza**

Update the ESC handler:

```js
if (plazaActive) {
  if (activePlazaTopic) {
    // Back to topic list
    activePlazaTopic = null;
    plazaTopicDetail.style.display = 'none';
    plazaTopicList.style.display = '';
    renderPlazaTopicList(plazaGalaxyId);
  } else {
    closeGalacticPlaza();
  }
}
```

- [ ] **Step 7: Commit**

```bash
git add Self_discovery/web/index.html
git commit -m "feat: add galactic plaza with topic list, detail, replies, and creation"
```

---

### Task 11: Navigation polish + mobile responsive

**Files:**
- Modify: `D:\cursor_workspace\Self_discovery\web\index.html`

- [ ] **Step 1: Add mobile responsive styles for galaxy view**

Add to `<style>` inside the existing `@media (max-width: 768px)` block:

```css
@media (max-width: 768px) {
  /* Galaxy view falls back to card grid on mobile */
  #galaxy-cards-fallback {
    display: flex;
    flex-wrap: wrap;
    gap: 12px;
    justify-content: center;
    padding: 80px 16px 20px;
  }
  .galaxy-fallback-card {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 12px;
    padding: 16px;
    width: calc(50% - 8px);
    cursor: pointer;
    text-align: center;
  }
  .galaxy-fallback-card .gf-name { font-size: 15px; color: #fff; }
  .galaxy-fallback-card .gf-mbti { font-size: 10px; color: rgba(255,255,255,0.4); margin-top: 4px; }
  .galaxy-fallback-card .gf-count { font-size: 10px; color: rgba(255,255,255,0.3); }
}
```

- [ ] **Step 2: Add mobile galaxy fallback HTML**

Add to body (hidden on desktop, shown on mobile):

```html
<div id="galaxy-cards-fallback" style="display:none;">
  <!-- filled by JS on mobile -->
</div>
```

Add JS to detect mobile and use cards instead of 3D:

```js
function isMobile() {
  return window.innerWidth <= 768;
}

// In buildGalaxyView(), if isMobile(), show fallback cards:
if (isMobile()) {
  const fallback = document.getElementById('galaxy-cards-fallback');
  fallback.style.display = '';
  fallback.innerHTML = '';
  for (const g of GALAXIES) {
    const card = document.createElement('div');
    card.className = 'galaxy-fallback-card';
    card.style.borderLeft = '3px solid ' + g.color;
    const count = mockUsers.filter(u => u.galaxyId === g.id).length;
    card.innerHTML = `
      <div class="gf-name">${g.name}</div>
      <div class="gf-mbti">${g.mbti.join(' / ')} · ${g.funcName}</div>
      <div class="gf-count">${count} 颗星球</div>
    `;
    card.addEventListener('click', () => enterGalaxy(g.id));
    fallback.appendChild(card);
  }
} else {
  // 3D view
}
```

- [ ] **Step 3: Keep search working in all layers**

Ensure search box hides/shows appropriately. In `buildGalaxyView()`:

```js
document.getElementById('search-box').style.display = '';
```

In `buildGalaxyStarCloud()`:

```js
document.getElementById('search-box').style.display = '';
```

- [ ] **Step 4: Commit**

```bash
git add Self_discovery/web/index.html
git commit -m "feat: add mobile responsive galaxy fallback + navigation polish"
```

---

### Task 12: Final integration test

**Files:**
- Modify: `D:\cursor_workspace\Self_discovery\web\index.html`

- [ ] **Step 1: End-to-end test checklist**

Test the following flows manually:
1. Fresh load → welcome screen → "随便逛逛" → galaxy view shows 8 galaxies ✓
2. Hover galaxy → glow expands + label appears ✓
3. Click galaxy → camera zooms → galaxy star cloud with 2-3 planets ✓
4. Galactic plaza node visible at center ✓
5. Click plaza → topic list with 2-3 topics ✓
6. Click topic → detail with replies ✓
7. Reply to topic → reply appears ✓
8. Create new topic → topic appears in list ✓
9. Click planet → camera zooms → planet interior with cards ✓
10. Click card → detail with star trace styling ✓
11. Click like on card → heart fills, count increments ✓
12. Click like in detail → works, returns to card wall updated ✓
13. Leave comment → appears with MBTI tag ✓
14. Toggle star trace → comment input hides/shows for visitors ✓
15. Click publish → form appears → publish new content ✓
16. ESC from interior → back to galaxy star cloud ✓
17. ESC from star cloud → back to galaxy view ✓
18. Click "← 返回星系" → back to galaxy view ✓
19. MBTI test → birth animation → lands in correct galaxy ✓
20. Search for planet across galaxies → navigates correctly ✓
21. Mobile: galaxy view shows card fallback ✓

- [ ] **Step 2: Fix any issues found during testing**

Address any bugs discovered in the test checklist.

- [ ] **Step 3: Commit final fixes**

```bash
git add Self_discovery/web/index.html
git commit -m "fix: final integration fixes for Phase 4"
```
