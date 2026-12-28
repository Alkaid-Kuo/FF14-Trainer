/* P5 三神過場秀：以太波動（擊退）→ 撞四對以太球 → 吸附以太炸彈 ×3 → 三隻蠻神輪流出招 → 以太槽充滿前擊倒究極神兵。
   規格、數值與來源見 docs/P5規格.md 與 docs/影片核對.md 第 1～4 節；站位照 B 站「菜菜的橙子QwQ」本體篇第 3 集，沒寫到的沿用原本攻略的 P5-F01～F22。職位對應同 P4。
   時間：本階段 0:00＝攻略的 0:00（第二次究極判定後 4 秒）。
   隨機：蠻神順序（3 種）、吸附以太炸彈的 3 個人、伊弗利特分身從哪兩個正點衝。
   以太槽：0～100，從 P4 帶過來（S.aether）。每吸收一隻蠻神 +4、每倒地一人 +4，最後每秒 +2；到 100 就狂暴。
   以太球：四對各算各的融合時間，看 P4 對應那顆球撞了幾人（s.soaks）。
   狂暴：充滿後約 7 秒處決第一人，之後每 3 秒一人；還沒被抓的人可以繼續打，途中打倒他也算過。
   Boss 血量依「能打的人數 × 時間」下降：全員活著時 KILL 秒打倒，倒地太久才會狂暴。 */
(function (root) {
'use strict';
const U = root.UWU;
const { PHASES, ROLES, isTank, inCircle, atBearing, mulberry32, shuffler, dist } = U;
const { MT, OT, H1, H2, D1, D2, D3, D4 } = U;
const PI = Math.PI;
const FR = U.FRAMES;

const K = {
  BOOM: 6.2, BOOM_KB: 10,
  ORB_AT: 9.0, ORB_RIPE: 0.75,                // 以太球出現的時間（擊退後 2.8 秒）；先是半透明的泡泡，這麼多秒後變成黑球
  ORB_TOUCH: 1.4, ORB_BLAST: 8, ORB_LIFE: 4, ORB_PER: 2.5, ORB_MEET: 0.7,   // 融合時間＝4 秒＋P4 那顆球每撞一人 2.5 秒（方向照攻略，秒數是推測）
  AETHER: 45, SOAKS: [2, 1, 1, 1],            // 單獨練 P5 時的以太槽與 P4 四顆球各撞幾人（照攻略：第 1 顆雙坦、後 3 顆 OT）
  ABSORB: 18.1, ABSORB_ADD: 4, DEATH_ADD: 4, DEATH_LAG: 2, CHARGE: 25.5, CHARGE_RATE: 2,   // 以太槽：吸收蠻神、倒地（晚 2 秒加）、最後一隻之後開始充能
  STICKY: 27.4, STACK_R: 4, STACK_NEED: 6,
  T0: 31.4, STEP: 20.1,                       // 第一隻蠻神召喚完成；每隻間隔
  WOL_R: 6, LANE_HALF: 9, ERUPT_R: 8, WHEEL_R: 8.7, WHEEL_IN2: 7, WHEEL_OUT2: 20, RAIN_R: 3,
  GONE: 18.8, BALL: 20.1, BACK: 20.8, SURGE: 23.8,   // 最後一隻之後：究極神兵縮成光球、光球消失、回到北側、全場閃光
  KILL: 110, FALL: 2.8, EXEC_FIRST: 6.9, EXEC_GAP: 3, EXEC_LAST: 7.5, LIFT: 2.95,   // 充滿 → 第一人；之後每人；最後一人；被抓到半空到被打死
  SEAT_R: 6.4, SEATS: 7,                      // 場中央法陣：外圍 7 個小圓，被抓的人依序在小圓上方，最後一人在正中央
};
const tP = (i) => K.T0 + K.STEP * i;          // 第 i 隻蠻神召喚完成的時間
const LAST = tP(2);
const END = K.KILL + K.FALL + 0.2;
/** 全員活著時，打到 KILL 秒剛好打倒（人 × 秒；究極神兵不在場上的時間不算）。 */
const WORK = (LAST + K.GONE + (K.KILL - LAST - K.BACK)) * 8;
/** 蠻神順序：第一隻決定後面兩隻（公開模組與 9 場實戰影片都只有這 3 種，攻略站位是第 3 種）。 */
const ORDERS = [['garuda', 'ifrit', 'titan'], ['ifrit', 'garuda', 'titan'], ['titan', 'ifrit', 'garuda']];
const NAME = { garuda: '迦樓羅', ifrit: '伊弗利特', titan: '泰坦' };
/** 四對以太球（座標取自攻略 F03）。orb：對應 P4 第幾顆以太炸彈；team：第一個去撞的人。 */
const PAIRS = [
  { name: '西北', orb: 0, spots: [[-7.8, -6.2], [-5.8, -8.4]], team: [MT] },
  { name: '東北', orb: 1, spots: [[9.0, -5.4], [6.8, -7.4]], team: [MT] },
  { name: '西南', orb: 3, spots: [[-7.8, 5.6], [-5.6, 7.4]], team: [OT] },
  { name: '東南', orb: 2, spots: [[7.2, 8.2], [9.0, 6.0]], team: [H1, H2, D1, D2, D3, D4] },
];
/** 職位 → 依序撞哪幾對：MT 先東北再西北（西北最晚融合），OT 西南，其他六人一起撞東南。 */
const ROUTE = [[1, 0], [2], [3], [3], [3], [3], [3], [3]];
/** 處決順序（對 Boss 的傷害由低到高，概略）。 */
const EXEC_ORDER = [H1, H2, MT, OT, D3, D4, D2, D1];

const fp = (id) => { const f = FR[id].pos; return ROLES.map((r) => f[r.key].slice()); };
const group = (p, mt) => ROLES.map((r) => (r.slot === MT && mt ? mt.slice() : p.slice()));
const tipf = (m) => (slot, S) => { const v = m[ROLES[slot].key] || m.def; return typeof v === 'function' ? v(S, slot) : v; };

// 站位（攻略座標；同一點集合時由 spread 散開一點）
const P = {
  BOOM: [[2.8, -3.2], [-3, 2.2], [3, 2.4]],                                  // 以太波動：MT 東北、OT 西南、人群東南
  NORTH: [0, -16.6], MT_S: [0, -3.6],                                        // 平常：MT 在究極神兵南邊、其他人在北邊
  W1: [-7.8, -14.4], W2: [0, -17.4], W3: [-7.8, -14.4],                      // 大地之重：A → 往 2 → 回 A → 往 2（人群本來就在 2 時反過來走）
  CORNER: [-12.6, -12.8], MT_NEAR: [-3.4, -10.6],                            // 深紅旋風
  OUT: [10.2, 0], IN: [5.2, 0],                                              // 邪輪旋風：3 點方向圈外 → 往內；飛翎雨時去 A
  FLANK: [4.4, -12.0], MT_END: [-2.6, -9.8],                                 // 結尾
};
const boomSpots = () => ROLES.map((r) => P.BOOM[Math.min(2, r.slot)].slice());

function roll(seed) {
  const rng = mulberry32(seed), sh = shuffler(rng);
  return { seed, order: ORDERS[Math.floor(rng() * ORDERS.length)], sticky: sh([0, 1, 2, 3, 4, 5, 6, 7]).slice(0, 3), dashEW: rng() < 0.5 ? 90 : 270, dashNS: rng() < 0.5 ? 180 : 0 };
}

function setup(S) {
  const s = S.s;
  s.ultima = S.actor('ultima', '究極神兵', 0, 0, 0);
  s.faceTank = true; s.charges = 0; s.woken = false;
  const from = S.carryAether === null ? { gauge: K.AETHER, soaks: K.SOAKS } : S.carryAether;
  s.aether = from.gauge; s.soaks = from.soaks.slice(); s.deaths = 0; s.owed = [];      // owed：倒地後還沒加上去的以太槽 [時間, …]
  s.sigil = null; s.pairs = []; s.sticky = [null, null, null]; s.clones = []; s.garuda = null; s.ifrit = null; s.titan = null; s.rain = [];
  s.work = 0; s.lbSeen = 0; s.gauge = null; s.downT = null; s.exec = null;
}

const open = (q) => q.orbs.find((o) => !o.popped);
/** 這個職位現在該撞哪一對（都撞完了是 -1）。 */
const pairOf = (S, slot) => { const i = ROUTE[slot].find((k) => S.s.pairs[k] && open(S.s.pairs[k])); return i === undefined ? -1 : i; };
const extra = (S, c) => {
  // 別組還沒撞掉的以太球：爆炸範圍內不要靠近
  const mine = pairOf(S, c.slot), orbs = [];
  S.s.pairs.forEach((q, i) => { if (i !== mine) for (const o of q.orbs) if (!o.popped) orbs.push(o); });
  return orbs.length ? (p) => orbs.some((o) => Math.hypot(p.x - o.a.pos.x, p.z - o.a.pos.z) <= K.ORB_BLAST + 0.4) : null;
};
const AI = U.AI.make({ horizon: 3.2, margin: 0.8, edge: (S) => S.edgeR - 0.8, extra });

function build(S) {
  const R = S.roll, s = S.s, at = (t, fn) => S.at(t, fn), ult = s.ultima;
  const raid = (name, pct, power) => { S.screenFx.push({ t: S.t, type: 'raidwide', power }); S.recordRaid(name, pct); for (const c of S.alive()) S.damage(c, pct, name, true); S.log(`${name}：全體攻擊`); };
  s.wipe = (slot, cause) => { S.mistake(slot, cause); for (const c of S.alive()) S.kill(c, cause, { force: true }); };
  const face = (a, x, z) => { a.rot = Math.atan2(x - a.pos.x, z - a.pos.z); };

  // ---------------------------------------------------------------- 以太波動：從究極神兵往外擊退
  at(K.BOOM - 4, () => { S.cast('究極神兵', '以太波動', K.BOOM - 4, 4.0); S.expect('raid', K.BOOM); S.log('以太波動：會從究極神兵往外擊退 10，先站到自己那個斜點的方向', -1, true); });
  at(K.BOOM, () => {
    raid('以太波動', 25, 0.9); S.sound('knock');
    for (const c of S.alive()) S.knock(c, ult.pos, K.BOOM_KB, 0.7);
  });
  // 四個斜點各一對以太球：會慢慢靠近，碰在一起就融合爆發（全滅）
  at(K.ORB_AT, () => {
    s.pairs = PAIRS.map((q) => {
      const mid = { x: (q.spots[0][0] + q.spots[1][0]) / 2, z: (q.spots[0][1] + q.spots[1][1]) / 2 }, human = q.team.some((k) => S.chars[k].alive && !S.chars[k].auto);
      return { t0: S.t, fuse: S.t + K.ORB_LIFE + K.ORB_PER * s.soaks[q.orb], go: S.t + (human ? 1.8 : 0.7),
        orbs: q.spots.map((p, i) => { const a = S.actor('darkorb', i ? '' : '以太球', p[0], p[1], 0); a.targetable = false; a.hp = 0; return { a, from: { x: p[0], z: p[1] }, mid, popped: false }; }) };
    });
    for (const q of s.pairs) { const [a, b] = q.orbs; S.tethers.push({ kind: 'aether', t0: S.t, t1: q.fuse, ends: () => (a.popped || b.popped ? [] : [[a.a.pos, b.a.pos]]) }); }
    S.log('四個斜點各出現一對以太球：在時間內撞掉，兩顆碰在一起就全滅', -1, true);
    S.log(`P4 撞的人越多越晚融合：${PAIRS.map((q, i) => `${q.name} ${(s.pairs[i].fuse - S.t).toFixed(1)} 秒`).join('、')}`, -1, true);
  });
  for (const k of [MT, OT]) at(K.ORB_AT - 2, () => S.expect('buster', K.ORB_AT + 0.8, '以太球', () => S.chars[k]));
  at(14.8, () => ult.moveTo(0, -10.4, 3.2));

  // ---------------------------------------------------------------- 吸附以太炸彈 ×3：每隻蠻神時爆一次，8 人分攤
  at(K.STICKY - 0.6, () => S.cast('究極神兵', '吸附以太炸彈 ×3', K.STICKY - 0.6, 0.6, true));
  at(K.STICKY, () => {
    const used = [];
    for (let i = 0; i < 3; i++) {
      const pool = [0, 1, 2, 3, 4, 5, 6, 7].filter((k) => !used.includes(k)), k = S.pickAlive(R.sticky[i], pool);
      if (!S.chars[k].alive || used.includes(k)) continue;
      used.push(k); s.sticky[i] = k; S.addStatus(k, 'sticky' + (i + 1), boomAt(i) - K.STICKY);
    }
    S.log(`吸附以太炸彈：${used.map((k) => ROLES[k].key).join('、')}`); S.log('每隻蠻神出場時會爆一顆：全員集合分攤', -1, true);
  });
  const BOOM_REL = { titan: 8.8, ifrit: 8.5, garuda: 8.4 };
  const boomAt = (i) => tP(i) + BOOM_REL[R.order[i]];
  [0, 1, 2].forEach((i) => {
    const tB = boomAt(i), has = () => s.sticky[i] !== null && S.hasStatus(s.sticky[i], 'sticky' + (i + 1));
    at(tB - 4, () => {
      if (!has()) return;
      const c = S.chars[s.sticky[i]];
      S.addFx({ kind: 'circle', x: c.pos.x, z: c.pos.z, r: K.STACK_R, t0: tB - 4, t1: tB, label: '吸附以太炸彈（分攤）', tint: 'share', bare: true, harmless: true, follow: (f) => { f.x = c.pos.x; f.z = c.pos.z; } });
    });
    at(tB - 0.01, () => {
      if (!has()) return;
      const h = S.chars[s.sticky[i]], hit = S.alive().filter((c) => inCircle(c.pos, h.pos, K.STACK_R)), n = hit.length, need = Math.min(K.STACK_NEED, S.alive().length);
      for (const c of S.alive()) if (!hit.includes(c)) c.stats.stackMiss = (c.stats.stackMiss || 0) + 1;
      S.sound('boom'); S.log(`吸附以太炸彈爆炸：${n} 人分攤`);
      for (const c of hit) { if (n >= need) S.damage(c, 22, '吸附以太炸彈', true); else S.kill(c, `吸附以太炸彈分攤人數不足（${n} 人，至少 ${need} 人）：全員要集合在一起`); }
    });
  });

  // ---------------------------------------------------------------- 三隻蠻神
  const summon = (look, T) => {
    at(T - 2, () => S.cast('究極神兵', `召喚${NAME[look]}`, T - 2, 2.0));
    at(T, () => { const a = s[look] = S.actor(look, NAME[look], 0, 0, PI); a.targetable = false; S.log(`${NAME[look]}出現在場地中央`); });
    at(T + 17.2, () => { S.despawn(s[look]); });
    at(T + K.ABSORB, () => { s.aether += K.ABSORB_ADD; S.log(`究極神兵吸收${NAME[look]}：以太槽 ${s.aether}`); });
  };
  /** 蠻神的全體大招（讀條 3 秒）。 */
  const burst = (look, name, castName, T, pct) => {
    at(T - 3, () => { S.cast(NAME[look], castName, T - 3, 3.0); S.expect('raid', T); });
    at(T, () => raid(name, pct, 1));
  };
  const titan = (T) => {
    [5.1, 8.1, 11.1].forEach((d, i) => {
      let spots = [];
      at(T + d - 3, () => {
        if (i === 0) S.log('大地之重 ×3：落在此刻每個人腳下，出現就一起換位置', -1, true);
        S.cast('泰坦', '大地之重', T + d - 3, 3.0);
        spots = [];
        for (const c of S.alive()) if (!spots.some((p) => dist(p, c.pos) < 0.8)) spots.push({ x: c.pos.x, z: c.pos.z });
        for (const p of spots) S.addFx({ kind: 'circle', x: p.x, z: p.z, r: K.WOL_R, t0: T + d - 3, t1: T + d, label: '大地之重', tint: 'earth' });
      });
      at(T + d, () => { for (const c of S.alive()) if (spots.some((p) => inCircle(c.pos, p, K.WOL_R))) S.kill(c, `被大地之重（半徑 ${K.WOL_R}）擊中：圈出現就要離開`); S.sound('rock'); });
    });
    burst('titan', '大地之怒', 'Earthen Fury（大地之怒）', T + 14.2, 35);
  };
  const ifrit = (T) => {
    const from = [R.dashEW, R.dashNS].map((b) => atBearing(b, 19.8));
    at(T, () => {
      s.clones = from.map((p) => S.actor('ifrit_clone', '伊弗利特分身', p.x, p.z, Math.atan2(-p.x, -p.z))); s.clones.forEach((a) => { a.targetable = false; });
      S.log('兩隻分身在正點：會沿十字衝過場中央，安全的只有斜角', -1, true);
    });
    from.forEach((p, i) => {
      S.hazard({ t0: T + 4.2, tRes: T + 7.2, kind: 'rect', label: '深紅旋風', bare: true, castBy: ['伊弗利特分身', '深紅旋風', 3.0],
        geom: { x: p.x, z: p.z, rot: Math.atan2(-p.x, -p.z), w: K.LANE_HALF * 2, len: 44 }, killMsg: '被深紅旋風（分身的俯衝線）擊中：要躲到斜角' });
      at(T + 7.05, () => s.clones[i].moveTo(-p.x, -p.z, 180));
      at(T + 7.35, () => S.despawn(s.clones[i]));
    });
    // 地火噴發：離伊弗利特最遠的 2 人腳下
    let spots = [];
    at(T + 4.2, () => {
      const far = S.alive().sort((a, b) => dist(b.pos, s.ifrit.pos) - dist(a.pos, s.ifrit.pos) || a.slot - b.slot).slice(0, 2);
      spots = far.map((c) => ({ x: c.pos.x, z: c.pos.z }));
      S.cast('伊弗利特', '地火噴發', T + 4.2, 2.5);
      for (const p of spots) S.addFx({ kind: 'circle', x: p.x, z: p.z, r: K.ERUPT_R, t0: T + 4.2, t1: T + 7.2, label: '地火噴發' });
      S.log(`地火噴發：${far.map((c) => c.key).join('、')} 腳下，全員馬上往西北斜角跑`, -1, true);
    });
    at(T + 7.2, () => { for (const c of S.alive()) if (spots.some((p) => inCircle(c.pos, p, K.ERUPT_R))) S.kill(c, `被地火噴發（半徑 ${K.ERUPT_R}）擊中`); });
    burst('ifrit', '地獄之火炎', 'Hellfire（地獄之火炎）', T + 15.2, 40);
    at(T + 6.4, () => ult.moveTo(-3.6, -11.2, 2.5));
  };
  const garuda = (T) => {
    S.hazard({ t0: T + 4.2, tRes: T + 7.2, kind: 'circle', label: '邪輪旋風（覺醒）第 1 段', castBy: ['迦樓羅', '邪輪旋風（覺醒）', 3.0], geom: { x: 0, z: 0, r: K.WHEEL_R }, killMsg: `被邪輪旋風第 1 段（迦樓羅腳下半徑 ${K.WHEEL_R}）擊中` });
    S.hazard({ t0: T + 7.2, omen: T + 9.15, assistFrom: T + 7.2, tRes: T + 9.3, kind: 'ring', label: '邪輪旋風第 2 段（環形，無預警）', bare: true, geom: { x: 0, z: 0, inner: K.WHEEL_IN2, r: K.WHEEL_OUT2 }, killMsg: '被邪輪旋風第 2 段（環形）擊中：第 1 段結束要馬上往迦樓羅靠近' });
    burst('garuda', '大氣爆發', 'Aerial Blast（大氣爆發）', T + 14.1, 40);
    let spots = [];
    at(T + 19.8, () => {
      spots = S.alive().map((c) => ({ x: c.pos.x, z: c.pos.z })); s.rain = spots;
      for (const p of spots) {
        S.previews.push({ kind: 'circle', x: p.x, z: p.z, r: K.RAIN_R, t0: S.t, t1: T + 20.8, label: '飛翎雨' });
        S.addFx({ kind: 'circle', x: p.x, z: p.z, r: K.RAIN_R, t0: T + 20.8, t1: T + 21.8, label: '飛翎雨', tint: 'rain' });
      }
      S.sound('eagle'); S.log('迦樓羅離場的飛翎雨：鎖定此刻腳下，立刻離開', -1, true);
    });
    at(T + 21.8, () => { for (const c of S.alive()) if (spots.some((p) => inCircle(c.pos, p, K.RAIN_R))) S.kill(c, '被飛翎雨命中（沒有離開鎖定位置）'); S.sound('feathers'); });
  };
  const PRIMAL = { titan, ifrit, garuda };
  R.order.forEach((look, i) => { summon(look, tP(i)); PRIMAL[look](tP(i)); });

  // ---------------------------------------------------------------- 結尾：以太槽充能
  at(LAST + K.GONE, () => {
    ult.targetable = false; s.faceTank = false; ult.goal = null; S.log('究極神兵縮成光球消失：會出現在 A 點前');
    S.addFx({ kind: 'circle', x: ult.pos.x, z: ult.pos.z, r: 4, t0: S.t, t1: LAST + K.BALL, label: '縮成光球', tint: 'warp', harmless: true });
  });
  at(LAST + K.GONE + 0.6, () => { ult.visible = false; });
  at(LAST + K.BACK - 0.45, () => S.addFx({ kind: 'circle', x: 0, z: -15.2, r: 4, t0: S.t, t1: LAST + K.BACK, label: '光球出現', tint: 'warp', harmless: true }));
  at(LAST + K.BACK, () => {
    ult.pos.x = 0; ult.pos.z = -15.2; ult.prev.x = 0; ult.prev.z = -15.2; ult.rot = 0; ult.visible = true; ult.targetable = true;
    S.log('究極神兵出現在 A 點前');
  });
  at(LAST + K.BACK + 1.5, () => { s.faceTank = true; });
  at(LAST + K.SURGE, () => { S.screenFx.push({ t: S.t, type: 'surge', power: 0.6 }); });
  at(LAST + K.CHARGE - 0.5, () => { s.sigil = { x: 0, z: 0, r: K.SEAT_R, style: 'sigil', t0: S.t, lit: -1 }; S.zones.push(s.sigil); });
  at(LAST + K.CHARGE, () => { s.gauge = s.aether / 100; S.log(`以太槽開始充能（現在 ${Math.floor(s.aether)}，每秒 +${K.CHARGE_RATE}）：到 100 之前打倒他`); });

  // ---------------------------------------------------------------- 走位
  const MV = (t, id, title, spots, tip, frame, opt) => S.move(t, id, title, (S2) => AI.sanitize(S2, S2.swapTanks(spots(S2))), Object.assign({ tip: tipf(tip), frame, noSwap: true, spread: true }, opt || {}));
  MV(0.05, 'boom', '以太波動：站到自己的斜點方向', boomSpots, {
    MT: '站究極神兵的東北側（貼著他）：以太波動會把你往外推 10，剛好推到東北那對球旁邊。', OT: '站究極神兵的西南側（貼著他）：以太波動會把你推到西南那對球旁邊。',
    def: '六個人一起站究極神兵的東南側（貼著他）：以太波動會把你們推到東南那對球旁邊。離太遠會被推出場外。',
  }, 'P5-F01', { noSwap: true });
  // 撞以太球：球會移動、會被撞掉，指引與 AI 都由 orbTick 每步決定
  MV(15.0, 'north1', 'MT 把究極神兵拉到北邊', () => fp('P5-F04'), { MT: '西北那對撞完，把究極神兵往 A 點拉。', def: '球都撞掉後，往 A 點移動。' }, 'P5-F04', { spread: false });
  MV(18.0, 'north2', 'MT 站南邊、其他人站北邊', () => fp('P5-F05'), {
    MT: '穿過究極神兵站到他南邊，讓他面向南。', def: '全員在究極神兵的北邊（背後）集合輸出。',
  }, 'P5-F05', { spread: false });
  MV(K.STICKY + 0.3, 'sticky', '集合準備第 1 隻蠻神', () => group(P.NORTH, P.MT_S), {
    MT: '站在究極神兵南邊。身上有吸附以太炸彈的 3 個人，會在三隻蠻神時各爆一次，每次都要全員分攤。', def: '全員在 A 點內側集合。吸附以太炸彈會在三隻蠻神時各爆一次，每次都要全員分攤。',
  }, 'P5-F07');
  const north = (t, i) => MV(t, 'wait' + i, `集合準備第 ${i + 1} 隻蠻神`, () => group(P.NORTH, P.MT_S), { MT: '回到究極神兵南邊。', def: '回到 A 點內側集合。' }, i === 1 ? 'P5-F11' : 'P5-F07');
  const together = (p) => () => group(p);
  const GO = {
    /** 人群在 A 等第一輪；上一隻是伊弗利特時人本來就在 2，順序反過來（2 → A → 2 之間）。 */
    titan(T, fromTwo) {
      const tip = { def: '大地之重落在腳下：全員一起換到下一個位置，不要分散（中途會爆一顆吸附以太炸彈，要分攤）。' };
      const steps = fromTwo ? [[P.W2, '一起往 A 走'], [P.W1, '一起往 2 走'], [P.W2, '一起回 A']] : [[P.W1, '一起往 2 走'], [P.W2, '一起回 A'], [P.W3, '一起往 2 走']];
      steps.forEach(([p, name], i) => MV(T + [2.15, 5.2, 8.2][i], 'wol', `大地之重 ${i + 1}：${name}${i === 2 ? '（分攤）' : ''}`, together(p), tip, 'P5-F0' + (8 + i > 9 ? 9 : 8 + i), { jitter: false }));
    },
    ifrit(T) {
      MV(T + 2.6, 'erupt', '引誘地火噴發', () => group(P.NORTH, P.MT_NEAR), {
        MT: '先往人群靠近一點，等一下要一起跑到 2 號標點。', def: '留在 A 點內側引誘地火噴發，圈一出現就往 2 號標點跑。',
      }, 'P5-F12');
      MV(T + 4.3, 'dash', '全員到 2 號標點', together(P.CORNER), { def: '深紅旋風沿十字衝過場中央（寬 18），地火噴發在剛才的位置：全員到西北斜角的 2 號標點，並分攤吸附以太炸彈。' }, 'P5-F13', { jitter: false });
    },
    garuda(T) {
      MV(T + 2.6, 'wheel1', '邪輪旋風：3 點方向圈外集合', together(P.OUT), { def: '邪輪旋風第 1 段在迦樓羅腳下（半徑 8.7）：全員先在 3 點方向（東邊）的圈外集合，等一下要馬上往內走。' }, 'P5-F15');
      MV(T + 7.25, 'wheel2', '往內靠近迦樓羅（分攤）', together(P.IN), { def: '第 2 段是環形（離迦樓羅 7 以外都會被打）：全員一起往內走，途中分攤吸附以太炸彈。之後留在這裡等大氣爆發和鳥叫聲。' }, 'P5-F16', { jitter: false });
    },
  };
  R.order.forEach((look, i) => {
    const T = tP(i), next = R.order[i + 1];
    GO[look](T, R.order[i - 1] === 'ifrit' && look === 'titan');
    if (look === 'garuda') {
      const to = next ? () => group(P.NORTH, P.MT_S) : () => group(P.FLANK, P.MT_END);
      MV(T + 19.9, 'rain', '飛翎雨：聽到鳥叫就去 A', to, { def: '迦樓羅升空的鳥叫聲＝飛翎雨鎖定腳下（半徑 3）：馬上離開，往 A 點移動。' }, 'P5-F18', { jitter: false, preview: false });
    } else if (look === 'ifrit' && next === 'titan') MV(T + 16.4, 'wait' + (i + 1), '留在 2 準備泰坦', () => group(P.W1, P.MT_NEAR), { MT: '回到究極神兵旁邊。', def: '留在 2 號標點內側：泰坦的第一輪大地之重從這裡開始，再往 A 走。' }, 'P5-F11');
    else if (next) north(T + 16.4, i + 1);
  });
  MV(LAST + K.BACK + 0.4, 'final', '以太槽充滿前打倒究極神兵', () => group(P.FLANK, P.MT_END), { MT: '究極神兵在 A 點前：拉住他，全力輸出。', def: '究極神兵在 A 點前充能：站側面全力輸出，以太槽到 100 之前打倒他。' }, 'P5-F21');
  // 輸出不夠時的處決順序由 tick 處理
}

const ORB_TIP = {
  MT: (S, k) => (pairOf(S, k) === 1 ? '東北這對球由你一個人撞：減傷全開，一顆一顆撞。撞完馬上跑去西北撞第二對。' : '西北這對球也由你一個人撞：它最晚融合，來得及。撞完把究極神兵拉到 A 點。'),
  OT: '西南這對球由你一個人撞：減傷全開，一顆一顆撞；爆炸半徑 8，不要拖到別人旁邊。極限技量表有一格就開坦克極限技。',
  def: '六個人一起撞東南這對球：傷害由範圍內的人分攤，一個人撞會死；兩顆碰在一起就全滅。',
};
/** 撞掉一顆以太球：範圍內的人分攤。坦克可以一個人撞，其他人至少要 2 個。 */
function popOrb(S, o, q) {
  const p = { x: o.a.pos.x, z: o.a.pos.z }, hit = S.alive().filter((c) => inCircle(c.pos, p, K.ORB_BLAST)), n = hit.length;
  o.popped = true; S.despawn(o.a);
  S.addFx({ kind: 'circle', x: p.x, z: p.z, r: K.ORB_BLAST, t0: S.t, t1: S.t + 0.05, label: '以太球爆炸', tint: 'meso', harmless: true });   // 爆炸聲由範圍判定發出
  const ok = n >= 2 || hit.some((c) => isTank(c.slot));
  for (const c of hit) {
    if (!ok) { S.kill(c, '以太球：傷害要分攤，不能一個人撞（坦克才可以）'); continue; }
    S.damage(c, isTank(c.slot) ? 34 : 80 / Math.max(2, n), '以太球爆炸', true);
    c.stats.orbSoak = (c.stats.orbSoak || 0) + 1;
    if (isTank(c.slot)) c.stats.busters.push({ t: S.t, name: '以太球', ok: ['mit', 'invuln', 'lbtank'].some((id) => S.hasStatus(c.slot, id)) });
  }
  S.log(`${q.name}的以太球爆炸：${n} 人分攤`);
}
function orbTick(S) {
  const s = S.s;
  s.pairs.forEach((q, i) => {
    const left = q.orbs.filter((o) => !o.popped), info = PAIRS[i];
    if (!left.length) return;
    const k = Math.min(1, (S.t - q.t0) / (q.fuse - q.t0));
    for (const o of left) {   // 往兩顆的中點靠近，時間到剛好碰在一起
      const dx = o.from.x - o.mid.x, dz = o.from.z - o.mid.z, r0 = Math.hypot(dx, dz), r = r0 + (K.ORB_MEET - r0) * k;
      o.a.pos.x = o.mid.x + dx / r0 * r; o.a.pos.z = o.mid.z + dz / r0 * r;
    }
    for (const o of left) o.a.hp = Math.min(1, (S.t - q.t0) / K.ORB_RIPE);   // hp：變成黑球的進度（0 泡泡 → 1 黑球）
    if (S.t >= q.t0 + 0.6) { const o = left.find((x) => S.alive().some((c) => dist(c.pos, x.a.pos) <= K.ORB_TOUCH)); if (o) { popOrb(S, o, info); q.go = S.t + 0.8; return; } }
    if (S.t >= q.fuse) {
      for (const o of left) { o.popped = true; S.despawn(o.a); }
      if (left.length === 2) { S.screenFx.push({ t: S.t, type: 'raidwide', power: 1 }); s.wipe(info.team.find((c) => S.humans.has(c)) || info.team[0], `${info.name}的兩顆以太球碰在一起：融合爆發（${info.team.map((c) => ROLES[c].key).join('、')} 要在時間內撞掉）`); return; }
      S.sound('boom'); S.log(`${info.name}剩下的以太球自爆`);
      for (const c of S.alive()) S.damage(c, 35, '以太球自爆');
    }
  });
  if (!s.pairs.length) return;
  // 教學指引：指著自己那對還沒撞掉的球
  for (const k of S.humans) {
    const c = S.chars[k], i = pairOf(S, k), g = S.guides[k];
    if (i < 0) {
      if (S.t < 15 && g.cur && /^orb[1-9]/.test(g.cur.id)) g.cur = { id: 'orb0', title: '球都撞掉了：等一下往 A 點移動', t: S.t, spot: { x: c.pos.x, z: c.pos.z }, tip: '不要走進別組的球（爆炸半徑 8）。', frame: 'P5-F03' };
      continue;
    }
    const o = open(s.pairs[i]), n = ROUTE[k].reduce((m, x) => m + s.pairs[x].orbs.filter((q) => !q.popped).length, 0), id = 'orb' + n;
    if (g.cur && g.cur.id === id && dist(g.cur.spot, o.a.pos) < 0.5) continue;
    g.cur = { id, title: `撞${PAIRS[i].name}的球（剩 ${n} 顆）`, t: S.t, spot: { x: o.a.pos.x, z: o.a.pos.z }, tip: tipf(ORB_TIP)(k, S), frame: 'P5-F03' };
  }
  if (!s.pairs.some(open)) return;
  // AI：走向自己那對球（同組有真人就多等一下；撞完一顆隔 0.8 秒再撞下一顆）；某一組沒人能撞時，已經撞完的人去補（坦克優先，沒有坦克就整組去）
  const can = (c) => c.alive && S.t >= c.stunUntil && !c.kb;
  const go = (c, o) => { if (c.auto && can(c)) { c.goal = { x: o.a.pos.x, z: o.a.pos.z }; c.goalAt = S.t; } };
  for (const c of S.chars) { const i = pairOf(S, c.slot); if (c.alive && i >= 0 && S.t >= s.pairs[i].go) go(c, open(s.pairs[i])); }
  for (let i = 0; i < 4; i++) {
    const o = open(s.pairs[i]);
    if (!o || PAIRS[i].team.some((k) => S.chars[k].alive)) continue;
    const free = S.chars.filter((c) => c.auto && can(c) && pairOf(S, c.slot) < 0).sort((a, b) => dist(a.pos, o.a.pos) - dist(b.pos, o.a.pos)), tank = free.find((c) => isTank(c.slot));
    for (const c of tank ? [tank] : free.slice(0, 3)) go(c, o);
  }
}
/** 被抓的第 i 個人在法陣的哪裡：外圍小圓依序，最後一人在正中央。 */
const seat = (i, last) => { if (last) return { x: 0, z: 0 }; const a = PI + i * 2 * PI / K.SEATS; return { x: Math.sin(a) * K.SEAT_R, z: Math.cos(a) * K.SEAT_R }; };
/** 狂暴：以太槽充滿後依序處決（不能復活），最後一人是大招。還沒被抓的人照常移動和攻擊。 */
function execTick(S) {
  const s = S.s, e = s.exec, u = s.ultima;
  if (e.i >= e.list.length) {
    if (S.t < e.done + 1.2) return;
    S.status = 'failed'; S.failure = { t: e.t0, slot: -1, cause: '狂暴：以太槽充滿之前沒有打倒究極神兵（倒地太多次，輸出不夠）' }; S.note('death', S.failure.cause, -1);
    return;
  }
  if (!e.lifted) {      // 被抓之前就倒地的人跳過
    e.list = e.list.filter((k, i) => i < e.i || S.chars[k].alive);
    if (e.i >= e.list.length) { e.done = S.t; return; }
  }
  const last = e.i === e.list.length - 1, tHit = e.at + (e.i === 0 ? K.EXEC_FIRST : last ? K.EXEC_LAST : K.EXEC_GAP), c = S.chars[e.list[e.i]], p = seat(e.i, last);
  if (!e.lifted && S.t >= tHit - K.LIFT) {
    e.lifted = true; s.sigil.lit = last ? K.SEATS : e.i; c.stunUntil = 9999; c.goal = null; c.cast = null; c.kb = null; S.addStatus(c.slot, 'lifted', K.LIFT + 0.4);
    S.cast('究極神兵', last ? '薩比克' : '魔導炮', S.t, tHit - S.t - 0.3, true);
    u.aims.push({ t1: tHit + 0.3, to: () => p, rest: 0 });
    S.addFx({ kind: 'circle', x: p.x, z: p.z, r: 1.7, t0: S.t, t1: tHit, label: '抓到半空', tint: 'cage', harmless: true });
    if (last) S.addFx({ kind: 'circle', x: 0, z: 0, r: 7, t0: tHit - 0.4, t1: tHit, label: '薩比克', bare: true, harmless: true });
    else S.addFx({ kind: 'rect', x: u.pos.x, z: u.pos.z, rot: Math.atan2(p.x - u.pos.x, p.z - u.pos.z), w: 2.4, len: Math.max(4, dist(p, u.pos)), t0: tHit - 0.4, t1: tHit, label: '魔導炮', bare: true, harmless: true });
    S.log(`${c.key} 被究極神兵抓到法陣上方`);
  }
  if (e.lifted) { c.pos.x = p.x; c.pos.z = p.z; }
  if (S.t < tHit) return;
  S.removeStatus(c.slot, 'lifted'); S.kill(c, '狂暴：以太槽充滿，被究極神兵處決', { force: true }); c.planned = true; c.plannedUntil = 9999;   // 不能復活
  if (last) S.screenFx.push({ t: S.t, type: 'raidwide', power: 1 });
  e.i++; e.lifted = false; e.done = S.t; e.at = S.t; s.sigil.lit = -1;
}
/** 以太槽充滿：開始處決。 */
function startExec(S) {
  const s = S.s;
  s.exec = { t0: S.t, at: S.t, list: EXEC_ORDER.filter((k) => S.chars[k].alive), i: 0, lifted: false, done: S.t };
  for (const c of S.chars) if (!c.alive) { c.planned = true; c.plannedUntil = 9999; c.raise = null; }
  S.screenFx.push({ t: S.t, type: 'surge', power: 1 }); S.sound('eagle'); S.log('以太槽充滿：狂暴。究極神兵會一個一個處決，還沒被抓的人繼續打');
  for (const k of S.humans) S.guides[k].cur = { id: 'exec', title: '狂暴：被抓到之前繼續打', t: S.t, spot: { x: (k === MT ? P.MT_END : P.FLANK)[0], z: (k === MT ? P.MT_END : P.FLANK)[1] }, tip: '約 7 秒後處決第一人，之後每 3 秒一人。還沒被抓的人可以移動和攻擊，在全員被處決前打倒他也算過。', frame: 'P5-F22' };
}

function tick(S, dt) {
  const s = S.s, u = s.ultima;
  if (s.downT !== null) {   // 打倒：崩壞約 3 秒後結束
    if (S.t >= s.downT + s.blast * 0.55 && s.blast < 4) { const a = s.blast * 2.1 + 0.6; S.addFx({ kind: 'circle', x: u.pos.x + Math.cos(a) * 2.2, z: u.pos.z + Math.sin(a) * 2.2, r: 3.4, t0: S.t, t1: S.t + 0.05, label: '究極神兵崩壞', tint: 'meso', harmless: true }); s.blast++; }
    if (S.t >= s.downT + 2.2 && u.visible) { u.visible = false; S.screenFx.push({ t: S.t, type: 'raidwide', power: 1 }); }
    if (S.t >= s.downT + K.FALL) S.finishWith(true);
    return;
  }
  if (s.faceTank) S.faceTank(u);
  orbTick(S);
  // 以太槽：每倒地一人 +4（約 2 秒後加上去），充能開始後每秒 +2
  if (!s.exec) {
    for (const n = S.chars.reduce((m, c) => m + c.stats.deaths, 0); s.deaths < n; s.deaths++) s.owed.push(S.t + K.DEATH_LAG);
    while (s.owed.length && S.t >= s.owed[0]) { s.owed.shift(); s.aether += K.DEATH_ADD; S.log(`有人倒地：以太槽 +${K.DEATH_ADD}（${Math.floor(s.aether)}）`); }
    if (s.gauge !== null) s.aether += K.CHARGE_RATE * dt;
    s.aether = Math.min(100, s.aether);
    if (s.gauge !== null) s.gauge = s.aether / 100;
  }
  // 究極神兵的血量：能打的人越多、時間越久打得越多；輸出職業的極限技另外算
  if (S.t >= 0 && u.targetable) s.work += S.alive().filter((c) => !S.hasStatus(c.slot, 'lifted')).length * dt;
  for (; s.lbSeen < S.lbLog.length; s.lbSeen++) { const l = S.lbLog[s.lbSeen]; if (l.kind !== 'tank' && l.kind !== 'healer') s.work += WORK * 0.02 * l.lv; }
  u.hp = Math.max(s.gauge === null ? 0.02 : 0, 1 - s.work / WORK);
  if (s.gauge === null) return;
  if (u.hp <= 0) {
    s.downT = S.t; s.blast = 0; s.faceTank = false; s.exec = null; u.targetable = false; s.sigil.lit = -1; S.log('究極神兵被打倒！');
    for (const c of S.alive()) if (S.hasStatus(c.slot, 'lifted')) { S.removeStatus(c.slot, 'lifted'); c.stunUntil = 0; }      // 抓著的人放下來
    S.casts = S.casts.filter((c) => c.who !== '究極神兵' || c.t1 <= S.t); S.fx = S.fx.filter((f) => f.t1 <= S.t || !/魔導炮|薩比克|抓到半空/.test(f.label));
    return;
  }
  if (!s.exec && s.aether >= 100) startExec(S);
  if (s.exec) execTick(S);
}

function objectives(S, slot) {
  const c = S.chars[slot], st = c.stats, out = [{ ok: c.alive, text: '全程存活' }];
  if (S.t >= 18) out.push({ ok: (st.orbSoak || 0) >= ROUTE[slot].length * 2, text: `以太球：撞掉${ROUTE[slot].map((i) => PAIRS[i].name).join('和')}那${ROUTE[slot].length > 1 ? '兩' : '一'}對${isTank(slot) ? '（單吃）' : '（六人分攤）'}` });
  if (S.t >= tP(0) + 9) out.push({ ok: !st.stackMiss, text: '吸附以太炸彈：每次爆炸都有一起分攤' });
  if (S.s.downT !== null || S.s.exec) out.push({ ok: S.s.downT !== null, text: '以太槽充滿之前打倒究極神兵' });
  return out;
}

const CHECKPOINTS = [
  { t: 0, name: '以太波動：擊退＋撞以太球' },
  { t: 26, name: '吸附以太炸彈 ×3' },
  { t: tP(0) - 2, name: '第 1 隻蠻神' },
  { t: tP(1) - 2, name: '第 2 隻蠻神' },
  { t: tP(2) - 2, name: '第 3 隻蠻神' },
  { t: LAST + K.GONE, name: '以太槽充能：打倒究極神兵' },
];
const CUES = [
  [0, '貼著究極神兵，站到自己的斜點方向'], [2.2, '以太波動：全體傷害＋往外擊退 10'], [K.ORB_AT, '四個斜點各一對以太球：MT 東北→西北、OT 西南、其他六人東南'],
  [15, 'MT 把究極神兵拉到 A 點前'], [K.STICKY, '吸附以太炸彈 ×3：三隻蠻神時各爆一次，全員分攤'],
  ...[0, 1, 2].map((i) => [tP(i) - 2, `召喚第 ${i + 1} 隻蠻神`]),
  [LAST + K.GONE, '究極神兵縮成光球消失'], [LAST + K.BACK, '究極神兵出現在 A 點前'], [LAST + K.CHARGE, '以太槽開始充能：到 100 之前打倒他'],
];
const ROLE_DESC = [
  '以太波動站東北，被推過去後一個人撞掉東北那對球，再跑去西北撞第二對。之後把究極神兵拉到 A 點前，站他南邊；蠻神的機制時和全員集合分攤。結尾在 A 點前拉住他。',
  '以太波動站西南，被推過去後一個人撞掉西南那對球。之後跟人群。',
  '以太波動站東南，和其他五人一起撞東南那對球。之後跟人群。', '以太波動站東南，和其他五人一起撞東南那對球。之後跟人群。',
  '以太波動站東南，和其他五人一起撞東南那對球。之後跟人群；極限技可以用在伊弗利特或迦樓羅時。', '以太波動站東南，和其他五人一起撞東南那對球。之後跟人群；極限技可以用在伊弗利特或迦樓羅時。',
  '以太波動站東南，和其他五人一起撞東南那對球。之後跟人群。', '以太波動站東南，和其他五人一起撞東南那對球。之後跟人群。',
];

PHASES.p5 = {
  id: 'p5', name: 'P5 三神過場秀', short: '三神', preRoll: -3, end: END, maxCharges: 0, chargeLabel: '', aether: 'gauge',
  bossLook: ['ultima'], bossR: 4, activeTank: () => MT,
  waymarks: { 2: [-12.7, -13.2], 3: [-5.9, -5.9], 4: [8, 7.5] }, checkpoints: CHECKPOINTS, cues: CUES, roleDesc: ROLE_DESC,
  roll, setup, build, tick, objectives,
  /** 處決中：不判全員倒地，演到最後一個人為止。 */
  holdWipe: (S) => !!S.s.exec,
  start: () => ROLES.map((r) => { const p = boomSpots()[r.slot], a = r.slot * 2.4; return [p[0] * 0.9 + Math.cos(a) * 0.5, p[1] * 0.9 + Math.sin(a) * 0.5]; }),
  transitSpots: boomSpots,
  rollSummary: (r) => [`蠻神順序：${r.order.map((k) => NAME[k]).join('→')}`, `吸附以太炸彈：${r.sticky.map((k) => ROLES[k].key).join('、')}（依爆炸順序）`],
};
root.UWU_P5 = { K, ORDERS, PAIRS, ROUTE, tP, WORK, seat };
})(typeof window !== 'undefined' ? window : globalThis);
