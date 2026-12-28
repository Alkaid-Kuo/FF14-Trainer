/* 3D 渲染（Three.js）：第三人稱跟隨鏡頭、程式生成模型、FF14 風格預警圈（讀條時填滿）、粒子與特效、場地主題。
   世界座標與 2D 相同：x 東、z 南、北 = -z。 */
(function (root) {
'use strict';
const T = root.THREE;
const MD = root.UWU_MODELS, IC = root.UWU_ICONS;
const PP = root.UWU_POST, ST = root.UWU_STAGE, A = root.UWU_ASSETS, VF = root.UWU_VFX, AC = root.UWU_ACTS;
const U = root.UWU;
const { C, ROLES, zh, WM_COLOR, ipos, irot } = U;
const fxState = root.fxState;
const PI = Math.PI;
const FONT = '"Noto Sans TC","Microsoft JhengHei","PingFang TC",sans-serif';

const TINT = IC.TINT;
const TETHER = { plume: 0xffa24a, spiny: 0x9be05a, meso: 0xc47bff, fetters: 0xff3b2a, chain: 0xfff0a8, aether: 0xb06bff };
const MARK_TYPES = ['song', 'friction', 'crush', 'gaol', 'erupt', 'pillar'];
const LEAD = [[/Incinerate/, 0.3], [/Slipstream|Downburst|寒風之歌（覺醒）|擴散射線/, 0.12]];   // 噴吐類的特效提早這麼多秒開始，判定那一刻剛好噴到底
const leadOf = (f) => { const e = LEAD.find((x) => x[0].test(f.label || '')); return e ? e[1] : 0; };
const ss = (x, a, b) => { const u = Math.min(1, Math.max(0, (x - a) / (b - a))); return u * u * (3 - 2 * u); };
const BARRIER = 0xb48cff;   // 場地邊界（碰到會死）：四個階段都是紫色電網
const WHITE = new T.Color(0xffffff), FEATHER_BLUE = new T.Color(0x9cc8ff);

const THEMES = {
  p1: { fog: 0x2b6c86, fogNear: 45, fogFar: 170, hemi: [0xc8ecf6, 0x2a4a44, 0.55], sun: [0xe8f4ff, 3.4], env: { top: '#3f8fc0', mid: '#a6dcec', low: '#27483c', k: 0.8, lamps: [] }, grade: [1.0, '#eef8ff', '#ffffff'], floor: 'grass', rim: 0x8ff4ff, pines: true, land: { deep: 7, hill: 15 }, below: 'clouds', belowY: -5.5, belowCol: 0x3f7f98, motes: [0x9fe8ff, 0.8, [0.7, 0.12, 0.3], 0.035],
    dome: { top: 0x0e2f4e, mid: 0x3f86a4, low: 0x1c4a5c, cd: 0x173a52, cl: 0x86bcd0, glow: 0x6fc0d0, glowK: 0.25, cov: 0.36, scale: 0.75, dens: 0.92, seed: 3 } },
  p2: { fog: 0x1a1216, fogNear: 55, fogFar: 200, hemi: [0xe8d8cc, 0x3a2218, 0.5], sun: [0xffe4cc, 3.4], env: { top: '#1e2030', mid: '#7a4a34', low: '#5a2410', k: 0.9, lamps: [[-40, 4, 0, 8, 0xff5a18, 7], [30, 3, -30, 7, 0xff6a20, 6], [10, 2, 42, 7, 0xff5a18, 5]] }, grade: [1.0, '#fff4ec', '#fffaf2'], floor: 'dirt', rim: 0xffa050, flames: true, spires: 0x6a5c58, land: { deep: 16, hill: 9 }, below: 'lava', belowY: -8, motes: [0xff7a2a, 3.0, [0.5, 1.1, 0.25], 0.045],
    dome: { top: 0x07070b, mid: 0x2a1a18, low: 0x3a1408, cd: 0x0c0b0e, cl: 0x5a3a2e, glow: 0xff5a18, glowK: 0.24, cov: 0.3, scale: 0.8, dens: 0.95, seed: 11 } },
  p3: { fog: 0x3a150c, fogNear: 60, fogFar: 210, hemi: [0xf2dcc0, 0x4a2414, 0.5], sun: [0xffeed8, 3.5], env: { top: '#2a1810', mid: '#8a4a26', low: '#6a2a10', k: 0.9, lamps: [[-42, 6, 8, 8, 0xff6a1a, 6], [36, 6, -24, 8, 0xff6a1a, 6]] }, grade: [1.0, '#fff4ea', '#fffcf2'], floor: 'amber', rim: 0xffc070, spires: 0x7a5c4c, land: { deep: 18, hill: 7 }, below: 'lava', belowY: -8, motes: [0xffa040, 2.6, [0.3, 0.9, 0.2], 0.05],
    dome: { top: 0x050304, mid: 0x1c0a07, low: 0x501404, cd: 0x070406, cl: 0x3a1a10, glow: 0xff4a10, glowK: 0.16, cov: 0.34, scale: 0.9, dens: 0.9, falls: 1, seed: 21 } },
  p4: { fog: 0x121826, fogNear: 55, fogFar: 200, hemi: [0xd0dcf0, 0x2a2e3a, 0.5], sun: [0xf0f4ff, 3.4], env: { top: '#26344e', mid: '#5e7290', low: '#2a2c36', k: 0.95, lamps: [[-42, 5, 6, 7, 0xffb050, 6], [38, 5, -20, 7, 0x58d0ff, 6]] }, grade: [1.0, '#f0f4ff', '#fffdf8'], floor: 'hex', rim: 0x8fe8ff, gold: true, pylons: true, below: 'clouds', belowY: -26, belowCol: 0x1c2434, motes: [0x8fd4ff, 1.4, [0.15, 0.35, 0.1], 0.04],
    dome: { top: 0x04060e, mid: 0x18263e, low: 0x0a0e18, cd: 0x080c18, cl: 0x3e5a86, glow: 0x3a6aa0, glowK: 0.35, cov: 0.38, scale: 0.7, dens: 0.8, stars: 1, seed: 33 } },
};
THEMES.p5 = THEMES.p4;   // 同一個場地

const canvasTex = (c, repeat) => {
  const t = new T.CanvasTexture(c);
  t.colorSpace = T.SRGBColorSpace;
  if (repeat) { t.wrapS = t.wrapT = T.RepeatWrapping; }
  return t;
};
const texCache = {};
const iconTex = (key, fn) => texCache[key] || (texCache[key] = canvasTex(fn()));

function textSprite(text, opt) {
  opt = opt || {};
  const h = 64, pad = 22;
  const c = document.createElement('canvas');
  const ctx = c.getContext('2d');
  ctx.font = `bold ${opt.size || 40}px ${FONT}`;
  const w = Math.max(h, Math.ceil(ctx.measureText(text).width) + pad * 2);
  c.width = w; c.height = h;
  ctx.font = `bold ${opt.size || 40}px ${FONT}`;
  ctx.fillStyle = opt.bg || 'rgba(8,12,20,0.7)';
  const r = 18;
  ctx.beginPath(); ctx.moveTo(r, 0); ctx.lineTo(w - r, 0); ctx.quadraticCurveTo(w, 0, w, r); ctx.lineTo(w, h - r); ctx.quadraticCurveTo(w, h, w - r, h);
  ctx.lineTo(r, h); ctx.quadraticCurveTo(0, h, 0, h - r); ctx.lineTo(0, r); ctx.quadraticCurveTo(0, 0, r, 0); ctx.fill();
  ctx.fillStyle = opt.fg || '#ffffff'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.fillText(text, w / 2, h / 2 + 2);
  const tex = canvasTex(c);
  tex.minFilter = T.LinearFilter;
  const s = new T.Sprite(new T.SpriteMaterial({ map: tex, transparent: true, depthTest: false, depthWrite: false, toneMapped: false }));
  const k = opt.scale || 0.0092;
  s.scale.set(w * k, h * k, 1);
  s.renderOrder = 20; s.layers.set(PP.UI_LAYER);
  return s;
}
function disposeSprite(s) { if (s && s.material) { if (s.material.map) s.material.map.dispose(); s.material.dispose(); } }
function disposeTree(o) {
  o.traverse((n) => {
    if (n.isSprite) { disposeSprite(n); return; }
    if (n.geometry && !n.geometry.userData.shared) n.geometry.dispose();
    if (n.material && !n.material.userData.shared) n.material.dispose();
  });
}
function iconSprite(canvas, size) {
  const s = new T.Sprite(new T.SpriteMaterial({ map: iconTex(canvas.__key || (canvas.__key = 'c' + Math.random()), () => canvas), transparent: true, depthTest: false, depthWrite: false }));
  s.scale.set(size, size, 1); s.renderOrder = 21; s.layers.set(PP.UI_LAYER);
  return s;
}

// ------------------------------------------------------------------ 場地貼圖（地面、電網、火牆在 icons.js）
function cloudCanvas(kind) {
  const wrapFill = (ctx, x, y, r, S, mk) => { for (const ox of [-S, 0, S]) for (const oy of [-S, 0, S]) { if (x + ox + r < 0 || x + ox - r > S || y + oy + r < 0 || y + oy - r > S) continue; ctx.fillStyle = mk(x + ox, y + oy); ctx.fillRect(x + ox - r, y + oy - r, r * 2, r * 2); } };
  const lava = kind === 'lava', dust = kind === 'dust';
  const S = 1024, c = document.createElement('canvas'); c.width = c.height = S;
  const ctx = c.getContext('2d');
  if (lava) {
    ctx.fillStyle = '#ff6a10'; ctx.fillRect(0, 0, S, S);
    for (let i = 0; i < 260; i++) {
      const x = Math.random() * S, y = Math.random() * S, r = 20 + Math.random() * 70;
      wrapFill(ctx, x, y, r, S, (X, Y) => { const g = ctx.createRadialGradient(X, Y, 0, X, Y, r); g.addColorStop(0, 'rgba(40,8,2,0.9)'); g.addColorStop(1, 'rgba(40,8,2,0)'); return g; });
    }
  } else {
    for (let i = 0; i < 220; i++) {
      const x = Math.random() * S, y = Math.random() * S, r = 30 + Math.random() * 110;
      const c0 = dust ? 'rgba(235,205,160,0.6)' : 'rgba(255,255,255,0.55)', c1 = dust ? 'rgba(235,205,160,0)' : 'rgba(255,255,255,0)';
      wrapFill(ctx, x, y, r, S, (X, Y) => { const g = ctx.createRadialGradient(X, Y, 0, X, Y, r); g.addColorStop(0, c0); g.addColorStop(1, c1); return g; });
    }
  }
  return c;
}

// ------------------------------------------------------------------ 粒子（CPU 更新的 Points）
/** 這個攻擊的屬性：決定判定瞬間用哪一種特效。 */
const elementOf = AC.element, RE = AC.RE;
class Particles {
  constructor(scene, max, size, tex, additive) {
    this.max = max; this.cursor = 0;
    this.pos = new Float32Array(max * 3); this.col = new Float32Array(max * 3);
    this.vel = new Float32Array(max * 3); this.base = new Float32Array(max * 3);
    this.life = new Float32Array(max); this.ttl = new Float32Array(max); this.grav = new Float32Array(max); this.drag = new Float32Array(max);
    for (let i = 0; i < max; i++) this.pos[i * 3 + 1] = -999;
    const g = new T.BufferGeometry();
    this.aPos = new T.BufferAttribute(this.pos, 3).setUsage(T.DynamicDrawUsage);
    this.aCol = new T.BufferAttribute(this.col, 3).setUsage(T.DynamicDrawUsage);
    g.setAttribute('position', this.aPos); g.setAttribute('color', this.aCol);
    const m = new T.PointsMaterial({ size, map: canvasTex(tex), vertexColors: true, transparent: true, depthWrite: false, blending: additive ? T.AdditiveBlending : T.NormalBlending, sizeAttenuation: true });
    // 限制粒子在螢幕上的最大尺寸：離鏡頭很近的粒子會被放大到蓋滿畫面，大量重疊時非常吃效能
    this.maxPx = { value: 40 };
    m.onBeforeCompile = (sh) => {
      sh.uniforms.maxPx = this.maxPx;
      sh.vertexShader = 'uniform float maxPx;\n' + sh.vertexShader.replace('#include <fog_vertex>', 'gl_PointSize = min( gl_PointSize, maxPx );\n#include <fog_vertex>');
    };
    this.points = new T.Points(g, m); this.points.frustumCulled = false; this.points.renderOrder = 5;
    scene.add(this.points);
    this.alive = 0; this.keep = 1;
  }
  spawn(x, y, z, vx, vy, vz, ttl, color, grav, drag) {
    if (this.keep < 1 && Math.random() > this.keep) return;   // 畫質較低時少一點粒子
    const i = this.cursor; this.cursor = (i + 1) % this.max;
    const j = i * 3;
    this.pos[j] = x; this.pos[j + 1] = y; this.pos[j + 2] = z;
    this.vel[j] = vx; this.vel[j + 1] = vy; this.vel[j + 2] = vz;
    this.base[j] = color.r; this.base[j + 1] = color.g; this.base[j + 2] = color.b;
    this.life[i] = ttl; this.ttl[i] = ttl; this.grav[i] = grav || 0; this.drag[i] = drag === undefined ? 1 : drag;
    this.alive = Math.max(this.alive, 1);
  }
  update(dt) {
    if (!this.alive) return;
    let n = 0;
    for (let i = 0; i < this.max; i++) {
      if (this.life[i] <= 0) continue;
      const j = i * 3;
      this.life[i] -= dt;
      if (this.life[i] <= 0) { this.pos[j + 1] = -999; this.col[j] = this.col[j + 1] = this.col[j + 2] = 0; continue; }
      n++;
      const d = Math.pow(this.drag[i], dt);
      this.vel[j] *= d; this.vel[j + 1] = this.vel[j + 1] * d - this.grav[i] * dt; this.vel[j + 2] *= d;
      this.pos[j] += this.vel[j] * dt; this.pos[j + 1] += this.vel[j + 1] * dt; this.pos[j + 2] += this.vel[j + 2] * dt;
      const f = Math.min(1, this.life[i] / this.ttl[i] * 1.6);
      this.col[j] = this.base[j] * f; this.col[j + 1] = this.base[j + 1] * f; this.col[j + 2] = this.base[j + 2] * f;
    }
    this.alive = n;
    this.aPos.needsUpdate = true; this.aCol.needsUpdate = true;
  }
  clear() {
    this.life.fill(0); this.col.fill(0);
    for (let i = 0; i < this.max; i++) this.pos[i * 3 + 1] = -999;
    this.aPos.needsUpdate = true; this.aCol.needsUpdate = true; this.alive = 0;
  }
}

const MIN_DIST = 2, MIN_PITCH = 0.09;
/** 畫質：dpr＝解析度上限；shadows＝即時陰影（否則用腳下圓形影子，便宜很多）；particles＝粒子保留比例；wall＝邊緣光牆；fireLight＝伊弗利特火光。 */
const QUALITY = {
  high: { dpr: 2, shadows: 2048, bloom: true, particles: 1, scenery: true, fireLight: true },
  normal: { dpr: 1.25, shadows: 1024, bloom: true, particles: 1, scenery: true, fireLight: false },
  smooth: { dpr: 1, shadows: 0, bloom: false, particles: 0.5, scenery: false, fireLight: false },
};
const HP_BAR_Y = { plume: 2.6, nail: 4.1, bit: 3.2, lahabrea: 4.0 };
const MAIN_BOSS = new Set(['garuda', 'ifrit', 'titan', 'ultima']);
const BOSSES = new Set(['garuda', 'sister', 'ifrit', 'ifrit_clone', 'titan', 'ultima', 'lahabrea']), FLYERS = new Set(['garuda', 'sister']);   // 出現與消失有過場的；其中會往上飛走、從天上降下的
const CINE_ACT = { garuda: 'blast', ifrit: 'howl', titan: 'slide', ultima: 'ultima' };
const OCCLUDE_R = { garuda: 1.6, sister: 1.2, ifrit: 2.0, ifrit_clone: 1.7, titan: 3.0, ultima: 2.8 };   // 會擋住自己時淡出的半徑
const BLOB_R = { garuda: 1.7, sister: 1.2, ifrit: 2.6, ifrit_clone: 2.2, titan: 3.2, bomb: 1.0, gaol: 1.3, spiny: 0.6, plume: 0.4, nail: 1.2, shard: 0.4, ultima: 3.6, lahabrea: 0.8, bit: 0.5, orb: 0.8, darkorb: 0.8, feather: 0.7 };
/** 準備畫面展示用：動作、鏡頭方向、距離、看的高度。 */
const CINE = { garuda: { anim: 'Garuda', yaw: 0.35, dist: 15, y: 4.6 }, ifrit: { anim: 'Ifrit', yaw: 0.5, dist: 15.5, y: 4.0 }, titan: { anim: 'Titan', yaw: 0.35, dist: 17, y: 4.6 }, ultima: { anim: 'Ultima', yaw: 0.45, dist: 20, y: 5.6 },
  trio: { yaw: 0.08, dist: 23, y: 5.2, parts: [['titan', 0.4, -4.2, 0], ['garuda', -6.0, 0.6, 0.3], ['ifrit', 6.2, 1.0, -0.35]] } };   // P5：三神站在一起，輪流做動作
/** 全體攻擊的特效：伊弗利特火雲、迦樓羅氣浪、泰坦震飛岩片、究極神兵能量波。this＝Renderer3D。 */
const RAID = {
  hellfire(x, z) { this.play(VF.wave('fire', x, z, 2, 27, 8), 1.0); this.play(VF.wave('fire', x, z, 1, 17, 6), 1.1); this.play(VF.column('fire', x, z, 4.5, 11), 0.9); this.flashUp(0.35); },
  blast(x, z) { this.play(VF.wave('gale', x, z, 1.5, 27, 8), 1.0); this.play(VF.wave('wind', x, z, 1, 20, 11), 1.1); this.play(VF.column('gale', x, z, 4, 13), 0.9); this.flashUp(0.25); },
  song(x, z) { this.play(VF.wave('gale', x, z, 1.5, 25, 4.5), 0.85); this.play(VF.wave('wind', x, z, 1, 16, 6), 0.8); },
  fury(x, z) {
    this.play(VF.debris(this.spires.geometry, this.rockMat, 10, 22, x, z, 5, 16, 8), 1.15); this.shockRing(x, z, 2, 24, 0xffe2a0, 0.25, 0.8);
    for (let i = 0; i < 6; i++) { const a = (i + Math.random() * 0.7) / 6 * PI * 2, r = 5 + Math.random() * 9; this.play(VF.column('gold', x + Math.cos(a) * r, z + Math.sin(a) * r, 0.7, 13), 0.65); }
    this.flashUp(0.9);
  },
  upheaval(x, z) { this.play(VF.debris(this.spires.geometry, this.rockMat, 10, 16, x, z, 3, 9, 6), 1.0); this.play(VF.wave('earth', x, z, 2, 24, 3.2), 0.8); this.shockRing(x, z, 2, 26, 0xe8c48a, 0.25, 0.8); this.flashUp(0.45); },
  ultima(x, z) { this.play(VF.wave('beam', x, z, 1, 28, 12), 1.2); this.play(VF.wave('gold', x, z, 1, 20, 8), 1.1); this.play(VF.column('beam', x, z, 5, 18), 1.1); this.flashUp(0.9); },
  cast(x, z, power) { if (power > 0.5) { this.play(VF.wave('beam', x, z, 1.5, 26, 5), 0.95); this.play(VF.column('beam', x, z, 3.4, 11), 0.8); this.flashUp(0.35); } },
};
const SH = (g) => { g.userData.shared = true; return g; };

class Renderer3D {
  constructor(canvas) {
    this.canvas = canvas;
    const r = this.renderer = new T.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance' });   // 反鋸齒在 post.js 的 HDR 畫布做
    this.post = new PP.Post(r); this.envs = {};
    r.shadowMap.enabled = false; r.shadowMap.type = T.PCFSoftShadowMap;
    this.scene = new T.Scene();
    this.camera = new T.PerspectiveCamera(45, 1, 0.1, 600);
    this.cam = { yaw: 0, pitch: 0.74, dist: 20 };
    /** 鏡頭限制（預設為 FF14 近似值，可在設定調整）：最大縮放距離 yalm、垂直視野角°、最大俯視角°。 */
    this.limits = { maxDist: 20, fov: 45, maxPitchDeg: 80 };
    this.shake = 0;
    this.last = performance.now();

    this.hemi = new T.HemisphereLight(0xffffff, 0x444444, 1.5); this.scene.add(this.hemi);
    const sun = this.sun = new T.DirectionalLight(0xffffff, 2.6);
    sun.position.set(14, 32, 10); sun.castShadow = false;
    sun.shadow.mapSize.set(2048, 2048);
    Object.assign(sun.shadow.camera, { left: -26, right: 26, top: 26, bottom: -26, near: 1, far: 90 });
    sun.shadow.bias = -0.0006; sun.shadow.normalBias = 0.02;
    this.scene.add(sun);
    this.fireLight = new T.PointLight(0xff5a1a, 0, 14, 2); this.scene.add(this.fireLight);

    this.texZone = canvasTex(IC.zoneDisc());
    
    this.texStack = canvasTex(IC.stackRing()); this.texChev = canvasTex(IC.chevrons(), true);
    this.texBlob = canvasTex(IC.softDot()); this.texFeather = canvasTex(IC.feather());
    this.iceMat = new T.MeshStandardMaterial({ color: 0xe4edf6, metalness: 0.35, roughness: 0.22, emissive: 0x4a86d8, emissiveIntensity: 0.9 }); this.iceMat.userData.shared = true;
    this.blobGeo = SH(new T.CircleGeometry(1, 20));
    this.sparks = new Particles(this.scene, 2600, 0.42, IC.softDot(), true);
    this.glows = new Particles(this.scene, 900, 1.3, IC.softDot(), true);
    this.feathers = new Particles(this.scene, 500, 0.75, IC.feather(), false);

    this.arena = new T.Group(); this.scene.add(this.arena);
    this.themeId = null;
    this.buildStatic();
    this.envObjs = new Set(this.scene.children);   // 環境（準備畫面只留這些）

    this.charObjs = ROLES.map((role) => this.makeChar(role));
    this.actorObjs = new Map(); this.zoneObjs = new Map(); this.fxMap = new Map();
    this.tornados = new Map(); this.effects = [];
    this.tetherPool = [];
    for (let i = 0; i < 14; i++) {
      const m = new T.Mesh(SH(new T.CylinderGeometry(1, 1, 1, 8, 1, true)), new T.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.85, depthWrite: false, toneMapped: false }));   // 一般混合：亮色地面上才看得到線
      m.visible = false; this.scene.add(m); this.tetherPool.push(m);
    }
    this.guideObjs = [this.makeGuideMarker(1), this.makeGuideMarker(0.5)];
    this.previewPool = [];
    for (let i = 0; i < 12; i++) {
      const m = new T.Mesh(SH(new T.RingGeometry(0.88, 1, 48)), new T.MeshBasicMaterial({ color: 0x8fd0ff, transparent: true, opacity: 0.8, side: T.DoubleSide, depthWrite: false }));
      m.rotation.x = -PI / 2; m.position.y = 0.06; m.visible = false; this.scene.add(m); this.previewPool.push(m);
    }
    // 目標圈：Boss（紅：背後缺口、兩側標記、前方箭頭）與隊友（綠）
    const ringMesh = (kind) => {
      const g = new T.Group();
      const m = new T.Mesh(SH(new T.PlaneGeometry(2, 2)), new T.MeshBasicMaterial({ map: canvasTex(IC.targetRing(kind)), transparent: true, depthWrite: false, blending: T.AdditiveBlending, toneMapped: false, side: T.DoubleSide }));
      m.rotation.x = -PI / 2; m.position.y = 0.08; m.renderOrder = 3;
      g.add(m); g.visible = false; this.scene.add(g);
      return g;
    };
    this.tRingBoss = ringMesh('enemy'); this.tRingAlly = ringMesh('ally');
    this.sim = null;
    this.Q = QUALITY.normal; this.quality = null;
    this.setQuality('normal');
  }

  /** 切換畫質（高／標準／流暢）。陰影開關會讓材質重新編譯，所以之後會預先編譯一次。 */
  setQuality(q) {
    const Q = QUALITY[q];
    this.quality = q; this.Q = Q;
    this.renderer.setPixelRatio(Math.min(Q.dpr, window.devicePixelRatio || 1));
    this.resize();
    const pr = this.renderer.getPixelRatio();
    for (const p of [this.sparks, this.glows, this.feathers]) p.maxPx.value = (p === this.glows ? 56 : 28) * pr;
    const on = Q.shadows > 0;
    if (on && this.sun.shadow.mapSize.x !== Q.shadows) { this.sun.shadow.mapSize.set(Q.shadows, Q.shadows); if (this.sun.shadow.map) { this.sun.shadow.map.dispose(); this.sun.shadow.map = null; } }
    if (this.renderer.shadowMap.enabled !== on) {
      this.renderer.shadowMap.enabled = on; this.sun.castShadow = on;
      this.scene.traverse((n) => { if (n.material) n.material.needsUpdate = true; });
    }
    for (const p of [this.sparks, this.glows, this.feathers]) p.keep = Q.particles;
    this.fireLight.visible = Q.fireLight && this.themeId === 'p2';
    if (this.themeId) { this.showScenery(THEMES[this.themeId]); this.prewarm(); }
  }
  /** 貼圖解碼完後一次上傳到顯示卡。 */
  upload() { for (const t of A.textures) this.renderer.initTexture(t); }
  /** 場外景物（火牆、金色刻紋、松樹、岩漿瀑布）：依階段開關，流暢畫質不畫。 */
  showScenery(th) {
    const on = this.Q.scenery;
    this.motes.visible = on; this.flames.visible = on && !!th.flames; this.goldRing.visible = on && !!th.gold;
    this.pines.visible = on && !!th.pines; this.spires.visible = on && !!th.spires; this.pylons.visible = on && !!th.pylons;
  }
  blob(r) {
    const m = new T.Mesh(this.blobGeo, new T.MeshBasicMaterial({ color: 0x000000, map: this.texBlob, transparent: true, opacity: 0.5, depthWrite: false }));
    m.rotation.x = -PI / 2; m.scale.set(r, r, 1); m.renderOrder = 1;
    return m;
  }
  /** 預先編譯所有會用到的材質（第一次出現新東西時才編譯著色器會卡一下）。
      編好的暫存物件保留（隱藏）到下一次預熱，材質沒被釋放，著色器才會留在快取裡。 */
  prewarm() {
    const old = this.warm;
    const made = ['garuda', 'sister', 'ifrit', 'ifrit_clone', 'titan', 'bomb', 'gaol', 'spiny', 'plume', 'nail', 'shard', 'orb', 'darkorb', 'feather', 'ultima', 'lahabrea', 'bit'].map((look) => this.makeActor({ look, name: look, tint: '#e0b25a', blue: false }));
    made.push(this.makeActor({ look: 'ifrit_clone', name: 'b', blue: true }));
    const fakes = [
      { kind: 'circle', r: 3, tint: 'danger' }, { kind: 'circle', r: 3, tint: 'share' }, { kind: 'rect', len: 10, w: 4, tint: 'line' },
      { kind: 'cone', len: 5, half: 0.5, tint: 'danger' }, { kind: 'ring', inner: 3, r: 6, tint: 'danger' }, { kind: 'rect', len: 10, w: 4, tint: 'earth' },
    ].map((f, i) => Object.assign({ id: 900000 + i, x: 0, z: 0, rot: 0, label: '' }, f));
    const fxObjs = fakes.map((f) => this.buildFx(f));
    const nEff = this.effects.length;
    this.shockRing(0, 0, 1, 2, 0xffffff);
    this.play(VF.column('fire', 0, 0, 1, 2), 1); this.play(VF.scorch(fakes[0], 'fire'), 1); this.play(VF.lance({ x: 0, z: 0, rot: 0, len: 5, w: 2 }, 'wind'), 1); this.rocks({ kind: 'circle', x: 0, z: 0, r: 1 }, 1, 0.1);
    this.addEffect(VF.funnel(0, 0, 1, 1).group, 1, () => {});
    const tz = new T.Group(); this.scene.add(tz);
    this.renderer.compile(this.scene, this.camera);
    const keep = made.map((info) => info.m.group).concat(fxObjs, this.effects.splice(nEff).map((e) => e.obj));
    for (const o of keep) o.visible = false;
    this.scene.remove(tz);
    if (old) for (const o of old) { this.scene.remove(o); disposeTree(o); }
    this.warm = keep;
  }

  // ---------------------------------------------------------------- 場地
  buildStatic() {
    this.sky = new T.Mesh(new T.SphereGeometry(300, 48, 24), new T.MeshBasicMaterial({ side: T.BackSide, fog: false, depthWrite: false })); this.sky.renderOrder = -10;
    this.scene.add(this.sky);
    // 地板與場外地形共用同一種地面材質
    ST.preload();
    this.floorMat = ST.groundMat();
    const floor = new T.Mesh(new T.CircleGeometry(C.ARENA_R, 128), this.floorMat); floor.rotation.x = -PI / 2; floor.receiveShadow = true;
    this.arena.add(floor);
    this.land = new T.Mesh(new T.BufferGeometry(), this.floorMat); this.land.receiveShadow = true; this.arena.add(this.land); this.lands = {};
    // 究極神兵場地：外圈石板、下緣、金色刻紋牆
    this.deck = new T.Group(); const rim = new T.Mesh(new T.RingGeometry(C.ARENA_R, 22.7, 128), this.floorMat); rim.rotation.x = -PI / 2; rim.receiveShadow = true; this.deck.add(rim); this.arena.add(this.deck);
    // 場地標點（玩家可自訂，render 時依版本號重建）
    this.wmGroup = new T.Group(); this.arena.add(this.wmGroup); this.wmVer = -1;
    this.ringGeo = SH(new T.RingGeometry(0.86, 1, 64)); this.ringThin = SH(new T.RingGeometry(0.955, 1, 96));
    this.wmGeo = { let: SH(new T.PlaneGeometry(3.2, 3.2)), num: SH(new T.PlaneGeometry(2.6, 2.6)) };
    // 邊緣（碰到會死）：外圈發光牆（不閃爍、不流動）
    this.wallTex = canvasTex(IC.barrier(), true); this.wallTex.wrapT = T.ClampToEdgeWrapping; this.wallTex.repeat.set(12, 1);
    this.wallMat = new T.MeshBasicMaterial({ color: BARRIER, map: this.wallTex, transparent: true, opacity: 0.95, blending: T.AdditiveBlending, depthWrite: false, side: T.DoubleSide, toneMapped: false });
    const wall = this.wall = new T.Mesh(new T.CylinderGeometry(C.ARENA_R + 0.05, C.ARENA_R + 0.05, 1.15, 128, 1, true), this.wallMat); wall.position.y = 0.57;
    this.arena.add(wall);
    const glow = new T.Mesh(new T.RingGeometry(C.ARENA_R - 0.18, C.ARENA_R + 0.2, 128), new T.MeshBasicMaterial({ color: 0xc9a6ff, transparent: true, opacity: 0.85, depthWrite: false, toneMapped: false })); glow.rotation.x = -PI / 2; glow.position.y = 0.02; this.arena.add(glow);
    this.flameTex = canvasTex(IC.fireWall(), true); this.flameTex.wrapT = T.ClampToEdgeWrapping; this.flameTex.repeat.set(5, 1);
    this.flames = new T.Mesh(new T.CylinderGeometry(C.ARENA_R + 4.2, C.ARENA_R + 2.6, 4.2, 96, 1, true), new T.MeshBasicMaterial({ color: new T.Color(1.25, 1.1, 1.0), map: this.flameTex, transparent: true, opacity: 0.95, blending: T.AdditiveBlending, depthWrite: false, side: T.DoubleSide, fog: false })); this.flames.position.y = 2.0; this.arena.add(this.flames);
    this.goldRing = ST.goldWall(); this.arena.add(this.goldRing);
    // 場外景物（烘焙模型＋實例化）：每種一次繪圖呼叫
    const ring = (name, n, place) => {
      const im = A.instanced(name, n, (m) => { const mt = new T.MeshStandardMaterial(m.o); mt.normalScale.set(1, -1); if (m.o.emissiveMap) mt.emissiveIntensity = 4; return mt; }), o = new T.Object3D(), rnd = (i, k) => { const v = Math.sin(i * 12.9898 + k * 78.233) * 43758.5453; return v - Math.floor(v); };
      for (let i = 0; i < n; i++) { place(o, i, (k) => rnd(i, k)); o.updateMatrix(); im.setMatrixAt(i, o.matrix); }
      im.frustumCulled = false; im.visible = false; this.scene.add(im); return im;
    };
    this.pines = ring('pine', 110, (o, i, q) => { const a = q(1) * PI * 2, r = 43 + 75 * q(2) ** 1.5, k = 1.0 + 0.9 * q(3), x = Math.cos(a) * r, z = Math.sin(a) * r; o.position.set(x, ST.height(THEMES.p1.land, x, z) - 0.4, z); o.scale.set(k, k * (0.95 + 0.3 * q(5)), k); o.rotation.set(0, q(6) * 6.3, 0); });
    this.spires = ring('spire', 34, (o, i, q) => { const a = (i + q(1) * 0.8) / 34 * PI * 2, r = 42 + 52 * q(2) ** 1.4, k = 1.5 + 2.6 * q(3) * (0.6 + (r - 40) / 60); o.position.set(Math.cos(a) * r, -13, Math.sin(a) * r); o.scale.set(k * 1.6, k * (0.8 + 0.8 * q(4)), k * 1.6); o.rotation.set((q(7) - 0.5) * 0.24, q(6) * 6.3, (q(8) - 0.5) * 0.24); });
    this.rockMat = this.spires.material.clone(); this.rockMat.color.set(0xc8a890); this.rockMat.userData.shared = true;   // 岩刺特效
    this.pylons = ring('pylon', 12, (o, i) => { const a = (i + 0.5) / 12 * PI * 2; o.position.set(Math.cos(a) * 33, -3.2, Math.sin(a) * 33); o.scale.setScalar(1.15); o.rotation.set(0, -a, 0); });
    // 場外：雲海／岩漿
    this.belowMat = new T.MeshBasicMaterial({ transparent: true, depthWrite: false, fog: true }); this.lava = ST.lavaMat();
    this.below = new T.Mesh(new T.PlaneGeometry(900, 900), this.belowMat); this.below.rotation.x = -PI / 2;
    this.scene.add(this.below);
    this.motes = ST.motes(170); this.scene.add(this.motes);
  }

  /** 環境反射：依主題的天色、太陽與地面光做一張小環境圖（金屬、濕亮表面才有東西可以反射）。 */
  envFor(id) {
    if (this.envs[id]) return this.envs[id];
    const th = THEMES[id], sc = new T.Scene(), E = th.env;
    const g = new T.SphereGeometry(50, 48, 32), n = g.attributes.position.count, col = new Float32Array(n * 3), c = new T.Color();
    const top = new T.Color(E.top).multiplyScalar(E.k), mid = new T.Color(E.mid).multiplyScalar(E.k), low = new T.Color(E.low).multiplyScalar(E.k);
    for (let i = 0; i < n; i++) { const y = g.attributes.position.getY(i) / 50; c.copy(mid).lerp(y > 0 ? top : low, Math.min(1, Math.abs(y) * (y > 0 ? 1.5 : 3))); col.set([c.r, c.g, c.b], i * 3); }
    g.setAttribute('color', new T.BufferAttribute(col, 3));
    sc.add(new T.Mesh(g, new T.MeshBasicMaterial({ vertexColors: true, side: T.BackSide })));
    const lamp = (x, y, z, r, hex, k) => { const m = new T.Mesh(new T.SphereGeometry(r, 16, 12), new T.MeshBasicMaterial({ color: new T.Color(hex).multiplyScalar(k) })); m.position.set(x, y, z); sc.add(m); };
    lamp(14, 30, 10, 5, th.sun[0], 26);
    for (const [x, y, z, r2, hex, k] of E.lamps) lamp(x, y, z, r2, hex, k);
    const pm = new T.PMREMGenerator(this.renderer), t = pm.fromScene(sc, 0.03, 0.1, 100).texture; pm.dispose();
    return (this.envs[id] = t);
  }

  applyTheme(id) {
    const th = THEMES[id];
    if (this.themeId && THEMES[this.themeId] === th) { this.themeId = id; return; }   // P4 接 P5：場地不變，不用重畫天空
    this.scene.environment = this.envFor(id);
    const pu = this.post.out.uniforms; pu.uExposure.value = this.exposure = th.grade[0]; pu.uShadow.value.set(th.grade[1]); pu.uLight.value.set(th.grade[2]);
    this.themeId = id;
    this.sky.material.map = ST.paintSky(this.renderer, th.dome); this.sky.material.needsUpdate = true;
    this.scene.fog = new T.Fog(th.fog, th.fogNear, th.fogFar);
    this.hemi.color.set(th.hemi[0]); this.hemi.groundColor.set(th.hemi[1]); this.hemi.intensity = th.hemi[2];
    MD.RIM.value.set(th.rim); this.sun.color.set(th.sun[0]); this.sun.intensity = th.sun[1];
    ST.setGround(this.floorMat, th.floor);
    this.land.visible = !!th.land; if (th.land) this.land.geometry = this.lands[id] || (this.lands[id] = ST.terrain(th.land));
    this.deck.visible = !th.land; if (th.spires) this.spires.material.color.set(th.spires); this.showScenery(th);
    const lava = th.below === 'lava'; this.below.material = lava ? this.lava : this.belowMat; this.below.position.y = th.belowY;
    if (!lava) { if (this.belowMat.map) this.belowMat.map.dispose(); this.belowMat.map = canvasTex(cloudCanvas(th.below), true); this.belowMat.map.repeat.set(5, 5); this.belowMat.color.set(th.belowCol); this.belowMat.opacity = 0.9; this.belowMat.needsUpdate = true; }
    const mu = this.motes.userData.u, M = th.motes; mu.uCol.value.set(M[0]).multiplyScalar(M[1]); mu.uVel.value.fromArray(M[2]); mu.uSize.value = M[3];
    this.fireLight.visible = this.Q.fireLight && id === 'p2';
    this.prewarm();
  }

  // ---------------------------------------------------------------- 物件
  /** 重建場地標點（字母標點有光柱，數字標點只有地面圖示）。 */
  setWaymarks(list) {
    this.wmGroup.traverse((m) => { if (m.material) m.material.dispose(); });
    this.wmGroup.clear();
    for (const { k, x, z } of list) {
      const col = WM_COLOR[k], num = /\d/.test(k);
      const m = new T.Mesh(num ? this.wmGeo.num : this.wmGeo.let, new T.MeshBasicMaterial({ map: iconTex('wm' + k, () => IC.waymark(k, col)), transparent: true, depthWrite: false, opacity: num ? 0.75 : 0.95 }));
      m.rotation.x = -PI / 2; m.position.set(x, 0.025, z); m.renderOrder = -1;
      this.wmGroup.add(m);
      this.wmGroup.add(ST.waymark(k, col, x, z));
    }
  }
  /** 螢幕座標 → 地面（y=0）座標；看不到地面時回傳 null。 */
  groundAt(clientX, clientY) {
    const r = this.canvas.getBoundingClientRect();
    this.ray = this.ray || new T.Raycaster();
    this.ray.setFromCamera(new T.Vector2((clientX - r.left) / r.width * 2 - 1, -(clientY - r.top) / r.height * 2 + 1), this.camera);
    const o = this.ray.ray.origin, d = this.ray.ray.direction;
    if (d.y > -1e-4) return null;
    const k = -o.y / d.y;
    return { x: o.x + d.x * k, z: o.z + d.z * k };
  }

  makeChar(role) {
    const m = MD.character(role);
    m.group.rotation.order = 'YXZ';
    const ring = new T.Mesh(SH(new T.RingGeometry(0.7, 0.9, 40)), new T.MeshBasicMaterial({ color: 0xffffff, side: T.DoubleSide, transparent: true, opacity: 0.95, depthWrite: false, toneMapped: false }));
    ring.rotation.x = -PI / 2; ring.position.y = 0.04; ring.visible = false;
    const lab = textSprite(role.key, { fg: role.ink, bg: role.color, size: 42 }); lab.userData.base = lab.scale.clone();
    lab.position.y = 2.6;
    const markers = {};
    for (const k of MARK_TYPES) { const s = iconSprite(IC.marker(k), 1.25); s.visible = false; m.group.add(s); markers[k] = s; }
    m.group.add(ring, lab);
    this.scene.add(m.group);
    const blob = this.blob(0.6); this.scene.add(blob);
    // 讀條光圈（腳下，藍：攻擊、金：復活）與倒地者的「已收到復活」標記：放在場景上（倒地時角色群組會躺平）
    const castRing = new T.Mesh(SH(new T.RingGeometry(0.62, 0.7, 48)), new T.MeshBasicMaterial({ color: 0x7fc4ff, side: T.DoubleSide, transparent: true, opacity: 0.8, depthWrite: false, toneMapped: false }));
    castRing.rotation.x = -PI / 2; castRing.visible = false; this.scene.add(castRing);
    const raiseMark = textSprite('✚ 復活', { fg: '#2a1d00', bg: '#ffd866', size: 34 }); raiseMark.visible = false; this.scene.add(raiseMark);
    return { m, ring, lab, markers, blob, castRing, raiseMark, kbRef: null, kbT0: 0, kbDur: 1, deadT: -1, fallY: 0, lift: 0, spin: 0, walkSm: 0, gcd: 0 };
  }

  makeActor(a) {
    let m;
    switch (a.look) {
      case 'garuda': m = MD.garuda(); break;
      case 'sister': m = MD.garuda(a.tint, 0.72); break;
      case 'ifrit': m = MD.ifrit('boss'); break;
      case 'ifrit_clone': m = MD.ifrit(a.blue ? 'blue' : 'clone'); break;
      case 'spiny': m = MD.spiny(); break;
      case 'plume': m = MD.plume(); break;
      case 'nail': m = MD.nail(); break;
      case 'titan': m = MD.titan(); break;
      case 'bomb': m = MD.bomb(); break;
      case 'gaol': m = MD.gaol(); break;
      case 'ultima': m = MD.ultima(); break;
      case 'lahabrea': m = MD.lahabrea(); break;
      case 'bit': m = MD.bit(); break;
      case 'orb': m = MD.orb(); break;
      case 'darkorb': m = MD.darkorb(); break;
      case 'feather': m = MD.plume(0xc8f59a, 0x3a9a2a); m.float.scale.setScalar(1.9); break;
      default: m = MD.shard(); break;
    }
    const info = { m, label: null, badgeKey: '', badge: null, blob: this.blob(BLOB_R[a.look]), acts: {}, pose: { t: 0, raise: 0, strike: 0, walk: 0, phase: 0, stomp: 0, thud: 0, stompSide: 1, land: 0, beat: 0, beatPhase: 0, laser: 0, acts: null }, wasCast: false, fade: 1, px: 0, pz: 0, yaw: 0, shown: false, was: null, flip: -9, out: { x: 0, z: 0 }, landT: -99, stomps: 0, cued: {} };
    info.pose.acts = info.acts;
    info.blob.position.y = 0.02; m.group.add(info.blob);
    const labelY = { garuda: 8.6, sister: 6.6, ifrit: 8.0, ifrit_clone: 6.9, titan: 8.6, spiny: 2.6, nail: 4.6, shard: 2.4, ultima: 11.0, lahabrea: 4.6, bit: 2.6 }[a.look];
    const bg = { garuda: 'rgba(8,40,28,0.85)', ifrit: 'rgba(60,12,8,0.85)', ifrit_clone: 'rgba(60,12,8,0.8)', nail: 'rgba(60,20,8,0.85)', titan: 'rgba(56,38,16,0.85)', ultima: 'rgba(36,24,70,0.85)', lahabrea: 'rgba(50,8,8,0.85)' }[a.look];
    if (labelY && a.name) { const l = textSprite(zh(a.name), { fg: '#fff', bg: bg || 'rgba(8,12,20,0.75)', size: 36 }); l.position.y = labelY; l.userData.base = l.scale.clone(); m.group.add(l); info.label = l; }
    const barY = HP_BAR_Y[a.look];
    if (barY) {   // 小怪血條：掉血時才顯示
      const part = (color, order) => { const s = new T.Sprite(new T.SpriteMaterial({ color, depthTest: false, depthWrite: false, transparent: true, toneMapped: false })); s.position.y = barY; s.renderOrder = order; s.visible = false; s.layers.set(PP.UI_LAYER); m.group.add(s); return s; };
      info.bar = [part(0x0b0f16, 20), part(0x57d08a, 21)];
      info.bar[0].scale.set(1.72, 0.2, 1);
    }
    this.scene.add(m.group);
    return info;
  }

  /** Boss 動作參數。raise／strike：沒有專屬動作的招式共用的舉手與揮下；各招自己的動作在 acts。移動時擺腿。 */
  poseOf(info, a, casting, dt, dts, tsec) {
    const p = info.pose;
    p.t = tsec + (a.look === 'sister' ? 1.3 : 0);
    p.raise += ((casting ? 1 : 0) - p.raise) * Math.min(1, dt * (casting ? 3.5 : 14));
    if (info.wasCast && !casting) p.strike = 1;
    info.wasCast = casting;
    p.strike = Math.max(0, p.strike - dt * 2.4); p.beatPhase += dt * 3.2 * Math.max(p.raise, AC.get(info.acts, 'song').w, AC.get(info.acts, 'blast').w);
    if (dts > 0) {
      const d = Math.hypot(a.pos.x - info.px, a.pos.z - info.pz) / dts;
      const w = d > 60 ? 0 : Math.min(1, d / 6);   // 超過 60 的是瞬移，不擺腿
      p.walk += (w - p.walk) * Math.min(1, dt * 10); p.phase += dts * 9 * p.walk;
    }
    info.px = a.pos.x; info.pz = a.pos.z;
    return p;
  }

  /** 鏡頭到自己之間的視線有沒有穿過這隻 Boss（當成半徑 r 的圓柱）。 */
  occludes(ap, r, sim) {
    const me = sim.chars[sim.playerSlot].pos, c = this.camera.position;
    const dx = me.x - c.x, dz = me.z - c.z, L2 = dx * dx + dz * dz;
    const k = ((ap.x - c.x) * dx + (ap.z - c.z) * dz) / L2;
    if (k <= 0 || k >= 1) return false;
    const ox = c.x + dx * k - ap.x, oz = c.z + dz * k - ap.z;
    return Math.hypot(ox, oz) < r && Math.hypot(me.x - ap.x, me.z - ap.z) > r * 0.6;
  }

  makeBubble(z) {
    const group = new T.Group();
    const dome = new T.Mesh(new T.SphereGeometry(z.r, 40, 16, 0, PI * 2, 0, PI / 2), new T.MeshBasicMaterial({ color: 0x66c4ff, transparent: true, opacity: 0.16, blending: T.AdditiveBlending, depthWrite: false, side: T.DoubleSide }));
    const disc = new T.Mesh(new T.CircleGeometry(z.r, 64), new T.MeshBasicMaterial({ color: 0x66c4ff, map: this.texZone, transparent: true, opacity: 0.4, depthWrite: false }));
    disc.rotation.x = -PI / 2; disc.position.y = 0.04;
    const lab = textSprite(z.label || '', { size: 36 }); lab.position.y = z.r + 0.8;
    group.add(dome, disc, lab); group.userData = { dome, disc };
    this.scene.add(group);
    return group;
  }
  /** 污泥：石牢被炸開後留下的地面（踩到會死）。 */
  makeSludge(z) {
    const group = new T.Group();
    const disc = new T.Mesh(new T.CircleGeometry(z.r, 40), new T.MeshBasicMaterial({ color: 0x241026, map: this.texZone, transparent: true, opacity: 0.94, depthWrite: false }));
    disc.rotation.x = -PI / 2; disc.position.y = 0.045;
    const rim = new T.Mesh(new T.RingGeometry(z.r - 0.18, z.r, 64), new T.MeshBasicMaterial({ color: 0xd08ae0, transparent: true, opacity: 0.8, depthWrite: false, side: T.DoubleSide, toneMapped: false }));
    rim.rotation.x = -PI / 2; rim.position.y = 0.05;
    const lab = textSprite(z.label || '污泥', { size: 34, bg: 'rgba(40,20,30,0.75)' }); lab.position.y = 1.6;
    group.add(disc, rim, lab); group.userData = { disc, rim };
    this.scene.add(group);
    return group;
  }
  /** 狂暴的大法陣：外圈 7 個發光小圓，正中央一個；z.lit＝正在處決的那個（7 是中央）。 */
  makeSigil(z) {
    const group = new T.Group(), R = z.r * 1.95, flat = (geo, o, y) => { const m = new T.Mesh(geo, new T.MeshBasicMaterial(Object.assign({ transparent: true, depthWrite: false, toneMapped: false }, o))); m.rotation.x = -PI / 2; m.position.y = y; return m; };
    const disc = flat(new T.CircleGeometry(R, 96), { map: canvasTex(IC.sigil()) }, 0.05); disc.renderOrder = 1; group.add(disc);
    const seats = [0, 1, 2, 3, 4, 5, 6, 7].map((i) => { const p = root.UWU_P5.seat(i, i === 7), m = flat(new T.CircleGeometry(1.35, 40), { map: this.texZone, color: 0xbfe0ff, blending: T.AdditiveBlending }, 0.07); m.position.x = p.x; m.position.z = p.z; m.renderOrder = 2; group.add(m); return m; });
    group.userData = { disc, seats }; this.scene.add(group);
    return group;
  }
  /** 場地縮小：外圈危險區（預告＝半透明紅色，生效＝亮黃綠色熔岩＋新的紫色電網；不閃爍）。 */
  updateShrink(sk, t) {
    if (!sk || t < sk.warn) { if (this.shrinkObj) this.shrinkObj.visible = false; return; }
    if (!this.shrinkObj || this.shrinkObj.userData.sk !== sk) {
      if (this.shrinkObj) { this.scene.remove(this.shrinkObj); disposeTree(this.shrinkObj); }
      const g = new T.Group();
      const band = VF.moat(sk.r, sk.prev || C.ARENA_R + 1.0, TINT.danger); band.position.y = 0.036;
      // 上一次縮小已生效的外圈
      const old = VF.moat(sk.prev || C.ARENA_R, C.ARENA_R + 1.0, TINT.danger); old.position.y = 0.035; old.visible = !!sk.prev; old.material.uniforms.uOn.value = 1;
      const edge = new T.Mesh(new T.RingGeometry(sk.r - 0.15, sk.r + 0.15, 128), new T.MeshBasicMaterial({ color: 0xffd0d4, transparent: true, opacity: 0.9, depthWrite: false, side: T.DoubleSide, toneMapped: false }));
      edge.rotation.x = -PI / 2; edge.position.y = 0.04;
      const wall = new T.Mesh(new T.CylinderGeometry(sk.r, sk.r, 1.15, 128, 1, true), new T.MeshBasicMaterial({ color: BARRIER, map: this.wallTex, transparent: true, opacity: 0.95, toneMapped: false, blending: T.AdditiveBlending, depthWrite: false, side: T.DoubleSide }));
      wall.position.y = 0.57;
      g.add(band, old, edge, wall); g.userData = { sk, band, edge, wall };
      this.scene.add(g); this.shrinkObj = g;
    }
    const u = this.shrinkObj.userData, on = t >= sk.from;
    this.shrinkObj.visible = true;
    u.band.material.uniforms.uOn.value = on ? Math.min(1, (t - sk.from) / 0.5) : 0;
    u.wall.visible = on; u.edge.material.color.set(on ? 0xc9a6ff : 0xffd0d4);
  }
  /** 泰坦落地：外圍翻起一圈往外傾斜的石板，加上塵土與衝擊波。 */
  landing(x, z) {
    this.shockRing(x, z, 2, 16, 0xe8c48a, 0.2, 0.9);
    this.shockRing(x, z, 1, 9, 0xffd8a0, 0.3, 0.6);
    const p = []; for (let i = 0; i < 13; i++) { const an = (i + Math.random() * 0.5) / 13 * PI * 2, r = 5 + Math.random() * 1.1; p.push({ x: x + Math.cos(an) * r, z: z + Math.sin(an) * r, s: 0.2 + Math.random() * 0.12, d: Math.random() * 0.03, out: Math.atan2(Math.cos(an), Math.sin(an)), tilt: 0.62 }); }
    this.play(VF.spikes(this.spires.geometry, this.rockMat, p, 10, 0.09, 0.62), 1.75);
    this.play(VF.scorch({ kind: 'ring', x, z, inner: 3.8, r: 7 }, 'earth'), 1.9);
    for (let i = 0; i < 70; i++) {
      const an = Math.random() * PI * 2, r = 2 + Math.random() * 3, v = 5 + Math.random() * 9;
      this.glows.spawn(x + Math.cos(an) * r, 0.4 + Math.random(), z + Math.sin(an) * r, Math.cos(an) * v, 1 + Math.random() * 3, Math.sin(an) * v, 0.8 + Math.random() * 0.5, new T.Color(0x9a7048), 2, 0.4);
      if (i % 2) this.sparks.spawn(x + Math.cos(an) * r, 0.3, z + Math.sin(an) * r, Math.cos(an) * v * 0.6, 4 + Math.random() * 5, Math.sin(an) * v * 0.6, 0.9, new T.Color(0xc86a2a), 12, 0.7);
    }
    this.shake = Math.max(this.shake, 0.3);
  }
  /** 全體攻擊：依照剛放完招的 Boss 決定樣子。 */
  raidFx(sim, power) {
    let best = null;
    for (const [a, info] of this.actorObjs) for (const k in RAID) { const r = info.acts[k]; if (r && r.a >= 0 && Math.abs(r.rel) < 0.75 && (!best || Math.abs(r.rel) < Math.abs(best.rel))) best = { rel: r.rel, k, x: a.pos.x, z: a.pos.z }; }
    if (best) RAID[best.k].call(this, best.x, best.z, power);
  }
  /** 究極神兵全身發光（回到北側後、以太槽充滿時）：紫紅閃光＋白光柱。 */
  surgeFx(sim, power) {
    const u = sim.actors.find((a) => a.look === 'ultima');
    this.play(VF.column('white', u.pos.x, u.pos.z, 4.2, 17), 1.2); this.play(VF.wave('magic', u.pos.x, u.pos.z, 1.5, 26, 8), 1.1); this.flashUp(0.9 * power);
  }
  /** 畫面瞬間變亮再退掉（k：0～1）。 */
  flashUp(k) { this.flash = Math.max(this.flash || 0, k); }
  /** 某個動作進行到距離判定 when 秒時回傳 true（每次出招只有一次）。 */
  cue(info, style, when) {
    const r = AC.get(info.acts, style), key = style + when;
    if (r.a < 0 || r.t1 === undefined || r.rel < when || r.rel > when + 0.3 || info.cued[key] === r.t1) return false;
    info.cued[key] = r.t1; return true;
  }
  /** 灼熱咆哮：從嘴巴往正前方被點名的人送出三圈吼聲，對方身上燃起熱氣。 */
  roarFx(m, yaw, a, sim) {
    const from = new T.Vector3(); m.b.jaw.getWorldPosition(from); from.x += Math.sin(yaw) * 1.2; from.z += Math.cos(yaw) * 1.2;
    const off = (c) => Math.abs(U.angDiff(Math.atan2(c.pos.x - a.pos.x, c.pos.z - a.pos.z), yaw)), who = sim.chars.filter((c) => c.alive && !U.isTank(c.slot)).sort((x, y) => off(x) - off(y))[0];
    if (!who) return;
    const to = new T.Vector3(who.pos.x, 1.3, who.pos.z);
    for (let i = 0; i < 3; i++) this.play(VF.roar(from, to, i * 0.2, 0xff5a2a), 0.62);
    this.play(VF.column('fire', who.pos.x, who.pos.z, 1.5, 4.2), 1.3);
  }
  /** 誘導射線：光球從手掌飛向被瞄準的坦克。 */
  beamFx(m, sim) {
    const f = sim.fx.find((x) => /誘導射線|魔導炮/.test(x.label || '') && sim.t < x.t1), from = new T.Vector3(); if (!f) return;
    const end = f.kind === 'rect' ? [f.x + Math.sin(f.rot) * f.len, 2.6, f.z + Math.cos(f.rot) * f.len] : [f.x, 1.2, f.z];   // 魔導炮打被抓到半空的人
    m.palm.L.getWorldPosition(from); const o = VF.ball('beam'), to = new T.Vector3(...end);
    this.addEffect(o, 0.3, (k) => { o.position.lerpVectors(from, to, k * k); o.scale.setScalar(0.75 + 0.35 * k); });
  }
  makeGuideMarker(alpha) {
    const group = new T.Group();
    const ring = new T.Mesh(new T.RingGeometry(0.7, 0.95, 40), new T.MeshBasicMaterial({ color: 0xffec78, transparent: true, opacity: 0.95 * alpha, side: T.DoubleSide, depthWrite: false }));
    ring.rotation.x = -PI / 2; ring.position.y = 0.07;
    const beam = new T.Mesh(new T.CylinderGeometry(0.55, 0.55, 5, 20, 1, true), new T.MeshBasicMaterial({ color: 0xffd84a, transparent: true, opacity: 0.16 * alpha, side: T.DoubleSide, depthWrite: false, toneMapped: false }));
    beam.position.y = 2.5;
    group.add(ring, beam);
    group.userData = { ring, beam, lab: null, labText: '', alpha };
    group.visible = false; this.scene.add(group);
    return group;
  }

  // ---------------------------------------------------------------- 預警圈
  buildFx(f) {
    if (AC.isCue(f)) {
      const c = VF.cue(f); c.obj.position.set(f.x, 0, f.z); if (f.kind === 'rect') c.obj.rotation.y = f.rot - PI / 2;
      c.obj.userData = { cue: c }; this.scene.add(c.obj); return c.obj;
    }
    const tint = /Searing/.test(f.label) ? TINT.fire : (TINT[f.tint] || TINT.danger);
    const g = new T.Group(), flat = new T.Group(); flat.rotation.x = -PI / 2; g.add(flat);
    const mat = new T.ShaderMaterial({
      uniforms: Object.assign(VF.shapeUniforms(f), { uCol: { value: new T.Color(tint) }, uHot: { value: new T.Vector3(...VF.EL[/激光/.test(f.label) ? 'gold' : elementOf(f)].hot) }, uP: { value: 0 }, uA: { value: 1 }, uFlash: { value: 0 }, uEarly: { value: 0 }, uT: VF.TIME, uGrain: { value: this.Q.bloom ? { fire: 1, earth: 1, wind: 2, magic: 0 }[elementOf(f)] : 0 }, uSeed: { value: (f.id % 17) * 3.7 } }),
      vertexShader: VF.SHAPE_VERT,
      fragmentShader: VF.SHAPE + VF.NOISE + `uniform vec3 uCol, uHot; uniform float uP,uA,uFlash,uEarly,uT,uSeed; uniform int uGrain;
      void main(){
        float d, s; shape(d, s);
        float aa = fwidth(d); if (d < -aa) discard;
        float inside = smoothstep(-aa, aa*0.5, d);
        float edge = 1.0 - smoothstep(0.17-aa, 0.17+aa, d);
        float casing = (1.0 - smoothstep(0.34-aa, 0.34+aa, d)) * (1.0-edge);
        float glow = exp(-max(d,0.0)*0.9);
        float done = s < 1.5 ? 1.0 - smoothstep(uP - 0.004, uP + 0.004, s) : uP;
        vec3 c = uCol; float al = mix(0.62, 0.80, glow) + 0.10*done;
        c = mix(c, vec3(1.0), 0.10*done);
        if (uGrain == 1) { float n = vf(vec3(vP*0.62, uSeed + uT*0.12)), v = pow(1.0 - abs(2.0*n - 1.0), 12.0); c = mix(c*(0.72 + 0.4*n), mix(uCol, vec3(1.0, 0.62, 0.42), 0.75), v*(0.3 + 0.35*done)); }      // 火、地：地面裂開的亮紋
        else if (uGrain == 2) { float l = length(vP), w = atan(vP.y, vP.x) + log(l + 1.0)*2.2 - uT*1.1, n = vn(vec3(cos(w)*3.2, sin(w)*3.2, l*0.5 + uSeed)); c = mix(c*(0.72 + 0.4*n), mix(uCol, vec3(1.0), 0.7), 0.32*smoothstep(0.62, 0.9, n)); }      // 風：旋轉的氣流
        c = mix(c, uCol*0.12, casing*0.85); al = mix(al, 0.80, casing);
        c = mix(c, mix(uCol, vec3(1.0), 0.62), edge); al = mix(al, 1.0, edge);
        if (uEarly > 0.5) al *= 0.45;
        if (uFlash > 0.0) { c = uHot; al = uFlash*uFlash*(0.12 + 0.75*edge + 0.35*glow); }   // 判定瞬間：只剩發燙的外框，裡面交給特效
        gl_FragColor = vec4(c, al*uA*inside);
        #include <colorspace_fragment>
      }`,
      transparent: true, depthWrite: false, side: T.DoubleSide, toneMapped: false });
    const geom = VF.shapeGeo(f);
    const m = new T.Mesh(geom, mat); m.renderOrder = 0; flat.add(m);
    const add = (geo, mm) => { const x = new T.Mesh(geo, mm); flat.add(x); return x; };
    let deco = null;
    if (f.tint === 'share' && f.kind === 'circle') {
      deco = add(new T.PlaneGeometry(f.r * 2, f.r * 2), new T.MeshBasicMaterial({ map: this.texStack, transparent: true, depthWrite: false, opacity: 0.9, color: 0xffe2a0, toneMapped: false })); deco.position.z = 0.01;
    } else if (f.tint === 'line' && f.kind === 'rect') {
      const tex = this.texChev.clone(); tex.needsUpdate = true; tex.repeat.set(f.len / (f.w * 0.9), 1);
      const dg = new T.PlaneGeometry(f.len, f.w * 0.3); dg.translate(f.len / 2, 0, 0);
      deco = add(dg, new T.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false, opacity: 0.3, color: 0xe8fff4, toneMapped: false })); deco.position.z = 0.01; deco.userData.tex = tex;
    }
    g.position.y = 0.03 + (f.id % 9) * 0.004;
    g.userData = { mat, deco };
    this.scene.add(g);
    return g;
  }
  updateFx(obj, f, st, t, now) {
    if (AC.isCue(f)) { obj.userData.cue.set(Math.min(1, (t - f.t0) / (f.t1 - f.t0))); return; }
    const u = obj.userData, q = u.mat.uniforms;
    obj.position.x = f.x; obj.position.z = f.z;
    if (f.kind === 'cone' || f.kind === 'rect') obj.rotation.y = f.rot - PI / 2;
    q.uP.value = st.early ? 0 : Math.max(0, Math.min(1, (t - f.t0) / Math.max(0.05, f.t1 - f.t0)));
    q.uFlash.value = st.flash; q.uEarly.value = st.early ? 1 : 0;
    if (u.deco) {
      if (u.deco.userData.tex) u.deco.userData.tex.offset.x = -now * 0.0012; else u.deco.rotation.z = now * 0.0008;
      u.deco.material.opacity = st.flash > 0 ? 0.5 * st.flash : (u.deco.userData.tex ? 0.32 : 0.85);
    }
  }

  // ---------------------------------------------------------------- 特效
  addEffect(obj, dur, update) { this.scene.add(obj); this.effects.push({ obj, t: 0, dur, update }); }
  /** vfx.js 的特效：{ obj, update }。 */
  play(e, dur) { e.update(0); this.addEffect(e.obj, dur, e.update); }
  /** 從地面竄出的岩刺：在範圍內隨機取 n 個點。run：從 (f.x, f.z) 往外依序裂開。 */
  rocks(f, n, size, run) {
    const p = [], reach = f.len || f.r;
    for (let i = 0; i < n; i++) { const [x, z] = this.samplePoint(f), d = Math.hypot(x - f.x, z - f.z); p.push(run ? { x, z, s: size * (0.6 + Math.random() * 0.8), d: d / reach * 0.26, out: Math.atan2(x - f.x, z - f.z), tilt: 0.25 + Math.random() * 0.35 } : { x, z, s: size * (0.6 + Math.random() * 0.8) }); }
    this.play(VF.spikes(this.spires.geometry, this.rockMat, p, 10), run ? 1.35 : 1.1);
  }
  /** 飛翎雨：羽毛斜插在地上，0.8 秒後消失。 */
  featherStuck(f) {
    const g = new T.Group(), mt = new T.MeshBasicMaterial({ map: this.texFeather, color: 0x8fc4ff, transparent: true, depthWrite: false, side: T.DoubleSide, toneMapped: false }), geo = new T.PlaneGeometry(1.5, 3.2); geo.translate(0, 1.3, 0);
    for (const ry of [0, PI / 2]) { const m = new T.Mesh(geo, mt); m.rotation.y = ry; g.add(m); }
    const spin = Math.random() * PI * 2; g.rotation.set(0.42, spin, 0, 'YXZ'); g.renderOrder = 3;
    this.addEffect(g, 1.0, (k) => { const u = Math.min(1, k / 0.07); g.position.set(f.x - Math.sin(spin) * (1 - u) * 3.2, (1 - u) * 7 - 0.25, f.z - Math.cos(spin) * (1 - u) * 3.2); mt.opacity = 1 - ss(k, 0.72, 1); });
    this.shockRing(f.x, f.z, f.r * 0.3, f.r * 1.2, 0xc8ffe0, 0.16, 0.45);
  }
  shockRing(x, z, r0, r1, color, y, dur) {
    const thin = r1 > 6;   // 大圈用細環，才不會整片發白蓋住地面
    const m = new T.Mesh(thin ? this.ringThin : this.ringGeo, new T.MeshBasicMaterial({ color, transparent: true, blending: T.AdditiveBlending, depthWrite: false, side: T.DoubleSide }));
    m.rotation.x = -PI / 2; m.position.set(x, y || 0.15, z);
    this.addEffect(m, dur || 0.55, (k) => { const r = r0 + (r1 - r0) * (1 - Math.pow(1 - k, 2)); m.scale.set(r, r, 1); m.material.opacity = 1 - k; });
  }
  /** 在預警範圍內取隨機點。 */
  samplePoint(f) {
    if (f.kind === 'circle') { const a = Math.random() * PI * 2, r = Math.sqrt(Math.random()) * f.r; return [f.x + Math.cos(a) * r, f.z + Math.sin(a) * r]; }
    if (f.kind === 'ring') { const a = Math.random() * PI * 2, r = f.inner + Math.random() * (f.r - f.inner); return [f.x + Math.cos(a) * r, f.z + Math.sin(a) * r]; }
    if (f.kind === 'cone') { const a = f.rot + (Math.random() * 2 - 1) * f.half, r = Math.sqrt(Math.random()) * f.len; return [f.x + Math.sin(a) * r, f.z + Math.cos(a) * r]; }
    const l = Math.random() * f.len, s = (Math.random() - 0.5) * f.w, fx = Math.sin(f.rot), fz = Math.cos(f.rot);
    return [f.x + fx * l + fz * s, f.z + fz * l - fx * s];
  }
  burst(f, me) {
    if (AC.isCue(f)) return;
    const L = f.label || '';
    const area = f.kind === 'circle' ? PI * f.r * f.r : f.kind === 'ring' ? PI * (f.r * f.r - f.inner * f.inner) : f.kind === 'cone' ? f.half * f.len * f.len : f.len * f.w;
    const n = Math.min(220, 18 + area * 0.5);
    const gold = /激光/.test(L), beam = !gold && RE.beam.test(L), el = gold ? 'gold' : beam ? 'beam' : /以太球/.test(L) ? 'gale' : elementOf(f), fire = el === 'fire', wind = el === 'wind', rain = RE.rain.test(L);
    const col = new T.Color(fire ? 0xff7a2a : wind ? 0xbff6ff : rain ? 0xbfe4ff : el === 'earth' ? 0xc8702c : gold ? 0xffc83c : beam ? 0x7fe6ff : el === 'gale' ? 0x5cf0b0 : (TINT[f.tint] || TINT.danger));
    const col2 = new T.Color(fire ? 0xffd27a : el === 'earth' ? 0x8a6a4c : 0xffffff);
    for (let i = 0; i < n; i++) {
      const [x, z] = this.samplePoint(f);
      const c = Math.random() < 0.3 ? col2 : col;
      if (wind) {
        const dx = x - f.x, dz = z - f.z, d = Math.hypot(dx, dz) || 1;
        this.sparks.spawn(x, 0.3 + Math.random() * 1.5, z, -dz / d * 6 + dx / d * 2, 2 + Math.random() * 3, dx / d * 6 + dz / d * 2, 0.6 + Math.random() * 0.5, c, 0, 0.3);
      } else {
        this.sparks.spawn(x, 0.2, z, (Math.random() - 0.5) * 2, 3 + Math.random() * (fire ? 9 : 5), (Math.random() - 0.5) * 2, 0.6 + Math.random() * 0.6, c, fire ? 4 : 9, 0.6);
      }
    }
    for (let i = 0; i < Math.min(24, n / 6); i++) {
      const [x, z] = this.samplePoint(f);
      this.glows.spawn(x, 0.6 + Math.random(), z, 0, fire ? 2.5 : 1.2, 0, 0.5 + Math.random() * 0.4, col, 0, 0.5);
    }
    if (f.kind === 'cone' && fire) { const s = VF.scorch(f, el); s.obj.visible = false; this.play({ obj: s.obj, update: (k) => { const q = (k * 1.95 - 0.45) / 1.5; s.obj.visible = q > 0; s.update(Math.max(0, q)); } }, 1.95); }      // 烈焰焚燒：火掃過之後地面才燒起來
    else this.play(VF.scorch(f, el), fire || el === 'earth' ? 1.5 : 0.9);
    if (f.kind === 'circle') {
      const big = Math.min(1, f.r / 6);
      if (/落地衝擊/.test(L)) {      // 爆破岩石落地：周圍冒出銀白色的尖晶
        const p = []; for (let i = 0; i < 7; i++) { const an = (i + Math.random() * 0.5) / 7 * PI * 2; p.push({ x: f.x + Math.cos(an) * 1.5, z: f.z + Math.sin(an) * 1.5, s: 0.13 + Math.random() * 0.09, d: 0, out: Math.atan2(Math.cos(an), Math.sin(an)), tilt: 0.55 + Math.random() * 0.25 }); }
        this.play(VF.spikes(this.spires.geometry, this.iceMat, p, 10, 0.08, 0.6), 1.3);
      } else if (el === 'earth') this.rocks(f, Math.round(5 + f.r * 1.5), 0.12 + 0.1 * big);
      else if (rain) this.featherStuck(f);
      else if (/地火|Eruption/.test(L)) this.play(VF.column('fire', f.x, f.z, f.r * 0.8, f.r * 1.2, 0.55), 1.0);
      else this.play(VF.column(el, f.x, f.z, f.r * (fire ? 0.82 : 0.9), fire ? 4 + f.r * 0.9 : wind ? 2.6 + f.r * 0.45 : 5), fire ? 1.0 : 0.8);
      if (!rain) this.shockRing(f.x, f.z, f.r * 0.3, f.r * 1.15, fire ? 0xffa060 : wind ? 0xd8fbff : col.getHex());
    } else if (f.kind === 'rect') {
      if (RE.cross.test(L)) this.play(VF.lance(f, 'fire', 0, 0.8), 1.2);      // 十字火焰：貼地的燒痕，火苗不高
      else if (fire) { this.play(VF.lance(f, 'fire', 1.2, 0.62), 1.0); this.play(VF.lance(f, 'fire', 0, 1), 1.3); }      // 俯衝經過的路徑
      else if (wind || f.tint === 'line') this.play(VF.lance(f, 'gale'), 0.7);
      else if (el === 'earth') { this.rocks(f, Math.round(f.len * 0.9), 0.19, true); this.play(VF.lance(f, 'earth', 0, 0.8), 1.0); }
      else if (gold) { this.play(VF.lance(f, 'gold', 1.6, 1), 0.95); this.play(VF.lance(f, 'gold', 0.2, 1), 1.0); }      // 魔科學激光：整條金黃色大爆炸
      else { this.play(VF.lance(f, 'beam', 2.6, 0.8), 0.75); this.play(VF.lance(f, 'beam', 0.2, 1), 0.7); }
    } else if (f.kind === 'ring') { this.shockRing(f.x, f.z, f.inner, f.r, 0xd8fbff, 0.2, 0.7); if (wind) this.play(VF.wave('gale', f.x, f.z, f.inner, f.r, 3), 0.75); }
    else if (f.kind === 'cone') {
      if (el === 'earth') this.rocks(f, 16, 0.24, true);
      else this.play(fire ? VF.breath(f, 'fire', 4.6, 3.6, 1.6, 0.6) : wind ? VF.breath(f, 'gale', 4.2, 1.0, 0.8) : VF.breath(f, 'beam', 6.4, 2.8, 0.8), fire ? 1.6 : 0.8);
    }
    // 震動：只有大範圍、而且判定點就在你附近時才震（避免畫面常常在晃）
    const cx = f.kind === 'circle' || f.kind === 'ring' ? f.x : f.x + Math.sin(f.rot) * f.len / 2;
    const cz = f.kind === 'circle' || f.kind === 'ring' ? f.z : f.z + Math.cos(f.rot) * f.len / 2;
    const reach = (f.kind === 'circle' || f.kind === 'ring' ? f.r : f.len / 2) + 3;
    const d = Math.hypot(me.pos.x - cx, me.pos.z - cz);
    if (area > 60 && d < reach) this.shake = Math.max(this.shake, Math.min(0.22, area / 2000));
  }

  resetTransient(sim) {
    this.sparks.clear(); this.glows.clear(); this.feathers.clear();
    for (const e of this.effects) { this.scene.remove(e.obj); disposeTree(e.obj); }
    this.effects = [];
    for (const [, tn] of this.tornados) { this.scene.remove(tn.group); disposeTree(tn.group); }
    this.tornados.clear();
    this.bursted = new Set(sim.fx.filter((f) => sim.t >= f.t1).map((f) => f.id));
    this.screenSeen = new WeakSet(sim.screenFx);
    for (const ob of this.charObjs) { ob.kbRef = null; ob.deadT = -1; ob.fallY = 0; ob.spin = 0; ob.walkSm = 0; ob.gcd = 1e9; }
    if (this.shrinkObj) this.shrinkObj.visible = false;
    this.shake = 0; this.flash = 0;
    for (const info of this.actorObjs.values()) { info.acts = info.pose.acts = {}; info.cued = {}; info.landT = -99; }
  }

  tornado(f, t) {
    const key = Math.round(f.x) + ',' + Math.round(f.z);
    let tn = this.tornados.get(key);
    if (!tn) {
      const fn = VF.funnel(f.x, f.z, 4.6, 11);
      this.scene.add(fn.group);
      tn = { fn, group: fn.group, last: t, born: t };
      this.tornados.set(key, tn);
    }
    tn.last = t;
  }

  /** 效能資訊：上一幀的繪圖呼叫、三角形、畫布像素、像素比、顯示卡名稱。 */
  perfInfo() {
    const r = this.renderer, gl = r.getContext(), info = r.info.render, sz = r.getDrawingBufferSize(new T.Vector2());
    if (this.gpuName === undefined) {
      const ext = gl.getExtension('WEBGL_debug_renderer_info');
      this.gpuName = ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER);
    }
    return { calls: info.calls, tris: info.triangles, w: sz.x, h: sz.y, pr: r.getPixelRatio(), gpu: this.gpuName, quality: this.quality };
  }
  /** 點擊選取：3D 射線打到的 Boss（{ actor }）或隊友（{ slot }），沒有就 null。 */
  pick(clientX, clientY, sim) {
    const r = this.canvas.getBoundingClientRect();
    const v = new T.Vector2((clientX - r.left) / r.width * 2 - 1, -((clientY - r.top) / r.height) * 2 + 1);
    const ray = this.raycaster || (this.raycaster = new T.Raycaster());
    ray.setFromCamera(v, this.camera);
    const targets = [], owner = new Map();
    for (const [a, info] of this.actorObjs) if (a.visible && !a.dead) { targets.push(info.m.group); owner.set(info.m.group, { actor: a }); }
    sim.chars.forEach((c, i) => { const g = this.charObjs[i].m.group; if (g.visible) { targets.push(g); owner.set(g, { slot: c.slot }); } });
    for (const h of ray.intersectObjects(targets, true)) {
      if (!h.object.isMesh || !h.object.visible) continue;
      let ob = h.object;
      while (ob && !owner.has(ob)) ob = ob.parent;
      if (ob) return owner.get(ob);
    }
    return null;
  }
  /** 目標圈：Boss 跟著位置與面向（前方箭頭），隊友腳下綠圈。 */
  updateTargetRings(sim, o, tsec) {
    const IP = (e) => ipos(e, o.alpha);
    const b = o.btarget === null ? null : U.bossList(sim).find((a) => a.id === o.btarget);
    this.tRingBoss.visible = !!b;
    if (b) {
      const p = IP(b), k = U.hitboxR(sim, b) * 256 / IC.RING_R;
      this.tRingBoss.position.set(p.x, 0, p.z); this.tRingBoss.rotation.y = irot(b, o.alpha); this.tRingBoss.scale.set(k, 1, k);
    }
    const c = o.atarget === null ? null : sim.chars[o.atarget];
    this.tRingAlly.visible = !!c && (!o.solo || c.slot === sim.playerSlot);
    if (this.tRingAlly.visible) {
      const p = IP(c), k = (1.05 + 0.06 * Math.sin(tsec * 5)) * 256 / IC.RING_R;
      this.tRingAlly.position.set(p.x, 0, p.z); this.tRingAlly.scale.set(k, 1, k);
    }
  }

  // ---------------------------------------------------------------- 鏡頭
  resize() {
    const r = this.canvas.getBoundingClientRect();
    const w = Math.max(1, Math.round(r.width)), h = Math.max(1, Math.round(r.height));
    this.renderer.setSize(w, h, false);
    const s = this.renderer.getDrawingBufferSize(new T.Vector2()); this.post.resize(s.x, s.y, 4, this.Q.bloom);
    this.camera.aspect = w / h;
    this.camera.updateProjectionMatrix();
  }
  get yaw() { return this.cam.yaw; }
  setLimits(o) {
    Object.assign(this.limits, o);
    const L = this.limits;
    this.camera.fov = L.fov;
    this.camera.updateProjectionMatrix();
    this.cam.dist = Math.max(MIN_DIST, Math.min(L.maxDist, this.cam.dist));
    this.cam.pitch = Math.max(MIN_PITCH, Math.min(L.maxPitchDeg * PI / 180, this.cam.pitch));
  }
  orbit(dYaw, dPitch) {
    this.cam.yaw += dYaw;
    this.cam.pitch = Math.max(MIN_PITCH, Math.min(this.limits.maxPitchDeg * PI / 180, this.cam.pitch + dPitch));
  }
  zoom(sign) {
    this.cam.dist = Math.max(MIN_DIST, Math.min(this.limits.maxDist, this.cam.dist * (1 + sign * 0.08)));
  }

  setGuide(marker, g, sim, now) {
    if (!g) { marker.visible = false; return; }
    const alpha = marker.userData.alpha;
    marker.visible = true;
    marker.position.set(g.spot.x, 0, g.spot.z);
    const s = 1 + Math.sin(now * 0.006) * 0.08;
    marker.userData.ring.scale.set(s, s, 1);
    const text = alpha < 1 ? '下一步：' + g.title : '建議站位';   // 不放倒數（倒數在畫面下方），避免每 0.1 秒重建貼圖
    if (marker.userData.labText !== text) {
      if (marker.userData.lab) { marker.remove(marker.userData.lab); disposeSprite(marker.userData.lab); }
      const l = textSprite(text, { fg: '#fff3a0', size: 34 }); l.position.y = 5.5; marker.add(l);
      marker.userData.lab = l; marker.userData.labText = text;
    }
  }

  /** 隊友名牌：遠近大小固定、互相避開。最多往上疊兩層；再擠就縮小留在本人頭上，才看得出是誰的。 */
  placeLabels() {
    const BASE_Y = 2.45, REF_DIST = 19, TRIES = 4;
    const world = new T.Vector3(), scr = new T.Vector3(), placed = [];
    const labs = this.charObjs.filter((ob) => ob.m.group.visible && ob.lab.visible).map((ob) => {
      ob.lab.position.y = BASE_Y; ob.lab.getWorldPosition(world);
      return { spr: ob.lab, dist: world.distanceTo(this.camera.position), x: world.x, y: world.y, z: world.z };
    }).sort((p, q) => p.dist - q.dist);
    const tilt = Math.max(0.35, Math.cos(this.cam.pitch));   // 俯視時往上移同樣距離，畫面上位移比較小
    for (const L of labs) {
      const base = L.spr.userData.base, k = Math.min(1, L.dist / REF_DIST);
      const w = base.x * k / L.dist, h = base.y * k / L.dist;
      let lift = 0, free = false;
      for (let n = 0; n < TRIES && !free; n++) {
        scr.set(L.x, L.y + lift, L.z).project(this.camera);
        free = !placed.some((b) => Math.abs(b.x - scr.x) < b.w + w && Math.abs(b.y - scr.y) < (b.h + h) * 1.18);
        if (free) placed.push({ x: scr.x, y: scr.y, w, h }); else lift += base.y * k * 0.63 / tilt;
      }
      L.spr.scale.copy(base).multiplyScalar(free ? k : k * 0.55);
      L.spr.position.y = BASE_Y + (free ? lift : -0.25);
    }
  }

  // ---------------------------------------------------------------- 準備畫面
  /** 準備畫面的背景：場景裡只留環境與一隻 Boss（待機、偶爾蓄力出招），鏡頭緩慢擺動。o：{ pid, look, now }。 */
  renderCine(o) {
    const now = o.now, dt = Math.max(0, Math.min(0.1, (now - this.last) / 1000)); this.last = now;
    const tsec = now / 1000; VF.TIME.value = tsec % 600;
    if (o.pid !== this.themeId) this.applyTheme(o.pid);
    if (!this.cine) this.cine = { look: null, infos: [], hidden: null };
    const ci = this.cine;
    const S = CINE[o.look], parts = S.parts || [[o.look, 0, 0, 0]];
    if (ci.look !== o.look) {
      for (const f of ci.infos) { this.scene.remove(f.m.group); disposeTree(f.m.group); }
      ci.look = o.look; ci.t0 = tsec;
      ci.infos = parts.map(([look, x, z, rot]) => { const f = this.makeActor({ look, name: look, tint: '#e0b25a', blue: false }); f.label.visible = false; f.m.group.position.set(x, 0, z); f.m.group.rotation.y = rot; return f; });
    }
    const gs = ci.infos.map((f) => f.m.group);
    if (!ci.hidden) { this.sparks.clear(); this.glows.clear(); this.feathers.clear(); ci.hidden = []; }
    for (const ob of this.scene.children) if (ob.visible && !gs.includes(ob) && !this.envObjs.has(ob)) { ob.visible = false; ci.hidden.push(ob); }
    for (const g of gs) g.visible = true;
    this.wmGroup.visible = false; this.wall.visible = false;
    if (this.belowMat.map) this.belowMat.map.offset.set(tsec * 0.004, tsec * 0.002);
    this.lava.userData.u.uT.value = tsec; this.motes.userData.u.uT.value = tsec; this.motes.userData.u.uPx.value = this.renderer.domElement.height;
    // 每 10 秒做一次出招動作（好幾隻時錯開）
    this.fireLight.intensity = 0;
    parts.forEach(([look, x, z], i) => {
      const info = ci.infos[i], lead = 5.5 + i * 1.6, from = ci.t0 + lead + Math.floor(Math.max(0, tsec - ci.t0 - lead) / 10) * 10;
      AC.update(info.acts, [{ style: CINE_ACT[look], t0: from, t1: from + 2.4 }], tsec, dt);
      const pose = this.poseOf(info, { look, pos: { x: 0, z: 0 } }, false, dt, dt, tsec);
      MD['animate' + CINE[look].anim](info.m, pose);
      if (look !== 'ifrit') return;
      const fc = new T.Color(info.m.flameCol), v = new T.Vector3();
      for (const e of info.m.emit) if (Math.random() < 0.4) { e.getWorldPosition(v); this.sparks.spawn(v.x + (Math.random() - 0.5) * 0.5, v.y, v.z + (Math.random() - 0.5) * 0.5, (Math.random() - 0.5) * 0.6, 2.2 + Math.random() * 1.5, (Math.random() - 0.5) * 0.6, 0.45 + Math.random() * 0.3, fc, -1, 0.8); }
      this.fireLight.position.set(x, 4, z + 3); this.fireLight.intensity = 9 + Math.sin(tsec * 11) * 2;
    });
    this.sparks.update(dt); this.glows.update(dt); this.feathers.update(dt);
    const yaw = S.yaw + 0.16 * Math.sin(tsec * 0.13), d = S.dist * (45 / this.limits.fov);
    this.camera.position.set(Math.sin(yaw) * d, S.y - 1.2 + 0.25 * Math.sin(tsec * 0.17), Math.cos(yaw) * d);
    this.camera.lookAt(0, S.y, 0);
    const w = this.canvas.clientWidth, h = this.canvas.clientHeight;
    this.camera.setViewOffset(w, h, -0.19 * w, 0.17 * h, w, h);   // Boss 放在右上，左邊與下半留給文字和選項
    this.sky.position.copy(this.camera.position);
    this.camera.updateMatrixWorld();
    this.post.render(this.scene, this.camera);
  }
  /** 離開準備畫面：把藏起來的東西還原。 */
  endCine() {
    for (const ob of this.cine.hidden) ob.visible = true;
    this.cine.hidden = null; for (const f of this.cine.infos) f.m.group.visible = false; this.wmGroup.visible = true; this.wall.visible = true;
    this.sparks.clear(); this.glows.clear(); this.feathers.clear();
    this.camera.clearViewOffset(); this.lift = 0;
  }

  // ---------------------------------------------------------------- 每幀
  /** o.lift：下方被選單蓋住的高度（像素），畫面往上移，角色才會在露出來的範圍正中央。 */
  render(sim, o) {
    if (this.cine && this.cine.hidden) this.endCine();
    if (o.lift !== this.lift) {
      this.lift = o.lift;
      const w = this.canvas.clientWidth, h = this.canvas.clientHeight;
      if (o.lift > 0) this.camera.setViewOffset(w, h, 0, o.lift / 2, w, h); else this.camera.clearViewOffset();
    }
    const now = o.now;
    const dt = Math.max(0, Math.min(0.1, (now - this.last) / 1000)); this.last = now;
    const tsec = now / 1000; VF.TIME.value = tsec % 600;
    if (o.pid !== this.themeId) this.applyTheme(o.pid);
    if (o.wm.ver !== this.wmVer) { this.setWaymarks(o.wm.list); this.wmVer = o.wm.ver; }
    if (sim !== this.sim) { this.sim = sim; this.lastSimT = sim.t; this.resetTransient(sim); }
    const t = sim.t, dts = Math.max(0, Math.min(0.1, t - this.lastSimT)); this.lastSimT = t;
    // 模擬一秒 60 步、螢幕可能 144Hz：有些幀不會推進模擬。「最近 0.12 秒內有推進」就當作在跑，動作才不會一頓一頓
    if (dts > 0) this.lastAdvance = now;
    const running = now - (this.lastAdvance || 0) < 120;
    const solo = o.solo, me = sim.pc;
    const IP = (e) => ipos(e, o.alpha);
    const mp = IP(me);

    // 環境動畫
    if (this.belowMat.map) this.belowMat.map.offset.set(tsec * 0.004, tsec * 0.002);
    this.lava.userData.u.uT.value = tsec; this.motes.userData.u.uT.value = tsec; this.motes.userData.u.uPx.value = this.renderer.domElement.height;

    // 隊員
    const marksOn = new Map();
    for (const m of sim.activeMarks()) { if (!marksOn.has(m.slot)) marksOn.set(m.slot, []); marksOn.get(m.slot).push(m); }
    sim.chars.forEach((c, i) => {
      const ob = this.charObjs[i], g = ob.m.group;
      const show = !solo || c.slot === sim.playerSlot;
      g.visible = show;
      if (!show) { ob.blob.visible = false; ob.castRing.visible = false; ob.raiseMark.visible = false; return; }
      if (c.kb !== ob.kbRef) { ob.kbRef = c.kb; if (c.kb) { ob.kbT0 = t; ob.kbDur = Math.max(0.1, c.kb.until - t); } }
      let y = 0;
      if (c.kb || (t - ob.kbT0 < ob.kbDur && ob.kbRef === null && ob.kbT0 > 0)) {
        const s = Math.max(0, Math.min(1, (t - ob.kbT0) / ob.kbDur));
        y = 4 * (c.alive ? 1.0 : 2.6) * s * (1 - s);
      }
      if (c.fell) { ob.fallY -= dt * 14; y += ob.fallY; }
      ob.lift += ((c.alive && sim.statusesOf(c).some((s) => s.id === 'lifted') ? 2.4 : 0) - ob.lift) * Math.min(1, dt * (c.alive ? 3 : 7)); y += ob.lift;   // 狂暴處決：被抓到半空
      const ip = IP(c);
      g.position.set(ip.x, y, ip.z);
      ob.blob.visible = !this.Q.shadows && !c.fell;
      ob.blob.position.set(ip.x, 0.02, ip.z);
      const bs = 0.6 / (1 + Math.max(0, y) * 0.25); ob.blob.scale.set(bs, bs, 1);
      MD.setCharacterDead(ob.m, !c.alive);
      if (c.alive) {
        ob.deadT = -1;
        g.rotation.set(0, irot(c, o.alpha), 0);
        ob.walkSm += ((running ? c.walk : 0) - ob.walkSm) * Math.min(1, dt * 12);
      } else {
        if (ob.deadT < 0) ob.deadT = tsec;
        const k = Math.min(1, (tsec - ob.deadT) / 0.35);
        if (c.kb) ob.spin += dt * 9;
        g.rotation.set(-PI / 2 * k, c.rot, ob.spin);
        g.position.y += 0.18 * k;
      }
      // 每次按下技能（公共冷卻重新開始）就揮一下
      const swing = c.alive && !c.cast && c.gcdUntil > ob.gcd + 0.5 && c.gcdUntil > t; ob.gcd = c.gcdUntil;
      MD.animateCharacter(ob.m, { t: tsec, dt, walk: c.alive ? ob.walkSm : 0, casting: c.alive && !!c.cast, raising: c.alive && !!c.cast && c.cast.id === 'raise', swing, dead: !c.alive, air: y > 0.1 ? 1 : 0 });
      const k = c.alive ? c.cast : null;
      ob.castRing.visible = !!k;
      if (k) {
        const p = Math.max(0, Math.min(1, (t - k.t0) / (k.t1 - k.t0))), sc = 0.55 + 0.45 * p;
        ob.castRing.position.set(ip.x, 0.06, ip.z); ob.castRing.scale.set(sc, sc, 1);
        ob.castRing.material.color.setHex(k.id === 'raise' ? 0xffd866 : 0x7fc4ff);
        ob.castRing.material.opacity = 0.45 + 0.4 * Math.abs(Math.sin(tsec * 5));
      }
      ob.raiseMark.visible = !c.alive && !!c.raise;
      if (ob.raiseMark.visible) ob.raiseMark.position.set(ip.x, 1.4 + Math.sin(tsec * 3) * 0.08, ip.z);
      ob.ring.visible = c.slot === sim.playerSlot && c.alive;
      if (ob.ring.visible) { const s = 1 + Math.sin(tsec * 4) * 0.06; ob.ring.scale.set(s, s, 1); }
      ob.lab.visible = c.alive && c.slot !== sim.playerSlot;   // 跟 FF14 預設一樣不顯示自己的名牌（鏡頭拉近時才不會擋到 Boss）
      const ms = c.alive ? (marksOn.get(c.slot) || []) : [];
      let my = 3.3;
      for (const k of MARK_TYPES) {
        const sp = ob.markers[k], m = ms.find((x) => x.type === k);
        sp.visible = !!m;
        if (!m) continue;
        const age = t - m.t0, pop = age < 0.25 ? 0.6 + age / 0.25 * 0.6 : age < 0.4 ? 1.2 - (age - 0.25) / 0.15 * 0.2 : 1;
        sp.scale.set(1.25 * pop, 1.25 * pop, 1);
        sp.position.y = my + Math.sin(tsec * 3) * 0.08; my += 1.2;
      }
      // 狀態光效
      if (c.alive && dts > 0) {
        for (const s of sim.statusesOf(c)) {
          if (s.id === 'searing' && Math.random() < 0.7) { const a = Math.random() * PI * 2; this.sparks.spawn(c.pos.x + Math.cos(a) * 0.7, 0.3 + Math.random() * 1.6, c.pos.z + Math.sin(a) * 0.7, 0, 1.8, 0, 0.6, new T.Color(0xff7a2a), -1, 0.8); }
          else if (s.id === 'lifted') { const a = Math.random() * PI * 2; this.sparks.spawn(c.pos.x + Math.cos(a) * 0.9, 1.6 + Math.random() * 2.6, c.pos.z + Math.sin(a) * 0.9, -Math.cos(a), 0.4, -Math.sin(a), 0.5, new T.Color(0xb06bff), 0, 1); }
          else if (s.id === 'curse' && Math.random() < 0.6) { const a = Math.random() * PI * 2; this.sparks.spawn(c.pos.x + Math.cos(a) * 0.6, 0.2 + Math.random() * 1.8, c.pos.z + Math.sin(a) * 0.6, 0, 1.5, 0, 0.7, new T.Color(0xc05aff), -1, 0.8); }
          else if (s.id === 'sprint' && c.walk > 1 && Math.random() < 0.9) {   // 衝刺：腳下往後飄的風
            const fx = Math.sin(c.rot), fz = Math.cos(c.rot), sd = (Math.random() - 0.5) * 0.8;
            this.sparks.spawn(c.pos.x - fx * 0.4 + fz * sd, 0.15 + Math.random() * 0.9, c.pos.z - fz * 0.4 - fx * sd, -fx * 5, 0.4, -fz * 5, 0.35, new T.Color(0x9fe4ff), 0, 3);
          } else if (s.id === 'thermal' && Math.random() < 0.08 * s.stacks) { const a = Math.random() * PI * 2; this.sparks.spawn(c.pos.x + Math.cos(a) * 0.5, 2.2, c.pos.z + Math.sin(a) * 0.5, 0, -0.6, 0, 1.0, new T.Color(0x9fd8ff), 0, 1); }
        }
      }
    });

    // 敵人與場上實體
    const seen = new Set();
    let fireOn = null;
    for (const a of sim.actors) {
      if (a.dead) continue;
      seen.add(a);
      let info = this.actorObjs.get(a);
      if (!info) { info = this.makeActor(a); info.px = a.pos.x; info.pz = a.pos.z; this.actorObjs.set(a, info); }
      const m = info.m, g = m.group, boss = BOSSES.has(a.look);
      if (boss) AC.update(info.acts, AC.of(sim, a), t, dt);
      // 出現與消失：迦樓羅往上飛走、從天上降下；俯衝到對面的伊弗利特直接不見；其他淡入淡出
      const dashed = AC.get(info.acts, 'dash');
      if (info.was !== a.visible) {
        const cut = !boss || dts <= 0 || (!a.visible && dashed.a >= 0 && Math.abs(dashed.rel) < 0.6);
        info.flip = cut || (info.was === null && !a.visible) ? -9 : tsec;
        if (!a.visible && cut && boss && dts > 0) { this.play(VF.column('fire', info.out.x, info.out.z, 3, 8), 0.8); this.shockRing(info.out.x, info.out.z, 1, 5, 0xffa060); }
        info.was = a.visible;
      }
      const fk = Math.min(1, (tsec - info.flip) / 0.4), gone = a.visible ? 1 - fk : fk;   // gone：0＝完全出現、1＝完全消失
      g.visible = a.visible || gone < 1;
      const ap = a.visible ? IP(a) : info.out;
      if (a.visible) { info.out.x = ap.x; info.out.z = ap.z; }
      // 跳到空中（泰坦）：往上飛出畫面，地上的影子跟著變化
      const ly = (a.lift ? a.lift * a.lift * 40 : 0) + (FLYERS.has(a.look) ? gone * gone * 17 : 0);
      g.position.set(ap.x, ly, ap.z);
      // 轉身要花時間（最快每秒 9 弧度）；瞬移或重新出現時直接朝向新方向
      const yaw = irot(a, o.alpha), turn = U.angDiff(yaw, info.yaw);
      info.yaw = info.shown ? info.yaw + Math.sign(turn) * Math.min(Math.abs(turn), Math.max(Math.abs(turn) * 8, 0.6) * dts, 9 * dts) : yaw;
      info.shown = a.visible;
      g.rotation.y = info.yaw;
      info.blob.position.y = 0.02 - ly;
      if (a.look === 'titan') {
        const k = 1 + (a.lift || 0) * 0.8; info.blob.scale.set(BLOB_R.titan * k, BLOB_R.titan * k, 1); info.blob.material.opacity = 0.5 * (1 - (a.lift || 0) * 0.6);
        if (info.prevLift > 0.02 && !a.lift && dts > 0) { this.landing(ap.x, ap.z); info.landT = t; }
        info.prevLift = a.lift || 0;
      }
      if (!g.visible) continue;
      if (info.label) info.label.scale.copy(info.label.userData.base).multiplyScalar(Math.min(1, this.camera.position.distanceTo(g.position) / 19));   // 離鏡頭近時名牌不要放大
      if (info.bar) {
        const hp = Math.max(0, Math.min(1, a.hp)), on = hp > 0.001 && hp < 0.999, [bg, fill] = info.bar;
        bg.visible = on; fill.visible = on;
        if (on) { fill.scale.set(1.6 * hp, 0.11, 1); fill.center.x = 0.5 / hp; }   // 中心點往右移，血條靠左縮短
      }
      const plain = AC.get(info.acts, 'cast'), pose = this.poseOf(info, a, plain.a >= 0 && plain.rel < 0, dt, dts, tsec);
      pose.beat = FLYERS.has(a.look) && gone > 0 && gone < 1 ? Math.sin(gone * PI) : 0;
      // 不能選取的 Boss、擋在鏡頭與自己之間的 Boss：網點淡出
      const ghost = a.look === 'ifrit_clone' ? 0.72 : a.targetable === false && MAIN_BOSS.has(a.look) ? 0.45 : 1;
      if (m.fades) {
        const block = !!OCCLUDE_R[a.look] && this.occludes(ap, OCCLUDE_R[a.look], sim), want = ghost * (block ? 0.4 : 1);
        if (info.label) info.label.visible = !block && gone < 0.5;
        info.fade += (want - info.fade) * Math.min(1, dt * 8);
        const fade = info.fade * (1 - gone); MD.setFade(m, fade > 0.985 ? 1 : fade);
      }
      if (m.kind === 'garuda') MD.animateGaruda(m, pose);
      else if (m.kind === 'ifrit') {
        MD.animateIfrit(m, pose);
        if (a.look === 'ifrit' && a.visible) fireOn = a;
        if (this.cue(info, 'howl', -0.42)) this.roarFx(m, info.yaw, a, sim);
        if (dts > 0 || Math.random() < 0.3) {
          const fc = new T.Color(m.flameCol);
          for (const e of m.emit) {
            if (Math.random() > 0.55 + 0.45 * m.fire) continue;
            const v = new T.Vector3(); e.getWorldPosition(v);
            for (let q = 0; q < 1 + 2 * m.fire; q++) this.sparks.spawn(v.x + (Math.random() - 0.5) * 0.5, v.y, v.z + (Math.random() - 0.5) * 0.5, (Math.random() - 0.5) * 0.6, 2.2 + Math.random() * 1.5, (Math.random() - 0.5) * 0.6, 0.45 + Math.random() * 0.3, fc, -1, 0.8);
          }
        }
      } else if (m.kind === 'titan') {
        // 怒震：每 1.1 秒跺一次地，左右腳輪流
        const tum = AC.get(info.acts, 'stomp'), beat = (t - tum.t0 - 0.3) / 1.1, count = Math.round((tum.D - 0.3) / 1.1), on = tum.a >= 0 && beat < count - 0.6, u = ((beat % 1) + 1) % 1, idx = Math.floor(beat);
        pose.stomp = on ? (beat < 0 ? ss(tum.a, 0, 0.18) * (1 - ss(tum.a, 0.22, 0.3)) : ss(u, 0.3, 0.75) * (1 - ss(u, 0.88, 1))) : 0; pose.stompSide = idx % 2 ? 1 : -1; pose.thud = tum.a >= 0.3 && beat < count ? 1 - ss(u, 0, 0.3) : 0;
        pose.land = t - info.landT < 1 ? ss(t - info.landT, 0, 0.07) * (1 - ss(t - info.landT, 0.5, 0.95)) : 0;
        MD.animateTitan(m, pose);
        if (tum.a >= 0.3 && beat < count && idx !== info.stomps) {
          info.stomps = idx;
          if (dts > 0) { const side = idx % 2 ? -1 : 1, fx = ap.x + Math.cos(info.yaw) * 1.6 * side, fz = ap.z - Math.sin(info.yaw) * 1.6 * side; this.shockRing(fx, fz, 1, 7, 0xe8c48a, 0.2, 0.5); for (let i = 0; i < 12; i++) { const an = Math.random() * PI * 2; this.glows.spawn(fx + Math.cos(an) * 1.4, 0.4, fz + Math.sin(an) * 1.4, Math.cos(an) * 5, 1.2, Math.sin(an) * 5, 0.7, new T.Color(0x9a7048), 0, 0.5); } }
        }
      } else if (m.kind === 'bomb') {
        const k = a.hp;
        m.mat.emissiveIntensity = 1.4 + k * (2.2 + Math.sin(tsec * (5 + 10 * k)) * 1.4);
        m.float.scale.setScalar(1 + k * 0.05 * Math.sin(tsec * 14));
        m.float.rotation.y = tsec * 0.25;
        if (k > 0 && dts > 0 && Math.random() < 0.3) this.sparks.spawn(a.pos.x + (Math.random() - 0.5) * 1.4, 1.2 + Math.random(), a.pos.z + (Math.random() - 0.5) * 1.4, 0, 1.6, 0, 0.5, new T.Color(0xff8a3a), -0.5, 0.8);
      } else if (m.kind === 'gaol') {
        m.halo.material.opacity = 0.25 + 0.1 * Math.sin(tsec * 3);
      } else if (m.kind === 'spiny') { m.float.position.y = 1.4 + Math.sin(tsec * 2.5) * 0.18; m.float.rotation.y = tsec * 0.8; }
      else if (m.kind === 'plume') {
        m.float.position.y = 1.3 + Math.sin(tsec * 2 + a.pos.x) * 0.2; m.float.rotation.y = tsec * 1.4;
        m.mat.opacity = 0.35 + 0.65 * a.hp;
      } else if (m.kind === 'nail') {
        m.crystal.scale.set(1, 0.45 + 0.55 * a.hp, 1);
        m.mat.emissiveIntensity = 2.2 + Math.sin(tsec * 5 + a.pos.x) * 0.5 + (a.hits || 0) * 0.6;
        if (Math.random() < 0.25) this.sparks.spawn(a.pos.x + (Math.random() - 0.5), 0.5 + Math.random() * 2.5, a.pos.z + (Math.random() - 0.5), 0, 1.2, 0, 0.8, new T.Color(0xff8a3a), -0.5, 0.9);
        const bk = a.badge ? '★'.repeat(Math.min(3, a.badge)) : '';
        if (bk !== info.badgeKey) {
          if (info.badge) { g.remove(info.badge); disposeSprite(info.badge); info.badge = null; }
          if (bk) { const s = textSprite(bk, { fg: '#ffe27a', size: 40 }); s.position.y = 5.4; g.add(s); info.badge = s; }
          info.badgeKey = bk;
        }
      } else if (m.kind === 'shard') { m.float.rotation.y = tsec * 2; m.float.position.y = Math.sin(tsec * 3) * 0.2; }
      else if (m.kind === 'ultima') {
        const L = AC.get(info.acts, 'laser'), d = L.rot === undefined ? 0 : U.angDiff(L.rot, info.yaw); pose.laser = Math.abs(d) < 0.3 ? 0 : Math.sign(d);
        MD.animateUltima(m, pose);
        if (this.cue(info, 'beam', -0.3)) this.beamFx(m, sim);
      }
      else if (m.kind === 'lahabrea') MD.animateLahabrea(m, pose);
      else if (m.kind === 'orb') {
        m.float.position.y = 1.4 + Math.sin(tsec * 2.2 + a.pos.x) * 0.15; m.float.rotation.y = tsec * 1.2;
        m.mats.core.emissiveIntensity = 2.0 + Math.sin(tsec * 6) * 0.8;
        if (dts > 0 && Math.random() < 0.3) this.sparks.spawn(a.pos.x + (Math.random() - 0.5) * 1.2, 1.0 + Math.random() * 0.8, a.pos.z + (Math.random() - 0.5) * 1.2, 0, 1.0, 0, 0.6, new T.Color(0xc27aff), -0.3, 0.8);
      } else if (m.kind === 'darkorb') {
        m.ripe(a.hp); m.float.position.y = 1.4 + Math.sin(tsec * 2.2 + a.pos.x) * 0.12; m.float.scale.setScalar(1 + 0.04 * Math.sin(tsec * 7 + a.pos.z));
        if (dts > 0 && Math.random() < 0.3) this.sparks.spawn(a.pos.x + (Math.random() - 0.5) * 1.6, 0.8 + Math.random() * 1.2, a.pos.z + (Math.random() - 0.5) * 1.6, 0, 0.9, 0, 0.6, new T.Color(0xa050ff), -0.3, 0.8);
      } else if (m.kind === 'bit') {
        m.float.position.y = 2.0 + Math.sin(tsec * 2.4 + a.pos.x) * 0.25; m.float.rotation.y = tsec * 1.5;
        m.mat.emissiveIntensity = 2.5 + Math.abs(Math.sin(tsec * 6)) * 5 * a.hp;
      }
      if (a.blue && Math.random() < 0.5) this.sparks.spawn(a.pos.x + (Math.random() - 0.5) * 2, 0.5 + Math.random() * 4, a.pos.z + (Math.random() - 0.5) * 2, 0, 2, 0, 0.6, new T.Color(0x5ab4ff), -1, 0.8);
    }
    for (const [a, info] of this.actorObjs) {
      if (!seen.has(a)) { this.scene.remove(info.m.group); disposeTree(info.m.group); this.actorObjs.delete(a); }
    }
    this.updateTargetRings(sim, o, tsec);
    if (fireOn) {
      this.fireLight.position.set(fireOn.pos.x, 4, fireOn.pos.z);
      this.fireLight.intensity = 9 + Math.sin(tsec * 11) * 2 + Math.sin(tsec * 17) * 1.2;
    } else this.fireLight.intensity = 0;

    // 持續區域
    const zseen = new Set();
    for (const z of sim.zones) {
      if (z.t0 !== undefined && t < z.t0) continue;
      zseen.add(z);
      let ob = this.zoneObjs.get(z);
      if (!ob) { ob = z.style === 'sludge' ? this.makeSludge(z) : z.style === 'sigil' ? this.makeSigil(z) : this.makeBubble(z); this.zoneObjs.set(z, ob); }
      ob.position.set(z.x, 0, z.z);
      if (z.style === 'sludge') {
        const fade = Math.max(0, Math.min(1, (z.t1 - t) / 0.8)) * Math.min(1, (t - z.t0) / 0.5);
        ob.userData.disc.material.opacity = 0.94 * fade; ob.userData.rim.material.opacity = 0.9 * fade;
        if (dts > 0 && Math.random() < 0.35 * fade) { const an = Math.random() * PI * 2, r = Math.random() * z.r * 0.9; this.glows.spawn(z.x + Math.cos(an) * r, 0.15, z.z + Math.sin(an) * r, 0, 0.6, 0, 0.6, new T.Color(0x8a5a8a), 0, 0.6); }
        continue;
      }
      if (z.style === 'sigil') {
        const up = Math.max(0, Math.min(1, (t - z.t0) / 1.6)), u = ob.userData; u.disc.scale.setScalar(0.35 + 0.65 * (1 - Math.pow(1 - up, 3))); u.disc.rotation.z = tsec * 0.12; u.disc.material.opacity = 0.95 * up;
        u.seats.forEach((m, i) => { m.material.opacity = up * (i === z.lit ? 1 : 0.72 + 0.14 * Math.sin(tsec * 2.4 + i)); m.scale.setScalar(i === z.lit ? 1.3 : 1); });
        continue;
      }
      const a = z.active === false ? 0.3 : 1;
      ob.userData.dome.material.opacity = (0.12 + 0.05 * Math.sin(tsec * 2.5)) * a; ob.userData.disc.material.opacity = 0.4 * a;
    }
    this.updateShrink(sim.shrink, t);
    for (const [z, ob] of this.zoneObjs) if (!zseen.has(z)) { this.scene.remove(ob); disposeTree(ob); this.zoneObjs.delete(z); }

    // 預警圈與判定特效
    const live = new Set();
    for (const f of sim.fx) {
      if (RE.tornado.test(f.label) && t >= f.t0 - 0.3 && t <= f.t1 + 0.4) this.tornado(f, t);
      if (/Feather Rain/.test(f.label) && t >= f.t0 && t < f.t1 && dts > 0 && Math.random() < 0.5) {
        const [x, z] = this.samplePoint(f);
        this.feathers.spawn(x, 9 + Math.random() * 3, z, (Math.random() - 0.5), -11, (Math.random() - 0.5), 0.9, FEATHER_BLUE, 0, 1);
      }
      if (t >= f.t1 - leadOf(f) && !this.bursted.has(f.id) && t - f.t1 < 0.35) { this.bursted.add(f.id); this.burst(f, me); }
      const st = fxState(f, t, o.assist);
      if (!st) continue;
      live.add(f.id);
      let obj = this.fxMap.get(f.id);
      if (!obj) { obj = this.buildFx(f); this.fxMap.set(f.id, obj); }
      this.updateFx(obj, f, st, t, now);
      obj.visible = true;
    }
    for (const [id, obj] of this.fxMap) {
      if (live.has(id)) continue;
      if (!sim.fx.some((f) => f.id === id)) { this.scene.remove(obj); disposeTree(obj); this.fxMap.delete(id); } else obj.visible = false;
    }
    for (const sf of sim.screenFx) if (!this.screenSeen.has(sf)) { this.screenSeen.add(sf); this.shake = Math.max(this.shake, 0.2 * sf.power); if (sf.type === 'raidwide') this.raidFx(sim, sf.power); else if (sf.type === 'surge') this.surgeFx(sim, sf.power); }
    const full = sim.gauge !== null && sim.gauge >= 1 ? 1 : 0, gm = this.goldRing.material;      // 以太槽充滿：場邊的金色刻紋變成亮青色
    if (this.goldRing.visible && gm.userData.full !== full) { gm.userData.full = full; if (full) { gm.color.setRGB(0.2, 1, 6); gm.emissive.setRGB(0.08, 1.5, 11);      /* 貼圖是金色，藍色要加很多才會變青 */ } else { gm.color.setHex(0xffffff); gm.emissive.setHex(0xffb84a); } gm.emissiveIntensity = full ? 0.95 : 0.45; }

    // 龍捲
    for (const [key, tn] of this.tornados) {
      const age = t - tn.last;
      const k = Math.min(1, (t - tn.born + 0.3) / 0.6) * Math.max(0, 1 - Math.max(0, age - 3) / 0.8);
      if (k <= 0 && age > 3.8) { this.scene.remove(tn.group); disposeTree(tn.group); this.tornados.delete(key); continue; }
      tn.fn.a = k;
      if (dts > 0 && Math.random() < 0.8 * k) {
        const a = Math.random() * PI * 2, r = 1 + Math.random() * 3;
        this.glows.spawn(tn.group.position.x + Math.cos(a) * r, Math.random() * 8, tn.group.position.z + Math.sin(a) * r, -Math.sin(a) * 6, 2.5, Math.cos(a) * 6, 0.6, new T.Color(0xcfeeff), 0, 0.7);
      }
    }

    // 特效更新
    this.effects = this.effects.filter((e) => {
      e.t += dt; const k = e.t / e.dur;
      if (k >= 1) { this.scene.remove(e.obj); disposeTree(e.obj); return false; }
      e.update(k); return true;
    });
    this.sparks.update(dt); this.glows.update(dt); this.feathers.update(dt);

    // 連線
    let ti = 0;
    const up = new T.Vector3(0, 1, 0), dir = new T.Vector3();
    const owner = new Map();
    for (const c of sim.chars) owner.set(c.pos, c);
    for (const a of sim.actors) owner.set(a.pos, a);
    const tp = (p) => (owner.has(p) ? IP(owner.get(p)) : p);
    for (const th of sim.tethers) {
      if (th.t0 !== undefined && t < th.t0) continue;
      const pairs = th.ends ? th.ends() : [];
      for (const [a0, b0] of pairs) {
        const a = tp(a0), b = tp(b0);
        if (ti >= this.tetherPool.length) break;
        const m = this.tetherPool[ti++];
        dir.set(b.x - a.x, 0, b.z - a.z);
        const len = dir.length() || 0.01;
        m.position.set((a.x + b.x) / 2, 1.3, (a.z + b.z) / 2);
        m.quaternion.setFromUnitVectors(up, dir.normalize());
        const rad = th.kind === 'fetters' ? 0.09 : th.kind === 'meso' || th.kind === 'aether' ? 0.12 : 0.05;
        m.scale.set(rad, len, rad);
        m.material.color.set(TETHER[th.kind] || 0xffd34d);
        m.material.opacity = th.kind === 'fetters' ? 0.8 + 0.2 * Math.sin(tsec * 10) : 0.9;
        m.visible = true;
      }
    }
    for (; ti < this.tetherPool.length; ti++) this.tetherPool[ti].visible = false;

    // 教學標記與預告
    if (o.assist) {
      this.setGuide(this.guideObjs[0], sim.guide.cur, sim, now);
      const nx = sim.guide.next;
      const same = nx && sim.guide.cur && nx.id === sim.guide.cur.id && Math.hypot(nx.spot.x - sim.guide.cur.spot.x, nx.spot.z - sim.guide.cur.spot.z) < 0.3;
      this.setGuide(this.guideObjs[1], same ? null : nx, sim, now);
    } else { this.guideObjs[0].visible = false; this.guideObjs[1].visible = false; }
    let pi = 0;
    if (o.assist) {
      for (const p of sim.previews) {
        if (t < p.t0 || t >= p.t1 || pi >= this.previewPool.length || (p.owner !== undefined && p.owner !== sim.playerSlot)) continue;
        const m = this.previewPool[pi++]; m.position.set(p.x, 0.06, p.z); m.scale.set(p.r, p.r, 1); m.visible = true;
      }
    }
    for (; pi < this.previewPool.length; pi++) this.previewPool[pi].visible = false;

    // 相機（含震動）
    const cam = this.cam;
    const cp = Math.cos(cam.pitch), sp = Math.sin(cam.pitch);
    const sh = this.shake; this.shake = sh < 0.005 ? 0 : sh * Math.exp(-dt * 6);
    // 平滑的正弦晃動（不是每幀亂數，避免看起來像畫面在抖）
    this.flash = Math.max(0, (this.flash || 0) - dt * 3); this.post.out.uniforms.uExposure.value = this.exposure * (1 + 0.55 * this.flash * this.flash);
    const jx = sh * Math.sin(tsec * 47), jy = sh * 0.6 * Math.sin(tsec * 61 + 1.3), jz = sh * Math.sin(tsec * 53 + 2.1);
    const fy = me.alive ? 1.3 : 0.6;
    this.camera.position.set(mp.x + Math.sin(cam.yaw) * cp * cam.dist + jx, fy + sp * cam.dist + jy, mp.z + Math.cos(cam.yaw) * cp * cam.dist + jz);
    this.camera.lookAt(mp.x + jx * 0.5, fy + cam.dist * 0.1, mp.z + jz * 0.5);
    this.sky.position.copy(this.camera.position);
    this.camera.updateMatrixWorld();
    this.placeLabels();
    this.post.render(this.scene, this.camera);
  }
}

root.Renderer3D = Renderer3D;
})(window);
