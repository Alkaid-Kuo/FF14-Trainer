/* P2 地獄之火炎的減傷判定，以及四連衝重練（PHASES.p2d）。用法：node tests/test_p2new.js [種子數] */
const U = require('../src/core.js'); for (const f of ['frames', 'p1', 'p2', 'tape']) require(`../src/${f}.js`);
const { Q, runPlan, startOf } = globalThis.UWU_P2, { ROLES, MT, H1, H2, D1, D3, PHASES, Tape } = U;
const N = parseInt(process.argv[2] || '80', 10), STEP = 1 / 60;
let bad = 0;
const check = (name, ok, extra) => { if (!ok) bad++; console.log(ok ? 'OK  ' : 'FAIL', name, ok || extra === undefined ? '' : JSON.stringify(extra).slice(0, 500)); };
const run = (s, until, each) => { while (s.status === 'running' && s.t < until) { s.step(STEP); if (each) each(s); } return s; };

// ---------------------------------------------------------------- 地獄之火炎：讀條 0:12.38～0:15.08，約 3.2 秒後扣血
/** 前面由 AI 打到 from 秒，之後真人 H2 站著不動，只在這幾個時間按群減；打到 until 秒。 */
const press = (times, o = {}, from = 11, until = 19) => {
  const list = times.slice(), s = new U.Sim(Object.assign({ phase: 'p2', seed: 3, playerSlot: H2, stopOnDeath: false }, o)); s.fastForward(from);
  return run(s, until, (S) => { if (list.length && S.t >= list[0]) { list.shift(); if (S.useSkill(H2, 'pmit').why !== undefined) throw new Error('群減按不出來'); } });
};
const dead = (s) => s.chars.filter((c) => !c.alive).map((c) => c.key).join();
const NON_TANK = 'H1,H2,D1,D2,D3,D4';
{
  let s = press([13.5]); check('讀條中開群減：全員活著、記為有蓋到', dead(s) === '' && s.s.hell.join() === 'true', [dead(s), s.s.hell]);
  check('扣血在讀條結束後約 3.2 秒', Math.abs(s.raids.find((r) => r.name === 'Hellfire').t - 18.28) < 0.05, s.raids);
  s = press([15.0]); check('讀條結束前最後一刻開也算', dead(s) === '', dead(s));
  s = press([15.2]); check('讀條結束後、扣血前才開：來不及，只剩坦克', dead(s) === NON_TANK, dead(s));
  check('失敗原因寫 H2', /地獄之火炎.*H2 沒開或開太晚/.test(s.notes.find((n) => n.slot === H2).text), s.notes);
  s = press([]); check('H2 沒開：H1 不會幫忙，只剩坦克', dead(s) === NON_TANK && s.s.hell.join() === 'false', [dead(s), s.s.hell]);
  check('扣血前都還活著', dead(press([], {}, 11, 18.2)) === '');
  s = press([62], {}, 61.5, 82); check('第二次開太早，讀條結束前就消失：算沒開', dead(s) === NON_TANK && s.s.hell.join() === 'true,false', [dead(s), s.s.hell]);
  s = press([13.5, 77], {}, 11, 19); check('第一次開完，第二次前已經轉好', s.chars[H2].cd.pmit < 75, s.chars[H2].cd);
  s = press([], { stopOnDeath: true }); check('立即重來模式：結算寫 H2', s.status === 'failed' && s.failure.slot === H2 && /地獄之火炎/.test(s.failure.cause), s.failure);
}
{ // 別人是玩家時由 AI 開；H2 倒地或冷卻中由 H1 補
  let wrong = [];
  for (const slot of [MT, H1, D1, D3]) { const s = run(new U.Sim({ phase: 'p2', seed: 4, playerSlot: slot, stopOnDeath: false }), 15.2); if (s.s.hell.join() !== 'true' || !(s.chars[H2].cd.pmit > s.t)) wrong.push([slot, s.s.hell]); }
  check('H2 是隊友時自己開', !wrong.length, wrong);
  const s = new U.Sim({ phase: 'p2', seed: 4, playerSlot: H1, autoPlayer: true, stopOnDeath: false }); run(s, 11); s.kill(s.chars[H2], '測試'); run(s, 15.2);
  check('H2 倒地：H1 補開', s.s.hell.join() === 'true' && s.chars[H1].cd.pmit > s.t, s.s.hell);
  const a = run(new U.Sim({ phase: 'p2', seed: 4, playerSlot: D1, autoPlayer: true, stopOnDeath: false }), 80);
  check('兩次都由 H2 開（冷卻 30 秒轉得過來）', a.s.hell.join() === 'true,true' && U.cdOf(H2, 'pmit') === 30 && U.cdOf(H1, 'pmit') === 120, a.s.hell);
}
{ // 各起始點都來得及
  const wrong = [];
  for (const cp of PHASES.p2.checkpoints) { const s = new U.Sim({ phase: 'p2', seed: 6, playerSlot: H2, autoPlayer: true }); s.fastForward(cp.t); run(s, 1e9); if (s.status !== 'cleared' || s.s.hell.includes(false)) wrong.push([cp.t, s.failure]); }
  check('從每個起始點開始都能過', !wrong.length, wrong);
}

// ---------------------------------------------------------------- 四連衝重練
const NAIL1 = '火楔1';
{
  const why = {}; let hide = 0, runs = 0;
  for (let seed = 1; seed <= N; seed++) for (let slot = 0; slot < 8; slot++) {
    const s = new U.Sim({ phase: 'p2d', seed, playerSlot: slot, autoPlayer: true }); let seen = false; runs++; if (slot === 0 && s.roll.hide1) hide++;
    run(s, 1e9, (S) => { if (S.actors.some((a) => a.name === NAIL1)) seen = true; });
    const miss = s.objectives(slot).filter((o) => !o.ok);
    const k = s.status !== 'cleared' ? s.failure.cause : s.notes.some((n) => n.type === 'death') ? '有人倒地' : miss.length ? miss[0].text : seen === s.roll.hide1 ? '火楔 1 該不該出現不對' : '';
    if (k) why[k] = (why[k] || 0) + 1;
  }
  check(`四連衝重練 ${runs} 局 AI 全過，火楔 1 遮住的那幾輪真的看不到`, !Object.keys(why).length, why);
  check(`約一半的回合遮住火楔 1（${hide}/${N}）`, hide > N * 0.3 && hide < N * 0.7);
}
{ // 遮住火楔 1 時的找法：伊弗利特在火楔 3、4 中間，正對面往右手邊（逆時針）第一個正／斜點＝起跑點
  const wrong = [], bearing = (p) => U.norm360(Math.atan2(p.x, -p.z) * 180 / Math.PI);
  for (let seed = 1; seed <= N; seed++) {
    const s = new U.Sim({ phase: 'p2d', seed, playerSlot: H2, autoPlayer: true }); run(s, 6);
    const f = U.norm360(bearing(s.s.ifrit.pos) + 180), first = U.norm360(Math.floor(f / 45) * 45), p = runPlan(s.roll), d = f - Math.floor(f / 45) * 45;
    if (first !== p.s0 || d < 10 || d > 35 || startOf(s.roll, s.roll.howl1) !== U.norm360(p.s0 + 180)) wrong.push([seed, f, p.s0]);
  }
  check('看伊弗利特的位置推得出起跑點', !wrong.length, wrong.slice(0, 5));
}
{ // 真人站著不動：起跑點判定要抓到，隊友的指引比隊友動作早出現
  const s = new U.Sim({ phase: 'p2d', seed: 5, playerSlot: H2, stopOnDeath: false }); let guide = 0, crowd = 0;
  run(s, 1e9, (S) => { const g = S.guides[H2].cur; if (!guide && g && g.id === 'predash') guide = S.t; const c = S.chars[D1]; if (!crowd && S.t > 6 && Math.hypot(c.pos.x, c.pos.z) > 4) crowd = S.t; });
  check('沒去起跑點：結算抓得到', s.objectives(H2)[1].ok === false, s.objectives(H2));
  check(`真人的指引先出（${guide.toFixed(1)} 秒），隊友後走（${crowd.toFixed(1)} 秒）`, guide > 0 && guide <= Q.GO + 0.1 && crowd > guide + 3, [guide, crowd]);
}
{ // 倒回與決定性
  const sig = (s) => JSON.stringify([s.t, s.status, s.chars.map((c) => [c.pos, c.hp, c.alive, c.cd, c.stats]), s.actors.map((a) => [a.look, a.pos, a.rot]), s.fx.map((f) => [f.kind, f.x, f.z, f.t1])]), wrong = [];
  for (let seed = 1; seed <= 6; seed++) for (const role of [MT, H2, D3]) {
    const r = Tape.begin({ chain: ['p2d'], seedOf: () => seed, role, variant: () => null, death: 'continue' }, 0, 0); let was = null, t = 0;
    for (let i = 0; r.sim.status === 'running'; i++) { const a = Math.floor(i / 40) * 2.4 + seed, inp = i % 80 < 40 ? { x: Math.sin(a), z: Math.cos(a) } : { x: 0, z: 0 }; r.sim.input = inp; r.tape.step(inp); r.sim.step(STEP); if (!was && r.sim.t >= 15) { was = sig(r.sim); t = r.sim.t; } }
    if (sig(r.tape.seek(0, t).sim) !== was) wrong.push([seed, role]);
  }
  check('倒回後和原本那一局相同', !wrong.length, wrong);
}
console.log('bad', bad); process.exitCode = bad ? 1 : 0;
