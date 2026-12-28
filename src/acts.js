/* 招式 → Boss 的動作與音效：從讀條與判定範圍推出每隻 Boss 正在做哪個動作、做到第幾秒，動作的第幾秒該發出什麼聲音。
   只看模擬的狀態，所以連線和倒回時的結果相同。 */
(function (root) {
'use strict';
/** 判定範圍的屬性（決定特效與音效）。 */
const RE = {
  fire: /Eruption|Plume|Incinerate|Crimson|深紅|十字|Searing|Crush|碎擊|地火|炎柱/,
  wind: /Whirlwind|Song|Wheel|Eye|Downburst|Slipstream|Friction|Gigastorm|邪輪|旋風|龍[捲卷]風|台風眼|寒風之歌|Mesohigh|羽毛爆炸/,
  earth: /Landslide|Buster|Geocrush|Land|Bomb Boulder|Burst|岩石|地裂|大地|石牢|花崗/,
  beam: /誘導射線|青磷|吸附|激光|擴散射線|光柱|魔導炮|薩比克/, rain: /Rain|羽毛雨/, tornado: /Whirlwind|大龍[捲卷]風/, cross: /十字/,
};
/** 只是提示（岩石落下的黑環、激光的裂紋、究極神兵縮成的光球、狂暴時抓人的光球），不是判定範圍：結束時沒有特效也沒有聲音。 */
const CUE_TINT = new Set(['drop', 'crack', 'warp', 'cage']);
const isCue = (f) => CUE_TINT.has(f.tint);
const element = (f) => { const L = f.label || ''; return RE.fire.test(L) ? 'fire' : RE.wind.test(L) ? 'wind' : RE.earth.test(L) || f.tint === 'earth' ? 'earth' : 'magic'; };
const WHO = { garuda: '迦樓羅', ifrit: '伊弗利特', titan: '泰坦', ultima: '究極神兵', lahabrea: '拉哈布雷亞' };
// 讀條名稱 → 動作。null：施放的不是本體（台風眼、飛翎雨、中高壓由看不見的分身放），本體不做動作；大地粉碎時泰坦跳到空中，由模擬端控制高度
const CASTS = {
  garuda: [[/Eye|台風眼|Rain|飛翎|Meso|中高壓/, null], [/Wheel|邪輪/, 'wheel'], [/Slipstream|Friction|烈風刃/, 'slash'], [/Aerial/, 'blast'], [/Downburst/, 'flap'], [/./, 'song']],
  ifrit: [[/Cyclone|深紅/, 'dash'], [/Incinerate/, 'breath'], [/咆哮/, 'howl'], [/Eruption|地火|Plume/, 'quake'], [/Hellfire/, 'hellfire'], [/./, 'cast']],
  titan: [[/Geocrush/, null], [/Upheaval/, 'upheaval'], [/怒震/, 'stomp'], [/地裂/, 'slide'], [/大地之重/, 'weight'], [/大地之怒/, 'fury'], [/./, 'cast']],
  ultima: [[/台風眼/, null], [/魔科學激光/, 'laser'], [/誘導射線|魔導炮/, 'beam'], [/吸附|火神爆裂/, 'thrust'], [/^究極$|以太波動|薩比克/, 'ultima'], [/幻想|召喚|光輝炎柱|光柱/, 'summon'], [/地裂/, 'slam'], [/./, 'cast']],
  lahabrea: [[/./, 'cast']],
};
CASTS.sister = CASTS.garuda; CASTS.ifrit_clone = CASTS.ifrit;
// 沒有讀條的招式：看從自己身上放出去的判定範圍
const OWN = {
  garuda: [[/Downburst/, 'flap']], sister: [[/邪輪/, 'wheel']],
  ifrit: [[/Cyclone|深紅旋風/, 'dash']], ifrit_clone: [[/Cyclone|深紅旋風/, 'dash']],
  titan: [[/Buster/, 'punch'], [/覺醒追加/, 'slide2']], ultima: [[/擴散射線/, 'thrust']],
};
/** 判定之後動作還要多久才收完（秒）。 */
const TAIL = { slash: 0.6, wheel: 0.6, song: 0.8, blast: 0.8, flap: 0.35, dash: 0.3, breath: 1.1, howl: 0.7, quake: 0.8, hellfire: 0.8, punch: 0.6, slide: 0.7, slide2: 0.7, weight: 0.6, upheaval: 1, fury: 0.9, stomp: 0, laser: 0.6, beam: 0.5, thrust: 0.6, ultima: 1, summon: 0.5, slam: 0.6, cast: 0 };
const SAME = { quake: /Eruption|Plume|炎柱/ };   // 讀條名稱和範圍名稱不同的招式
const RUSH = /Cyclone|深紅旋風/;
const LAG = 0.3;   // 讀條結束到判定的間隔（有判定範圍的用範圍的時間）
const pick = (list, name) => { const e = list.find((x) => x[0].test(name)); return e ? e[1] : null; };
const near = (f, a) => Math.hypot(f.x - a.pos.x, f.z - a.pos.z) < 0.6;

/** 正沿著衝刺路線往前衝（已經離開起點）。 */
const dashing = (f, a, t) => {
  if (f.kind !== 'rect' || !RUSH.test(f.label) || t < f.t1 - 0.4 || t > f.t1 + 0.1) return false;
  if (Math.hypot(a.pos.x - a.prev.x, a.pos.z - a.prev.z) < 0.05) return false;
  const dx = a.pos.x - f.x, dz = a.pos.z - f.z, s = Math.sin(f.rot), c = Math.cos(f.rot), along = dx * s + dz * c;
  return Math.abs(dx * c - dz * s) < 0.6 && along > 0 && along < f.len - 3;
};
/** 這隻 Boss 目前的動作：[{ style, t0 開始, t1 判定, rot 範圍朝向, guess 還沒有判定範圍、時間是估的 }]。同一種動作只留最後開始的。 */
function of(sim, a) {
  const out = new Map(), t = sim.t, put = (style, t0, t1, rot, name, guess) => { const o = out.get(style); if (style && t0 <= t && (!o || t0 > o.t0)) out.set(style, { style, t0, t1, rot, name, guess }); };
  if (!CASTS[a.look]) return [];
  const who = a.look === 'sister' || a.look === 'ifrit_clone' ? a.name : WHO[a.look];
  for (const c of sim.casts) {
    if (c.who !== who) continue;
    const style = pick(CASTS[a.look], c.name), key = c.name.split('（')[0]; let f = null;      // 這次讀條對應的判定範圍：同名的優先，其次是從自己身上放出去的
    for (const x of sim.fx) {
      const same = (x.label || '').startsWith(key) || (style in SAME && SAME[style].test(x.label));
      if ((same || near(x, a)) && x.t1 >= c.t1 - 0.05 && x.t1 <= c.t1 + (same ? 1.25 : 0.7) && x.t0 <= c.t1 && (!f || x.t1 < f.t1)) f = x;
    }
    put(style, c.t0, f ? f.t1 : c.t1 + LAG, f && near(f, a) ? f.rot : undefined, c.name, !f);
  }
  if (OWN[a.look]) for (const f of sim.fx) if (near(f, a) || dashing(f, a, t)) put(pick(OWN[a.look], f.label || ''), f.assistFrom === undefined ? f.t0 : Math.min(f.t0, f.assistFrom), f.t1, f.rot, f.label);
  return [...out.values()];
}
// 動作的聲音：[從什麼時候算（s＝開始、r＝判定）, 差幾秒, 音效名稱]。帶 d 的音效會持續到判定（蓄力）
const CUES = {
  slash: [['s', 0, 'windup'], ['r', -0.1, 'slash']], wheel: [['s', 0, 'windup'], ['r', -0.42, 'spin']], song: [['s', 0.05, 'song'], ['r', -0.06, 'gust']], blast: [['s', 0, 'stormRise']], flap: [['r', -0.16, 'flap']],
  dash: [['s', 0, 'growl'], ['r', -0.16, 'dash']], breath: [['r', -0.7, 'inhale'], ['r', -0.3, 'breath']], howl: [['s', 0.33, 'gasp'], ['r', -0.42, 'roar']], quake: [['s', 0, 'growl'], ['r', -0.05, 'slam']], hellfire: [['s', 0, 'fireRise']],
  slide: [['s', 0, 'rumble'], ['r', -0.03, 'slam']], slide2: [['r', -0.03, 'slam']], weight: [['s', 0, 'rumble']], upheaval: [['s', 0, 'grind'], ['r', -0.31, 'heave']], fury: [['s', 0, 'rumble']], punch: [['r', -0.2, 'swing'], ['r', -0.01, 'punch']], stomp: [],
  laser: [['s', 0, 'power'], ['r', -0.01, 'laser']], beam: [['s', 0, 'power'], ['r', -0.3, 'shot'], ['r', 0, 'zap']], thrust: [['r', -0.26, 'shot'], ['r', 0, 'zap']], ultima: [['s', 0, 'ultimaRise']], summon: [['s', 0, 'summon']], slam: [['s', 0, 'rumble'], ['r', -0.03, 'slam']],
};
const CAST_CUE = { garuda: 'windup', sister: 'windup', ifrit: 'growl', ifrit_clone: 'growl', titan: 'stone', ultima: 'power', lahabrea: 'dark' };   // 沒有專屬動作的讀條
const LOUD = { sister: 0.6, ifrit_clone: 0.6 };   // 分身小聲一點
/** 一個動作的所有聲音：[{ key 這一聲的代號, t 時間, name, dur 蓄力秒數, gain }]。 */
function cues(a, x) {
  const list = x.style === 'cast' ? [['s', 0, CAST_CUE[a.look]]] : CUES[x.style];
  return list.map(([from, dt, name], i) => { const t = (from === 's' ? x.t0 : x.t1) + dt; return { key: `${a.id}|${x.style}|${x.t0.toFixed(2)}|${i}`, t, name, dur: Math.max(0.2, x.t1 - t), gain: LOUD[a.look] || 1 }; });
}
const COVER = new Set(['slash', 'wheel', 'song', 'flap', 'dash', 'breath', 'punch', 'laser', 'beam', 'thrust']);   // 自己的聲音就是判定聲，範圍不再另外發聲
/** 判定範圍生效時的聲音；null＝已經由動作發出。acts：目前所有動作。 */
function hitSound(f, acts) {
  if (isCue(f)) return null;
  const L = f.label || '', el = element(f);
  if (acts.some((x) => COVER.has(x.style) && Math.abs(x.t1 - f.t1) < 0.06 && (L === x.name || L.startsWith(x.name.split('（')[0])))) return null;
  if (RUSH.test(L)) return null;      // 衝刺聲就是判定聲
  if (/Searing/.test(L)) return 'flare';
  if ((f.kind === 'rect' && el === 'earth') || /Geocrush|落地衝擊/.test(L)) return null;      // 地裂、泰坦落地、岩石落地：模擬端會直接發出聲音
  if (/爆炸|Burst/.test(L) && el !== 'wind') return 'boom';
  if (f.tint === 'share' || /Crush|碎擊/.test(L)) return 'stack';
  return RE.beam.test(L) ? 'zap' : RE.rain.test(L) ? 'feathers' : el === 'fire' ? 'erupt' : el === 'wind' ? 'gust' : el === 'earth' ? 'spikes' : 'boom';
}
// 全體攻擊的聲音：看是哪個動作放的。null＝動作自己已經有聲音
const RAID = { blast: 'storm', hellfire: 'hellfire', fury: 'fury', upheaval: null, ultima: 'ultima', song: 'gust', stomp: 'stomp' };
function raidSound(acts, t) {
  const near = acts.filter((x) => x.style in RAID && (x.style === 'stomp' ? t < x.t1 + 0.3 : Math.abs(t - x.t1) < 0.75)).sort((p, q) => Math.abs(t - p.t1) - Math.abs(t - q.t1))[0];
  return near ? RAID[near.style] : 'raidwide';
}
/** 沒有對應動作的讀條用什麼詠唱聲；null＝動作自己有聲音。 */
const castSound = (sim, c) => (sim.actors.some((a) => CASTS[a.look] && c.who === (a.look === 'sister' || a.look === 'ifrit_clone' ? a.name : WHO[a.look]) && pick(CASTS[a.look], c.name)) ? null : RE.wind.test(c.name) ? 'windup' : 'cast');
const NONE = { w: 0, a: -1, rel: -9, D: 1 };
/** 更新動作的權重。rec：{ 動作: { t0, t1, a 開始後幾秒, rel 距離判定幾秒（負＝之前）, D 讀條長度, w 權重 } }。 */
function update(rec, list, t, dt) {
  for (const x of list) { const r = rec[x.style]; if (!r) rec[x.style] = Object.assign({ w: 0 }, x); else if (!(x.guess && !r.guess && r.t0 === x.t0)) Object.assign(r, x); }   // 判定範圍消失後，沿用原本的判定時間
  for (const k in rec) {
    const r = rec[k]; r.a = t - r.t0; r.rel = t - r.t1; r.D = r.t1 - r.t0;
    r.w += ((r.a >= 0 && r.rel < TAIL[k] ? 1 : 0) - r.w) * Math.min(1, dt * 14);
  }
}
const get = (rec, k) => rec[k] || NONE;
root.UWU_ACTS = { of, update, get, cues, hitSound, raidSound, castSound, element, isCue, RE, TAIL, CASTS, OWN, CUES, CAST_CUE, RAID };
if (typeof module !== 'undefined') module.exports = root.UWU_ACTS;
})(typeof window !== 'undefined' ? window : globalThis);
