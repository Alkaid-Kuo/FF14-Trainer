/* 實戰模式只顯示原版看得到的東西：沒有地面預警的招式不畫預警、沒有讀條列的招式不顯示讀條；教學模式全部照畫。
   名單來自第三方模擬資料的招式表；和影片不一樣的以影片為準（docs/影片核對.md 第 6 節）。用法：node tests/test_bare.js [種子數] */
const U = require('../src/core.js');
for (const f of ['frames', 'p1', 'p2', 'p3', 'p4', 'p5']) require(`../src/${f}.js`);
globalThis.window = globalThis; globalThis.UWU_ICONS = { TINT: {} };      // render2d.js 只借用判斷顯示與否的 fxState
require('../src/acts.js'); require('../src/render2d.js');
const fxState = globalThis.fxState;
const N = parseInt(process.argv[2] || '4', 10);
let bad = 0;
const check = (name, ok, extra) => { if (!ok) bad++; console.log(ok ? 'OK  ' : 'FAIL', name, ok || extra === undefined ? '' : JSON.stringify(extra).slice(0, 400)); };
// 原版有地面預警的（其餘都不該在實戰模式出現）
const OMEN = {
  p1: [/Whirlwind/, /Feather Rain/, /Gigastorm/, /Eye of the Storm/, /Wicked Wheel/],
  p2: [/Eruption/, /Radiant Plume/],
  p3: [/Weight of the Land/, /^Landslide（地裂）$/, /岩石落下/, /爆破岩石爆炸/, /花崗石牢（爆炸）/],
  p4: [/邪輪旋風（覺醒）第 1 段/, /^地裂（(覺醒|泰坦|究極神兵)）$/, /Feather Rain/, /Eruption/, /炎柱|Radiant Plume/, /爆破岩石爆炸/, /岩石落下/, /激光裂紋/, /^台風眼/, /大地之重/, /大龍捲風/, /羽毛爆炸/, /寒風之歌（覺醒）/, /以太炸彈爆炸/],
  p5: [/大地之重/, /地火噴發/, /邪輪旋風（覺醒）第 1 段/, /飛翎雨/, /以太球爆炸|崩壞/, /縮成光球|光球出現|抓到半空/],
};
// 原版看得到讀條的
const CAST = {
  p1: [/Slipstream/, /Friction/, /Wicked Wheel/, /Gigastorm/, /Shriek/, /Aerial Blast/],
  p2: [/Crimson Cyclone/, /Hellfire/, /Inferno Howl/, /Eruption/],
  p3: [/Geocrush/, /Earthen Fury/, /Weight/, /Upheaval/, /Landslide/, /Granite Impact/],
  p4: [/自爆|死亡宣告|冥暗/, /究極/, /魔導核爆/, /誘導射線/, /召喚/, /邪輪旋風/, /深紅旋風/, /地裂/, /青磷放射/, /地火噴發/, /光輝炎柱/, /寒風之嘯/, /大地之重/, /灼熱咆哮/, /花崗岩衝擊/, /寒風之歌（覺醒）/, /光柱/, /魔科學激光/],
  p5: [/以太波動/, /召喚/, /大地之重/, /Earthen Fury/, /地火噴發/, /Hellfire/, /深紅旋風/, /邪輪旋風/, /Aerial Blast/],
};
OMEN.p2d = OMEN.p2; CAST.p2d = CAST.p2;   // 四連衝重練和 P2 同一套
for (const pid of ['p1', 'p2', 'p2d', 'p3', 'p4', 'p5']) {
  const seen = new Map(), casts = new Map(), wrong = new Set(), late = new Set(); let front = 0, lines = 0;
  for (let seed = 1; seed <= N; seed++) {
    const s = new U.Sim({ phase: pid, seed, playerSlot: 4, autoPlayer: true, stopOnDeath: false });
    while (s.status === 'running') {
      s.step(1 / 60);
      for (const c of s.casts) casts.set(c.name, c.bare);
      for (const f of s.fx) {
        seen.set(f.label, (seen.get(f.label) || false) || !f.bare);
        const sim = fxState(f, s.t, false), guide = fxState(f, s.t, true);
        if (f.bare && s.t <= f.t1 && sim) wrong.add(f.label);
        if (f.bare && s.t > f.t0 && s.t <= f.t1 && !f.hidden && !guide) late.add(f.label);      // 教學模式照畫
        if (f.bare && s.t > f.t1 && s.t < f.t1 + 0.3 && !f.hidden && !sim) late.add(f.label + '（判定瞬間）');
      }
    }
  }
  const drawn = [...seen].filter(([, on]) => on).map(([l]) => l), none = [...seen].filter(([, on]) => !on).map(([l]) => l);
  check(`${pid} 實戰模式畫得出預警的都是原版有的（${drawn.length} 種）`, drawn.every((l) => OMEN[pid].some((r) => r.test(l))), drawn.filter((l) => !OMEN[pid].some((r) => r.test(l))));
  check(`${pid} 原版有預警的沒有被拿掉`, none.every((l) => !OMEN[pid].some((r) => r.test(l))), none.filter((l) => OMEN[pid].some((r) => r.test(l))));
  check(`${pid} 沒有預警的招式：實戰不畫、教學照畫、判定瞬間照畫（${none.length} 種）`, wrong.size + late.size === 0, [...wrong, ...late]);
  const on = [...casts].filter(([, b]) => !b).map(([n]) => n), off = [...casts].filter(([, b]) => b).map(([n]) => n);
  check(`${pid} 實戰模式的讀條都是原版看得到的（${on.length} 種，隱藏 ${off.length} 種）`, on.every((n) => CAST[pid].some((r) => r.test(n))), on.filter((n) => !CAST[pid].some((r) => r.test(n))));
  check(`${pid} 看得到的讀條沒有被拿掉`, off.every((n) => !CAST[pid].some((r) => r.test(n))), off.filter((n) => CAST[pid].some((r) => r.test(n))));
}
// 地裂：5 條線都有預警（影片核對 6.6），覺醒追加的第二波沒有
{
  const s = new U.Sim({ phase: 'p3', seed: 2, playerSlot: 4, autoPlayer: true, stopOnDeath: false });
  s.fastForward(46.5); while (!s.fx.some((f) => f.label === 'Landslide（地裂）')) s.step(1 / 60);
  const l = s.fx.filter((f) => f.label === 'Landslide（地裂）');
  check('地裂：5 條線都有預警', l.length === 5 && l.every((f) => !f.bare));
}
// 提示（岩石落下的黑環、激光的裂紋）：實戰模式也看得到、比判定早出現、判定後就消失，而且和判定範圍對得上
for (const [pid, cue, hit, lead] of [['p3', '岩石落下', /落地衝擊/, 0.6], ['p4', '岩石落下', /落地衝擊/, 0.6], ['p4', '激光裂紋', /^魔科學激光$/, 2]]) {
  const s = new U.Sim({ phase: pid, seed: 3, playerSlot: 4, autoPlayer: true, stopOnDeath: false }), cues = new Map(), hits = new Map(); let shown = 0, after = 0;
  while (s.status === 'running') {
    s.step(1 / 60);
    for (const f of s.fx) {
      if (f.label === cue) { cues.set(f.id, f); if (fxState(f, s.t, false)) shown++; if (s.t > f.t1 && fxState(f, s.t, true)) after++; }
      if (hit.test(f.label)) hits.set(f.id, f);
    }
  }
  const pair = [...cues.values()].every((c) => Math.abs(c.t1 - c.t0 - lead) < 0.05 && [...hits.values()].some((h) => Math.abs(h.t1 - c.t1) < 0.05 && Math.abs(h.x - c.x) + Math.abs(h.z - c.z) < 0.01 && (h.rot || 0) === (c.rot || 0)));
  check(`${pid} ${cue}：每次判定前 ${lead} 秒出現，判定後消失`, cues.size > 0 && cues.size === hits.size && pair && shown > 0 && after === 0, { cues: cues.size, hits: hits.size, pair, shown, after });
}
// 連線：房主送出的資料要帶著標記，房客的實戰模式才會一樣不顯示
{
  require('../src/net.js');
  const { Replicator, Mirror } = globalThis.UWU_NET;
  const s = new U.Sim({ phase: 'p2', seed: 2, playerSlot: 4, autoPlayer: true, stopOnDeath: false }), rep = new Replicator();
  let mir = null, fx = 0, cast = 0, diff = 0;
  while (s.status === 'running' && s.t < 60) {
    s.step(1 / 60);
    const m = JSON.parse(JSON.stringify(rep.snapshot(s, !mir)));
    if (!mir) mir = new Mirror('p2', undefined, 5, m);
    mir.apply(m, true);
    for (const f of mir.fx) { const o = s.fx.find((x) => x.id === f.id); if (o) { if (o.bare) fx++; if (!!o.bare !== !!f.bare) diff++; } }
    for (const c of mir.casts) { const o = s.casts.find((x) => x.name === c.name && x.t0 === c.t0); if (o) { if (o.bare) cast++; if (o.bare !== c.bare) diff++; } }
  }
  check('連線後房客看到的標記和房主相同', fx > 0 && cast > 0 && diff === 0, { fx, cast, diff });
}
console.log('bad', bad); process.exitCode = bad ? 1 : 0;
