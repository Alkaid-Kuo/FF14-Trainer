/* 倒回：照紀錄重跑的結果要和原本那一局完全相同（位置、狀態、冷卻、倒地者、Boss）；倒回後接著打、往後跳、換職位、跨階段都要能用。
   用法：node tests/test_rewind.js [種子數] */
const path = require('path');
const src = path.join(__dirname, '..', 'src');
const U = require(path.join(src, 'core.js'));
for (const f of ['frames', 'p1', 'p2', 'p3', 'p4', 'p5', 'tape']) require(path.join(src, f + '.js'));
const { Tape, PHASES, LOADOUT } = U;
const N = parseInt(process.argv[2] || '3', 10), STEP = 1 / 60, CHAIN = ['p1', 'p2', 'p3', 'p4', 'p5'];
let bad = 0, checks = 0, slowest = 0;
const check = (name, ok, extra) => { checks++; if (!ok) { bad++; console.log('FAIL', name, extra === undefined ? '' : JSON.stringify(extra)); } };
const sig = (s) => JSON.stringify([s.t, s.status, s.lb, s.charges, s.woken, s.aether, s.gauge, s.failure, s.chars.map((c) => [c.pos, c.rot, c.hp, c.alive, c.planned, c.raise, c.cd, c.cast, c.queued, c.gcdUntil, c.thermal, c.stunUntil, c.auto, c.stats]),
  s.actors.map((a) => [a.id, a.look, a.pos, a.rot, a.hp, a.visible, a.dead]), s.statuses, s.casts, s.marks.length, s.notes, s.fx.map((f) => [f.id, f.kind, f.x, f.z, f.rot, f.t0, f.t1]), s.zones.length, s.feed.map((f) => f.text)]);
const rng = (seed) => { let r = seed * 7919 + 13; return () => (r = (r * 1103515245 + 12345) % 2147483648) / 2147483648; };
const opts = (chain, seed, role, death) => ({ chain, seedOf: (pid) => (seed * 1000 + CHAIN.indexOf(pid)) >>> 0, role, variant: (pid) => (pid === 'p3' ? 'regular' : null), death });
/** 隨機亂動、放技能、偶爾讓 AI 代打，邊打邊記錄。marks：這些時間點留下當時的狀態。 */
function playOn(run, rnd, until, marks) {
  let inp = { x: 0, z: 0 }, i = 0; const role = run.sim.playerSlot, saved = [];
  while (run.sim.status === 'running' && run.sim.t < until) {
    const { sim, tape } = run;
    if (i % 25 === 0) { const a = rnd() * Math.PI * 2; inp = rnd() < 0.5 ? { x: 0, z: 0 } : { x: Math.sin(a), z: Math.cos(a) }; }
    if (i % 53 === 0) { const id = LOADOUT[role][Math.floor(rnd() * LOADOUT[role].length)], bt = sim.actors.length ? sim.actors[Math.floor(rnd() * sim.actors.length)].id : null; const r = sim.useSkill(role, id, 4, bt); if (r.why === undefined) tape.op('skill', id, 4, bt); }
    if (i % 400 === 399) { const on = !sim.pc.auto; sim.setPlayerAuto(on); tape.op('auto', on); }
    if (!sim.pc.alive && sim.pc.raise && i % 40 === 0) { sim.acceptRaise(role); tape.op('raise'); }
    sim.input = inp; tape.step(inp); sim.step(STEP); i++;
    if (marks.length && sim.t >= marks[0]) { marks.shift(); saved.push([sim.t, sig(sim)]); }
  }
  return saved;
}

for (const pid of CHAIN) for (let seed = 1; seed <= N; seed++) for (const role of [0, 3, 4, 7]) {
  const where = `${pid} 種子 ${seed} 職位 ${role}`, rnd = rng(seed * 31 + role), start = seed % 2 ? 0 : 40;
  const run = Tape.begin(opts([pid], seed, role, 'continue'), 0, start);
  const saved = playOn(run, rnd, PHASES[pid].end - 2, [45, 60.5, 88, 110, 131, 160, 200, 260].filter((t) => t > start)), endSig = sig(run.sim), endT = run.sim.t;
  for (const [t, was] of saved) {
    const t0 = process.hrtime.bigint(), r = run.tape.seek(0, t); slowest = Math.max(slowest, Number(process.hrtime.bigint() - t0) / 1e6);
    check(where + ' 倒回到 ' + t.toFixed(1), sig(r.sim) === was, [r.sim.t, t]);
    // 倒回後接著打一小段，再倒回一次：新的紀錄也要能重跑
    const more = playOn(r, rng(99), t + 6, [t + 3]);
    for (const [t2, was2] of more) check(where + ` 倒回到 ${t.toFixed(1)} 接著打再倒回`, sig(r.tape.seek(0, t2).sim) === was2);
  }
  check(where + ' 原本的紀錄不受影響', sig(run.tape.play(run.tape.seg, Infinity).sim) === endSig, endT);
  if (saved.length) {
    const [t, was] = saved[0], ahead = Math.min(PHASES[pid].end - 1, t + 50), r = run.tape.seek(0, t), f = r.tape.seek(0, ahead);
    check(where + ' 往後跳', f.sim.status === 'running' && Math.abs(f.sim.t - ahead) < 0.03 && !f.mine && f.sim.playerSlot === role && (f.sim.pc.auto === r.sim.pc.auto || !f.tape.seg.inp.length), [f.sim.t, ahead, f.sim.status]);
    if (f.tape.seg.inp.length) check(where + ' 往後跳再倒回', sig(f.tape.seek(0, t).sim) === was);   // 自己那一局接不下去時會改成全程 AI，就沒有原本的紀錄可以比
    const s = run.tape.as(5, 0, t); check(where + ' 換職位', s.sim.playerSlot === 5 && Math.abs(s.sim.t - t) < 0.03 && s.sim.pc.alive && s.sim.status === 'running');
  }
}
// 失敗後（立即重來模式）：倒回 10 秒可以接著打；往後跳由 AI 重打
for (let seed = 1; seed <= N; seed++) for (const pid of CHAIN) {
  const run = Tape.begin(opts([pid], seed, 6, 'stop'), 0, 0); playOn(run, rng(seed), 1e9, []);
  const T = run.sim.t; check(`${pid} 種子 ${seed} 亂打會失敗`, run.sim.status === 'failed');
  if (T > 11) { const r = run.tape.seek(0, T - 10); check(`${pid} 種子 ${seed} 失敗後倒回 10 秒`, r.sim.status === 'running' && Math.abs(r.sim.t - (T - 10)) < 0.03); }
  const f = run.tape.seek(0, PHASES[pid].end - 5); check(`${pid} 種子 ${seed} 失敗後往後跳`, f.sim.status === 'running' && !f.mine);
}
// 完整體驗：跨階段接續（位置、冷卻、極限技），倒回上一階段再打回來
for (let seed = 1; seed <= N; seed++) {
  const run = Tape.begin(opts(CHAIN, seed, 2, 'continue'), 0, 0), marks = {};
  run.sim.setPlayerAuto(true); run.tape.op('auto', true);
  for (let ci = 0; ci < CHAIN.length; ci++) {
    while (run.sim.status === 'running') { run.sim.input = { x: 0, z: 0 }; run.tape.step(run.sim.input); run.sim.step(STEP); if (marks[ci] === undefined && run.sim.t >= 70) marks[ci] = [run.sim.t, sig(run.sim)]; }
    check(`完整體驗 種子 ${seed} 第 ${ci + 1} 階段 AI 通過`, run.sim.status === 'cleared', run.sim.failure);
    if (ci === CHAIN.length - 1) break;
    const prev = run.sim;
    run.tape.next({ startPos: prev.chars.map((c) => [c.pos.x, c.pos.z]), preRoll: 0, dead: [], lb: prev.lb, aether: prev.aetherCarry, carry: prev.chars.map((c) => { const o = {}; for (const k of Object.keys(c.cd)) if (c.cd[k] > prev.t) o[k] = c.cd[k] - prev.t; return o; }) });
    run.sim = run.tape.play(run.tape.seg, Infinity).sim; run.sim.setPlayerAuto(true); run.tape.op('auto', true);
  }
  for (const ci of CHAIN.keys()) { const r = run.tape.seek(ci, marks[ci][0]); check(`完整體驗 種子 ${seed} 倒回第 ${ci + 1} 階段`, sig(r.sim) === marks[ci][1] && r.tape.segs.length === ci + 1); }
}
console.log(`倒回：${checks} 項檢查，${bad} 項不符；最慢一次重跑 ${slowest.toFixed(0)} ms`);
process.exit(bad ? 1 : 0);
