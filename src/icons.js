/* 共用圖示（2D 與 3D 都用）：頭頂點名標記、分攤箭頭環、粒子貼圖、龍捲紋理、場地標點。全部用 canvas 畫出來並快取。 */
(function (root) {
'use strict';
const PI = Math.PI;
const cache = {};
const make = (key, w, h, draw) => {
  if (cache[key]) return cache[key];
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  draw(c.getContext('2d'), w, h);
  cache[key] = c;
  return c;
};

function glowCircle(ctx, x, y, r, inner, outer) {
  const g = ctx.createRadialGradient(x, y, r * 0.2, x, y, r);
  g.addColorStop(0, inner); g.addColorStop(0.7, outer); g.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, r, 0, PI * 2); ctx.fill();
}
function arrow(ctx, len, w) {
  ctx.beginPath();
  ctx.moveTo(0, 0); ctx.lineTo(-w, -w * 1.1); ctx.lineTo(-w * 0.42, -w * 1.1); ctx.lineTo(-w * 0.42, -len);
  ctx.lineTo(w * 0.42, -len); ctx.lineTo(w * 0.42, -w * 1.1); ctx.lineTo(w, -w * 1.1); ctx.closePath();
}

/** 頭頂點名標記（128×128）。 */
function marker(type) {
  return make('marker-' + type, 128, 128, (ctx) => {
    const cx = 64, cy = 60;
    if (type === 'song') {
      // 寒風之歌：綠色點名（菱形＋向下箭頭）
      glowCircle(ctx, cx, cy, 60, 'rgba(120,255,160,0.9)', 'rgba(30,200,90,0.4)');
      ctx.save(); ctx.translate(cx, cy); ctx.rotate(PI / 4);
      ctx.fillStyle = '#138a3e'; ctx.strokeStyle = '#d6ffe2'; ctx.lineWidth = 6;
      ctx.beginPath(); ctx.rect(-28, -28, 56, 56); ctx.fill(); ctx.stroke();
      ctx.restore();
      ctx.fillStyle = '#f2fff6';
      ctx.beginPath(); ctx.moveTo(cx - 17, cy - 12); ctx.lineTo(cx, cy + 6); ctx.lineTo(cx + 17, cy - 12); ctx.lineTo(cx + 17, cy - 1); ctx.lineTo(cx, cy + 17); ctx.lineTo(cx - 17, cy - 1); ctx.closePath(); ctx.fill();
      ctx.fillStyle = '#7dffaa'; ctx.beginPath(); ctx.moveTo(cx - 12, 108); ctx.lineTo(cx + 12, 108); ctx.lineTo(cx, 124); ctx.closePath(); ctx.fill();
    } else if (type === 'friction') {
      // 烈風刃：黃色鎖定準星
      glowCircle(ctx, cx, cy, 58, 'rgba(255,230,120,0.9)', 'rgba(255,170,30,0.35)');
      ctx.strokeStyle = '#fff3b0'; ctx.lineWidth = 6;
      ctx.beginPath(); ctx.arc(cx, cy, 30, 0, PI * 2); ctx.stroke();
      ctx.strokeStyle = '#ffb21e'; ctx.lineWidth = 7;
      for (let i = 0; i < 4; i++) {
        const a = i * PI / 2 + PI / 4;
        ctx.beginPath(); ctx.moveTo(cx + Math.cos(a) * 18, cy + Math.sin(a) * 18); ctx.lineTo(cx + Math.cos(a) * 44, cy + Math.sin(a) * 44); ctx.stroke();
      }
      ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(cx, cy, 7, 0, PI * 2); ctx.fill();
    } else if (type === 'crush') {
      // 烈焰碎擊：分攤標記（四支箭頭指向中心）
      glowCircle(ctx, cx, cy, 62, 'rgba(255,170,90,0.95)', 'rgba(230,60,20,0.45)');
      ctx.save(); ctx.translate(cx, cy);
      for (let i = 0; i < 4; i++) {
        ctx.save(); ctx.rotate(i * PI / 2);
        ctx.translate(0, -12);
        ctx.fillStyle = '#ffefdc'; ctx.strokeStyle = '#a3260a'; ctx.lineWidth = 3;
        arrow(ctx, 40, 16); ctx.fill(); ctx.stroke();
        ctx.restore();
      }
      ctx.fillStyle = '#ff3d14'; ctx.beginPath(); ctx.arc(0, 0, 9, 0, PI * 2); ctx.fill();
      ctx.restore();
    } else if (type === 'gaol') {
      // 花崗石牢：琥珀色光暈＋石頭牢籠
      glowCircle(ctx, cx, cy, 60, 'rgba(255,200,120,0.95)', 'rgba(170,100,40,0.45)');
      ctx.fillStyle = '#6a4a2a'; ctx.strokeStyle = '#ffe2b0'; ctx.lineWidth = 5;
      ctx.beginPath(); ctx.moveTo(cx - 30, cy + 30); ctx.lineTo(cx - 34, cy - 18); ctx.lineTo(cx - 16, cy - 34); ctx.lineTo(cx + 16, cy - 34); ctx.lineTo(cx + 34, cy - 18); ctx.lineTo(cx + 30, cy + 30); ctx.closePath(); ctx.fill(); ctx.stroke();
      ctx.strokeStyle = '#ffd08a'; ctx.lineWidth = 6;
      for (const x of [-16, 0, 16]) { ctx.beginPath(); ctx.moveTo(cx + x, cy - 26); ctx.lineTo(cx + x, cy + 26); ctx.stroke(); }
      ctx.fillStyle = '#ffd08a'; ctx.beginPath(); ctx.moveTo(cx - 12, 108); ctx.lineTo(cx + 12, 108); ctx.lineTo(cx, 124); ctx.closePath(); ctx.fill();
    } else if (type === 'erupt') {
      // 地火噴發：橘紅光暈＋往上噴的火焰
      glowCircle(ctx, cx, cy, 60, 'rgba(255,150,70,0.95)', 'rgba(220,60,10,0.45)');
      ctx.fillStyle = '#ffcf8a'; ctx.strokeStyle = '#8a2208'; ctx.lineWidth = 4;
      ctx.beginPath(); ctx.moveTo(cx, cy - 36); ctx.quadraticCurveTo(cx + 26, cy - 4, cx + 18, cy + 22); ctx.quadraticCurveTo(cx, cy + 34, cx - 18, cy + 22);
      ctx.quadraticCurveTo(cx - 26, cy - 4, cx, cy - 36); ctx.closePath(); ctx.fill(); ctx.stroke();
      ctx.fillStyle = '#ff6a1e'; ctx.beginPath(); ctx.ellipse(cx, cy + 10, 9, 14, 0, 0, PI * 2); ctx.fill();
      ctx.fillStyle = '#ffcf8a'; ctx.beginPath(); ctx.moveTo(cx - 12, 108); ctx.lineTo(cx + 12, 108); ctx.lineTo(cx, 124); ctx.closePath(); ctx.fill();
    } else if (type === 'pillar') {
      // 光柱：青色光暈＋直立的光柱
      glowCircle(ctx, cx, cy, 60, 'rgba(140,255,240,0.95)', 'rgba(30,170,200,0.45)');
      ctx.fillStyle = '#e8fffb'; ctx.strokeStyle = '#1a8a9a'; ctx.lineWidth = 4;
      ctx.beginPath(); ctx.rect(cx - 11, cy - 36, 22, 66); ctx.fill(); ctx.stroke();
      ctx.beginPath(); ctx.ellipse(cx, cy + 30, 26, 9, 0, 0, PI * 2); ctx.stroke();
      ctx.fillStyle = '#8affef'; ctx.beginPath(); ctx.moveTo(cx - 12, 108); ctx.lineTo(cx + 12, 108); ctx.lineTo(cx, 124); ctx.closePath(); ctx.fill();
    } else {
      glowCircle(ctx, cx, cy, 56, 'rgba(255,255,255,0.9)', 'rgba(150,150,255,0.4)');
    }
  });
}

/** 目標圈（512×512，圓環半徑 200）：enemy＝紅色、背後缺口、兩側標記、前方箭頭（前方＝畫布下方）；ally＝綠色完整圓環。 */
const RING_R = 200;
function targetRing(kind) {
  return make('tring-' + kind, 512, 512, (ctx) => {
    const cx = 256, cy = 256, R = RING_R, enemy = kind === 'enemy';
    const glow = enemy ? 'rgba(255,40,30,' : 'rgba(60,255,140,', line = enemy ? '#fff2ee' : '#effff4';
    const gap = enemy ? 0.62 : 0;   // 背後缺口（半角，弧度）
    const a0 = -PI / 2 + gap, a1 = PI * 1.5 - gap;
    const arc = (r, w, style, blur) => {
      ctx.save(); ctx.lineWidth = w; ctx.strokeStyle = style; ctx.lineCap = 'round';
      if (blur) { ctx.shadowColor = glow + '1)'; ctx.shadowBlur = blur; }
      ctx.beginPath(); if (gap) ctx.arc(cx, cy, r, a0, a1); else ctx.arc(cx, cy, r, 0, PI * 2); ctx.stroke(); ctx.restore();
    };
    arc(R - 9, 34, glow + '0.55)', 28);   // 外層紅光
    arc(R + 6, 5, line, 10);
    arc(R - 22, 4, line, 8);
    if (!enemy) return;
    // 兩側標記（左右各一個 V 形）
    for (const sx of [-1, 1]) {
      ctx.save(); ctx.translate(cx + sx * (R - 8), cy); ctx.rotate(sx * -PI / 2);
      ctx.shadowColor = glow + '1)'; ctx.shadowBlur = 12;
      ctx.strokeStyle = line; ctx.lineWidth = 6; ctx.lineJoin = 'round';
      ctx.beginPath(); ctx.moveTo(-17, -9); ctx.lineTo(0, 9); ctx.lineTo(17, -9); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(-10, -20); ctx.lineTo(0, -10); ctx.lineTo(10, -20); ctx.stroke();
      ctx.restore();
    }
    // 前方箭頭（畫布下方）
    ctx.save(); ctx.translate(cx, cy + R + 4);
    ctx.shadowColor = glow + '1)'; ctx.shadowBlur = 16;
    ctx.fillStyle = line; ctx.strokeStyle = '#c21a10'; ctx.lineWidth = 5;
    ctx.beginPath(); ctx.moveTo(0, 44); ctx.quadraticCurveTo(-24, 6, -20, -22); ctx.lineTo(20, -22); ctx.quadraticCurveTo(24, 6, 0, 44); ctx.closePath(); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#c21a10'; ctx.beginPath(); ctx.ellipse(0, -2, 5, 14, 0, 0, PI * 2); ctx.fill();
    ctx.restore();
  });
}

/** 分攤地面箭頭環（256×256，箭頭指向中心）。 */
function stackRing() {
  return make('stackRing', 256, 256, (ctx) => {
    ctx.translate(128, 128);
    for (let i = 0; i < 8; i++) {
      ctx.save(); ctx.rotate(i * PI / 4);
      ctx.translate(0, -84);
      ctx.fillStyle = 'rgba(255,236,190,0.95)'; ctx.strokeStyle = 'rgba(160,60,0,0.9)'; ctx.lineWidth = 3;
      arrow(ctx, 34, 15); ctx.fill(); ctx.stroke();
      ctx.restore();
    }
  });
}
/** 方向箭頭帶（直線攻擊上流動用，256×64）。 */
function chevrons() {
  return make('chevrons', 256, 64, (ctx) => {
    ctx.strokeStyle = 'rgba(255,255,255,0.9)'; ctx.lineWidth = 8; ctx.lineJoin = 'round';
    for (let i = 0; i < 4; i++) {
      const x = 20 + i * 64;
      ctx.beginPath(); ctx.moveTo(x, 10); ctx.lineTo(x + 26, 32); ctx.lineTo(x, 54); ctx.stroke();
    }
  });
}
/** 粒子：柔和光點。 */
function softDot() {
  return make('softDot', 64, 64, (ctx) => {
    const g = ctx.createRadialGradient(32, 32, 0, 32, 32, 32);
    g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.35, 'rgba(255,255,255,0.6)'); g.addColorStop(1, 'rgba(255,255,255,0)');
    ctx.fillStyle = g; ctx.fillRect(0, 0, 64, 64);
  });
}
/** 粒子：羽毛。 */
function feather() {
  return make('feather', 64, 64, (ctx) => {
    ctx.translate(32, 32); ctx.rotate(-0.7);
    const g = ctx.createLinearGradient(0, -28, 0, 28);
    g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(1, 'rgba(190,225,255,0.9)');
    ctx.fillStyle = g; ctx.beginPath(); ctx.ellipse(0, 0, 9, 28, 0, 0, PI * 2); ctx.fill();
    ctx.strokeStyle = 'rgba(120,150,190,0.9)'; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(0, -26); ctx.lineTo(0, 30); ctx.stroke();
  });
}
/** 圓形區域貼圖：中心淡、邊緣亮（高氣壓圈、污泥）。 */
function zoneDisc() {
  return make('zoneDisc', 256, 256, (ctx) => {
    const g = ctx.createRadialGradient(128, 128, 0, 128, 128, 128);
    g.addColorStop(0, 'rgba(255,255,255,0.35)'); g.addColorStop(0.7, 'rgba(255,255,255,0.55)');
    g.addColorStop(0.93, 'rgba(255,255,255,0.95)'); g.addColorStop(1, 'rgba(255,255,255,1)');
    ctx.fillStyle = g; ctx.fillRect(0, 0, 256, 256);
  });
}
/** 狂暴的大法陣：外圈藍色水波，中間黑底白紋（影片核對第 4 節）。小圓另外畫。 */
function sigil() {
  return make('sigil', 1024, 1024, (ctx) => {
    ctx.translate(512, 512);
    const ring = (r, w, c) => { ctx.strokeStyle = c; ctx.lineWidth = w; ctx.beginPath(); ctx.arc(0, 0, r, 0, Math.PI * 2); ctx.stroke(); };
    const water = ctx.createRadialGradient(0, 0, 390, 0, 0, 508); water.addColorStop(0, 'rgba(30,110,230,0.95)'); water.addColorStop(0.55, 'rgba(60,170,255,0.8)'); water.addColorStop(1, 'rgba(60,160,255,0)');
    ctx.fillStyle = water; ctx.beginPath(); ctx.arc(0, 0, 508, 0, Math.PI * 2); ctx.fill();
    for (let k = 0; k < 7; k++) {      // 水波：半徑微微起伏的亮線
      ctx.beginPath(); for (let i = 0; i <= 240; i++) { const a = i / 240 * Math.PI * 2, r = 398 + k * 15 + Math.sin(a * (9 + k * 2) + k * 1.7) * 5; ctx.lineTo(Math.cos(a) * r, Math.sin(a) * r); }
      ctx.strokeStyle = `rgba(200,235,255,${0.75 - k * 0.09})`; ctx.lineWidth = 3; ctx.stroke();
    }
    ctx.fillStyle = 'rgba(8,8,14,0.93)'; ctx.beginPath(); ctx.arc(0, 0, 392, 0, Math.PI * 2); ctx.fill();
    ring(388, 8, '#ffffff'); ring(372, 3, '#dfe6ff'); ring(262, 4, '#ffffff'); ring(150, 6, '#ffffff'); ring(136, 2, '#dfe6ff');
    ctx.strokeStyle = 'rgba(240,244,255,0.9)'; ctx.lineWidth = 3;
    for (const step of [2, 3]) { ctx.beginPath(); for (let i = 0; i <= 7; i++) { const a = -Math.PI / 2 + i * step * 2 * Math.PI / 7; ctx.lineTo(Math.cos(a) * 262, Math.sin(a) * 262); } ctx.stroke(); }
    for (let i = 0; i < 56; i++) { const a = i / 56 * Math.PI * 2, r1 = i % 2 ? 352 : 336; ctx.beginPath(); ctx.moveTo(Math.cos(a) * 370, Math.sin(a) * 370); ctx.lineTo(Math.cos(a) * r1, Math.sin(a) * r1); ctx.stroke(); }
    for (let i = 0; i < 14; i++) { const a = i / 14 * Math.PI * 2; ctx.beginPath(); ctx.arc(Math.cos(a) * 316, Math.sin(a) * 316, 13, 0, Math.PI * 2); ctx.stroke(); }
  });
}
/** 場地標點 A/B/C/D/1（FF14 風格：發光外圈＋字）。 */
function waymark(letter, color) {
  return make('wm-' + letter, 256, 256, (ctx) => {
    const square = /\d/.test(letter);
    ctx.translate(128, 128);
    const g = ctx.createRadialGradient(0, 0, 40, 0, 0, 128);
    g.addColorStop(0, color + '55'); g.addColorStop(0.8, color + '33'); g.addColorStop(1, color + '00');
    ctx.fillStyle = g; ctx.fillRect(-128, -128, 256, 256);
    ctx.strokeStyle = color; ctx.lineWidth = 10; ctx.shadowColor = color; ctx.shadowBlur = 24;
    ctx.beginPath();
    if (square) ctx.rect(-86, -86, 172, 172); else ctx.arc(0, 0, 92, 0, PI * 2);
    ctx.stroke();
    ctx.shadowBlur = 16; ctx.fillStyle = '#ffffff';
    ctx.font = 'bold 120px "Segoe UI", Arial, sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText(letter, 0, 8);
  });
}

// ------------------------------------------------------------------ 場地素材（2D 地圖與 3D 場地共用，全部程式畫的）
const GROUND_R = 20;   // 場地半徑（yalm），貼圖邊長對應直徑
const GROUND = {
  grass: { base: ['#2f6456', '#163c36'], line: '190,240,220' },   // P1：深青綠草地
  dirt: { base: ['#5e5246', '#3a3229'], line: '240,215,180' },    // P2：深褐泥地
  amber: { base: ['#b0681f', '#84461a'], line: '60,24,8' },       // P3：亮橘熔岩石
  hex: { base: ['#42444b', '#292b31'], line: '215,228,255' },     // P4：深灰六角石板
};
let groundCache = { kind: '', canvas: null };   // 只留目前階段這一張（2048×2048 很大）
/** 場地地面貼圖（2048×2048，圓形場地內接於方形）。 */
function ground(kind) {
  if (groundCache.kind === kind) return groundCache.canvas;
  const S = 2048, c = document.createElement('canvas'); c.width = c.height = S;
  const ctx = c.getContext('2d'), R = S / 2, k = R / GROUND_R, rnd = Math.random, D = GROUND[kind];
  const g = ctx.createRadialGradient(R, R, 0, R, R, R); g.addColorStop(0, D.base[0]); g.addColorStop(1, D.base[1]);
  ctx.fillStyle = g; ctx.fillRect(0, 0, S, S);
  const blob = (n, r0, r1, col, a) => {
    for (let i = 0; i < n; i++) {
      const x = rnd() * S, y = rnd() * S, r = r0 + rnd() * (r1 - r0), q = ctx.createRadialGradient(x, y, 0, x, y, r);
      q.addColorStop(0, `rgba(${col},${a})`); q.addColorStop(1, `rgba(${col},0)`); ctx.fillStyle = q; ctx.fillRect(x - r, y - r, r * 2, r * 2);
    }
  };
  const crack = (n, col, w, len) => {
    ctx.strokeStyle = col; ctx.lineCap = 'round';
    for (let i = 0; i < n; i++) {
      let x = rnd() * S, y = rnd() * S, a = rnd() * PI * 2; ctx.lineWidth = w * (0.5 + rnd()); ctx.beginPath(); ctx.moveTo(x, y);
      for (let j = 0; j < 7; j++) { a += (rnd() - 0.5) * 1.3; x += Math.cos(a) * len; y += Math.sin(a) * len; ctx.lineTo(x, y); }
      ctx.stroke();
    }
  };
  if (kind === 'grass') {
    blob(70, 80, 240, '10,40,40', 0.35); blob(50, 60, 200, '70,140,100', 0.16);
    for (let i = 0; i < 30000; i++) {
      const x = rnd() * S, y = rnd() * S, h = 5 + rnd() * 11; ctx.strokeStyle = rnd() < 0.5 ? 'rgba(8,36,34,0.35)' : 'rgba(110,190,150,0.15)'; ctx.lineWidth = 1.4;
      ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + (rnd() - 0.5) * 7, y - h); ctx.stroke();
    }
  } else if (kind === 'dirt') {
    blob(80, 60, 220, '24,18,12', 0.3); blob(50, 60, 180, '130,110,84', 0.16);
    for (let i = 0; i < 12000; i++) { const s = 2 + rnd() * 6; ctx.fillStyle = rnd() < 0.55 ? 'rgba(20,14,8,0.22)' : 'rgba(190,170,140,0.12)'; ctx.fillRect(rnd() * S, rnd() * S, s, s * 0.7); }
    crack(90, 'rgba(18,12,8,0.5)', 3, 34);
  } else if (kind === 'amber') {
    blob(60, 70, 230, '226,142,44', 0.4); blob(75, 50, 190, '58,26,14', 0.55); blob(40, 20, 70, '255,196,96', 0.28);
    crack(130, 'rgba(48,20,8,0.5)', 5, 46); crack(50, 'rgba(255,206,110,0.35)', 2.2, 38);
  } else {
    const a = 34, w = a * Math.sqrt(3), h = a * 1.5; ctx.lineWidth = 4;
    for (let row = -1; row < S / h + 1; row++) for (let q = -1; q < S / w + 1; q++) {
      const x = q * w + (row & 1 ? w / 2 : 0), y = row * h; ctx.beginPath();
      for (let i = 0; i < 6; i++) { const t = PI / 6 + i * PI / 3; ctx.lineTo(x + Math.cos(t) * a, y + Math.sin(t) * a); } ctx.closePath();
      ctx.fillStyle = rnd() < 0.5 ? `rgba(0,0,0,${rnd() * 0.16})` : `rgba(190,205,225,${rnd() * 0.08})`; ctx.fill(); ctx.strokeStyle = 'rgba(12,13,16,0.6)'; ctx.stroke();
    }
    blob(40, 80, 220, '10,10,14', 0.3);
  }
  // 距離參考環（5／10／15）：練習用，刻意壓得很淡
  ctx.lineWidth = 4; ctx.strokeStyle = `rgba(${D.line},${kind === 'amber' ? 0.32 : 0.2})`;
  for (const r of [5, 10, 15]) { ctx.beginPath(); ctx.arc(R, R, r * k, 0, PI * 2); ctx.stroke(); }
  groundCache = { kind, canvas: c };
  return c;
}
/** 場地邊界的電網：底部亮線＋短刺（可水平重複）。 */
function barrier() {
  return make('barrier', 512, 64, (ctx) => {
    for (let i = 0; i < 16; i++) {
      const x = i * 32 + 16, h = i % 4 ? 34 : 58, g = ctx.createLinearGradient(0, 64, 0, 64 - h);
      g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(1, 'rgba(255,255,255,0.05)');
      ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(x - 4, 64); ctx.lineTo(x, 64 - h); ctx.lineTo(x + 4, 64); ctx.fill();
    }
    const b = ctx.createLinearGradient(0, 64, 0, 34);
    b.addColorStop(0, 'rgba(255,255,255,0.95)'); b.addColorStop(0.35, 'rgba(255,255,255,0.35)'); b.addColorStop(1, 'rgba(255,255,255,0)');
    ctx.fillStyle = b; ctx.fillRect(0, 0, 512, 64);
  });
}
/** 場外火牆（可水平重複）。 */
function fireWall() {
  return make('fireWall', 1024, 160, (ctx, W, H) => {
    ctx.globalCompositeOperation = 'lighter';
    for (let i = 0; i < 230; i++) {
      const x = Math.random() * W, w = 14 + Math.random() * 40, h = 40 + Math.pow(Math.random(), 1.6) * 118, lean = (Math.random() - 0.5) * 40;
      for (const ox of [-W, 0, W]) {
        const g = ctx.createLinearGradient(0, H, 0, H - h);
        g.addColorStop(0, 'rgba(255,190,90,0.30)'); g.addColorStop(0.35, 'rgba(255,110,24,0.22)'); g.addColorStop(1, 'rgba(150,20,4,0)');
        ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(x + ox - w / 2, H); ctx.quadraticCurveTo(x + ox - w * 0.45, H - h * 0.5, x + ox + lean, H - h);
        ctx.quadraticCurveTo(x + ox + w * 0.5, H - h * 0.45, x + ox + w / 2, H); ctx.fill();
      }
    }
  });
}
/** 究極神兵場外的金色刻紋環（圖樣是自己設計的；半徑 GROUND_R＋7）。 */
function goldRing() {
  return make('goldRing', 2048, 2048, (ctx, S) => {
    const R = S / 2, k = R / (GROUND_R + 7);
    ctx.strokeStyle = 'rgba(232,186,96,0.75)';
    for (const [r, w] of [[20.8, 5], [21.4, 2], [23.6, 2], [24.2, 5]]) { ctx.lineWidth = w; ctx.beginPath(); ctx.arc(R, R, r * k, 0, PI * 2); ctx.stroke(); }
    ctx.lineWidth = 3;
    for (let i = 0; i < 72; i++) {
      const a = i / 72 * PI * 2; ctx.save(); ctx.translate(R + Math.cos(a) * 22.5 * k, R + Math.sin(a) * 22.5 * k); ctx.rotate(a);
      if (i % 6 === 0) { ctx.beginPath(); ctx.moveTo(-34, 0); ctx.lineTo(0, -22); ctx.lineTo(34, 0); ctx.lineTo(0, 22); ctx.closePath(); ctx.stroke(); } else ctx.strokeRect(-14, -14, 28, 28);
      ctx.restore();
    }
  });
}

// ------------------------------------------------------------------ 預警色（2D／3D 共用；四個階段的地面都要看得清楚）
//   紅色系＝不能站（danger 一般、fire 灼熱、earth 岩石；偏緋紅，才不會跟 P3 的橘色地面混在一起），黃＝分攤、綠＝擋線、紫＝中高壓連線、藍＝羽毛雨
const TINT = { danger: 0xf40046, fire: 0xff1670, earth: 0xe0004e, share: 0xffd92e, line: 0x3fe8a0, meso: 0xc47bff, rain: 0x8fd0ff, good: 0x5ab4ff, drop: 0x0a0608, crack: 0xffe9a8, warp: 0x9fb4ff, cage: 0xffa04a };

root.UWU_ICONS = { marker, stackRing, chevrons, softDot, feather, zoneDisc, sigil, waymark, targetRing, RING_R, ground, barrier, fireWall, goldRing, TINT };
})(window);
