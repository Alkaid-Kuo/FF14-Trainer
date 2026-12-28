/* P5：全 AI 每個職位、多組隨機都要通過；以太球、分攤、以太槽、狂暴的規則。用法：node tests/test_p5.js [每個職位的局數] */
const U = require('../src/core.js'); for (const f of ['frames', 'p1', 'p2', 'p3', 'p4', 'p5']) require(`../src/${f}.js`);
const N = parseInt(process.argv[2] || '12', 10), { K, ORDERS, PAIRS, tP, seat } = globalThis.UWU_P5;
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
{ // 以太球：沒人撞就融合全滅；一個人撞（不是坦克）會死；坦克可以一個人撞；坦克倒地時別組補
  const T = K.ORB_AT;
  const mt = run(make({ playerSlot: 0, autoPlayer: false }), 30);
  check('MT 不撞球 → 融合爆發，記在他頭上', mt.status === 'failed' && mt.failure.slot === 0 && /融合/.test(mt.failure.cause), mt.failure);
  const solo = make({ playerSlot: 2, onDeath: 'continue' });
  run(solo, T + 0.1); for (const k of [3, 4, 5, 6, 7]) solo.kill(solo.chars[k], '測試', { force: true });
  run(solo, T + 5); check('補師一個人撞球會死', solo.chars[2].stats.deaths > 0, solo.chars.map((c) => c.stats.deaths));
  const cover = make({ playerSlot: 4, onDeath: 'continue' });
  run(cover, T + 0.1); cover.kill(cover.chars[1], '測試', { force: true });
  run(cover, 24); check('OT 倒地時由別組補撞西南，不會全滅', cover.status === 'running' && cover.s.pairs.every((q) => q.orbs.every((o) => o.popped)), cover.failure);
}
{ // 融合時間：看 P4 對應那顆球撞了幾人，四對各算各的
  const fuse = (aether) => { const s = run(make({ aether }), K.ORB_AT + 0.1); return s.s.pairs.map((q) => +(q.fuse - q.t0).toFixed(2)); };
  const a = fuse({ gauge: 46, soaks: [3, 1, 0, 2] }), b = fuse({ gauge: 45, soaks: [2, 1, 1, 1] }), c = fuse(undefined), want = (soaks) => PAIRS.map((q) => K.ORB_LIFE + K.ORB_PER * soaks[q.orb]);
  check('P4 撞的人越多越晚融合：第 1～4 顆＝西北、東北、東南、西南；單獨練時用 2、1、1、1', a.join() === want([3, 1, 0, 2]).join() && a[0] > a[2] && a[2] > a[1] && a[1] > a[3] && b.join() === c.join(), [a, b, c]);
  // 完整體驗時 P4 每顆只有 OT 撞，AI 也要來得及
  const why = []; for (let seed = 1; seed <= 6; seed++) { const s = run(make({ seed, aether: { gauge: 44, soaks: [1, 1, 1, 1] } }), 30); if (s.status !== 'running') why.push(s.failure); }
  check('P4 四顆球都只有一個人撞：AI 還是撞得完', why.length === 0, why);
}
{ // 以太槽：每吸收一隻蠻神 +4、每倒地一人 +4（約 2 秒後），最後一隻之後開始每秒 +2
  const s = make({ onDeath: 'continue' }), at = {}, L = tP(2);
  for (const [k, t] of [['start', 1], ['one', tP(0) + K.ABSORB + 0.1], ['three', L + K.ABSORB + 0.1], ['charge', L + K.CHARGE + 5]]) { run(s, t); at[k] = s.aether; }
  check('以太槽：45 → 吸收三隻 57 → 充能 5 秒約 67', at.start === 45 && at.one === 49 && at.three === 57 && Math.abs(at.charge - 67) < 0.3, at);
  const d = make({ onDeath: 'continue' }); run(d, 40); d.kill(d.chars[5], '測試', { force: true }); run(d, 41.5); const early = d.aether; run(d, 42.5);
  check('倒地一人：約 2 秒後 +4', early === 45 && d.aether === 49, [early, d.aether]);
}
{ // 吸附以太炸彈：少一個人分攤會死人
  const s = make({ playerSlot: 7, onDeath: 'continue' }), rel = { titan: 8.8, ifrit: 8.5, garuda: 8.4 }[s.roll.order[0]]; run(s, tP(0) + rel - 0.1);
  for (const k of U.ROLES.map((r) => r.slot).filter((k) => k !== s.s.sticky[0]).slice(0, 3)) { const p = s.chars[k].pos; s.chars[k].auto = false; s.chars[k].goal = null; p.x = s.chars[s.s.sticky[0]].pos.x + 5.5; }
  const before = s.alive().length; run(s, tP(0) + rel + 0.1); check('分攤少 3 個人：範圍內的 5 個人死亡', before === 8 && s.alive().length === 3, [before, s.alive().length]);
}
{ // 狂暴：倒地太多次 → 以太槽先充滿 → 依序處決 → 失敗；過程中不能復活、不提早結束
  let next = 30, off = 0, t100 = 0; const deadAt = [], seats = [];
  const s = run(make({ onDeath: 'continue' }), 260, (S) => {
    if (S.t > next && S.t < 95) { next += 7; const a = S.alive().filter((c) => c.slot !== 2 && c.slot !== 4); if (a.length) S.kill(a[0], '測試', { force: true }); }
    if (S.s.exec) {
      if (!t100) t100 = S.t;
      S.chars.forEach((c, i) => { if (!c.alive && deadAt[i] === undefined) deadAt[i] = S.t; });
      const e = S.s.exec; if (e.lifted) { const q = seat(e.i, e.i === e.list.length - 1), c = S.chars[e.list[e.i]]; seats[e.i] = 1; if (Math.hypot(c.pos.x - q.x, c.pos.z - q.z) > 0.01) off++; }
    }
  });
  check('倒地太多次會狂暴', s.status === 'failed' && /狂暴/.test(s.failure.cause), s.failure);
  const ts = deadAt.filter((t) => t > t100 + 0.1).sort((a, b) => a - b), gap = ts.map((t, i) => +(t - (i ? ts[i - 1] : t100)).toFixed(1));
  check('充滿後 6.9 秒處決第一人，之後每 3 秒一人，最後一人 7.5 秒', gap.length >= 4 && gap[0] === 6.9 && gap.slice(1, -1).every((g) => g === 3) && gap[gap.length - 1] === 7.5 && s.chars.every((c) => !c.alive), gap);
  check('被抓的人在法陣的小圓上方，最後一人在正中央', off === 0 && seats.length === gap.length, { off, n: seats.length });
}
{ // 處決途中打倒他也算過：還沒被抓的人可以繼續打，被抓著的人會放下來
  let held = null;
  const s = run(make({ onDeath: 'continue' }), 260, (S) => { if (S.s.exec && S.s.exec.i === 2 && S.s.exec.lifted && held === null) { held = S.s.exec.list[2]; S.s.work = 1e9; } if (S.s.gauge !== null && !S.s.exec && S.t < tP(2) + K.CHARGE + 0.2) { S.s.aether = 99.9; S.s.work = 0; } });
  check('處決到一半打倒究極神兵：過關，被抓的人活著放下來', s.status === 'cleared' && held !== null && s.chars[held].alive && !s.hasStatus(held, 'lifted'), [s.status, held, s.failure]);
  const ok = run(make({ onDeath: 'continue' }), 220, (S) => { if (Math.abs(S.t - 40) < 0.01) S.kill(S.chars[5], '測試', { force: true }); });
  check('只倒地一次、有復活：還是打得完', ok.status === 'cleared' && ok.chars[5].stats.deaths >= 1, ok.failure);
}
{ // 連線：隊員看得到同樣的以太槽與充能進度
  globalThis.window = globalThis;
  require('../src/net.js');
  const { Replicator, Mirror } = globalThis.UWU_NET, s = make({}), rep = new Replicator(); let mir = null, diff = 0, seen = 0;
  while (s.status === 'running') { s.step(1 / 60); const m = JSON.parse(JSON.stringify(rep.snapshot(s, !mir))); if (!mir) mir = new Mirror('p5', undefined, 5, m); mir.apply(m, true); if (Math.abs(mir.aether - s.aether) > 0.002 || (mir.gauge === null) !== (s.gauge === null) || Math.abs((mir.gauge || 0) - (s.gauge || 0)) > 0.002) diff++; if (s.gauge > 0) seen++; }
  check('連線後隊員的以太槽與房主相同', diff === 0 && seen > 100, { diff, seen });
}
console.log('bad', bad); process.exitCode = bad ? 1 : 0;
