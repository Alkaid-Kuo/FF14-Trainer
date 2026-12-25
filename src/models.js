/* 3D 模型：全部用 Three.js 基本幾何程式生成（隊員、迦樓羅、伊弗利特、小怪、場上物件），附簡單動作。
   模型正面朝 +z（與模擬的 rot = 0 一致）；腳底在 y = 0。 */
(function (root) {
'use strict';
const T = root.THREE;
const PI = Math.PI;

const GEO = {};
const geo = (key, make) => {
  if (!GEO[key]) { GEO[key] = make(); GEO[key].userData.shared = true; }   // 共用幾何：移除物件時不要釋放
  return GEO[key];
};
const RIM = { value: new T.Color(0xffffff) };
// 著色器掛勾：輪廓光（rim）＋網點淡出（材質的 userData.fade.value，1＝完整）
const BAYER = `uniform float uFade;
float bayer2( vec2 a ) { a = floor( a ); return fract( a.x * 0.5 + a.y * a.y * 0.75 ); }
float bayer4( vec2 a ) { return bayer2( 0.5 * a ) * 0.25 + bayer2( a ); }
`;
function hook(mt, rim) {
  mt.userData.fade = { value: 1 };
  mt.onBeforeCompile = (sh) => {
    sh.uniforms.uFade = mt.userData.fade;
    let f = BAYER + sh.fragmentShader.replace('void main() {', 'void main() {\nif ( uFade < 0.999 && bayer4( gl_FragCoord.xy ) + 0.03 > uFade ) discard;');
    if (rim) { sh.uniforms.uRim = RIM; f = 'uniform vec3 uRim;\n' + f.replace('#include <opaque_fragment>', 'outgoingLight += uRim * pow( 1.0 - saturate( dot( normal, normalize( vViewPosition ) ) ), 3.0 ) * 0.55;\n#include <opaque_fragment>'); }
    sh.fragmentShader = f;
  };
  mt.customProgramCacheKey = () => (rim ? 'rim' : 'fade');
  return mt;
}
const rimmed = (mt) => hook(mt, true);
const std = (color, o) => rimmed(new T.MeshStandardMaterial(Object.assign({ color, roughness: 0.62, metalness: 0.05 }, o || {})));
const glowMat = (color, intensity, o) => hook(new T.MeshStandardMaterial(Object.assign({ color, emissive: color, emissiveIntensity: intensity, roughness: 0.4 }, o || {})), false);
function mesh(g, m, x, y, z) {
  const o = new T.Mesh(g, m);
  o.position.set(x || 0, y || 0, z || 0);
  o.castShadow = true;
  return o;
}
function pivot(x, y, z) { const g = new T.Group(); g.position.set(x, y, z); return g; }
/** 沿 -y 方向延伸的圓柱／膠囊（原點在頂端，方便當關節）。 */
const limb = (key, r0, r1, len, seg) => geo(key, () => { const g = new T.CylinderGeometry(r0, r1, len, seg || 10); g.translate(0, -len / 2, 0); return g; });
const capsule = (key, r, len) => geo(key, () => { const g = new T.CapsuleGeometry(r, len, 4, 10); g.translate(0, -len / 2 - r, 0); return g; });
const ball = (key, r, ws, hs) => geo(key, () => new T.SphereGeometry(r, ws || 14, hs || 10));
/** 沿曲線、由粗變細的管子（角、羽毛、長髮、尾巴）。points：[[x,y,z]...]。 */
function taper(key, points, r0, r1, seg, radial) {
  return geo(key, () => {
    const curve = new T.CatmullRomCurve3(points.map((p) => new T.Vector3(p[0], p[1], p[2])));
    const S = seg || 16, Rr = radial || 8;
    const g = new T.TubeGeometry(curve, S, 1, Rr, false);
    const pos = g.attributes.position, v = new T.Vector3();
    for (let i = 0; i <= S; i++) {
      const u = i / S, c = curve.getPointAt(u), r = r0 + (r1 - r0) * u;
      for (let j = 0; j <= Rr; j++) {
        const k = i * (Rr + 1) + j;
        v.set(pos.getX(k), pos.getY(k), pos.getZ(k)).sub(c).multiplyScalar(r).add(c);
        pos.setXYZ(k, v.x, v.y, v.z);
      }
    }
    g.computeVertexNormals();
    g.userData.along = 'x';   // uv.x 是沿長度方向（漸層用）
    return g;
  });
}
// ------------------------------------------------------------------ 隊員
const guardGeo = () => geo('cGuard', () => new T.BoxGeometry(0.22, 0.04, 0.05));
const hiltGeo = () => geo('cHilt', () => { const g = new T.CylinderGeometry(0.025, 0.025, 0.2, 6); g.translate(0, 0.1, 0); return g; });
const HAIR = [0x3b2a20, 0xd8bf86, 0x8a3b22, 0x22222c, 0xe9e3da, 0x5a3a72, 0xb2602c, 0x2c3d5e];
const SKIN = [0xf1d2b0, 0xe8c09a, 0xf3d9be, 0xd9a882, 0xf0cfae, 0xe2b48e, 0xf4dcc4, 0xe6bf9c];

function character(role) {
  const col = new T.Color(role.color);
  const mats = {
    cloth: std(col.clone(), { roughness: 0.68 }),
    cloth2: std(col.clone().multiplyScalar(0.5), { roughness: 0.72 }),
    trim: std(0xe8d9a8, { metalness: 0.55, roughness: 0.35 }),
    skin: std(SKIN[role.slot], { roughness: 0.8 }),
    hair: std(HAIR[role.slot], { roughness: 0.5 }),
    boot: std(0x2e2620, { roughness: 0.75 }),
    metal: std(0xc9ced8, { metalness: 0.75, roughness: 0.3 }),
    wood: std(0x6e4a2c, { roughness: 0.7 }),
    eye: std(0x15171c),
  };
  const group = new T.Group();
  const body = new T.Group(); group.add(body);

  // 腿
  const legL = pivot(-0.13, 0.88, 0), legR = pivot(0.13, 0.88, 0);
  for (const leg of [legL, legR]) {
    leg.add(mesh(capsule('cLeg', 0.085, 0.56), mats.cloth2));
    leg.add(mesh(geo('cBoot', () => { const g = new T.CapsuleGeometry(0.085, 0.16, 3, 8); g.rotateX(PI / 2); g.translate(0, -0.8, 0.06); return g; }), mats.boot));
  }
  body.add(legL, legR);
  // 身體（車床旋轉：裙擺→腰→胸→肩）
  const torso = mesh(geo('cTorso', () => new T.LatheGeometry([
    [0.0, 0.78], [0.29, 0.8], [0.31, 0.9], [0.23, 1.05], [0.22, 1.12], [0.25, 1.3], [0.28, 1.5], [0.24, 1.63], [0.1, 1.7], [0.0, 1.71],
  ].map(([r, y]) => new T.Vector2(r, y)), 18)), mats.cloth);
  body.add(torso);
  body.add(mesh(geo('cBelt', () => { const g = new T.TorusGeometry(0.225, 0.03, 6, 18); g.rotateX(PI / 2); return g; }), mats.trim, 0, 1.08, 0));
  body.add(mesh(geo('cCollar', () => { const g = new T.TorusGeometry(0.13, 0.03, 6, 16); g.rotateX(PI / 2); return g; }), mats.trim, 0, 1.68, 0));
  for (const sx of [-1, 1]) { const pad = mesh(ball('cPad', 0.11), mats.cloth2, sx * 0.28, 1.6, 0); pad.scale.set(1, 0.75, 1); body.add(pad); }
  // 手臂
  const armL = pivot(-0.3, 1.6, 0), armR = pivot(0.3, 1.6, 0);
  for (const arm of [armL, armR]) {
    arm.add(mesh(capsule('cArm', 0.062, 0.48), mats.cloth));
    arm.add(mesh(geo('cCuff', () => { const g = new T.CylinderGeometry(0.075, 0.07, 0.1, 10); g.translate(0, -0.5, 0); return g; }), mats.trim));
    arm.add(mesh(geo('cHand', () => { const g = new T.SphereGeometry(0.07, 10, 8); g.translate(0, -0.64, 0); return g; }), mats.skin));
  }
  armL.rotation.z = -0.1; armR.rotation.z = 0.1;
  body.add(armL, armR);
  // 頭
  body.add(mesh(geo('cNeck', () => new T.CylinderGeometry(0.06, 0.07, 0.12, 8)), mats.skin, 0, 1.74, 0));
  const head = pivot(0, 1.93, 0);
  const skull = mesh(ball('cHead', 0.19, 18, 14), mats.skin); skull.scale.set(1, 1.05, 1); head.add(skull);
  for (const sx of [-1, 1]) {
    const e = mesh(ball('cEye', 0.03, 8, 6), mats.eye, sx * 0.068, 0.0, 0.168); e.scale.set(1, 1.4, 0.6); head.add(e);
  }
  head.add(mesh(geo('cHairCap', () => new T.SphereGeometry(0.205, 18, 10, 0, PI * 2, 0, PI * 0.55)), mats.hair, 0, 0.025, -0.012));
  head.add(mesh(geo('cBangs', () => { const g = new T.SphereGeometry(0.2, 14, 6, -PI * 0.4, PI * 0.8, PI * 0.25, PI * 0.2); return g; }), mats.hair, 0, 0.02, 0.012));
  const style = role.slot % 4;
  if (style === 0) head.add(mesh(taper('cHairShort', [[0, 0.05, -0.15], [0, -0.08, -0.2], [0, -0.16, -0.17]], 0.14, 0.06, 8, 8), mats.hair));
  if (style === 1) head.add(mesh(taper('cPony', [[0, 0.12, -0.17], [0, 0.02, -0.3], [0, -0.22, -0.32], [0, -0.42, -0.26]], 0.07, 0.02, 12, 8), mats.hair));
  if (style === 2) head.add(mesh(taper('cLong', [[0, 0.05, -0.12], [0, -0.15, -0.2], [0, -0.45, -0.2], [0, -0.62, -0.16]], 0.16, 0.07, 12, 10), mats.hair));
  if (style === 3) for (const sx of [-1, 1]) head.add(mesh(taper('cTwin' + sx, [[sx * 0.17, 0.08, -0.05], [sx * 0.26, -0.05, -0.08], [sx * 0.27, -0.3, -0.05]], 0.06, 0.02, 10, 6), mats.hair));
  body.add(head);

  // 武器背在背上（不跟著手臂甩，也不會穿模）
  const back = pivot(0, 1.35, -0.25);
  body.add(back);
  if (role.kind === 'tank') {
    // 大盾（六角、上寬下窄）＋金屬肩甲：從背後一眼看出是坦克
    const shield = mesh(geo('cShield2', () => { const g = new T.CylinderGeometry(1, 1, 0.07, 6); g.rotateX(PI / 2); const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const y = p.getY(i); p.setXYZ(i, p.getX(i) * (0.4 + (y > 0 ? 0.03 : -0.06)), y * 0.62, p.getZ(i) - Math.abs(p.getX(i)) * -0.08); } g.computeVertexNormals(); return g; }), mats.metal, 0, -0.08, -0.05);
    const face = mesh(shield.geometry, mats.cloth, 0, -0.08, -0.075); face.scale.set(0.8, 0.84, 1);
    const boss = mesh(ball('cShieldBoss', 0.08, 10, 8), mats.trim, 0, -0.02, -0.12); boss.scale.set(1.2, 1.6, 0.6);
    back.add(shield, face, boss);
    for (const sx of [-1, 1]) {
      const pad = mesh(ball('cPad', 0.11), mats.metal, sx * 0.31, 1.62, 0); pad.scale.set(1.45, 1.05, 1.55); body.add(pad);
      const spike = mesh(geo('cPadSpike', () => new T.ConeGeometry(0.05, 0.16, 6)), mats.trim, sx * 0.42, 1.72, 0); spike.rotation.z = -sx * 0.9; body.add(spike);
    }
    const sword = new T.Group(); sword.position.set(0.12, 0.05, 0.02); sword.rotation.z = -0.5;
    sword.add(mesh(geo('cBlade', () => { const g = new T.BoxGeometry(0.07, 0.75, 0.02); g.translate(0, -0.42, 0); return g; }), mats.metal));
    sword.add(mesh(guardGeo(), mats.trim, 0, -0.03, 0));
    sword.add(mesh(hiltGeo(), mats.wood));
    back.add(sword);
  } else if (role.kind === 'healer') {
    // 長袍到腳踝＋淺色披帶
    body.add(mesh(geo('cRobe', () => new T.LatheGeometry([[0.36, 0.16], [0.38, 0.19], [0.31, 0.55], [0.26, 0.9], [0.235, 1.06]].map(([q, y]) => new T.Vector2(q, y)), 18)), mats.cloth));
    body.add(mesh(geo('cRobeHem', () => { const g = new T.TorusGeometry(0.37, 0.022, 6, 24); g.rotateX(PI / 2); return g; }), mats.trim, 0, 0.18, 0));
    for (const sx of [-1, 1]) { const st = mesh(geo('cStole', () => { const g = new T.BoxGeometry(0.09, 0.95, 0.025); g.translate(0, -0.475, 0); return g; }), mats.trim, sx * 0.11, 1.62, 0.235); st.rotation.x = -0.1; body.add(st); }
    const staff = new T.Group(); staff.rotation.z = 0.42;
    staff.add(mesh(geo('cStaff', () => new T.CylinderGeometry(0.025, 0.03, 1.45, 8)), mats.wood));
    staff.add(mesh(geo('cStaffHead', () => new T.TorusGeometry(0.09, 0.02, 6, 14)), mats.trim, 0, 0.78, 0));
    staff.add(mesh(ball('cOrb', 0.07, 12, 10), glowMat(role.slot === 2 ? 0x9cffc0 : 0xe8ff9c, 1.8), 0, 0.78, 0));
    back.add(staff);
  } else if (role.key === 'D3') {
    // 寬簷羽毛帽
    head.add(mesh(geo('cBrim', () => { const g = new T.CylinderGeometry(0.4, 0.37, 0.025, 22); return g; }), mats.cloth2, 0, 0.12, -0.01));
    head.add(mesh(geo('cCrown', () => new T.CylinderGeometry(0.17, 0.215, 0.17, 16)), mats.cloth2, 0, 0.2, -0.01));
    head.add(mesh(geo('cHatBand', () => new T.CylinderGeometry(0.212, 0.22, 0.045, 16)), mats.trim, 0, 0.15, -0.01));
    head.add(mesh(taper('cHatFeather', [[0.18, 0.16, 0.02], [0.3, 0.36, -0.12], [0.3, 0.42, -0.36], [0.24, 0.32, -0.56]], 0.05, 0.012, 10, 5), mats.trim));
    const bow = mesh(geo('cBow', () => new T.TorusGeometry(0.45, 0.02, 6, 24, PI)), mats.wood, 0, 0, 0);
    bow.rotation.z = PI / 2 + 0.35;
    back.add(bow);
    const quiver = mesh(geo('cQuiver', () => new T.CylinderGeometry(0.07, 0.06, 0.45, 10)), mats.cloth2, -0.12, -0.05, 0.04);
    quiver.rotation.z = -0.4; back.add(quiver);
  } else if (role.key === 'D4') {
    // 尖頂法師帽（帽尖往後彎）＋及膝長外套
    head.add(mesh(geo('cWizBrim', () => new T.CylinderGeometry(0.42, 0.4, 0.025, 22)), mats.cloth2, 0, 0.12, -0.01));
    head.add(mesh(taper('cWizHat', [[0, 0.12, 0], [0, 0.34, -0.03], [0, 0.53, -0.12], [0.03, 0.62, -0.3]], 0.215, 0.02, 12, 12), mats.cloth));
    head.add(mesh(geo('cWizBand', () => new T.CylinderGeometry(0.2, 0.225, 0.05, 16)), mats.trim, 0, 0.16, -0.005));
    body.add(mesh(geo('cCoat', () => new T.LatheGeometry([[0.35, 0.48], [0.36, 0.5], [0.27, 0.85], [0.235, 1.06]].map(([q, y]) => new T.Vector2(q, y)), 18)), mats.cloth));
    const orb = mesh(ball('cCorb', 0.12, 14, 10), glowMat(0xc58bff, 1.8), 0.32, 1.85, -0.1);
    body.add(orb);
    mats.orb = orb;
    back.add(mesh(geo('cBook', () => new T.BoxGeometry(0.28, 0.34, 0.07)), std(0x4a2a6a), 0, 0, 0));
  } else {
    const n = role.key === 'D2' ? 2 : 1;
    for (let i = 0; i < n; i++) {
      const s = new T.Group(); s.rotation.z = n === 2 ? (i ? 0.55 : -0.55) : -0.45;
      const bl = n === 2 ? 0.55 : 1.05, bw = n === 2 ? 0.06 : 0.15;   // D1 大劍、D2 雙刀
      s.add(mesh(geo('cBlade' + n, () => { const g = new T.BoxGeometry(bw, bl, 0.025); g.translate(0, -bl / 2 - 0.02, 0); return g; }), mats.metal));
      s.add(mesh(guardGeo(), mats.trim, 0, 0.02, 0));
      s.add(mesh(hiltGeo(), mats.wood, 0, 0.02, 0));
      back.add(s);
    }
  }

  const m = { group, body, legL, legR, armL, armR, head, mats, phase: Math.random() * 6, dead: false };
  bakeCharacter(m);
  return m;
}

// 效能：每個角色原本約 27 個網格（每個一次繪圖呼叫）。同一個不會動的部件（身體＋頭＋背上武器、每條腿、每隻手臂）
// 依「霧面／金屬」合成一個網格，顏色寫進頂點，8 個角色共用兩個材質；會發光的零件（寶珠）維持獨立。
const CHAR_MATTE = rimmed(new T.MeshStandardMaterial({ vertexColors: true, roughness: 0.68, metalness: 0.05 }));
const CHAR_METAL = new T.MeshStandardMaterial({ vertexColors: true, roughness: 0.32, metalness: 0.65 });
const TINTED = ['cloth', 'cloth2', 'skin', 'hair'];   // 倒地時變灰的材質
const METALLIC = ['trim', 'metal'];
function bakeCharacter(m) {
  m.group.updateMatrixWorld(true);
  const keyOf = new Map(Object.entries(m.mats).filter(([, v]) => v.isMaterial).map(([k, v]) => [v, k]));
  const skip = new Set([m.legL, m.legR, m.armL, m.armR, m.mats.orb]);
  m.baked = [];
  for (const root of [m.body, m.legL, m.legR, m.armL, m.armR]) {
    const inv = new T.Matrix4().copy(root.matrixWorld).invert();
    const parts = { matte: [], metal: [] };
    root.traverse((o) => {
      if (o === root || !o.isMesh) return;
      for (let p = o.parent; p !== root; p = p.parent) if (skip.has(p)) return;
      if (skip.has(o) || (o.material.emissive && o.material.emissive.getHex() !== 0)) return;   // 會動、會發光的零件不合併
      const key = keyOf.get(o.material);
      parts[METALLIC.includes(key) ? 'metal' : 'matte'].push({ o, key, mat: new T.Matrix4().multiplyMatrices(inv, o.matrixWorld) });
    });
    for (const kind of ['matte', 'metal']) {
      const list = parts[kind];
      if (!list.length) continue;
      const merged = mergeParts(list, true);
      for (const { o } of list) o.parent.remove(o);
      const mesh = new T.Mesh(merged, kind === 'metal' ? CHAR_METAL : CHAR_MATTE);
      mesh.castShadow = true;
      root.add(mesh);
      m.baked.push(mesh);
    }
  }
}
/** 合併幾何（套用相對位置），顏色寫進頂點。dead：另外準備「倒地（變灰）」的顏色。
    材質的 flatShading → 逐面法線；userData.tip → 往尖端漸層；userData.flame → 底亮尖暗，並附上搖晃用的 aTip。 */
function mergeParts(list, dead) {
  let nv = 0;
  const geos = list.map(({ o, mat }) => {
    let g = o.geometry.clone().applyMatrix4(mat);
    if (o.material.flatShading) { if (g.index) g = g.toNonIndexed(); g.computeVertexNormals(); }
    nv += g.attributes.position.count;
    return g;
  });
  const pos = new Float32Array(nv * 3), nor = new Float32Array(nv * 3), col = new Float32Array(nv * 3), gray = new Float32Array(dead ? nv * 3 : 0), tipW = new Float32Array(nv);
  const idx = [];
  let v = 0;
  const c = new T.Color(), d = new T.Color();
  geos.forEach((g, gi) => {
    const { o, key } = list[gi], n = g.attributes.position.count, { tip, flame } = o.material.userData, uv = g.attributes.uv, x = o.geometry.userData.along === 'x';
    pos.set(g.attributes.position.array, v * 3); nor.set(g.attributes.normal.array, v * 3);
    for (let k = 0; k < n; k++) {
      c.copy(o.material.color);
      const u = tip || flame ? (x ? uv.getX(k) : uv.getY(k)) : 0;
      if (tip) c.lerp(tip, u * u * (3 - 2 * u));
      if (!dead && !flame) {   // Boss：表面斑駁、朝下的面暗一點，看起來不像光滑的黏土
        const i = (v + k) * 3, x = pos[i], y = pos[i + 1], z = pos[i + 2];
        const mott = Math.sin(x * 5.1 + y * 3.3) * Math.sin(y * 6.7 + z * 4.1) + 0.6 * Math.sin(x * 13.7 + z * 11.3 + y * 9.1);
        c.multiplyScalar((1 + mott * 0.1) * (0.8 + 0.2 * nor[i + 1]));
      }
      if (flame) { c.setScalar((1 - u) * (1 - u)); tipW[v + k] = u; }
      c.toArray(col, (v + k) * 3);
      if (dead) { d.copy(c); if (TINTED.includes(key)) d.lerp(GRAY, 0.75); d.toArray(gray, (v + k) * 3); }
    }
    const flip = list[gi].mat.determinant() < 0, m = g.index ? g.index.count : n;
    for (let k = 0; k < m; k += 3) {
      const at = (j) => (g.index ? g.index.getX(k + j) : k + j) + v;
      idx.push(at(0), at(flip ? 2 : 1), at(flip ? 1 : 2));
    }
    v += n;
    g.dispose();
  });
  const out = new T.BufferGeometry();
  out.setAttribute('position', new T.BufferAttribute(pos, 3));
  out.setAttribute('normal', new T.BufferAttribute(nor, 3));
  out.setAttribute('color', new T.BufferAttribute(dead ? col.slice() : col, 3));
  if (list[0].o.material.userData.flame) out.setAttribute('aTip', new T.BufferAttribute(tipW, 1));
  out.setIndex(idx);
  if (dead) { out.userData.alive = col; out.userData.dead = gray; }
  out.computeBoundingSphere();
  return out;
}

const GRAY = new T.Color(0x5a5f68);
function animateCharacter(m, dt, t, walk) {
  const a = Math.min(1, walk / 5);
  m.phase += dt * (2 + walk * 1.5);
  const s = Math.sin(m.phase);
  m.legL.rotation.x = s * 0.6 * a; m.legR.rotation.x = -s * 0.6 * a;
  m.armL.rotation.x = -s * 0.42 * a + (1 - a) * Math.sin(t * 1.3 + m.phase) * 0.03;
  m.armR.rotation.x = s * 0.42 * a;
  m.body.position.y = Math.abs(Math.cos(m.phase)) * 0.05 * a + (1 - a) * Math.sin(t * 2 + m.phase) * 0.01;
  m.body.rotation.x = 0.07 * a;
  if (m.mats.orb) m.mats.orb.position.y = 1.85 + Math.sin(t * 2.4) * 0.07;
}
function setCharacterDead(m, dead) {
  if (m.dead === dead) return;
  m.dead = dead;
  for (const mesh of m.baked) {
    const g = mesh.geometry, col = g.attributes.color;
    col.array.set(dead ? g.userData.dead : g.userData.alive); col.needsUpdate = true;
  }
  m.legL.rotation.x = 0; m.legR.rotation.x = 0;
}

// ------------------------------------------------------------------ Boss 共用零件
// 「顏料」：只用來記顏色的材質，bake() 會把顏色寫進頂點後丟掉。tip：往尖端漸層的顏色；flat：稜角分明的岩石／裝甲面。
const P = (color, o) => {
  const mt = new T.MeshStandardMaterial({ color, flatShading: !!(o && o.flat) });
  if (o && o.tip !== undefined) mt.userData.tip = new T.Color(o.tip);
  return mt;
};
/** 放一個零件：pos／rot／scale 都是 [x, y, z]。 */
function put(parent, g, mt, pos, rot, scale) {
  const o = new T.Mesh(g, mt);
  if (pos) o.position.set(pos[0], pos[1], pos[2]);
  if (rot) o.rotation.set(rot[0], rot[1], rot[2]);
  if (scale) o.scale.set(scale[0], scale[1], scale[2]);
  parent.add(o);
  return o;
}
const vec = (p) => new T.Vector3(p[0], p[1], p[2]);
const DOWN = new T.Vector3(0, -1, 0);
/** 肌肉／裝甲肢段：兩端圓、中段鼓起，從 a 接到 b。 */
function seg(parent, mt, a, b, r0, r1, bulge, sides) {
  const d = vec(b).sub(vec(a)), len = d.length(), k = bulge || 1.12, n = sides || 9;
  const g = geo('sg' + [r0, r1, len, k, n].map((v) => v.toFixed(2)).join(), () => {
    const pts = [], N = 3;
    for (let i = 0; i <= N; i++) { const q = i / N * PI / 2; pts.push(new T.Vector2(Math.sin(q) * r1, -len - Math.cos(q) * r1)); }
    for (const u of [0.72, 0.45, 0.22]) pts.push(new T.Vector2((r0 + (r1 - r0) * u) * (1 + (k - 1) * Math.sin(PI * (1 - u))), -len * u));
    for (let i = 0; i <= N; i++) { const q = PI / 2 * (1 - i / N); pts.push(new T.Vector2(Math.sin(q) * r0, Math.cos(q) * r0)); }
    return new T.LatheGeometry(pts, n);
  });
  const o = put(parent, g, mt, a);
  o.quaternion.setFromUnitVectors(DOWN, d.normalize());
  return o;
}
/** 彎曲、由粗變細的零件（角、刺、羽冠、尾巴）。 */
const horn = (parent, mt, pts, r0, r1, sg, radial) => put(parent, taper('hn' + JSON.stringify([pts, r0, r1, sg, radial]), pts, r0, r1, sg || 10, radial || 7), mt);
/** 表面凹凸不平的岩塊（同一位置的頂點位移一致，不會裂開）。 */
const crag = (r, detail, amp, seed) => geo('cg' + [r, detail, amp, seed].join(), () => {
  const g = new T.IcosahedronGeometry(r, detail), p = g.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), y = p.getY(i), z = p.getZ(i);
    const h = Math.sin(Math.round(x * 50) * 12.9898 + Math.round(y * 50) * 78.233 + Math.round(z * 50) * 37.719 + seed) * 43758.5453;
    const k = 1 + (h - Math.floor(h) - 0.5) * 2 * amp;
    p.setXYZ(i, x * k, y * k, z * k);
  }
  return g;
});
const octa = () => geo('octa', () => new T.OctahedronGeometry(1));
const cone = (sides) => geo('cone' + sides, () => { const g = new T.ConeGeometry(1, 1, sides); g.translate(0, 0.5, 0); return g; });
const blob = () => geo('blob', () => new T.SphereGeometry(1, 14, 10));
const bead = () => geo('bead', () => new T.SphereGeometry(1, 8, 6));

/** 火焰：加亮混合的錐體，底亮尖暗；搖晃寫在頂點著色器裡，所以整組可以合成一個網格。 */
const FLAME_T = { value: 0 };
function flameMat(color) {
  const mt = new T.MeshBasicMaterial({ color: new T.Color(color).multiplyScalar(1.6), vertexColors: true, transparent: true, blending: T.AdditiveBlending, depthWrite: false });
  mt.userData.flame = true; mt.userData.shared = true;
  mt.onBeforeCompile = (sh) => {
    sh.uniforms.uT = FLAME_T;
    sh.vertexShader = 'uniform float uT;\nattribute float aTip;\n' + sh.vertexShader.replace('#include <begin_vertex>',
      '#include <begin_vertex>\nfloat w = uT * 9.0 + position.x * 5.0 + position.z * 4.0;\ntransformed += vec3( sin( w ) * 0.10, sin( w * 1.37 ) * 0.22, cos( w * 0.8 ) * 0.10 ) * aTip;');
  };
  mt.customProgramCacheKey = () => 'flame';
  return mt;
}
const flameCone = (parent, mt, pos, rot, w, h) => put(parent, cone(7), mt, pos, rot, [w, h, w]);

/** 把每個關節底下的零件合成一個網格（會發光的依材質另外合），顏色寫進頂點。key 相同的模型共用合併後的幾何。
    joints：會動的群組，第一個是根；keep：只當位置標記的空物件。 */
function bake(m, key, joints, o, keep) {
  const set = new Set(joints), kept = new Set(keep || []);
  m.group.updateMatrixWorld(true);
  m.mats.skin = std(0xffffff, Object.assign({ vertexColors: true, roughness: 0.6, metalness: 0.05 }, o || {}));
  joints.forEach((root, ji) => {
    const inv = new T.Matrix4().copy(root.matrixWorld).invert();
    const buckets = new Map();
    root.traverse((n) => {
      if (!n.isMesh) return;
      let p = n.parent; while (!set.has(p)) p = p.parent;
      if (p !== root) return;
      const glows = n.material.userData.flame || n.material.emissive.getHex() !== 0;
      const mt = glows ? n.material : m.mats.skin;
      if (!buckets.has(mt)) buckets.set(mt, []);
      buckets.get(mt).push({ o: n, mat: new T.Matrix4().multiplyMatrices(inv, n.matrixWorld) });
    });
    let bi = 0;
    for (const [mt, list] of buckets) {
      const g = geo(`bk:${key}:${ji}:${bi++}`, () => mergeParts(list));
      for (const { o: n } of list) n.parent.remove(n);
      const out = new T.Mesh(g, mt);
      out.castShadow = mt === m.mats.skin;
      root.add(out);
    }
  });
  const empty = [];
  m.group.traverse((n) => { if (n.isGroup && !n.children.length && !set.has(n) && !kept.has(n)) empty.push(n); });
  for (const n of empty) n.parent.remove(n);
  m.fades = Object.values(m.mats).filter((x) => x.userData.fade);
  m.flames = Object.values(m.mats).filter((x) => x.userData.flame).map((x) => ({ x, base: x.color.clone() }));
  for (const x of Object.values(m.mats)) x.userData.shared = true;   // 材質不釋放：著色器留著，下一隻出場時不會再編譯一次
  return m;
}
/** 整隻淡出（0～1）：用網點鏤空，不會看到身體裡面的零件，也不用排序。 */
function setFade(m, k) {
  for (const x of m.fades) x.userData.fade.value = k;
  for (const { x, base } of m.flames) x.color.copy(base).multiplyScalar(k);
}

// ------------------------------------------------------------------ 迦樓羅（與分身）：修長的鳥人，肩後與腰後各一對翅膀
function garuda(tint, scale) {
  const main = new T.Color(tint || 0x46c0b4), mul = (k) => main.clone().multiplyScalar(k);
  const pa = {
    cover: P(mul(0.75), { tip: main.clone().lerp(new T.Color(0xffffff), 0.15) }),
    second: P(mul(0.34), { tip: mul(0.95) }),
    prime: P(mul(0.22), { tip: main.clone().lerp(new T.Color(0xffffff), 0.6) }),
    hair: P(mul(0.6), { tip: 0xe6fff4 }),
    skin: P(0x9a7f60), dark: P(0x40332a), gold: P(0xd9b355), claw: P(0x2c2420, { tip: 0xd8c09a }),
  };
  const mats = { eye: glowMat(0x9ffcff, 2.4) };
  const group = new T.Group(), float = new T.Group(); group.add(float);
  float.scale.setScalar((scale || 1) * 1.1);
  const F = (parent, mt, len, w, pos, rot) => put(parent, geo('fth2', () => { const g = new T.SphereGeometry(1, 8, 5); g.translate(0, 1, 0); return g; }), mt, pos, rot, [w, len / 2, w * 0.2]);

  // 軀幹：細腰、胸前羽甲
  put(float, geo('gTorso2', () => new T.LatheGeometry([
    [0, 2.35], [0.26, 2.42], [0.34, 2.6], [0.24, 2.92], [0.23, 3.05], [0.33, 3.4], [0.4, 3.68], [0.3, 3.88], [0.13, 3.98], [0, 4.0],
  ].map(([r, y]) => new T.Vector2(r, y)), 16)), pa.skin, null, null, [1, 1, 0.78]);
  for (let row = 0; row < 3; row++) for (let i = 0; i < 9; i++) {   // 羽甲：三排羽毛由肩披到腰上
    const a = (i - 4) * 0.42 + (row % 2) * 0.2, y = 3.86 - row * 0.2;
    F(float, row === 1 ? pa.second : pa.cover, 0.5, 0.12, [Math.sin(a) * (0.33 - row * 0.015), y, Math.cos(a) * 0.24], [0, 0, 0]).rotation.set(PI - 0.12, a, 0, 'YXZ');
  }
  for (const sx of [-1, 1]) put(float, blob(), pa.cover, [sx * 0.42, 3.84, 0], null, [0.2, 0.15, 0.18]);
  put(float, geo('gBelt2', () => { const g = new T.TorusGeometry(0.29, 0.05, 6, 18); g.rotateX(PI / 2); return g; }), pa.gold, [0, 2.72, 0], null, [1, 1, 0.85]);
  put(float, geo('gCollar2', () => { const g = new T.TorusGeometry(0.17, 0.045, 6, 16); g.rotateX(PI / 2); return g; }), pa.gold, [0, 3.95, 0]);
  put(float, geo('gNeck', () => new T.CylinderGeometry(0.1, 0.13, 0.3, 10)), pa.skin, [0, 4.08, 0]);
  // 腰羽與尾羽
  for (let i = 0; i < 11; i++) { const a = i / 11 * PI * 2; F(float, pa.second, 0.85 - Math.cos(a) * 0.15, 0.13, [Math.sin(a) * 0.27, 2.62, Math.cos(a) * 0.2], [0, 0, 0]).rotation.set(PI - 0.32, a, 0, 'YXZ'); }
  for (let i = 0; i < 7; i++) { const a = (i - 3) * 0.2; F(float, pa.prime, 2.0 - Math.abs(i - 3) * 0.16, 0.15, [Math.sin(a) * 0.2, 2.6, -0.2], [0, 0, 0]).rotation.set(PI + 0.55, a, 0, 'YXZ'); }

  // 長腿＋鳥爪
  const legs = [];
  for (const sx of [-1, 1]) {
    const leg = pivot(sx * 0.17, 2.5, 0);
    seg(leg, pa.skin, [0, 0, 0], [sx * 0.1, -0.9, 0.14], 0.18, 0.11, 1.15);
    seg(leg, pa.dark, [sx * 0.1, -0.9, 0.14], [sx * 0.14, -1.85, -0.12], 0.115, 0.055, 1.1);
    for (let k = 0; k < 4; k++) F(leg, pa.cover, 0.5, 0.09, [sx * 0.1 + Math.sin(k * 1.57) * 0.08, -0.82, 0.14 + Math.cos(k * 1.57) * 0.08], [0, 0, 0]).rotation.set(PI - 0.25, k * 1.57, 0, 'YXZ');
    for (const a of [-0.5, 0, 0.5, PI]) horn(leg, pa.claw, [[sx * 0.14, -1.85, -0.12], [sx * 0.14 + Math.sin(a) * 0.2, -1.92, -0.12 + Math.cos(a) * 0.2], [sx * 0.14 + Math.sin(a) * 0.36, -2.14, -0.12 + Math.cos(a) * 0.36]], 0.05, 0.008, 6, 5);
    float.add(leg); legs.push(leg);
  }
  // 頭：尖臉、金色額飾、往後掃的羽冠與長髮
  const head = pivot(0, 4.42, 0.02);
  put(head, blob(), pa.skin, [0, 0, 0], null, [0.24, 0.29, 0.26]);
  put(head, blob(), pa.skin, [0, -0.14, 0.09], null, [0.13, 0.16, 0.15]);
  for (const sx of [-1, 1]) {
    put(head, bead(), mats.eye, [sx * 0.095, 0.0, 0.225], [0, 0, sx * 0.35], [0.055, 0.026, 0.03]);
    horn(head, pa.gold, [[sx * 0.06, 0.13, 0.24], [sx * 0.24, 0.24, 0.1], [sx * 0.42, 0.5, -0.2]], 0.05, 0.01, 8, 5);
  }
  for (let i = 0; i < 7; i++) {
    const k = i - 3, off = k * 0.07;
    horn(head, i % 2 ? pa.cover : pa.hair, [[off, 0.18, 0.08], [off * 1.8, 0.5, -0.15], [off * 3, 0.78 - Math.abs(k) * 0.06, -0.55], [off * 4, 0.86 - Math.abs(k) * 0.12, -1.0 + Math.abs(k) * 0.1]], 0.075, 0.008, 10, 5);
  }
  const hair = new T.Group(); head.add(hair);
  for (let i = 0; i < 7; i++) {
    const off = (i - 3) * 0.1;
    horn(hair, pa.hair, [[off, 0.1, -0.16], [off * 1.6, -0.35, -0.42], [off * 2.2, -1.1, -0.6], [off * 2.8, -1.8 - (i % 2) * 0.25, -0.5]], 0.1, 0.015, 10, 5);
  }
  float.add(head);
  // 手臂＋長爪
  const arms = [];
  for (const sx of [-1, 1]) {
    const arm = pivot(sx * 0.42, 3.82, 0);
    seg(arm, pa.skin, [0, 0, 0], [0, -0.55, 0], 0.09, 0.065, 1.1);
    seg(arm, pa.dark, [0, -0.55, 0], [0, -1.1, 0.12], 0.075, 0.05, 1.1);
    for (let k = 0; k < 3; k++) F(arm, pa.second, 0.6, 0.09, [sx * 0.04, -0.5 - k * 0.14, -0.04], [0.5, 0, PI + sx * 0.5]);
    for (let k = -1; k <= 1; k++) horn(arm, pa.claw, [[k * 0.04, -1.1, 0.12], [k * 0.08, -1.28, 0.2], [k * 0.09, -1.48, 0.18]], 0.032, 0.004, 6, 5);
    arm.rotation.z = sx * 0.5;
    float.add(arm); arms.push(arm);
  }
  // 翅膀：上一對往上張、下一對往兩側平展；羽毛沿翅骨由朝下漸漸轉到朝外
  const wings = [];
  const wing = (sx, up) => {
    const w = up ? pivot(sx * 0.24, 3.75, -0.24) : pivot(sx * 0.16, 2.95, -0.2);
    const pts = (up ? [[0, 0, 0], [0.75, 0.75, -0.2], [1.8, 1.15, -0.3], [2.65, 1.75, -0.25], [3.15, 2.35, -0.15]]
      : [[0, 0, 0], [0.95, 0.2, -0.2], [2.0, 0.42, -0.3], [3.0, 0.3, -0.25], [3.7, -0.05, -0.1]]).map(([x, y, z]) => [sx * x, y, z]);
    horn(w, pa.cover, pts, 0.15, 0.035, 12, 6);
    const curve = new T.CatmullRomCurve3(pts.map(vec));
    // [數量, 起點, 終點, 長度起, 長度終, 寬, 角度起, 角度終, 顏料, 前後]
    const rows = up ? [[11, 0.05, 1, 0.5, 0.75, 0.15, 0.25, 1.9, pa.cover, 0.07], [9, 0.12, 0.72, 1.15, 1.65, 0.17, 0.2, 1.35, pa.second, 0.02], [8, 0.62, 1, 1.6, 1.7, 0.15, 1.15, 2.4, pa.prime, -0.03]]
      : [[11, 0.05, 1, 0.45, 0.7, 0.15, 0.1, 1.0, pa.cover, 0.07], [10, 0.08, 0.72, 0.95, 1.5, 0.17, 0.05, 0.6, pa.second, 0.02], [8, 0.62, 1, 1.6, 1.9, 0.15, 0.55, 1.5, pa.prime, -0.03]];
    for (const [n, u0, u1, l0, l1, wd, a0, a1, mt, dz] of rows) for (let i = 0; i < n; i++) {
      const k = i / (n - 1), p = curve.getPointAt(u0 + (u1 - u0) * k);
      F(w, mt, l0 + (l1 - l0) * k, wd, [p.x, p.y, p.z + dz], [0, sx * 0.15, PI + sx * (a0 + (a1 - a0) * k)]);
    }
    w.rotation.y = sx * 0.28;
    float.add(w); wings.push({ w, sx, up });
  };
  for (const sx of [-1, 1]) { wing(sx, true); wing(sx, false); }
  return bake({ group, float, head, hair, arms, legs, wings, mats, kind: 'garuda' }, 'garuda' + main.getHexString(), [float, head, hair, ...arms, ...legs, ...wings.map((x) => x.w)], { side: T.DoubleSide, roughness: 0.55 });
}
/** p：{ t 時間, raise 讀條舉起 0～1, strike 出招下揮 1→0, walk 步伐 0～1, phase 步伐相位, stomp 跺地 0～1 }。以下各 Boss 相同。 */
function animateGaruda(m, p) {
  const { t, raise, strike } = p;
  m.float.position.y = 0.45 + Math.sin(t * 1.5) * 0.16 + raise * 0.25 - strike * 0.35;
  m.float.rotation.x = p.walk * 0.25 + strike * 0.22 - raise * 0.08;
  for (const { w, sx, up } of m.wings) {
    const flap = Math.sin(t * (2.2 + raise * 3.4) - (up ? 0 : 0.7)) * (0.1 + raise * 0.12);
    w.rotation.z = sx * (flap + raise * (up ? 0.12 : 0.3) - strike * 0.45);
    w.rotation.y = sx * (0.28 - raise * 0.2 - strike * 0.5);
  }
  m.arms.forEach((a, i) => {
    const sx = i ? 1 : -1;
    a.rotation.z = sx * (0.5 + raise * 1.6 - strike * 0.3);
    a.rotation.x = -raise * 0.3 - strike * 1.2;
  });
  m.legs.forEach((l, i) => { l.rotation.x = 0.12 + Math.sin(t * 1.5 + i * 0.9) * 0.05 + p.walk * 0.4 + (i ? 0.1 : -0.08); });
  m.head.rotation.x = -0.18 * raise + 0.25 * strike + (1 - raise) * Math.sin(t * 0.9) * 0.05;
  m.hair.rotation.x = 0.08 + Math.sin(t * 1.7) * 0.06 + p.walk * 0.4 + raise * 0.15;
}

// ------------------------------------------------------------------ 伊弗利特（與分身）：深褐色四足巨獸，發光的捲角
const IF_HIP = [0, 2.45, -1.5];
function ifrit(variant) {
  const ghost = variant !== 'boss', blue = variant === 'blue';
  const flameCol = blue ? 0x4aa8ff : 0xff6a1a;
  const c = blue ? { skin: 0x2f4f94, mus: 0x4268b4, dark: 0x16294f, belly: 0x86a8e0, horn: 0x2a52a8, tip: 0xc8e6ff, claw: 0x101c38 }
    : { skin: 0x46302a, mus: 0x5e4032, dark: 0x271c18, belly: 0xa27450, horn: 0x8a3c12, tip: 0xffc058, claw: 0x1a110d };
  const pa = { skin: P(c.skin), mus: P(c.mus), dark: P(c.dark), belly: P(c.belly), horn: P(c.horn, { tip: c.tip }), spike: P(c.dark, { tip: c.tip }), claw: P(c.claw, { tip: c.belly }), bone: P(0xe8d8b8) };
  const mats = { flame: flameMat(flameCol), seam: glowMat(blue ? 0x8fd0ff : 0xff8a2a, 2.4), eye: glowMat(blue ? 0xbfe4ff : 0xffe14a, 3) };
  const group = new T.Group();
  const body = pivot(...IF_HIP); group.add(body);
  const tr = pivot(-IF_HIP[0], -IF_HIP[1], -IF_HIP[2]); body.add(tr);   // 以下零件用地面座標，方便對位
  const emit = [];
  const mark = (parent, x, y, z) => { const e = new T.Object3D(); e.position.set(x, y, z); parent.add(e); emit.push(e); };

  // 軀幹：後臀低、肩背高聳
  put(tr, blob(), pa.skin, [0, 2.5, -1.6], null, [0.92, 0.85, 0.95]);
  put(tr, blob(), pa.skin, [0, 2.72, -0.45], null, [0.95, 0.9, 1.35]);
  put(tr, blob(), pa.belly, [0, 2.38, 0.05], [-0.18, 0, 0], [0.78, 0.72, 1.45]);
  put(tr, blob(), pa.skin, [0, 3.2, 0.8], null, [1.3, 1.15, 1.15]);
  put(tr, blob(), pa.mus, [0, 3.85, 0.4], [0.25, 0, 0], [1.0, 0.62, 1.05]);
  for (let i = 0; i < 6; i++) { const z = 1.25 - i * 0.42, y = 2.0 + Math.abs(i - 1.5) * 0.02; horn(tr, pa.dark, [[-0.78, y + 0.45, z], [-0.45, y - 0.12, z + 0.04], [0, y - 0.3, z + 0.08]], 0.03, 0.055, 6, 5); horn(tr, pa.dark, [[0.78, y + 0.45, z], [0.45, y - 0.12, z + 0.04], [0, y - 0.3, z + 0.08]], 0.03, 0.055, 6, 5); }
  seg(tr, pa.mus, [0, 3.5, 1.2], [0, 3.35, 2.15], 0.78, 0.5, 1.05);
  for (const sx of [-1, 1]) {
    put(tr, blob(), pa.mus, [sx * 1.12, 3.4, 0.95], [0, 0, sx * 0.35], [0.72, 0.85, 0.75]);
    put(tr, blob(), pa.mus, [sx * 0.62, 2.55, -1.55], [0.2, 0, 0], [0.5, 0.8, 0.72]);
    // 體側的熔岩紋
    horn(tr, mats.seam, [[sx * 0.98, 3.3, 0.1], [sx * 1.0, 2.95, -0.35], [sx * 0.9, 3.05, -0.9], [sx * 0.8, 2.75, -1.4]], 0.045, 0.012, 12, 4);
    horn(tr, mats.seam, [[sx * 1.0, 2.95, -0.35], [sx * 0.95, 2.6, -0.2], [sx * 0.85, 2.45, 0.15]], 0.035, 0.01, 8, 4);
    horn(tr, mats.seam, [[sx * 0.62, 4.25, 0.75], [sx * 1.15, 3.95, 0.7], [sx * 1.62, 3.55, 1.0]], 0.04, 0.012, 8, 4);
  }
  // 背脊的尖刺（中間一排大、兩側各一排小）
  for (let i = 0; i < 9; i++) {
    const k = i / 8, z = 1.35 - k * 3.6, y = 4.3 + Math.sin(k * 2.2) * 0.12 - k * 1.15, h = 0.95 - k * 0.45;
    horn(tr, pa.spike, [[0, y - 0.1, z], [0, y + h * 0.6, z - h * 0.35], [0, y + h * 0.85, z - h * 1.05]], 0.17 - k * 0.05, 0.012, 7, 5);
    if (i % 2 === 0) for (const sx of [-1, 1]) horn(tr, pa.spike, [[sx * 0.5, y - 0.22, z - 0.1], [sx * 0.72, y + h * 0.28, z - 0.3], [sx * 0.82, y + h * 0.42, z - h * 0.95]], 0.12 - k * 0.03, 0.01, 6, 5);
  }
  // 頸後的火
  for (let i = 0; i < 12; i++) { const a = -1.35 + i * (2.7 / 11); flameCone(tr, mats.flame, [Math.sin(a) * 0.72, 3.65 + Math.cos(a) * 0.62, 1.15 - (i % 2) * 0.3], [-0.85, 0, -a * 0.75], 0.24, 1.15 + (i % 3) * 0.2); }
  mark(tr, 0, 4.8, 0.7); mark(tr, -0.7, 4.4, 0.6); mark(tr, 0.7, 4.4, 0.6);

  // 頭：低伸在前，兩對角（一對往上、一對大彎捲到臉側）
  const head = pivot(0, 3.3, 2.35);
  put(head, blob(), pa.skin, [0, 0.02, 0], null, [0.5, 0.45, 0.58]);
  put(head, blob(), pa.skin, [0, -0.1, 0.52], [0.18, 0, 0], [0.31, 0.24, 0.44]);
  put(head, blob(), pa.dark, [0, -0.33, 0.4], [0.3, 0, 0], [0.29, 0.13, 0.46]);
  put(head, octa(), pa.dark, [0, 0.24, 0.36], [0.2, 0, 0], [0.48, 0.11, 0.3]);
  for (const sx of [-1, 1]) {
    put(head, bead(), mats.eye, [sx * 0.24, 0.1, 0.43], [0, sx * 0.5, sx * 0.3], [0.1, 0.045, 0.05]);
    for (let k = 0; k < 3; k++) put(head, cone(5), pa.bone, [sx * (0.24 - k * 0.05), -0.2, 0.55 + k * 0.13], [PI, 0, 0], [0.035, 0.17 - k * 0.02, 0.035]);
    horn(head, pa.bone, [[sx * 0.24, -0.34, 0.6], [sx * 0.34, -0.2, 0.74], [sx * 0.33, 0.08, 0.8]], 0.055, 0.008, 6, 5);
    horn(head, pa.horn, [[sx * 0.36, 0.2, -0.05], [sx * 0.95, 0.62, -0.4], [sx * 1.5, 0.4, -0.55], [sx * 1.62, -0.25, -0.2], [sx * 1.35, -0.7, 0.4], [sx * 1.05, -0.55, 0.95]], 0.25, 0.02, 20, 8);
    horn(head, pa.horn, [[sx * 0.2, 0.36, 0], [sx * 0.38, 0.95, -0.3], [sx * 0.62, 1.55, -0.85], [sx * 0.6, 2.15, -1.05]], 0.17, 0.012, 14, 7);
  }
  tr.add(head);
  // 前肢：粗壯、兩段、大爪
  const arms = [];
  for (const sx of [-1, 1]) {
    const arm = pivot(sx * 1.25, 3.3, 1.0);
    seg(arm, pa.mus, [0, 0, 0], [sx * 0.3, -1.25, -0.12], 0.52, 0.36, 1.12);
    const fore = pivot(sx * 0.3, -1.25, -0.12);
    seg(fore, pa.skin, [0, 0, 0], [-sx * 0.05, -1.4, 0.32], 0.4, 0.3, 1.22);
    horn(fore, pa.spike, [[0, 0.05, -0.25], [sx * 0.08, 0.2, -0.65], [sx * 0.1, 0.55, -0.95]], 0.17, 0.012, 7, 5);
    horn(fore, mats.seam, [[sx * 0.4, -0.25, 0.12], [sx * 0.42, -0.65, 0.2], [sx * 0.3, -1.1, 0.42]], 0.035, 0.012, 7, 4);
    put(fore, blob(), pa.dark, [-sx * 0.05, -1.72, 0.45], null, [0.42, 0.24, 0.5]);
    for (let k = 0; k < 4; k++) horn(fore, pa.claw, [[-sx * 0.05 + (k - 1.5) * 0.2, -1.72, 0.75], [-sx * 0.05 + (k - 1.5) * 0.25, -1.7, 1.08], [-sx * 0.05 + (k - 1.5) * 0.27, -1.95, 1.3]], 0.085, 0.01, 6, 5);
    mark(fore, 0, -1.6, 0.5);
    arm.add(fore); tr.add(arm); arms.push({ arm, fore, sx });
  }
  // 尾巴＋尾焰
  const tail = pivot(0, 2.7, -2.3); tr.add(tail);
  horn(tail, pa.skin, [[0, 0, 0.2], [0, -0.25, -0.75], [0.1, -0.85, -1.55], [0.35, -0.95, -2.4]], 0.44, 0.07, 14, 8);
  for (let i = 0; i < 4; i++) horn(tail, pa.spike, [[0.02 * i, 0.2 - i * 0.24, -0.25 - i * 0.42], [0.02 * i, 0.55 - i * 0.26, -0.6 - i * 0.42], [0.03 * i, 0.62 - i * 0.28, -0.95 - i * 0.4]], 0.11 - i * 0.015, 0.01, 6, 5);
  for (let i = 0; i < 3; i++) flameCone(tail, mats.flame, [0.35, -0.95, -2.3], [-1.3 + i * 0.5, 0, (i - 1) * 0.5], 0.2, 0.9);
  // 後腿（不跟著身體抬起）
  const legs = [];
  for (const sx of [-1, 1]) {
    const leg = pivot(sx * 0.72, 2.4, -1.65);
    seg(leg, pa.skin, [0, 0, 0], [sx * 0.28, -0.95, 0.42], 0.55, 0.33, 1.15);
    seg(leg, pa.mus, [sx * 0.28, -0.95, 0.42], [sx * 0.3, -1.7, -0.25], 0.32, 0.19, 1.12);
    seg(leg, pa.skin, [sx * 0.3, -1.7, -0.25], [sx * 0.3, -2.15, 0.1], 0.2, 0.17);
    put(leg, blob(), pa.dark, [sx * 0.3, -2.22, 0.3], null, [0.3, 0.17, 0.4]);
    for (let k = -1; k <= 1; k++) horn(leg, pa.claw, [[sx * 0.3 + k * 0.18, -2.2, 0.5], [sx * 0.3 + k * 0.22, -2.18, 0.78], [sx * 0.3 + k * 0.23, -2.38, 0.95]], 0.07, 0.01, 6, 5);
    group.add(leg); legs.push(leg);
  }
  if (ghost) group.scale.setScalar(0.85);
  return bake({ group, body, head, arms, legs, tail, mats, emit, ghost, kind: 'ifrit', flameCol }, 'ifrit' + variant, [group, body, head, tail, ...legs, ...arms.map((x) => x.arm), ...arms.map((x) => x.fore)],
    { roughness: 0.58, emissive: blue ? 0x0a2a6a : 0x240a02, emissiveIntensity: ghost ? 1.1 : 0.5 });
}
function animateIfrit(m, p) {
  const { t, raise, strike, walk, phase } = p;
  // 讀條時前半身撐起，出招時往下砸
  m.body.rotation.x = -raise * 0.42 + strike * 0.12 + Math.sin(t * 1.6) * 0.012;
  m.body.position.y = IF_HIP[1] + Math.sin(t * 1.6) * 0.03 + Math.abs(Math.sin(phase)) * walk * 0.12;
  for (const { arm, fore, sx } of m.arms) {
    const st = Math.sin(phase + (sx > 0 ? 0 : PI)) * walk;
    arm.rotation.x = -raise * 0.75 + strike * 0.05 - st * 0.55;
    fore.rotation.x = raise * 0.35 - Math.max(0, st) * 0.5;
  }
  m.legs.forEach((l, i) => { l.rotation.x = -Math.sin(phase + (i ? PI : 0)) * walk * 0.55; });
  m.head.rotation.x = raise * 0.15 + strike * 0.2 + (1 - raise) * Math.sin(t * 0.9) * 0.05;
  m.head.rotation.y = (1 - raise) * Math.sin(t * 0.5) * 0.12;
  m.tail.rotation.y = Math.sin(t * 1.3) * 0.25; m.tail.rotation.x = raise * 0.3;
  m.mats.seam.emissiveIntensity = 2.0 + Math.sin(t * 2.6) * 0.5 + raise * 1.6 + strike;
}

// ------------------------------------------------------------------ 小怪與場上物件
function spiny() {
  const pa = { body: P(0x5fae34), spike: P(0x6fa03a, { tip: 0xf0ffc0 }) };
  const mats = { eye: glowMat(0xff4a2a, 2) };
  const group = new T.Group(), float = new T.Group(); group.add(float);
  put(float, blob(), pa.body, null, null, [0.6, 0.6, 0.6]);
  for (let i = 0; i < 18; i++) {
    const a = i * 2.39996, y = 1 - (i + 0.5) / 18 * 2, r = Math.sqrt(1 - y * y);
    const dir = new T.Vector3(Math.cos(a) * r, y, Math.sin(a) * r);
    put(float, cone(6), pa.spike, [dir.x * 0.5, dir.y * 0.5, dir.z * 0.5], null, [0.1, 0.55, 0.1]).quaternion.setFromUnitVectors(new T.Vector3(0, 1, 0), dir);
  }
  for (const sx of [-1, 1]) put(float, bead(), mats.eye, [sx * 0.2, 0.15, 0.52], null, [0.09, 0.09, 0.09]);
  return bake({ group, float, mats, kind: 'spiny' }, 'spiny', [float]);
}
function plume(color, glow) {
  const mats = { f: std(color || 0xf3eefe, { roughness: 0.4, emissive: glow || 0x6a4aa0, emissiveIntensity: 0.35, transparent: true }) };
  const group = new T.Group(), float = new T.Group(); group.add(float);
  const f = mesh(ball('plF', 1, 12, 8), mats.f); f.scale.set(0.28, 0.85, 0.07); f.rotation.z = 0.5;
  const quill = mesh(geo('plQ', () => new T.CylinderGeometry(0.02, 0.02, 1.8, 5)), std(0xb8a8d8)); quill.rotation.z = 0.5;
  float.add(f, quill);
  return { group, float, mats, kind: 'plume' };
}
/** 火獄之楔：岩座上的黑紅晶柱，中間透出發光的核心。 */
function nail() {
  const pa = { rock: P(0x6a2c1a, { flat: true }), base: P(0x33211a, { flat: true }) };
  const mats = { core: glowMat(0xff7a2a, 2.2) };
  const group = new T.Group(), crystal = new T.Group(); group.add(crystal);
  for (let i = 0; i < 4; i++) { const a = i / 4 * PI * 2 + 0.4; put(crystal, octa(), pa.rock, [Math.cos(a) * 0.5, 1.85 + (i % 2) * 0.25, Math.sin(a) * 0.5], [Math.sin(a) * 0.14, a, -Math.cos(a) * 0.14], [0.34, 1.7 - (i % 2) * 0.3, 0.34]); }
  put(crystal, octa(), mats.core, [0, 2.0, 0], null, [0.42, 1.75, 0.42]);
  put(group, crag(1.2, 1, 0.12, 5), pa.base, [0, 0.15, 0], null, [1, 0.32, 1]);
  return bake({ group, crystal, mats, kind: 'nail' }, 'nail', [group, crystal], { roughness: 0.6, emissive: 0x2a0802, emissiveIntensity: 0.5 });
}
function shard() {
  const mats = { c: glowMat(0xffd34d, 1.4, { metalness: 0.4 }) };
  const group = new T.Group(), float = new T.Group(); group.add(float);
  float.add(mesh(geo('shard', () => new T.OctahedronGeometry(0.55)), mats.c, 0, 1.3, 0));
  return { group, float, mats, kind: 'shard' };
}

// ------------------------------------------------------------------ 泰坦：前傾的岩石巨人，淺色鬃毛與根鬚狀的鬍子
function titan() {
  const F = { flat: true };
  const pa = { rock: P(0x6a4a36, F), dark: P(0x3e2c22, F), light: P(0x8a6446, F), mane: P(0xa87c5c, { tip: 0xffe4c8 }), root: P(0x5a3e2e, { tip: 0xd8b090 }), spike: P(0x4a3428, { flat: true, tip: 0xc09468 }) };
  const mats = { crack: glowMat(0xffa030, 1.6), eye: glowMat(0xffe27a, 3.2) };
  const group = new T.Group(), body = new T.Group(); group.add(body);
  // 粗短的腿＋大石塊腳
  const legs = [];
  for (const sx of [-1, 1]) {
    const leg = pivot(sx * 1.05, 2.5, -0.1);
    put(leg, crag(1, 1, 0.1, 1), pa.dark, [sx * 0.1, -0.5, 0.1], null, [0.85, 1.05, 0.9]);
    put(leg, crag(1, 1, 0.1, 2), pa.rock, [sx * 0.15, -1.45, 0], null, [0.78, 0.85, 0.82]);
    put(leg, crag(1, 1, 0.12, 3), pa.dark, [sx * 0.18, -2.15, 0.3], null, [0.98, 0.42, 1.2]);
    for (let k = -1; k <= 1; k++) put(leg, crag(1, 0, 0.1, 4), pa.light, [sx * 0.18 + k * 0.52, -2.25, 1.3], null, [0.28, 0.22, 0.34]);
    body.add(leg); legs.push(leg);
  }
  put(body, crag(1, 1, 0.1, 6), pa.dark, [0, 2.75, 0], null, [1.6, 0.85, 1.15]);
  // 上半身：樞軸在腰，往前傾
  const upper = pivot(0, 2.9, 0); body.add(upper);
  put(upper, crag(1, 2, 0.07, 7), pa.rock, [0, 1.35, 0.1], null, [2.15, 1.75, 1.6]);
  put(upper, crag(1, 1, 0.09, 8), pa.rock, [0, 2.5, -0.35], null, [2.35, 1.35, 1.5]);
  for (const sx of [-1, 1]) {
    put(upper, crag(1, 1, 0.08, 9), pa.light, [sx * 0.85, 1.95, 1.25], [0.2, sx * 0.25, 0], [0.98, 0.72, 0.5]);
    for (let k = 0; k < 3; k++) put(upper, crag(1, 1, 0.08, 10 + k), k % 2 ? pa.rock : pa.dark, [sx * 0.52, 1.1 - k * 0.42, 1.52 - k * 0.12], [0, sx * 0.2, 0], [0.56, 0.24, 0.32]);
    // 肩上的岩刺
    for (let k = 0; k < 3; k++) put(upper, cone(5), pa.spike, [sx * (1.5 + k * 0.5), 3.3 - k * 0.28, -0.5 - k * 0.12], [-0.5, 0, -sx * (0.25 + k * 0.28)], [0.32 - k * 0.04, 1.35 - k * 0.2, 0.32 - k * 0.04]);
  }
  for (let k = 0; k < 4; k++) put(upper, cone(5), pa.spike, [(k % 2 ? 0.45 : -0.45), 2.9 - k * 0.55, -1.45 - (k === 1 || k === 2 ? 0.2 : 0)], [-1.0 - k * 0.12, 0, 0], [0.36, 1.2, 0.36]);
  // 發光的裂紋
  for (const pts of [
    [[-1.35, 1.35, 1.36], [-0.6, 1.5, 1.72], [0.1, 1.42, 1.78], [0.9, 1.6, 1.62]],
    [[0.1, 2.5, 1.3], [0.05, 1.95, 1.72], [-0.05, 1.42, 1.8], [0.08, 0.6, 1.68]],
    [[-1.75, 2.3, 1.0], [-2.05, 1.7, 0.75], [-1.85, 1.0, 0.85]], [[1.75, 2.3, 1.0], [2.05, 1.7, 0.75], [1.85, 1.0, 0.85]],
    [[-1.0, 2.6, -1.55], [-0.5, 1.9, -1.62], [0.2, 1.5, -1.6], [0.6, 0.7, -1.45]],
  ]) horn(upper, mats.crack, pts, 0.075, 0.03, 10, 4);
  // 手臂：巨石肩、上臂、前臂、大拳頭
  const arms = [];
  for (const sx of [-1, 1]) {
    const arm = pivot(sx * 2.2, 2.45, 0.05);
    put(arm, crag(1, 1, 0.1, 14), pa.rock, [sx * 0.1, 0.1, 0], null, [1.12, 1.0, 1.08]);
    put(arm, crag(1, 1, 0.1, 15), pa.dark, [sx * 0.2, -1.05, 0], null, [0.72, 0.95, 0.75]);
    const fore = pivot(sx * 0.22, -1.8, 0);
    put(fore, crag(1, 1, 0.1, 16), pa.rock, [0, -0.7, 0.1], null, [0.85, 1.1, 0.88]);
    put(fore, crag(1, 1, 0.1, 17), pa.light, [0, -1.95, 0.25], null, [0.92, 0.72, 0.95]);
    for (let k = 0; k < 3; k++) put(fore, crag(1, 0, 0.1, 18), pa.dark, [(k - 1) * 0.55, -2.25, 0.95], null, [0.3, 0.32, 0.3]);
    put(fore, cone(5), pa.spike, [sx * 0.55, -0.3, -0.3], [-0.7, 0, -sx * 0.8], [0.26, 1.0, 0.26]);
    horn(fore, mats.crack, [[sx * 0.55, -0.2, 0.75], [sx * 0.3, -0.75, 0.98], [sx * 0.5, -1.3, 0.85]], 0.055, 0.025, 7, 4);
    fore.rotation.x = -0.3; arm.add(fore); arm.rotation.z = sx * 0.2;
    upper.add(arm); arms.push({ arm, fore, sx });
  }
  // 頭：低埋在肩膀前方；鬃毛往後上方豎起、鬍鬚像樹根
  const head = pivot(0, 3.15, 1.2);
  put(head, crag(1, 1, 0.08, 20), pa.rock, [0, 0, 0], null, [0.66, 0.62, 0.66]);
  put(head, crag(1, 1, 0.08, 21), pa.dark, [0, -0.42, 0.22], null, [0.52, 0.3, 0.46]);
  put(head, octa(), pa.dark, [0, 0.2, 0.52], [0.25, 0, 0], [0.62, 0.14, 0.26]);
  put(head, octa(), pa.light, [0, -0.08, 0.66], null, [0.13, 0.22, 0.14]);
  for (const sx of [-1, 1]) {
    put(head, bead(), mats.eye, [sx * 0.25, 0.05, 0.6], [0, 0, sx * 0.25], [0.13, 0.06, 0.06]);
    horn(head, pa.root, [[sx * 0.42, 0.25, 0.2], [sx * 0.85, 0.5, 0.05], [sx * 1.25, 0.42, -0.1], [sx * 1.6, 0.75, -0.2]], 0.13, 0.02, 10, 5);
    horn(head, pa.root, [[sx * 0.85, 0.5, 0.05], [sx * 1.0, 0.85, 0], [sx * 1.3, 1.1, -0.15]], 0.09, 0.015, 8, 5);
  }
  for (let i = 0; i < 13; i++) {
    const k = (i - 6) / 6, h = 1.55 - Math.abs(k) * 0.55 + (i % 2) * 0.2;
    horn(head, pa.mane, [[k * 0.45, 0.42 - Math.abs(k) * 0.12, 0.25 - (i % 3) * 0.12], [k * 0.75, 0.42 + h * 0.6, -0.1], [k * 1.05, 0.42 + h * 0.85, -0.85], [k * 1.2, 0.2 + h * 0.6, -1.75 - (i % 2) * 0.35]], 0.19, 0.02, 10, 5);
  }
  for (let i = 0; i < 7; i++) { const k = (i - 3) / 3; horn(head, pa.root, [[k * 0.36, -0.55, 0.45 - Math.abs(k) * 0.12], [k * 0.5, -0.9, 0.62], [k * 0.62 + (i % 2) * 0.08, -1.3 - (1 - Math.abs(k)) * 0.3, 0.55]], 0.09, 0.015, 7, 5); }
  upper.add(head);
  return bake({ group, body, upper, head, arms, legs, mats, kind: 'titan' }, 'titan', [body, upper, head, ...legs, ...arms.map((x) => x.arm), ...arms.map((x) => x.fore)], { roughness: 0.95, metalness: 0 });
}
function animateTitan(m, p) {
  const { t, raise, strike, walk, phase } = p, st = Math.sin(p.stomp * PI);
  m.body.position.y = Math.sin(t * 0.9) * 0.03 - st * 0.2 + Math.abs(Math.sin(phase)) * walk * 0.15;
  m.upper.rotation.x = 0.14 - raise * 0.24 + strike * 0.3 + st * 0.12;
  m.upper.scale.setScalar(1 + Math.sin(t * 1.6) * 0.008);
  m.legs[0].rotation.x = -st * 0.55 - Math.sin(phase) * walk * 0.45; m.legs[1].rotation.x = Math.sin(phase) * walk * 0.45;
  for (const { arm, fore, sx } of m.arms) {
    arm.rotation.x = -raise * 2.1 - strike * 0.9 + st * 0.4 + (1 - raise) * Math.sin(t * 1.1 + sx) * 0.04 + sx * Math.sin(phase) * walk * 0.35;
    arm.rotation.z = sx * (0.2 + raise * 0.3);
    fore.rotation.x = -0.35 - raise * 0.5 + strike * 0.3;
  }
  m.head.rotation.x = -0.14 - raise * 0.15 + strike * 0.2 + (1 - raise) * Math.sin(t * 0.7) * 0.03;
  m.mats.crack.emissiveIntensity = 1.5 + Math.sin(t * 3.1) * 0.35 + raise * 1.2 + strike;
}
/** 爆破岩石：岩球＋發光的裂口（讀條爆炸時越來越亮）。 */
function bomb() {
  const pa = { rock: P(0x6a4a30, { flat: true }) }, mats = { vent: glowMat(0xff7a2a, 1.5) };
  const group = new T.Group(), float = new T.Group(); group.add(float);
  put(float, crag(0.95, 1, 0.08, 30), pa.rock, [0, 0.95, 0]);
  for (let i = 0; i < 7; i++) {
    const a = i * 2.39996, y = 1 - (i + 0.5) / 7 * 1.6, r = Math.sqrt(Math.max(0, 1 - y * y));
    put(float, bead(), mats.vent, [Math.cos(a) * r * 0.86, 0.95 + y * 0.86, Math.sin(a) * r * 0.86], null, [0.2, 0.09, 0.2]).lookAt(0, 0.95, 0);
  }
  return bake({ group, float, mats, kind: 'bomb' }, 'bomb', [float], { roughness: 0.95 });
}
/** 花崗石牢：一圈往內傾的石柱＋頂蓋，被關的人在裡面看得到。 */
function gaol() {
  const pa = { rock: P(0x7a6048, { flat: true }), dark: P(0x4a3a2a, { flat: true }) };
  const mats = { glow: glowMat(0xffc070, 1.2, { transparent: true, opacity: 0.35 }) };
  const group = new T.Group();
  for (let i = 0; i < 7; i++) {
    const a = i / 7 * PI * 2;
    put(group, geo('gPillar', () => { const g = new T.BoxGeometry(0.42, 2.6, 0.42); g.translate(0, 1.3, 0); return g; }), i % 2 ? pa.rock : pa.dark, [Math.cos(a), 0, Math.sin(a)], [-Math.sin(a) * 0.14, -a, Math.cos(a) * 0.14]);
  }
  put(group, crag(0.9, 1, 0.08, 31), pa.rock, [0, 2.75, 0], null, [1.25, 0.45, 1.25]);
  put(group, geo('gBase', () => { const g = new T.TorusGeometry(1.05, 0.22, 6, 14); g.rotateX(PI / 2); return g; }), pa.dark, [0, 0.12, 0]);
  put(group, geo('gGlow', () => new T.CylinderGeometry(0.95, 0.95, 2.4, 14, 1, true)), mats.glow, [0, 1.2, 0]);
  return bake({ group, mats, kind: 'gaol' }, 'gaol', [group], { roughness: 0.95 });
}

// ------------------------------------------------------------------ P4
/** 究極神兵：黑鋼半人馬。四足獸身、前方立起人形上半身，紅色翼膜與胸腹，粗尾。 */
function ultima() {
  const F = { flat: true };
  const pa = { steel: P(0x4a505e, F), dark: P(0x282b34, F), edge: P(0x7d879a, F), red: P(0xa82430, F), wing: P(0x8c1c28), bone: P(0x3a3e4a, { tip: 0xaab4c6 }), claw: P(0x3a3e4a, { tip: 0xe2e8f2 }), sinew: P(0x3a2228, { tip: 0xc03040 }) };
  const mats = { core: glowMat(0x7ad8ff, 1.5), eye: glowMat(0xff3020, 3.4), vein: glowMat(0xff4a3a, 1.2) };
  const group = new T.Group(), body = new T.Group(); group.add(body);
  // 獸身
  put(body, blob(), pa.dark, [0, 3.0, -0.7], null, [1.0, 0.85, 1.9]);
  put(body, blob(), pa.steel, [0, 3.1, 0.75], null, [1.12, 0.98, 0.95]);
  put(body, blob(), pa.steel, [0, 3.0, -2.1], null, [1.0, 0.92, 0.85]);
  put(body, blob(), pa.red, [0, 2.62, 0.55], [-0.5, 0, 0], [0.7, 0.55, 1.1]);
  for (let i = 0; i < 6; i++) put(body, octa(), i % 2 ? pa.edge : pa.steel, [0, 3.82 - Math.abs(i - 1) * 0.04, -0.1 - i * 0.5], [-0.55, 0, 0], [0.42 - i * 0.03, 0.17, 0.5]);
  for (const sx of [-1, 1]) for (let i = 0; i < 4; i++) horn(body, pa.bone, [[sx * 0.55, 3.55, -0.05 - i * 0.42], [sx * 1.08, 3.1, -0.15 - i * 0.42], [sx * 0.85, 2.4, -0.05 - i * 0.42]], 0.09, 0.03, 8, 5);
  // 四條腿：大腿裝甲、反折的小腿、三爪
  const legs = [];
  for (const [sx, front] of [[-1, true], [1, true], [-1, false], [1, false]]) {
    const leg = front ? pivot(sx * 0.95, 3.05, 0.95) : pivot(sx * 0.85, 2.95, -2.05);
    const kn = front ? [sx * 0.55, -1.15, 0.45] : [sx * 0.5, -1.05, 0.35], an = front ? [sx * 0.6, -2.35, 0.1] : [sx * 0.55, -2.15, -0.45], ft = -leg.position.y + 0.22;
    seg(leg, pa.steel, [0, 0, 0], kn, 0.58, 0.36, 1.15, 8);
    put(leg, octa(), pa.edge, [sx * 0.42, -0.4, 0.25], [0.25, 0, sx * 0.4], [0.36, 0.78, 0.5]);
    put(leg, octa(), pa.red, [kn[0], kn[1] + 0.05, kn[2] + 0.16], null, [0.3, 0.42, 0.3]);
    seg(leg, pa.dark, kn, an, 0.36, 0.22, 1.2, 8);
    horn(leg, pa.bone, [[kn[0], kn[1], kn[2] - 0.2], [kn[0], kn[1] + 0.25, kn[2] - 0.55], [kn[0] + sx * 0.05, kn[1] + 0.7, kn[2] - 0.8]], 0.13, 0.012, 6, 5);
    put(leg, blob(), pa.steel, [an[0], ft, an[2] + 0.3], null, [0.4, 0.24, 0.52]);
    seg(leg, pa.dark, an, [an[0], ft + 0.1, an[2] + 0.2], 0.22, 0.2, 1, 8);
    for (let k = -1; k <= 1; k++) horn(leg, pa.claw, [[an[0] + k * 0.24, ft + 0.02, an[2] + 0.6], [an[0] + k * 0.32, ft + 0.05, an[2] + 0.95], [an[0] + k * 0.35, ft - 0.2, an[2] + 1.2]], 0.1, 0.012, 6, 5);
    body.add(leg); legs.push(leg);
  }
  // 尾
  const tail = pivot(0, 3.1, -2.7); body.add(tail);
  horn(tail, pa.sinew, [[0, 0, 0.2], [0, 0.15, -0.9], [0.2, -0.45, -1.8], [0.65, -1.1, -2.5], [1.2, -1.1, -3.1]], 0.46, 0.04, 16, 7);
  for (let i = 0; i < 5; i++) put(tail, octa(), pa.steel, [0.02 + i * i * 0.022, 0.32 - i * i * 0.055, -0.25 - i * 0.44], [-0.2 - i * 0.12, 0, 0], [0.3 - i * 0.04, 0.16, 0.42 - i * 0.03]);

  // 人形上半身
  const upper = pivot(0, 3.5, 0.75); body.add(upper);
  seg(upper, pa.red, [0, 0.9, 0.08], [0, -0.3, 0.1], 0.66, 0.78, 1, 10);
  for (let i = 0; i < 4; i++) put(upper, octa(), pa.dark, [0, 0.05 + i * 0.3, 0.55 + i * 0.02], [0.15, 0, 0], [0.52 + i * 0.05, 0.11, 0.3]);
  put(upper, blob(), pa.steel, [0, 1.75, 0], null, [1.22, 0.82, 0.8]);
  put(upper, octa(), pa.dark, [0, 1.95, -0.55], null, [1.1, 0.95, 0.5]);
  for (const sx of [-1, 1]) {
    put(upper, octa(), pa.edge, [sx * 0.56, 1.85, 0.62], [0.1, sx * 0.35, sx * 0.35], [0.66, 0.42, 0.26]);
    put(upper, octa(), pa.red, [sx * 0.55, 1.35, 0.6], [0, sx * 0.3, -sx * 0.4], [0.5, 0.2, 0.22]);
    horn(upper, mats.vein, [[sx * 0.18, 1.62, 0.92], [sx * 0.5, 1.45, 0.86], [sx * 0.85, 1.6, 0.6]], 0.035, 0.012, 7, 4);
  }
  put(upper, blob(), mats.core, [0, 1.62, 0.8], null, [0.24, 0.3, 0.2]);
  // 手臂：層疊肩甲、細長前臂、利爪
  const arms = [];
  for (const sx of [-1, 1]) {
    const arm = pivot(sx * 1.35, 2.0, 0);
    for (let k = 0; k < 3; k++) put(arm, octa(), [pa.steel, pa.edge, pa.red][k], [sx * (0.22 + k * 0.06), 0.3 - k * 0.32, 0], [0, 0, -sx * (0.35 - k * 0.2)], [0.86 - k * 0.12, 0.3, 0.72 - k * 0.08]);
    horn(arm, pa.bone, [[sx * 0.55, 0.35, 0], [sx * 0.95, 0.75, -0.1], [sx * 1.05, 1.3, -0.3]], 0.16, 0.012, 8, 5);
    seg(arm, pa.dark, [sx * 0.1, 0, 0], [sx * 0.35, -1.25, 0], 0.34, 0.25, 1.12, 8);
    const fore = pivot(sx * 0.35, -1.25, 0);
    seg(fore, pa.steel, [0, 0, 0], [0, -1.35, 0.15], 0.3, 0.24, 1.3, 8);
    put(fore, octa(), pa.edge, [sx * 0.18, -0.6, 0], null, [0.2, 0.7, 0.34]);
    horn(fore, pa.bone, [[0, 0, -0.18], [sx * 0.05, 0.12, -0.55], [sx * 0.05, 0.5, -0.85]], 0.12, 0.012, 6, 5);
    put(fore, blob(), pa.dark, [0, -1.5, 0.18], null, [0.24, 0.24, 0.24]);
    for (let k = 0; k < 4; k++) horn(fore, pa.claw, [[(k - 1.5) * 0.12, -1.6, 0.25], [(k - 1.5) * 0.2, -1.9, 0.42], [(k - 1.5) * 0.2, -2.25, 0.36]], 0.07, 0.008, 6, 5);
    fore.rotation.x = -0.5; arm.add(fore); arm.rotation.z = sx * 0.28;
    upper.add(arm); arms.push({ arm, fore, sx });
  }
  // 頭：尖下巴、後掠的角冠、紅眼
  const head = pivot(0, 2.85, 0.25);
  seg(upper, pa.dark, [0, 2.75, 0.15], [0, 2.3, 0], 0.26, 0.4, 1, 8);
  put(head, octa(), pa.steel, [0, 0.12, 0], null, [0.42, 0.58, 0.55]);
  put(head, octa(), pa.dark, [0, -0.18, 0.22], [0.4, 0, 0], [0.28, 0.42, 0.3]);
  put(head, octa(), pa.edge, [0, 0.38, 0.25], [0.6, 0, 0], [0.22, 0.46, 0.14]);
  for (const sx of [-1, 1]) {
    put(head, bead(), mats.eye, [sx * 0.16, 0.08, 0.37], [0, sx * 0.4, sx * 0.4], [0.1, 0.035, 0.05]);
    horn(head, pa.bone, [[sx * 0.25, 0.35, 0.05], [sx * 0.6, 0.7, -0.25], [sx * 0.72, 1.15, -0.8]], 0.14, 0.012, 10, 5);
    horn(head, pa.bone, [[sx * 0.3, 0.05, 0], [sx * 0.62, 0.1, -0.3], [sx * 0.75, 0.3, -0.8]], 0.1, 0.012, 8, 5);
  }
  horn(head, pa.bone, [[0, 0.55, 0.1], [0, 1.0, -0.05], [0, 1.4, -0.45]], 0.1, 0.012, 8, 5);
  upper.add(head);
  // 龍翼：骨架＋扇貝形翼膜
  const wings = [];
  const EL = [1.25, 1.45], TIPS = [[4.0, 2.35], [4.1, 0.55], [3.05, -0.85], [1.5, -1.55]];
  for (const sx of [-1, 1]) {
    const w = pivot(sx * 0.55, 2.1, -0.65);
    put(w, geo('uMembrane' + sx, () => {
      const s = new T.Shape(); s.moveTo(0, 0); s.lineTo(sx * EL[0], EL[1]); s.lineTo(sx * TIPS[0][0], TIPS[0][1]);
      for (let i = 1; i < TIPS.length; i++) {
        const a = TIPS[i - 1], b = TIPS[i], mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2, k = 0.72;
        s.quadraticCurveTo(sx * (EL[0] + (mx - EL[0]) * k), EL[1] + (my - EL[1]) * k, sx * b[0], b[1]);
      }
      s.quadraticCurveTo(sx * 0.7, -0.6, 0, -0.5);
      const g = new T.ShapeGeometry(s, 6), p = g.attributes.position;
      for (let i = 0; i < p.count; i++) p.setZ(i, -0.12 * Math.sin(Math.abs(p.getX(i)) * 0.8));
      return g;
    }), pa.wing);
    horn(w, pa.bone, [[0, 0, 0], [sx * 0.7, 0.55, -0.05], [sx * EL[0], EL[1], -0.08]], 0.2, 0.13, 8, 6);
    for (const [x, y] of TIPS) horn(w, pa.bone, [[sx * EL[0], EL[1], -0.08], [sx * (EL[0] + (x - EL[0]) * 0.5), EL[1] + (y - EL[1]) * 0.42, -0.14], [sx * x, y, -0.02]], 0.11, 0.015, 9, 5);
    horn(w, pa.claw, [[sx * EL[0], EL[1], -0.05], [sx * (EL[0] - 0.05), EL[1] + 0.35, 0.05], [sx * (EL[0] + 0.15), EL[1] + 0.7, 0.2]], 0.11, 0.01, 6, 5);
    w.rotation.y = sx * 0.45;
    upper.add(w); wings.push({ w, sx });
  }
  return bake({ group, body, upper, legs, arms, head, wings, tail, mats, kind: 'ultima' }, 'ultima', [body, upper, head, tail, ...legs, ...arms.map((x) => x.arm), ...arms.map((x) => x.fore), ...wings.map((x) => x.w)], { roughness: 0.42, metalness: 0.25, side: T.DoubleSide });
}
function animateUltima(m, p) {
  const { t, raise, strike, walk, phase } = p;
  m.body.position.y = Math.sin(t * 1.2) * 0.03 + Math.abs(Math.sin(phase)) * walk * 0.12;
  m.upper.rotation.x = 0.05 - raise * 0.16 + strike * 0.3 + Math.sin(t * 1.2) * 0.012;
  for (const { arm, fore, sx } of m.arms) {
    arm.rotation.x = -raise * 1.9 - strike * 0.8 + (1 - raise) * Math.sin(t * 0.9 + sx) * 0.05;
    arm.rotation.z = sx * (0.28 + raise * 0.4);
    fore.rotation.x = -0.5 - raise * 0.4 + strike * 0.3;
  }
  m.legs.forEach((l, i) => { l.rotation.x = -Math.sin(phase + (i === 0 || i === 3 ? 0 : PI)) * walk * 0.45; });
  for (const { w, sx } of m.wings) { w.rotation.z = sx * (Math.sin(t * 1.4) * 0.05 + raise * 0.3 - strike * 0.35); w.rotation.y = sx * (0.45 - raise * 0.25); }
  m.tail.rotation.y = Math.sin(t * 0.9) * 0.2;
  m.head.rotation.x = -raise * 0.12 + strike * 0.15 + (1 - raise) * Math.sin(t * 0.7) * 0.04;
  m.mats.core.emissiveIntensity = 1.4 + Math.sin(t * 3) * 0.3 + raise * 1.2 + strike;
}
/** 拉哈布雷亞：黑色長袍、兜帽、白髮、紅色面紋，飄在空中。 */
function lahabrea() {
  const pa = { robe: P(0x2e2838), fold: P(0x453c56), red: P(0xa81c20), mask: P(0xeae2d2), hair: P(0xd8d4dc), gold: P(0xc8a048) };
  const mats = { glow: glowMat(0xff3a3a, 2.4) };
  const group = new T.Group(), float = new T.Group(); group.add(float);
  put(float, geo('lRobe2', () => new T.LatheGeometry([[0.62, 0.25], [0.78, 0.3], [0.62, 0.8], [0.42, 1.5], [0.34, 1.95], [0.42, 2.3], [0.46, 2.55], [0.28, 2.72], [0, 2.76]].map(([r, y]) => new T.Vector2(r, y)), 14)), pa.robe, null, null, [1, 1, 0.85]);
  for (let i = 0; i < 7; i++) { const a = i / 7 * PI * 2 + 0.45; horn(float, pa.fold, [[Math.sin(a) * 0.36, 1.9, Math.cos(a) * 0.31], [Math.sin(a) * 0.56, 1.1, Math.cos(a) * 0.48], [Math.sin(a) * 0.8, 0.28, Math.cos(a) * 0.68]], 0.03, 0.09, 8, 5); }
  put(float, geo('lSash2', () => { const g = new T.BoxGeometry(0.2, 1.5, 0.05); g.translate(0, -0.75, 0); return g; }), pa.red, [0, 1.95, 0.32], [-0.2, 0, 0]);
  put(float, geo('lBelt', () => { const g = new T.TorusGeometry(0.35, 0.045, 6, 16); g.rotateX(PI / 2); return g; }), pa.gold, [0, 1.95, 0], null, [1, 1, 0.85]);
  for (const sx of [-1, 1]) {
    horn(float, pa.red, [[sx * 0.36, 2.55, 0], [sx * 0.72, 2.68, 0], [sx * 0.98, 2.95, -0.05]], 0.19, 0.015, 8, 6);
    seg(float, pa.robe, [sx * 0.44, 2.45, 0], [sx * 0.72, 1.85, 0.12], 0.14, 0.12);
    horn(float, pa.robe, [[sx * 0.72, 1.85, 0.12], [sx * 0.8, 1.6, 0.35], [sx * 0.82, 1.4, 0.45]], 0.12, 0.2, 6, 8);
    put(float, bead(), pa.mask, [sx * 0.82, 1.42, 0.52], null, [0.07, 0.1, 0.07]);
  }
  put(float, blob(), pa.robe, [0, 2.95, -0.04], null, [0.31, 0.36, 0.33]);
  put(float, cone(8), pa.robe, [0, 3.1, -0.12], [-0.6, 0, 0], [0.24, 0.45, 0.22]);
  put(float, blob(), pa.mask, [0, 2.92, 0.12], null, [0.2, 0.25, 0.2]);
  for (const sx of [-1, 1]) {
    horn(float, pa.hair, [[sx * 0.1, 3.14, 0.22], [sx * 0.23, 2.95, 0.24], [sx * 0.22, 2.62, 0.26]], 0.06, 0.015, 7, 5);
    horn(float, pa.red, [[sx * 0.04, 3.02, 0.31], [sx * 0.12, 2.9, 0.31], [sx * 0.1, 2.76, 0.28]], 0.02, 0.008, 6, 4);
    put(float, bead(), mats.glow, [sx * 0.085, 2.95, 0.3], null, [0.045, 0.022, 0.03]);
  }
  return bake({ group, float, mats, kind: 'lahabrea' }, 'lahabrea', [float], { roughness: 0.75, side: T.DoubleSide });
}
/** 以太炸彈：浮空的紫色能量球（外殼半透明）。 */
function orb() {
  const mats = { core: glowMat(0xc27aff, 2.6, { transparent: true, opacity: 0.95 }), shell: glowMat(0x8a4ad8, 0.9, { transparent: true, opacity: 0.3, depthWrite: false }) };
  const group = new T.Group(), float = new T.Group(); group.add(float);
  float.add(mesh(ball('oCore', 0.5, 16, 12), mats.core, 0, 0, 0));
  const shell = mesh(ball('oShell', 0.95, 18, 14), mats.shell, 0, 0, 0); shell.castShadow = false; float.add(shell);
  float.position.y = 1.4;
  return { group, float, mats, kind: 'orb' };
}
/** 魔導浮游炮：浮空的三角錐砲台，紅色感應眼。 */
function bit() {
  const pa = { body: P(0x8a92a6, { flat: true }), fin: P(0x4a5062, { flat: true }), red: P(0xa82430, { flat: true }) };
  const mats = { eye: glowMat(0xff4a3a, 2.4) };
  const group = new T.Group(), float = new T.Group(); group.add(float);
  put(float, octa(), pa.body, null, null, [0.55, 0.72, 0.55]);
  for (let i = 0; i < 3; i++) {
    const a = i * 2.094;
    put(float, octa(), pa.fin, [Math.cos(a) * 0.62, 0.05, Math.sin(a) * 0.62], [0, -a, 0.35], [0.5, 0.16, 0.24]);
    put(float, octa(), pa.red, [Math.cos(a) * 0.98, 0.2, Math.sin(a) * 0.98], [0, -a, 0.9], [0.32, 0.07, 0.12]);
  }
  put(float, bead(), mats.eye, [0, 0.05, 0.46], null, [0.16, 0.16, 0.12]);
  return bake({ group, float, mats, kind: 'bit' }, 'bit', [float], { roughness: 0.4, metalness: 0.2 });
}

root.UWU_MODELS = { RIM, FLAME_T, setFade, character, animateCharacter, setCharacterDead, garuda, animateGaruda, ifrit, animateIfrit, titan, animateTitan, bomb, gaol, spiny, plume, nail, shard, ultima, animateUltima, lahabrea, bit, orb };
})(window);
