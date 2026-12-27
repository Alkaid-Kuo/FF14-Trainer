/* P5 三神過場秀：以太波動（擊退）→ 撞四對以太球 → 吸附以太炸彈 ×3 → 三隻蠻神輪流出招 → 以太槽充滿前擊倒究極神兵。
   規格、數值與來源見 docs/P5規格.md；站位取自攻略 P5-F01～F22。職位對應同 P4。
   時間：本階段 0:00＝攻略的 0:00（第二次究極判定後 4 秒）。
   隨機：蠻神順序（3 種）、吸附以太炸彈的 3 個人、伊弗利特分身從哪兩個正點衝。
   以太槽：P4 每有一人撞以太炸彈 +1（S.aether），槽數越多，以太球越晚融合；單獨練 P5 時用攻略的打法（OT 撞 4 顆＝4）。
   狂暴：究極神兵回到北側後以太槽開始充能，有人倒地會再多充 4%；充滿就每 3 秒處決一人。
   Boss 血量依「活著的人數 × 時間」下降：全員活著時剛好在充滿前打倒，倒地太久才會狂暴。 */
(function (root) {
'use strict';
const U = root.UWU;
const { PHASES, ROLES, isTank, inCircle, atBearing, mulberry32, shuffler, dist } = U;
const { MT, OT, H1, H2, D1, D2, D3, D4 } = U;
const PI = Math.PI;
const FR = U.FRAMES;

const K = {
  BOOM: 6.2, BOOM_KB: 10,
  ORB_TOUCH: 1.4, ORB_BLAST: 8, ORB_LIFE: 5, ORB_PER: 0.5, ORB_LIFE_MAX: 9, ORB_MEET: 0.7,   // 融合時間＝5 秒＋每格以太槽 0.5 秒（推測）
  AETHER: 4,                                  // 單獨練 P5 時的以太槽（P4 照攻略打）
  STICKY: 27.4, STACK_R: 4, STACK_NEED: 6,
  T0: 31.4, STEP: 20.1,                       // 第一隻蠻神召喚完成；每隻間隔
  WOL_R: 6, LANE_HALF: 9, ERUPT_R: 8, WHEEL_R: 8.7, WHEEL_IN2: 7, WHEEL_OUT2: 20, RAIN_R: 3,
  GONE: 18.1, BACK: 22.4,                     // 最後一隻之後：究極神兵消失、回到北側
  GAUGE: 18.8, GAUGE_DEATH: 0.04,             // 以太槽充滿的秒數、每人次倒地多充的量
  KILL: 104.5, FALL: 2.8, EXEC_GAP: 3, EXEC_LAST: 6, LIFT: 2.2,
};
const tP = (i) => K.T0 + K.STEP * i;          // 第 i 隻蠻神召喚完成的時間
const LAST = tP(2);
const END = K.KILL + K.FALL + 0.2;
/** 全員活著時，打到 KILL 秒剛好打倒（人 × 秒；究極神兵不在場上的時間不算）。 */
const WORK = (LAST + K.GONE + (K.KILL - LAST - K.BACK)) * 8;
/** 蠻神順序：第一隻決定後面兩隻（公開模組只有這 3 種，攻略站位是第 3 種）。 */
const ORDERS = [['garuda', 'ifrit', 'titan'], ['ifrit', 'garuda', 'titan'], ['titan', 'ifrit', 'garuda']];
const NAME = { garuda: '迦樓羅', ifrit: '伊弗利特', titan: '泰坦' };
/** 四對以太球（攻略 F03 的座標）與負責的人。 */
const PAIRS = [
  { name: '西北', spots: [[-7.8, -6.2], [-5.8, -8.4]], team: [MT] },
  { name: '東北', spots: [[9.0, -5.4], [6.8, -7.4]], team: [OT] },
  { name: '西南', spots: [[-7.8, 5.6], [-5.6, 7.4]], team: [H1, D2, D4] },
  { name: '東南', spots: [[7.2, 8.2], [9.0, 6.0]], team: [H2, D1, D3] },
];
const PAIR_OF = [0, 1, 2, 3, 3, 2, 3, 2];     // 職位 → 第幾對
/** 處決順序（對 Boss 的傷害由低到高，概略）。 */
const EXEC_ORDER = [H1, H2, MT, OT, D3, D4, D2, D1];

const fp = (id) => { const f = FR[id].pos; return ROLES.map((r) => f[r.key].slice()); };
const group = (p, mt) => ROLES.map((r) => (r.slot === MT && mt ? mt.slice() : p.slice()));
const tipf = (m) => (slot, S) => { const v = m[ROLES[slot].key] || m.def; return typeof v === 'function' ? v(S, slot) : v; };

// 站位（攻略座標；同一點集合時由 spread 散開一點）
const P = {
  NORTH: [0, -16.6], MT_S: [0, -3.6],                                        // 平常：MT 在究極神兵南邊、其他人在北邊
  W1: [-7.8, -14.4], W2: [0, -17.4], W3: [-7.8, -14.4],                      // 大地之重
  CORNER: [-12.6, -12.8], MT_NEAR: [-3.4, -10.6],                            // 深紅旋風
  OUT: [-4.3, -9.1], IN: [-2.6, -5.4], RAIN_N: [4.6, -16.0], RAIN_MT: [-4.4, -4.6], RAIN_C: [2.6, -7.4],   // 邪輪旋風外→內、飛翎雨離開
  FLANK: [4.4, -12.0], MT_END: [-2.6, -9.8],                                 // 結尾
};

function roll(seed) {
  const rng = mulberry32(seed), sh = shuffler(rng);
  return { seed, order: ORDERS[Math.floor(rng() * ORDERS.length)], sticky: sh([0, 1, 2, 3, 4, 5, 6, 7]).slice(0, 3), dashEW: rng() < 0.5 ? 90 : 270, dashNS: rng() < 0.5 ? 180 : 0 };
}

function setup(S) {
  const s = S.s;
  s.ultima = S.actor('ultima', '究極神兵', 0, 0, 0);
  s.faceTank = true; s.charges = 0; s.woken = false;
  s.aether = S.carryAether === null ? K.AETHER : S.carryAether;
  s.pairs = []; s.fuseT = 0; s.sticky = [null, null, null]; s.clones = []; s.garuda = null; s.ifrit = null; s.titan = null; s.rain = [];
  s.work = 0; s.lbSeen = 0; s.gauge = null; s.downT = null; s.exec = null;
}

const extra = (S, c) => {
  // 別組還沒撞掉的以太球：爆炸範圍內不要靠近
  const orbs = []; S.s.pairs.forEach((q, i) => { if (i !== PAIR_OF[c.slot]) for (const o of q.orbs) if (!o.popped) orbs.push(o); });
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
  at(K.BOOM + 0.1, () => {
    s.fuseT = S.t + Math.min(K.ORB_LIFE_MAX, K.ORB_LIFE + K.ORB_PER * s.aether);
    s.pairs = PAIRS.map((q) => {
      const mid = { x: (q.spots[0][0] + q.spots[1][0]) / 2, z: (q.spots[0][1] + q.spots[1][1]) / 2 };
      return { t0: S.t, go: S.t + (q.team.some((k) => S.chars[k].alive && !S.chars[k].auto) ? 2.8 : 2.1), orbs: q.spots.map((p, i) => { const a = S.actor('orb', i ? '' : '以太球', p[0], p[1], 0); a.targetable = false; return { a, from: { x: p[0], z: p[1] }, mid, popped: false }; }) };
    });
    for (const q of s.pairs) { const [a, b] = q.orbs; S.tethers.push({ kind: 'aether', t0: S.t, t1: s.fuseT, ends: () => (a.popped || b.popped ? [] : [[a.a.pos, b.a.pos]]) }); }
    S.log(`四個斜點各出現一對以太球：${(s.fuseT - S.t).toFixed(1)} 秒內撞掉，兩顆碰在一起就全滅（以太槽 ${s.aether}）`, -1, true);
  });
  for (const k of [MT, OT]) at(K.BOOM + 0.2, () => S.expect('buster', K.BOOM + 3, '以太球', () => S.chars[k]));
  at(10.6, () => ult.moveTo(0, -10.4, 3.2));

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
  at(LAST + K.GONE, () => { ult.targetable = false; s.faceTank = false; S.log('究極神兵消失：會出現在 A 點前'); });
  at(LAST + K.GONE + 0.5, () => { ult.visible = false; });
  at(LAST + K.BACK, () => {
    ult.goal = null; ult.pos.x = 0; ult.pos.z = -15.2; ult.prev.x = 0; ult.prev.z = -15.2; ult.rot = 0; ult.visible = true; ult.targetable = true; s.gauge = 0;
    S.log('究極神兵的以太槽開始充能：充滿之前打倒他');
  });
  at(LAST + K.BACK + 1.5, () => { s.faceTank = true; });

  // ---------------------------------------------------------------- 走位
  const MV = (t, id, title, spots, tip, frame, opt) => S.move(t, id, title, (S2) => AI.sanitize(S2, S2.swapTanks(spots(S2))), Object.assign({ tip: tipf(tip), frame, noSwap: true, spread: true }, opt || {}));
  const QUAD = (slot) => PAIRS[PAIR_OF[slot]].name;
  MV(0.05, 'boom', '以太波動：站到自己的斜點方向', () => fp('P5-F01'), {
    MT: '站究極神兵的西北側（貼著他）：以太波動會把你往外推 10，剛好推到西北那對球旁邊。', OT: '站究極神兵的東北側（貼著他）：以太波動會把你推到東北那對球旁邊。',
    def: (S2, k) => `和同組站在究極神兵的${QUAD(k)}側（貼著他）：以太波動會把你們推到${QUAD(k)}那對球旁邊。離太遠會被推出場外。`,
  }, 'P5-F01', { noSwap: true });
  // 撞以太球：球會移動、會被撞掉，指引與 AI 都由 orbTick 每步決定
  MV(11.4, 'north1', 'MT 把究極神兵拉到北邊', () => fp('P5-F04'), { MT: '把究極神兵往 A 點拉。', def: '球都撞掉後，往 A 點移動。' }, 'P5-F04', { spread: false });
  MV(14.4, 'north2', 'MT 站南邊、其他人站北邊', () => fp('P5-F05'), {
    MT: '穿過究極神兵站到他南邊，讓他面向南。', def: '全員在究極神兵的北邊（背後）集合輸出。',
  }, 'P5-F05', { spread: false });
  MV(K.STICKY + 0.3, 'sticky', '集合準備第 1 隻蠻神', () => group(P.NORTH, P.MT_S), {
    MT: '站在究極神兵南邊。身上有吸附以太炸彈的 3 個人，會在三隻蠻神時各爆一次，每次都要全員分攤。', def: '全員在 A 點內側集合。吸附以太炸彈會在三隻蠻神時各爆一次，每次都要全員分攤。',
  }, 'P5-F07');
  const north = (t, i) => MV(t, 'wait' + i, `集合準備第 ${i + 1} 隻蠻神`, () => group(P.NORTH, P.MT_S), { MT: '回到究極神兵南邊。', def: '回到 A 點內側集合。' }, i === 1 ? 'P5-F11' : 'P5-F07');
  const together = (p) => () => group(p);
  const GO = {
    titan(T) {
      const tip = { def: '大地之重落在腳下：全員一起換到下一個位置，不要分散（中途會爆一顆吸附以太炸彈，要分攤）。' };
      MV(T + 2.15, 'wol', '大地之重 1：一起往西移', together(P.W1), tip, 'P5-F08', { jitter: false });
      MV(T + 5.2, 'wol', '大地之重 2：一起回 A 點（分攤）', together(P.W2), tip, 'P5-F09', { jitter: false });
      MV(T + 8.2, 'wol', '大地之重 3：一起往西移（分攤）', together(P.W3), tip, 'P5-F10', { jitter: false });
    },
    ifrit(T) {
      MV(T + 2.6, 'erupt', '引誘地火噴發', () => group(P.NORTH, P.MT_NEAR), {
        MT: '先往人群靠近一點，等一下要一起跑到西北斜角。', def: '留在 A 點內側引誘地火噴發，圈一出現就往西北斜角跑。',
      }, 'P5-F12');
      MV(T + 4.3, 'dash', '全員到西北斜角', together(P.CORNER), { def: '深紅旋風沿十字衝過場中央（寬 18），地火噴發在剛才的位置：全員到西北斜角，並分攤吸附以太炸彈。' }, 'P5-F13', { jitter: false });
    },
    garuda(T) {
      MV(T + 2.6, 'wheel1', '邪輪旋風：先遠離迦樓羅', together(P.OUT), { def: '邪輪旋風第 1 段在迦樓羅腳下（半徑 8.7）：全員先站在圈外，等一下要馬上往內走。' }, 'P5-F15');
      MV(T + 7.25, 'wheel2', '往內靠近迦樓羅（分攤）', together(P.IN), { def: '第 2 段是環形（離迦樓羅 7 以外都會被打）：全員一起往內走，途中分攤吸附以太炸彈。' }, 'P5-F16', { jitter: false });
    },
  };
  R.order.forEach((look, i) => {
    const T = tP(i), next = i < 2;
    GO[look](T);
    if (look === 'garuda') {
      if (next) north(T + 15.6, i + 1);
      MV(T + 19.9, 'rain', '飛翎雨：離開原地', () => (next ? group(P.RAIN_N, P.RAIN_MT) : group(P.RAIN_C)), { def: '飛翎雨鎖定腳下（半徑 3）：馬上離開。' }, 'P5-F18', { jitter: false, preview: false });
      if (next) north(T + 21.95, i + 1);
    } else if (next) north(T + 16.4, i + 1);
  });
  MV(LAST + 23.2, 'final', '以太槽充滿前打倒究極神兵', () => group(P.FLANK, P.MT_END), { MT: '究極神兵在 A 點前：拉住他，全力輸出。', def: '究極神兵在 A 點前充能：站側面全力輸出，充滿之前打倒他。' }, 'P5-F21');
  // 輸出不夠時的處決順序由 tick 處理
}

const ORB_TIP = { MT: '西北這對球由你一個人撞：開減傷，一顆一顆撞；爆炸半徑 8，不要拖到別人旁邊。', OT: '東北這對球由你一個人撞：開減傷，一顆一顆撞；爆炸半徑 8，不要拖到別人旁邊。',
  def: (S, k) => `和同組（${PAIRS[PAIR_OF[k]].team.map((j) => ROLES[j].key).join('、')}）一起撞${PAIRS[PAIR_OF[k]].name}的球：傷害由範圍內的人分攤，一個人撞會死；兩顆碰在一起就全滅。` };
/** 撞掉一顆以太球：範圍內的人分攤。坦克可以一個人撞，其他人至少要 2 個。 */
function popOrb(S, o, q) {
  const p = { x: o.a.pos.x, z: o.a.pos.z }, hit = S.alive().filter((c) => inCircle(c.pos, p, K.ORB_BLAST)), n = hit.length;
  o.popped = true; S.despawn(o.a);
  S.addFx({ kind: 'circle', x: p.x, z: p.z, r: K.ORB_BLAST, t0: S.t, t1: S.t + 0.4, label: '以太球爆炸', tint: 'meso', harmless: true });
  S.sound('boom');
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
    const k = Math.min(1, (S.t - q.t0) / (s.fuseT - q.t0));
    for (const o of left) {   // 往兩顆的中點靠近，時間到剛好碰在一起
      const dx = o.from.x - o.mid.x, dz = o.from.z - o.mid.z, r0 = Math.hypot(dx, dz), r = r0 + (K.ORB_MEET - r0) * k;
      o.a.pos.x = o.mid.x + dx / r0 * r; o.a.pos.z = o.mid.z + dz / r0 * r;
    }
    if (S.t >= q.t0 + 0.6) { const o = left.find((x) => S.alive().some((c) => dist(c.pos, x.a.pos) <= K.ORB_TOUCH)); if (o) { popOrb(S, o, info); q.go = S.t + 0.8; return; } }
    if (S.t >= s.fuseT) {
      for (const o of left) { o.popped = true; S.despawn(o.a); }
      if (left.length === 2) { S.screenFx.push({ t: S.t, type: 'raidwide', power: 1 }); s.wipe(info.team.find((c) => S.humans.has(c)) || info.team[0], `${info.name}的兩顆以太球碰在一起：融合爆發（${info.team.map((c) => ROLES[c].key).join('、')} 要在時間內撞掉）`); return; }
      S.sound('boom'); S.log(`${info.name}剩下的以太球自爆`);
      for (const c of S.alive()) S.damage(c, 35, '以太球自爆');
    }
  });
  if (!s.pairs.length || S.t > 11.3) return;
  // 教學指引：指著自己那對還沒撞掉的球
  for (const k of S.humans) {
    const c = S.chars[k], q = s.pairs[PAIR_OF[k]], n = q.orbs.filter((o) => !o.popped).length, o = q.orbs.find((x) => !x.popped), id = 'orb' + n, g = S.guides[k], p = o ? o.a.pos : c.pos;
    if (g.cur && g.cur.id === id && (!o || dist(g.cur.spot, p) < 0.5)) continue;
    g.cur = { id, title: o ? `撞第 ${3 - n} 顆以太球` : '球都撞掉了：等一下往 A 點移動', t: S.t, spot: { x: p.x, z: p.z }, tip: o ? tipf(ORB_TIP)(k, S) : '不要走進別組的球（爆炸半徑 8）。', frame: 'P5-F03' };
  }
  if (!s.pairs.some((q) => q.orbs.some((o) => !o.popped))) return;
  // AI：走向自己那對球（同組有真人就多等一下；撞完一顆隔 0.8 秒再撞下一顆）；某一組沒人能撞時，已經撞完的人去補（坦克優先，沒有坦克就整組去）
  const open = (i) => s.pairs[i].orbs.find((o) => !o.popped), can = (c) => c.alive && S.t >= c.stunUntil && !c.kb;
  const go = (c, o) => { if (c.auto && can(c)) { c.goal = { x: o.a.pos.x, z: o.a.pos.z }; c.goalAt = S.t; } };
  for (const c of S.chars) if (c.alive && open(PAIR_OF[c.slot]) && S.t >= s.pairs[PAIR_OF[c.slot]].go) go(c, open(PAIR_OF[c.slot]));
  for (let i = 0; i < 4; i++) {
    const o = open(i);
    if (!o || PAIRS[i].team.some((k) => S.chars[k].alive)) continue;
    const free = S.chars.filter((c) => c.auto && can(c) && !open(PAIR_OF[c.slot])).sort((a, b) => dist(a.pos, o.a.pos) - dist(b.pos, o.a.pos)), tank = free.find((c) => isTank(c.slot));
    for (const c of tank ? [tank] : free.slice(0, 3)) go(c, o);
  }
}
/** 狂暴：以太槽充滿，每 3 秒處決一人（不能復活），最後一人是大招。 */
function execTick(S) {
  const s = S.s, e = s.exec, u = s.ultima;
  if (e.i >= e.list.length) {
    if (S.t < e.done + 1.2) return;
    S.status = 'failed'; S.failure = { t: e.t0, slot: -1, cause: '狂暴：以太槽充滿之前沒有打倒究極神兵（倒地太多次，輸出不夠）' }; S.note('death', S.failure.cause, -1);
    return;
  }
  const last = e.i === e.list.length - 1, tHit = e.next, c = S.chars[e.list[e.i]];
  if (!e.lifted && S.t >= tHit - K.LIFT) {
    e.lifted = true; S.addStatus(c.slot, 'lifted', K.LIFT + 0.4);
    S.cast('究極神兵', last ? '薩比克' : '魔導炮', S.t, tHit - S.t - 0.3, true);
    u.aims.push({ t1: tHit + 0.3, to: () => c.pos });
    S.addFx({ kind: 'rect', x: u.pos.x, z: u.pos.z, rot: Math.atan2(c.pos.x - u.pos.x, c.pos.z - u.pos.z), w: last ? 5 : 2.4, len: Math.max(4, dist(c.pos, u.pos)), t0: tHit - 0.4, t1: tHit, label: last ? '薩比克' : '魔導炮', bare: true, harmless: true });
  }
  if (S.t < tHit) return;
  S.kill(c, '狂暴：以太槽充滿，被究極神兵處決', { force: true }); c.planned = true; c.plannedUntil = 9999;   // 不能復活
  if (last) S.screenFx.push({ t: S.t, type: 'raidwide', power: 1 });
  e.i++; e.lifted = false; e.done = S.t; e.next = S.t + (e.i === e.list.length - 1 ? K.EXEC_LAST : K.EXEC_GAP);
}

function tick(S, dt) {
  const s = S.s, u = s.ultima;
  if (s.exec) { execTick(S); return; }
  if (s.downT !== null) {   // 打倒：崩壞約 3 秒後結束
    if (S.t >= s.downT + s.blast * 0.55 && s.blast < 4) { const a = s.blast * 2.1 + 0.6; S.addFx({ kind: 'circle', x: u.pos.x + Math.cos(a) * 2.2, z: u.pos.z + Math.sin(a) * 2.2, r: 3.4, t0: S.t, t1: S.t + 0.25, label: '究極神兵崩壞', tint: 'meso', harmless: true }); S.sound('boom'); s.blast++; }
    if (S.t >= s.downT + 2.2 && u.visible) { u.visible = false; S.screenFx.push({ t: S.t, type: 'raidwide', power: 1 }); }
    if (S.t >= s.downT + K.FALL) S.finishWith(true);
    return;
  }
  if (s.faceTank) S.faceTank(u);
  orbTick(S);
  // 究極神兵的血量：活著的人越多、時間越久打得越多；輸出職業的極限技另外算
  if (S.t >= 0 && u.targetable) s.work += S.alive().length * dt;
  for (; s.lbSeen < S.lbLog.length; s.lbSeen++) { const l = S.lbLog[s.lbSeen]; if (l.kind !== 'tank' && l.kind !== 'healer') s.work += WORK * 0.02 * l.lv; }
  u.hp = Math.max(s.gauge === null ? 0.02 : 0, 1 - s.work / WORK);
  if (s.gauge === null) return;
  s.gauge = Math.min(1, (S.t - LAST - K.BACK) / K.GAUGE + K.GAUGE_DEATH * S.chars.reduce((n, c) => n + c.stats.deaths, 0));
  if (u.hp <= 0) { s.downT = S.t; s.blast = 0; s.faceTank = false; u.targetable = false; S.log('究極神兵被打倒！'); return; }
  if (s.gauge >= 1) {
    const list = EXEC_ORDER.filter((k) => S.chars[k].alive);
    s.exec = { t0: S.t, list, i: 0, next: S.t + K.EXEC_GAP, lifted: false, done: S.t }; s.faceTank = false;
    for (const c of S.chars) { c.stunUntil = 9999; c.goal = null; c.cast = null; if (!c.alive) { c.planned = true; c.plannedUntil = 9999; c.raise = null; } }
    S.log('以太槽充滿：狂暴。究極神兵依序處決所有人'); S.sound('eagle');
  }
}

function objectives(S, slot) {
  const c = S.chars[slot], st = c.stats, out = [{ ok: c.alive, text: '全程存活' }];
  if (S.t >= K.BOOM + 6) out.push({ ok: (st.orbSoak || 0) >= 2, text: `以太球：撞掉${PAIRS[PAIR_OF[slot]].name}那一對${isTank(slot) ? '（單吃）' : '（和同組分攤）'}` });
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
  [0, '貼著究極神兵，站到自己的斜點方向'], [2.2, '以太波動：全體傷害＋往外擊退 10'], [6.3, '四個斜點各一對以太球：分組撞掉，不能讓兩顆碰在一起'],
  [11, 'MT 把究極神兵拉到 A 點前'], [K.STICKY, '吸附以太炸彈 ×3：三隻蠻神時各爆一次，全員分攤'],
  ...[0, 1, 2].map((i) => [tP(i) - 2, `召喚第 ${i + 1} 隻蠻神`]),
  [LAST + K.GONE, '究極神兵消失'], [LAST + K.BACK, '以太槽開始充能：充滿之前打倒他'],
];
const ROLE_DESC = [
  '以太波動站西北，被推過去後一個人撞掉西北那對球。之後把究極神兵拉到 A 點前，站他南邊；蠻神的機制時和全員集合分攤。結尾在 A 點前拉住他。',
  '以太波動站東北，被推過去後一個人撞掉東北那對球。之後跟人群。',
  '以太波動站西南，和 D2、D4 一起撞西南那對球。之後跟人群。',
  '以太波動站東南，和 D1、D3 一起撞東南那對球。之後跟人群。',
  '以太波動站東南，和 H2、D3 一起撞東南那對球。之後跟人群；極限技可以用在伊弗利特或迦樓羅時。',
  '以太波動站西南，和 H1、D4 一起撞西南那對球。之後跟人群；極限技可以用在伊弗利特或迦樓羅時。',
  '以太波動站東南，和 H2、D1 一起撞東南那對球。之後跟人群。',
  '以太波動站西南，和 H1、D2 一起撞西南那對球。之後跟人群。',
];

PHASES.p5 = {
  id: 'p5', name: 'P5 三神過場秀', short: '三神', preRoll: -3, end: END, maxCharges: 0, chargeLabel: '', aether: 'gauge',
  bossLook: ['ultima'], bossR: 4, activeTank: () => MT,
  waymarks: { 2: [-9.2, -3.6] }, checkpoints: CHECKPOINTS, cues: CUES, roleDesc: ROLE_DESC,
  roll, setup, build, tick, objectives,
  /** 處決中：不判全員倒地，演到最後一個人為止。 */
  holdWipe: (S) => !!S.s.exec,
  start: () => ROLES.map((r) => { const p = FR['P5-F01'].pos[r.key], a = r.slot * 2.4; return [p[0] * 0.9 + Math.cos(a) * 0.5, p[1] * 0.9 + Math.sin(a) * 0.5]; }),
  transitSpots: () => fp('P5-F01'),
  rollSummary: (r) => [`蠻神順序：${r.order.map((k) => NAME[k]).join('→')}`, `吸附以太炸彈：${r.sticky.map((k) => ROLES[k].key).join('、')}（依爆炸順序）`],
};
root.UWU_P5 = { K, ORDERS, PAIRS, tP, WORK };
})(typeof window !== 'undefined' ? window : globalThis);
