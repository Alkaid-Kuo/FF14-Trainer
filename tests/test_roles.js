/* 分工照主攻略（docs/影片核對.md 第 5 節）：誰離開、誰擋線、什麼時候換坦、誰吃死刑。用法：node tests/test_roles.js */
const U = require('../src/core.js'); for (const f of ['frames', 'p1', 'p2', 'p3', 'p4']) require(`../src/${f}.js`);
const { MT, OT, H1, H2 } = U;
let bad = 0;
const check = (name, ok, extra) => { if (!ok) bad++; console.log(ok ? 'OK  ' : 'FAIL', name, ok || extra === undefined ? '' : JSON.stringify(extra).slice(0, 500)); };
const play = (phase, seed, opt, each) => {
  const s = new U.Sim(Object.assign({ phase, seed, playerSlot: 4, autoPlayer: true }, opt));
  while (s.status === 'running' && s.t < 400) { s.step(1 / 60); if (each) each(s); }
  return s;
};
const SEEDS = 30, wrong = {};
const note = (k, v) => { (wrong[k] = wrong[k] || []).push(v); };
const done = (k, name) => check(name, !wrong[k], wrong[k]);

for (let seed = 1; seed <= SEEDS; seed++) {
  { // P1：烈風刃 ① 只有 MT 沒吃到；中高壓前 MT 1 層、OT 2 層；OT 擋東邊、MT 沒碰到線
    let a = null, b = null;
    const s = play('p1', seed, {}, (S) => { if (!a && S.t > 50.8) a = S.chars.map((c) => c.thermal).join(''); if (!b && S.t > 119) b = S.chars.map((c) => c.thermal).join(''); });
    if (s.status !== 'cleared') note('p1', [seed, s.failure]);
    if (a !== '01111111') note('fric', [seed, a]);
    if (b !== '12110011') note('stack', [seed, b]);
    if (s.chars[OT].stats.mesoCharge !== 1 || s.chars[MT].stats.mesoClean || s.chars[MT].thermal !== 1) note('meso', [seed, s.chars.map((c) => c.thermal)]);
  }
  { // P2：第一次烈焰焚燒（33.6）打完 1 秒內換 MT，之後不再換
    const seen = []; const s = play('p2', seed, {}, (S) => { const k = S.s.tank; if (!seen.length || seen[seen.length - 1][1] !== k) seen.push([+S.t.toFixed(1), k]); });
    if (s.status !== 'cleared') note('p2', [seed, s.failure]);
    if (seen.length !== 2 || seen[1][1] !== MT || seen[1][0] < 33.6 || seen[1][0] > 34.7) note('swap', [seed, seen]);
    if (s.chars[OT].stats.busters.length !== 3 || s.chars[MT].stats.busters.length !== 3) note('inc', [seed, s.chars.map((c) => c.stats.busters.length)]);
  }
  for (const variant of ['regular', 'suicide']) { // P3：單人石牢點補師；第二次碎岩／山崩 OT 吃，其他 MT 吃，都有開減傷
    const s = play('p3', seed, { variant });
    if (s.status !== 'cleared') note('p3', [seed, variant, s.failure]);
    if (![H1, H2].includes(s.s.gaol2.slot)) note('gaol2', [seed, variant, s.s.gaol2.slot]);
    const t = (k) => s.chars[k].stats.busters.map((x) => Math.round(x.t)).join();
    if (t(OT) !== '116,120' || t(MT) !== '19,22,140,144') note('rock', [seed, variant, t(MT), t(OT)]);
    if (s.chars[OT].stats.busters.some((x) => !x.ok)) note('mit', [seed, variant, s.chars[OT].stats.busters]);
  }
}
done('p1', 'P1 全 AI 通過'); done('fric', 'P1 烈風刃①：MT 離開，其他七人吃'); done('stack', 'P1 中高壓前：MT 1 層、OT 2 層'); done('meso', 'P1 中高壓：OT 擋東邊充能，MT 的 1 層留著');
done('p2', 'P2 全 AI 通過'); done('swap', 'P2 第一次烈焰焚燒打完馬上換 MT，之後都是 MT'); done('inc', 'P2 前三段 OT 吃、後三段 MT 吃');
done('p3', 'P3 全 AI 通過（正規、自殺流）'); done('gaol2', 'P3 單人石牢點一名補師'); done('rock', 'P3 第二次碎岩／山崩 OT 吃，其他 MT 吃'); done('mit', 'P3 OT 吃的時候有開減傷');
{ // 三連桶順序：OT 排第一個
  let first = 0, n = 0;
  for (let seed = 1; seed <= 60; seed++) {
    const s = new U.Sim({ phase: 'p3', seed, playerSlot: 4, autoPlayer: true }); while (s.status === 'running' && s.t < 45.2) s.step(1 / 60);
    if (s.s.gaol.some((g) => g.slot === OT)) { n++; if (s.s.gaol[0].slot === OT) first++; }
  }
  check('P3 三連桶：OT 被點就站泰坦位', n > 10 && first === n, { n, first });
}
console.log('bad', bad); process.exitCode = bad ? 1 : 0;
