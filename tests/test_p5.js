/* P5：全 AI 每個職位、多組隨機都要通過；以太球、分攤、以太槽、狂暴的規則。用法：node tests/test_p5.js [每個職位的局數] */
const U = require('../src/core.js'); for (const f of ['frames', 'p1', 'p2', 'p3', 'p4', 'p5']) require(`../src/${f}.js`);
const N = parseInt(process.argv[2] || '12', 10), { K, ORDERS, tP } = globalThis.UWU_P5;
let bad = 0;
const check = (name, ok, extra) => { if (!ok) bad++; console.log(ok ? 'OK  ' : 'FAIL', name, ok || extra === undefined ? '' : JSON.stringify(extra).slice(0, 500)); };
const make = (o) => new U.Sim(Object.assign({ phase: 'p5', seed: 3, playerSlot: 4, autoPlayer: true }, o));
const run = (s, until, each) => { while (s.status === 'running' && s.t < until) { if (each) each(s); s.step(1 / 60); } return s; };

{ // 每個職位、多組隨機
  const why = {}, orders = new Set(); let n = 0;
  for (let slot = 0; slot < 8; slot++) for (let seed = 1; seed <= N; seed++) {
    const s = run(make({ seed: seed * 977 + slot, playerSlot: slot }), 1e9); n++; orders.add(s.roll.order.join('>'));
    if (s.status !== 'cleared') why[`${s.failure.t.toFixed(1)} ${s.failure.cause}`] = 1;
    for (let k = 0; k < 8; k++) for (const o of s.objectives(k)) if (!o.ok) why[`${U.ROLES[k].key} ${o.text}`] = 1;
  }
  check(`全 AI ${n} 局都通過，而且 8 個人的項目全部達成`, !Object.keys(why).length, why);
  check('三種蠻神順序都出現過', orders.size === ORDERS.length, [...orders]);
}
{ // 以太球：沒人撞就融合全滅；一個人撞（不是坦克）會死；坦克可以一個人撞
  const mt = run(make({ playerSlot: 0, autoPlayer: false }), 30);
  check('坦克不撞自己那對球 → 融合爆發，記在他頭上', mt.status === 'failed' && mt.failure.slot === 0 && /融合/.test(mt.failure.cause), mt.failure);
  const solo = make({ playerSlot: 2, onDeath: 'continue' });
  run(solo, 6.4); for (const k of [5, 7]) solo.kill(solo.chars[k], '測試', { force: true });
  run(solo, 12); check('補師一個人撞球會死', !solo.chars[2].alive || solo.chars[2].stats.deaths > 0, solo.chars.map((c) => c.stats.deaths));
  const cover = make({ playerSlot: 4, onDeath: 'continue' });
  run(cover, 6.4); for (const k of [2, 5, 7]) cover.kill(cover.chars[k], '測試', { force: true });
  run(cover, 16); check('整組倒地時由別組補撞，不會全滅', cover.status === 'running' && cover.s.pairs.every((q) => q.orbs.every((o) => o.popped)), cover.failure);
}
{ // 以太槽越多，融合越晚
  const life = (aether) => { const s = run(make({ aether }), K.BOOM + 0.2); return +(s.s.fuseT - s.t).toFixed(1); };
  const a = life(0), b = life(4), c = life(undefined);
  check('以太槽越多，以太球越晚融合；單獨練時用 4 格', a < b && b === c && make({ aether: 7 }).aether === 7, [a, b, c]);
}
{ // 吸附以太炸彈：少一個人分攤會死人
  const s = make({ playerSlot: 7, onDeath: 'continue' }), rel = { titan: 8.8, ifrit: 8.5, garuda: 8.4 }[s.roll.order[0]]; run(s, tP(0) + rel - 0.1);
  for (const k of U.ROLES.map((r) => r.slot).filter((k) => k !== s.s.sticky[0]).slice(0, 3)) { const p = s.chars[k].pos; s.chars[k].auto = false; s.chars[k].goal = null; p.x = s.chars[s.s.sticky[0]].pos.x + 5.5; }
  const before = s.alive().length; run(s, tP(0) + rel + 0.1); check('分攤少 3 個人：範圍內的 5 個人死亡', before === 8 && s.alive().length === 3, [before, s.alive().length]);
}
{ // 狂暴：倒地太多次 → 以太槽先充滿 → 依序處決 → 失敗；過程中不能復活、不提早結束
  let next = 30; const deadAt = [];
  const s = run(make({ onDeath: 'continue' }), 220, (S) => {
    if (S.t > next && S.t < 95) { next += 7; const a = S.alive().filter((c) => c.slot !== 2 && c.slot !== 4); if (a.length) S.kill(a[0], '測試', { force: true }); }
    if (S.s.exec) S.chars.forEach((c, i) => { if (!c.alive && deadAt[i] === undefined) deadAt[i] = S.t; });
  });
  check('倒地太多次會狂暴', s.status === 'failed' && /狂暴/.test(s.failure.cause), s.failure);
  const ts = deadAt.filter((t) => t > s.failure.t).sort((a, b) => a - b), gap = ts.slice(1).map((t, i) => +(t - ts[i]).toFixed(1));
  check('每 3 秒處決一人，最後一人 6 秒', gap.length >= 3 && gap.slice(0, -1).every((g) => g === 3) && gap[gap.length - 1] === 6 && s.chars.every((c) => !c.alive), gap);
  const ok = run(make({ onDeath: 'continue' }), 220, (S) => { if (Math.abs(S.t - 40) < 0.01) S.kill(S.chars[5], '測試', { force: true }); });
  check('只倒地一次、有復活：還是打得完', ok.status === 'cleared' && ok.chars[5].stats.deaths >= 1, ok.failure);
}
{ // 連線：隊員看得到同樣的以太槽與充能進度
  globalThis.window = globalThis;
  require('../src/net.js');
  const { Replicator, Mirror } = globalThis.UWU_NET, s = make({}), rep = new Replicator(); let mir = null, diff = 0, seen = 0;
  while (s.status === 'running') { s.step(1 / 60); const m = JSON.parse(JSON.stringify(rep.snapshot(s, !mir))); if (!mir) mir = new Mirror('p5', undefined, 5, m); mir.apply(m, true); if (mir.aether !== s.aether || (mir.gauge === null) !== (s.gauge === null) || Math.abs((mir.gauge || 0) - (s.gauge || 0)) > 0.002) diff++; if (s.gauge > 0) seen++; }
  check('連線後隊員的以太槽與房主相同', diff === 0 && seen > 100, { diff, seen });
}
console.log('bad', bad); process.exitCode = bad ? 1 : 0;
