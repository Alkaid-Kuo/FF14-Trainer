/* 骨架模型與動作：模型本體在 assets/*.glb（art/ 產生），這裡只負責材質與擺姿勢。
   骨頭在靜止姿勢都沒有旋轉，所以 rotation.x 就是繞模型的左右軸轉。 */
(function (root) {
'use strict';
const T = root.THREE, A = root.UWU_ASSETS, MD = root.UWU_MODELS;
const PI = Math.PI, sin = Math.sin, max = Math.max;

/** 建模型。o.glow：自發光強度；o.swap：換色（貼圖的紅綠藍對調順序）。貼圖共用，材質每隻一份（淡出要各自控制）。 */
function make(name, kind, o) {
  o = o || {};
  const r = A.rigged(name, (m) => {
    const mt = MD.hook(new T.MeshStandardMaterial(m.o), true, o);
    if (m.o.emissiveMap) mt.emissiveIntensity = o.glow || 3;
    return mt;
  });
  const group = new T.Group(); group.add(r.group);
  if (o.scale) r.group.scale.setScalar(o.scale);
  const rest = {}; for (const k in r.bones) rest[k] = r.bones[k].position.clone();
  return { group, kind, b: r.bones, rest, mat: r.mats[0], fades: r.mats, flames: [], emit: [] };
}
/** 掛在骨頭上的發射點（粒子用），pos 是模型座標。 */
function emitter(m, bone, pos) {
  const e = new T.Object3D(), w = new T.Vector3(); let b = m.b[bone];
  for (let x = b; x && x.isBone; x = x.parent) w.add(x.position);
  e.position.set(pos[0], pos[1], pos[2]).sub(w); b.add(e); m.emit.push(e);
}

// ------------------------------------------------------------------ 伊弗利特
function ifrit(variant) {
  const m = make('ifrit', 'ifrit', { glow: 5, swap: variant === 'blue' ? 'bgr' : undefined, scale: variant === 'boss' ? 1.07 : 0.92 });
  m.flameCol = variant === 'blue' ? 0x5ab4ff : 0xff7a2a; m.at = { hand: where(m.b['hand.R']).p, foot: where(m.b['foot.R']).p }; m.rush = 0; m.was = [0, 0, 0];      // at：靜止時手腕、腳跟的位置；rush、was：俯衝的程度、上一幀的時間與位置
  for (const s of [-1, 1]) emitter(m, 'chest', [s * 0.8, 5.65, 1.0]);
  emitter(m, 'spine', [0, 6.45, -0.6]); emitter(m, 'tail4', [0, 5.3, -5.2]);
  return m;
}
/** 骨頭目前在模型座標裡的旋轉與位置。 */
function where(b) {
  const q = new T.Quaternion(), p = new T.Vector3();
  for (let x = b; x && x.isBone; x = x.parent) { p.applyQuaternion(x.quaternion).add(x.position); q.premultiply(x.quaternion); }
  return { q, p };
}
/** 以 a 為 x 軸、n 為 y 軸的朝向。 */
function facing(a, n) {
  const x = a.clone().normalize(), y = n.clone().addScaledVector(x, -n.dot(x)).normalize();
  return new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(x, y, new T.Vector3().crossVectors(x, y)));
}
/** 兩節肢體的反向運動學：u（上臂）→ l（前臂）→ e（手），手腕落在模型座標 to、手的朝向是 turn，手肘往 pole 那邊頂。身體怎麼動，手腳都會踩在原地。 */
function reach(m, u, l, e, to, pole, turn) {
  const b = m.b, A = m.rest[l], B = m.rest[e], up = where(b[u].parent), D = to.clone().sub(b[u].position.clone().applyQuaternion(up.q).add(up.p));
  const la = A.length(), lb = B.length(), d = Math.min(D.length(), (la + lb) * 0.998); D.normalize();
  const x = (la * la - lb * lb + d * d) / (2 * d), side = pole.clone().addScaledVector(D, -pole.dot(D)).normalize();
  const a = D.clone().multiplyScalar(x).addScaledVector(side, Math.sqrt(max(0, la * la - x * x))), c = D.clone().multiplyScalar(d).sub(a), n = a.clone().cross(c), n0 = A.clone().cross(B);
  const q1 = facing(a, n).multiply(facing(A, n0).invert()), q2 = facing(c, n).multiply(facing(B, n0).invert());
  b[u].quaternion.copy(up.q.invert().multiply(q1)); b[l].quaternion.copy(q1.invert().multiply(q2)); b[e].quaternion.copy(q2.invert().multiply(turn));
}
/** 走路的一步：回傳 [前後, 抬高 0～1]。前半圈抬起往前跨，後半圈等速往後推（位移跟移動速度一致，才不會滑步）。 */
function step(ph) { const u = ((ph / PI) % 2 + 2) % 2, r = 0.98; return u < 1 ? [-r * Math.cos(u * PI), sin(u * PI)] : [r * (3 - 2 * u), 0]; }
function animateIfrit(m, p) {
  // 俯衝（一幀移動一大段）時不管有沒有在讀條，都前半身壓低、四肢著地撲過去，停下來再回到原本的動作
  const { t, walk, phase } = p, { x, z } = m.group.position, dt = t - m.was[0]; m.rush = dt > 0 && dt < 0.2 && Math.hypot(x - m.was[1], z - m.was[2]) > dt * 30 ? 1 : max(0, m.rush - max(0, dt) * 3); m.was = [t, x, z];
  const raise = p.raise * (1 - m.rush), strike = max(p.strike, m.rush), b = m.b, br = sin(t * 1.6), go = Math.min(1, walk * 2), calm = 1 - raise, h0 = (1 - go) * calm * max(0, 1 - strike * 1.6), hang = h0 * h0 * (3 - 2 * h0);
  // 待機時一手撐地、另一手懸在胸前（hang）；讀條時前半身撐起、雙手離地張開、仰頭咆哮；出招時整個前半身砸回地上
  b.hips.position.set(sin(t * 0.55) * 0.05 * calm, m.rest.hips.y - 0.12 + br * 0.025 - go * 0.14 + Math.abs(sin(phase)) * walk * 0.1 + raise * 0.05 - strike * 0.45, m.rest.hips.z);
  b.hips.rotation.x = -0.02 - raise * 0.05; b.spine.rotation.set(-raise * 0.22 + strike * 0.1, hang * 0.05, 0); b.chest.rotation.set(0.01 - raise * 0.32 + strike * 0.16 + br * 0.014, hang * 0.08 - sin(phase) * walk * 0.06, sin(t * 0.55) * 0.02 * calm - hang * 0.05);
  b.neck.rotation.set(-0.02 + raise * 0.16 + strike * 0.02 - br * 0.02, calm * sin(t * 0.5) * 0.1 - hang * 0.08, 0); b.head.rotation.set(0.1 - raise * 0.12 + strike * 0.06 + calm * sin(t * 0.9) * 0.05, calm * sin(t * 0.5 - 0.4) * 0.14 - hang * 0.05, 0);
  b.jaw.rotation.x = 0.06 + raise * 0.42 + strike * 0.3 + max(0, br) * 0.04;
  // 站姿左右錯開：右手撐在前面、左手懸著，後腿右後左前
  for (const [s, sx, k, hx, hz, fz] of [['R', 1, 0, 0.1, 0.45, -1.1], ['L', -1, PI, 0.05, 0.1, 0.75]]) {
    const [az, ay] = step(phase + k), [lz, ly] = step(phase + k + PI), rest = 1 - go, W = m.at.hand, K = m.at.foot, h = sx < 0 ? hang : 0;
    const hand = new T.Vector3(sx * (W.x + hx * rest), W.y + ay * 0.7 * go, W.z + hz * rest + (az - 0.25) * go).lerp(new T.Vector3(sx * 2.8, 3.85 + sx * 0.25, 2.6), raise * raise).lerp(new T.Vector3(-1.2 + sin(t * 0.8) * 0.05, 3.35 + br * 0.07, 2.05 + sin(t * 0.8 + 1) * 0.05), h);
    const pole = new T.Vector3(sx * 0.35, -0.05, -1).lerp(new T.Vector3(sx * 1.5, 0.35 + br * 0.05, -0.8), raise).lerp(new T.Vector3(-1.2, -0.1, -0.7), h);      // 撐地的手：手肘朝後，上臂近乎垂直；懸著的手：手肘往外頂
    reach(m, 'armU.' + s, 'armL.' + s, 'hand.' + s, hand, pole, new T.Quaternion().setFromEuler(new T.Euler(ay * go * 0.3 - raise * 0.5 + h * (1.35 + sin(t * 0.8 + 0.6) * 0.06), sx * (0.1 * rest + raise * 0.2) * (1 - h) - h * 0.15, h * 0.12))); b['fing.' + s].rotation.x = h * (0.75 + sin(t * 0.8 + 0.2) * 0.08) + raise * 0.2 + ay * go * 0.2;
    reach(m, 'legU.' + s, 'legL.' + s, 'foot.' + s, new T.Vector3(sx * (K.x + 0.12 * rest), K.y + ly * 0.4 * go, K.z + fz * rest + lz * go), new T.Vector3(sx * 0.5, 0.3, 1), new T.Quaternion().setFromEuler(new T.Euler(ly * go * 0.25, sx * 0.12, 0)));
    b['cap.' + s].quaternion.identity().slerp(b['armU.' + s].quaternion, 0.5);      // 肩甲只跟著上臂轉一半
    b['spur.' + s].rotation.set(sin(t * 0.8 - 0.5) * 0.03 + raise * 0.18 - strike * 0.12, sx * raise * 0.12, sx * (sin(t * 0.8) * 0.03 + raise * 0.2 - strike * 0.1));
  }
  for (let i = 1; i <= 4; i++) { b['tail' + i].rotation.y = sin(t * 1.3 - i * 0.55) * 0.13; b['tail' + i].rotation.x = -0.02 + raise * 0.09 + sin(t * 0.9 - i * 0.4) * 0.05; }
  m.mat.emissiveIntensity = 4.2 + sin(t * 2.6) * 0.8 + raise * 4 + strike * 3;
}

// ------------------------------------------------------------------ 泰坦
function titan() {
  const m = make('titan', 'titan', { glow: 4, rim: 0.12 }); return m;
}
function animateTitan(m, p) {
  // 模型本身就是待機姿勢（下巴貼著胸口、沒有脖子），脖子與頭只能小幅轉，前傾由脊椎和胸口帶
  const { t, raise, strike, walk, phase } = p, b = m.b, st = sin(p.stomp * PI), br = sin(t * 1.1), low = strike + st * 0.7, wk = Math.min(1, walk * 2), tri = Math.asin(sin(phase)) / (PI / 2);
  b.hips.position.y = m.rest.hips.y + br * 0.01 - low * 0.217 - (1 - Math.cos(0.58 * tri * wk)) * 1.9;   // 蹲下、跨步時身體降低的量剛好等於腿彎掉的長度，踩地的腳才不會浮起或陷進地裡
  b.spine.rotation.x = -raise * 0.1 + strike * 0.24 + st * 0.06 + walk * 0.05; b.chest.rotation.x = -raise * 0.18 + strike * 0.28 + br * 0.016 + walk * 0.04; b.chest.rotation.y = sin(phase) * walk * 0.1;
  b.neck.rotation.x = -strike * 0.06; b.head.rotation.x = -raise * 0.1 - strike * 0.12 - br * 0.012 + sin(t * 0.7) * 0.015; b.head.rotation.y = (1 - raise) * sin(t * 0.45) * 0.09;
  b.jaw.rotation.x = 0.01 + raise * 0.2 + strike * 0.24; b.mane.rotation.x = 0.02 + sin(t * 1.4) * 0.03 + walk * 0.03 - strike * 0.1; b.mane.rotation.z = sin(t * 1.1) * 0.04;
  b.mane2.rotation.x = sin(t * 1.4 - 0.7) * 0.05 + walk * 0.04 - strike * 0.12; b.mane2.rotation.y = sin(t * 1.1 - 0.6) * 0.08; b.mane3.rotation.x = sin(t * 1.4 - 1.5) * 0.09 + walk * 0.04 + strike * 0.1; b.mane3.rotation.y = sin(t * 1.1 - 1.3) * 0.14;
  for (const [s, k, sx] of [['R', 0, 1], ['L', PI, -1]]) {
    const sw = (s === 'R' ? tri : -tri) * wk, lift = max(0, Math.cos(phase + k)) * wk, foot = s === 'R' ? st : 0;   // 踩地的腿等速往後推，一步的長度剛好等於他移動的速度，腳才不會滑
    b['armU.' + s].rotation.x = -raise * 2.1 - strike * 0.6 + sin(phase + k) * wk * 0.24 + st * 0.35 + br * 0.015; b['armU.' + s].rotation.z = sx * (-0.4 + raise * 0.34 + strike * 0.08 + br * 0.012);   // 模型的手臂是張開的（才不會跟身側黏住），待機時放下來
    b['armL.' + s].rotation.x = -raise * 0.75 + strike * 0.1 - Math.abs(sw) * 0.16; b['hand.' + s].rotation.x = -raise * 0.2 + strike * 0.2;
    b['legU.' + s].rotation.x = -sw * 0.58 - lift * 0.35 - foot * 0.65 - low * 0.32; b['legL.' + s].rotation.x = lift * 0.85 + foot * 0.75 + low * 0.6; b['foot.' + s].rotation.x = sw * 0.58 - lift * 0.4 - foot * 0.1 - low * 0.28;
  }
  m.mat.emissiveIntensity = 2.7 + sin(t * 3.1) * 0.4 + raise * 2 + strike * 2;
}

// ------------------------------------------------------------------ 迦樓羅（分身：同一份貼圖換色）
function garuda(tint, scale) {
  const warm = !!tint && new T.Color(tint).r > new T.Color(tint).b;
  const m = make('garuda', 'garuda', { glow: 4, scale: scale || 1.05, swap: warm ? 'gbr' : undefined });
  if (tint && !warm) for (const q of m.fades) q.color.set(0xd8f4ff);
  m.float = m.b.root; return m;
}
function animateGaruda(m, p) {
  const { t, raise, strike, walk } = p, b = m.b, fl = sin(t * 1.5);
  b.root.position.y = 0.6 + fl * 0.16 + raise * 0.3 - strike * 0.4;
  b.hips.rotation.x = 0.1 + walk * 0.3 + strike * 0.15 - raise * 0.12; b.spine.rotation.x = -0.05 - raise * 0.1 + strike * 0.12; b.chest.rotation.x = -0.06 - raise * 0.12 + strike * 0.25 + fl * 0.02;
  b.neck.rotation.x = 0.04 + strike * 0.05; b.head.rotation.x = -walk * 0.2 - raise * 0.12 + strike * 0.2 + (1 - raise) * sin(t * 0.9) * 0.05; b.head.rotation.y = (1 - raise) * sin(t * 0.6) * 0.16;
  b.hair.rotation.x = 0.1 + sin(t * 1.7) * 0.07 + walk * 0.45 + raise * 0.15; b.hair.rotation.z = sin(t * 1.1) * 0.05; b.tail.rotation.x = 0.1 + sin(t * 1.3) * 0.08 + walk * 0.3;
  const w = t * (2.2 + raise * 3.2), amp = 0.12 + raise * 0.1;
  for (const [s, sx] of [['R', 1], ['L', -1]]) {
    const f1 = sin(w), f2 = sin(w - 0.8), g1 = sin(w - 0.7), g2 = sin(w - 1.5);
    b['wingA.' + s].rotation.z = sx * (f1 * amp + raise * 0.12 - strike * 0.45); b['wingA.' + s].rotation.y = sx * (0.22 - raise * 0.22 - strike * 0.55);
    b['wingA2.' + s].rotation.z = sx * (f2 * amp * 1.4 - strike * 0.3); b['wingA2.' + s].rotation.y = sx * (0.12 - strike * 0.35);
    b['wingB.' + s].rotation.z = sx * (g1 * amp + raise * 0.22 - strike * 0.3); b['wingB.' + s].rotation.y = sx * (0.26 - raise * 0.2 - strike * 0.45);
    b['wingB2.' + s].rotation.z = sx * (g2 * amp * 1.3 - strike * 0.2); b['wingB2.' + s].rotation.y = sx * 0.1;
    b['armU.' + s].rotation.z = sx * (0.35 + raise * 1.25 - strike * 0.2); b['armU.' + s].rotation.x = -0.1 - raise * 0.4 - strike * 1.3 + sin(t * 1.2 + sx) * 0.05;
    b['armL.' + s].rotation.x = -0.35 - raise * 0.5 + strike * 0.2; b['armL.' + s].rotation.z = sx * raise * 0.5; b['hand.' + s].rotation.x = -0.1 - raise * 0.4 + strike * 0.3;
    const lg = s === 'R' ? 0.2 : -0.08; b['legU.' + s].rotation.x = lg + sin(t * 1.5 + sx) * 0.05 - walk * 0.1; b['legL.' + s].rotation.x = 0.14 + lg * 0.8 + walk * 0.35; b['foot.' + s].rotation.x = 0.3 + sin(t * 1.3 + sx) * 0.08;
  }
  m.mat.emissiveIntensity = 3.5 + raise * 3;
}

// ------------------------------------------------------------------ 究極神兵
function ultima() { return make('ultima', 'ultima', { glow: 6, scale: 1.2, rim: 0.13 }); }
function animateUltima(m, p) {
  const { t, raise, strike, walk, phase } = p, b = m.b, br = sin(t * 1.2);
  b.hips.position.y = m.rest.hips.y + br * 0.025 + Math.abs(sin(phase)) * walk * 0.1 - strike * 0.12; b.hips.rotation.x = -raise * 0.05 + strike * 0.05; b.rear.rotation.x = raise * 0.05 - strike * 0.05;
  b.spine.rotation.x = 0.03 - raise * 0.1 + strike * 0.16 + br * 0.01; b.chest.rotation.x = 0.03 - raise * 0.14 + strike * 0.22 + br * 0.014; b.chest.rotation.y = (1 - raise) * sin(t * 0.5) * 0.05;
  b.neck.rotation.x = -strike * 0.06; b.head.rotation.x = -raise * 0.1 - strike * 0.2 + (1 - raise) * sin(t * 0.7) * 0.04; b.head.rotation.y = (1 - raise) * sin(t * 0.5 - 0.3) * 0.16; b.apron.rotation.x = -walk * 0.15 + sin(t * 1.4) * 0.03;
  for (const [s, k, sx] of [['R', 0, 1], ['L', PI, -1]]) {
    b['armU.' + s].rotation.x = -raise * 1.5 - strike * 1.0 + br * 0.03; b['armU.' + s].rotation.z = sx * (0.06 + raise * 0.4 - strike * 0.3); b['armL.' + s].rotation.x = -0.25 - raise * 0.5 + strike * 0.25; b['hand.' + s].rotation.x = -raise * 0.35 + strike * 0.3;
    for (const [q, ph, sg] of [['F', k, 1], ['B', k + PI, -1]]) {
      const sw = sin(phase + ph) * walk, lift = max(0, Math.cos(phase + ph)) * walk;
      b['leg' + q + 'U.' + s].rotation.x = -sw * 0.42 - sg * lift * 0.2; b['leg' + q + 'L.' + s].rotation.x = lift * 0.55; b['foot' + q + '.' + s].rotation.x = -lift * 0.3;
    }
    b['wing.' + s].rotation.z = sx * (sin(t * 1.4) * 0.05 + raise * 0.22 - strike * 0.3); b['wing.' + s].rotation.y = sx * (0.1 - raise * 0.25); b['wing2.' + s].rotation.z = sx * (sin(t * 1.4 - 0.8) * 0.07 + raise * 0.12 - strike * 0.25); b['wing2.' + s].rotation.y = sx * (sin(t * 1.4 - 1) * 0.05 + 0.08);
  }
  for (let i = 1; i <= 4; i++) { b['tail' + i].rotation.y = sin(t * 0.95 - i * 0.6) * 0.12 + sin(t * 0.4 - i * 0.25) * 0.17; b['tail' + i].rotation.x = 0.03 + raise * 0.07 + sin(t * 0.8 - i * 0.4) * 0.04; }
  m.mat.emissiveIntensity = 5 + sin(t * 3) * 0.8 + raise * 5 + strike * 4;
}

// ------------------------------------------------------------------ 隊員（面向 +z：右手是骨頭 .L、左手是 .R）
// 站姿：[右上臂 x,z, 右前臂 x, 武器 x,z, 左上臂 x,z, 左前臂 x, 左手武器 x]。武器在建模時是直立的，x 往前倒、z 往旁倒。
const STANCE = {
  MT: [0.12, 0.3, -0.75, 1.75, 0.1, -0.12, -0.38, -1.0, 0], OT: [0.1, 0.28, -0.55, 0.62, -0.28, -0.05, -0.32, -0.35, 0],
  H1: [-0.12, 0.04, -0.75, 0.87, 0, -0.1, -0.12, -0.35, 0], H2: [0.05, 0.1, -0.25, 0, 0, -0.18, -0.22, -1.15, 1.33],
  D1: [0.22, 0.34, -0.35, 2.55, 0.0, -0.05, -0.34, -0.4, 0], D2: [0.0, 0.22, -1.0, 1.9, 0.25, 0.0, -0.22, -1.0, 1.9],
  D3: [0.08, 0.16, -0.3, 0, 0, -0.25, -0.02, -0.55, 0.8], D4: [-0.12, 0.04, -0.75, 0.87, 0, -0.1, -0.1, -0.4, 0],
};
const BULK = { MT: 1.1, OT: 1.14, D1: 1.05 }, ROBE = { H1: 0.55, D4: 0.55 };   // ROBE：穿長袍的步幅小一點，腿才不會踢穿袍子
function character(role) {
  const m = make('char_' + role.key.toLowerCase(), 'char', { glow: 4, scale: 1.08, rim: 0.09 });
  m.group.traverse((q) => { q.receiveShadow = false; });   // 頭髮的影子打在臉上會變成一塊塊髒污
  Object.assign(m, { key: role.key, st: STANCE[role.key], phase: role.slot * 0.8, dead: false, swing: 0, cast: 0, hold: 0, death: 0, lastGcd: 0 });
  const k = BULK[role.key] || 1; m.b.hips.scale.set(k, 1, k); m.b.head.scale.set(1.12 / k, 1.12, 1.12 / k);
  return m;
}
/** p：{ t, dt, walk（速度）, casting, raising, swing（true＝這一幀出招）, dead, air } */
function animateCharacter(m, p) {
  const b = m.b, s = m.st, t = p.t, a = Math.min(1, p.walk / 5), ease = (k) => 1 - Math.exp(-p.dt * k);
  if (p.swing) m.swing = 1;
  m.swing = max(0, m.swing - p.dt * 2.2); m.cast += ((p.casting ? 1 : 0) - m.cast) * ease(9); m.hold += ((p.raising ? 1 : 0) - m.hold) * ease(8); m.death += ((p.dead ? 1 : 0) - m.death) * ease(p.dead ? 9 : 5);
  m.phase += p.dt * (1.2 + p.walk * 1.45);
  const ph = m.phase, w = sin(ph), c = Math.cos(ph), idle = (1 - a) * (1 - m.death), br = sin(t * 1.9 + m.st[0] * 9), q = m.cast * (1 - a), sw = m.swing, D = m.death;
  // 揮擊：先往後拉再甩出去
  const u = 1 - sw, wind = sw > 0 ? (u < 0.25 ? u / 0.25 : max(0, 1 - (u - 0.25) / 0.2)) : 0, hit = sw > 0 && u > 0.25 ? sin(Math.min(1, (u - 0.25) / 0.75) * PI) : 0;
  b.root.position.y = 0;
  b.hips.position.y = m.rest.hips.y - 0.035 * (1 - a) + br * 0.004 * idle + (Math.abs(c) * 0.07 - 0.05) * a - hit * 0.05 - D * 0.02;
  b.hips.rotation.set(a * 0.16 + hit * 0.06, -w * 0.12 * a + idle * -0.18, w * 0.03 * a);
  b.spine.rotation.set(a * 0.08 - q * 0.04 + br * 0.012 * idle, w * 0.1 * a + idle * 0.1 - wind * 0.35 + hit * 0.3, 0);
  b.chest.rotation.set(a * 0.06 - q * 0.08 + br * 0.016 * idle + hit * 0.12 - m.hold * 0.1, w * 0.16 * a + idle * 0.08 - wind * 0.4 + hit * 0.45, 0);
  b.neck.rotation.x = -a * 0.1; b.head.rotation.set(-a * 0.14 - q * 0.12 - m.hold * 0.1 + D * 0.25, -w * 0.1 * a - hit * 0.4 + wind * 0.4, D * 0.3);
  const step = ROBE[m.key] || 1;
  for (const [side, k, sx] of [['L', 1, -1], ['R', -1, 1]]) {
    const v = w * k, lift = max(0, c * k);
    b['legU.' + side].rotation.set(-v * 0.85 * a * step - 0.12 * a + idle * (k > 0 ? 0.14 : -0.24) - hit * (k > 0 ? -0.2 : 0.25), 0, sx * (0.05 * idle + 0.02));
    b['legL.' + side].rotation.x = (0.25 + lift * 1.15) * a * step + idle * (k > 0 ? 0.1 : 0.26) + D * 0.25; b['foot.' + side].rotation.x = (0.1 - lift * 0.1 + v * 0.25) * a + idle * (k > 0 ? -0.2 : 0.0) + D * 0.5;
  }
  const melee = m.key === 'MT' || m.key === 'OT' || m.key === 'D1' || m.key === 'D2', two = m.key === 'D2', bow = m.key === 'D3', book = m.key === 'H2', run = a * 0.7;
  // 右手（主手）
  let ux = s[0] * (1 - run) + w * 0.5 * run, uz = s[1], lx = s[2] - 0.35 * run, wx = s[3], wz = s[4];
  // 左手
  let vx = s[5] * (1 - run) - w * 0.5 * run, vz = s[6], kx = s[7] - 0.3 * run, yx = s[8];
  ux += br * 0.03 * idle; vx -= br * 0.03 * idle;
  if (melee) { ux += -wind * 2.2 - hit * 1.0; lx += -wind * 0.5 + hit * 0.45; wx += -wind * 1.6 + hit * (m.key === 'D1' ? -1.0 : 0.25); uz += wind * 0.35 - hit * 0.25; if (two) { vx += -hit * 1.5 + wind * 0.4; kx += hit * 0.5; } else vx += wind * 0.25 + hit * 0.3; }
  else if (bow) { ux += -hit * 1.35 - wind * 1.3; lx += -wind * 1.5; vx += -(hit + wind) * 1.1; kx += (hit + wind) * 0.45; yx += (hit + wind) * 0.7; }
  else { const g = max(hit, wind); ux += -g * 0.9; lx += g * 0.2; wx += g * 0.75; vx += -g * 1.2; }
  // 讀條：法杖／書舉到身前；復活：雙手高舉
  const sway = sin(t * 3) * 0.05;
  if (!melee) { ux += q * (-0.95 + sway); lx += q * -0.1; wx += q * 1.0; vx += q * ((book ? -0.25 : -0.95) - sway); vz += q * 0.22; kx += q * (book ? 0 : -0.25); if (book || bow) yx += q * (book ? 0.25 : 1.2); }   // 書和弓保持水平／直立
  ux -= m.hold * 1.1; vx -= m.hold * (book ? 0.55 : 1.3); vz += m.hold * 0.25; wx += m.hold * 1.2; if (book || bow) yx += m.hold * (book ? 0.55 : 1.3);
  const L = (x, y) => x + (y - x) * D;
  b['armU.L'].rotation.set(L(ux, -0.3), 0, L(uz, -0.5)); b['armL.L'].rotation.x = L(lx, -0.2); b['hand.L'].rotation.x = 0; b['wp.L'].rotation.set(L(wx, 1.4), 0, L(wz, 1.2));
  b['armU.R'].rotation.set(L(vx, 0.1), 0, L(vz, 0.6)); b['armL.R'].rotation.x = L(kx, -0.4); b['wp.R'].rotation.set(L(yx, 1.4), 0, L(two ? -0.25 : 0, -1.2));
  // 頭髮、披風：跑步時往後飄
  const fly = a * 0.75 + p.air * 0.8; b.hair.rotation.x = fly * 0.35 + sin(t * 2.1 + ph * 0.5) * 0.04; b.hair.rotation.z = w * 0.06 * a;
  b.cape1.rotation.x = 0.03 + fly * 0.55 + sin(t * 1.7) * 0.02 + Math.abs(c) * 0.06 * a; b.cape2.rotation.x = 0.03 + fly * 0.35 + sin(t * 1.7 - 0.9) * 0.05 + sin(ph * 2) * 0.1 * a; b.cape1.rotation.z = -w * 0.05 * a;
  m.mat.emissiveIntensity = 3 + m.cast * 7 + m.hold * 6 + sin(t * 2.4) * 0.5;
}
function setCharacterDead(m, dead) {
  if (m.dead === dead) return;
  m.dead = dead; m.mat.color.set(dead ? 0x6a6f78 : 0xffffff);
}

// ------------------------------------------------------------------ 拉哈布雷亞：跟隊員同一副骨架，放大、飄浮
function lahabrea() {
  const m = make('lahabrea', 'lahabrea', { glow: 5, scale: 1.75 }); m.float = m.b.root; m.b.head.scale.setScalar(1.08); return m;
}
function animateLahabrea(m, p) {
  const { t, raise, strike } = p, b = m.b, fl = sin(t * 1.6);
  b.root.position.y = 0.34 + fl * 0.08 + raise * 0.12;
  b.spine.rotation.x = -raise * 0.08 + strike * 0.12; b.chest.rotation.x = -raise * 0.16 + strike * 0.2 + fl * 0.015; b.head.rotation.x = -raise * 0.12 + strike * 0.12 + 0.04;
  b.head.rotation.y = (1 - raise) * sin(t * 0.6) * 0.16;
  for (const [s, sx] of [['R', 1], ['L', -1]]) {
    b['armU.' + s].rotation.set(-0.12 - raise * 0.75 - strike * 1.1, 0, sx * (-0.06 + raise * 0.8 - strike * 0.35)); b['armL.' + s].rotation.x = -0.45 - raise * 0.35 + strike * 0.3; b['hand.' + s].rotation.x = -raise * 0.5;
    b['legU.' + s].rotation.x = 0.1 + sin(t * 1.3 + sx) * 0.05; b['legL.' + s].rotation.x = 0.25 + sin(t * 1.3 + sx) * 0.05;
  }
  b.hair.rotation.x = 0.12 + fl * 0.05 + raise * 0.2; b.cape1.rotation.x = 0.14 + fl * 0.04 + raise * 0.25; b.cape2.rotation.x = 0.16 + sin(t * 1.6 - 0.9) * 0.08 + raise * 0.2;
  m.mat.emissiveIntensity = 4 + fl + raise * 8;
}

// ------------------------------------------------------------------ 小物件
const spiny = () => { const m = make('spiny', 'spiny', { glow: 5 }); m.float = m.b.float; return m; };
const nail = () => { const m = make('nail', 'nail', { glow: 2.4 }); m.crystal = m.b.crystal; return m; };
const bomb = () => { const m = make('bomb', 'bomb', { glow: 2 }); m.float = m.b.float; return m; };
const bit = () => { const m = make('bit', 'bit', { glow: 5 }); m.float = m.b.float; return m; };
/** 羽毛：color 染色、glow 發光色。 */
function plume(color, glow) {
  const m = make('plume', 'plume', { glow: 1 }); m.float = m.b.float; m.mat.transparent = true; m.mat.color.set(color || 0xffffff); m.mat.emissive.set(glow || 0xb89cff); m.mat.emissiveIntensity = 2.2; return m;
}
function gaol() {
  const m = make('gaol', 'gaol', {});
  m.halo = new T.Mesh(new T.CylinderGeometry(0.95, 0.95, 2.3, 18, 1, true), new T.MeshBasicMaterial({ color: 0xffb060, transparent: true, opacity: 0.35, blending: T.AdditiveBlending, depthWrite: false, side: T.DoubleSide })); m.halo.position.y = 1.15; m.group.add(m.halo);
  return m;
}

Object.assign(MD, { character, animateCharacter, setCharacterDead, ifrit, animateIfrit, titan, animateTitan, garuda, animateGaruda, ultima, animateUltima, lahabrea, animateLahabrea, spiny, nail, bomb, bit, plume, gaol });
})(window);
