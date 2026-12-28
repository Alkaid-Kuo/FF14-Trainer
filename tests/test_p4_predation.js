/* P4 追擊之究極幻想：照團隊打法硬扛十字火焰（docs/影片核對.md 第 7 節）。
   384 種召喚獸位置都站得住、減傷要三個人都開、少開就只剩坦克。用法：node tests/test_p4_predation.js */
const U = require('../src/core.js'); for (const f of ['frames', 'p1', 'p2', 'p3', 'p4']) require(`../src/${f}.js`);
const { predationPlan, GUARD } = globalThis.UWU_P4, B = 61, { MT, OT, H1, H2, D1, D3 } = U;
let bad = 0;
const check = (name, ok, extra) => { if (!ok) bad++; console.log(ok ? 'OK  ' : 'FAIL', name, ok || extra === undefined ? '' : JSON.stringify(extra).slice(0, 500)); };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]), ang = (a, b) => Math.abs(U.norm360(a - b + 180) - 180);
const make = (o) => new U.Sim(Object.assign({ phase: 'p4', seed: 5, playerSlot: 4, autoPlayer: true }, o));
const run = (s, until, each) => { while (s.status === 'running' && s.t < until) { s.step(1 / 60); if (each) each(s); } return s; };

const rolls = new Map();
for (let seed = 1; seed < 6000; seed++) { const r = U.PHASES.p4.roll(seed), k = [r.pg, r.pi, r.pt, r.pu].join(); if (!rolls.has(k)) rolls.set(k, r); }
{ // 站位：迦樓羅對角、沒有泰坦的正點；兩輪之間走得到
  const wrong = [], far = []; let max = 0;
  for (const [k, r] of rolls) {
    const p = predationPlan({ roll: r }), d = dist(p.p1, p.p2), card = Math.round(p.card / 90) * 90 % 360;
    if (ang(card, p.card) > 0.1 || ang(card, r.pg) !== 135 || ang(card, r.pt) < 45 || Math.hypot(...p.p2) < 14) wrong.push([k, p]);
    // 兩個正點都沒有泰坦時，選旁邊沒有究極神兵的
    const other = [r.pg + 135, r.pg + 225].map(U.norm360).find((b) => ang(b, card) > 1);
    if (ang(other, r.pt) >= 45 && ang(card, r.pu) < 50 && ang(other, r.pu) > 50) wrong.push([k, '應該選另一個正點', p]);
    max = Math.max(max, d); if (d > 6 * 1.6) far.push([k, d]);
  }
  check(`${rolls.size} 種組合：都站在迦樓羅對角、沒有泰坦的正點場邊`, rolls.size === 384 && !wrong.length, wrong.slice(0, 3));
  check(`兩輪之間的移動走得到（最遠 ${max.toFixed(1)}）`, !far.length, far.slice(0, 5));
}
{ // 真的跑：每種組合全員活著，而且八個人都吃到十字火焰
  const why = {}; let miss = 0;
  for (const r of rolls.values()) {
    const s = make({ seed: r.seed }); s.fastForward(B + 26); let ate = 0;
    run(s, B + 46, (S) => { if (!ate && S.t >= B + 40) ate = S.chars.filter((c) => c.hp < 100).length; });
    if (s.status !== 'running') why[`${s.failure.t.toFixed(1)} ${s.failure.cause}`] = [r.pg, r.pi, r.pt, r.pu]; else if (ate !== 8) miss++;
  }
  check('384 種組合都活著，八個人都吃到十字火焰', !Object.keys(why).length && miss === 0, { why, miss });
}
{ // 減傷：真人沒開 → 只剩坦克，記在他頭上；雪仇、牽制、昏亂不算；倒地的人不用開
  const skip = make({ playerSlot: H1, autoPlayer: true, onDeath: 'continue' }); run(skip, B + 30); skip.chars[H1].cd.pmit = 1e9;
  run(skip, B + 33); for (const [k, id] of [[MT, 'reprisal'], [D1, 'feint'], [7, 'addle']]) skip.useSkill(k, id);
  run(skip, B + 40.2); check('H1 沒開群減：只有坦克活著（雪仇、牽制、昏亂不算）', skip.alive().map((c) => c.slot).join() === [MT, OT].join(), skip.alive().map((c) => c.key));
  const stop = make({ playerSlot: H1 }); run(stop, B + 30); stop.chars[H1].cd.pmit = 1e9; run(stop, B + 41);
  check('失誤記在沒開減傷的人頭上', stop.status === 'failed' && stop.failure.slot === H1 && /H1 沒開團隊減傷/.test(stop.failure.cause), stop.failure);
  const dead = make({ onDeath: 'continue' }); run(dead, B + 31); dead.kill(dead.chars[D3], '測試', { force: true }); run(dead, B + 40.2);
  check('D3 倒地：剩下兩個補師都開就扛得住', dead.status === 'running' && dead.alive().length >= 7, dead.alive().map((c) => c.key));
  const early = make({ playerSlot: H2 }); run(early, B + 20); early.useSkill(H2, 'pmit'); run(early, B + 41);
  check('太早開（蓋不到 0:40）也不算', early.status === 'failed' && early.failure.slot === H2, early.failure);
}
console.log('bad', bad); process.exitCode = bad ? 1 : 0;
