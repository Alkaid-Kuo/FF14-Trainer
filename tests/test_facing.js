/* Boss 朝向：衝刺朝移動方向、正面招式的預警方向和身體一致、點名招式看著被點名的人、讀條中不跟著坦克轉。
   用法：node tests/test_facing.js [種子數] [src 路徑] */
const path = require('path');
const src = path.resolve(process.argv[3] || path.join(__dirname, '..', 'src'));
const U = require(path.join(src, 'core.js'));
for (const f of ['frames', 'p1', 'p2', 'p3', 'p4', 'p5']) require(path.join(src, f + '.js'));
const N = parseInt(process.argv[2] || '4', 10), DT = 1 / 30, TOL = 0.06, LEN = { p1: 170, p2: 170, p2d: 30, p3: 175, p4: 330, p5: 130 };
const LOOKS = new Set(['garuda', 'sister', 'ifrit', 'ifrit_clone', 'titan', 'ultima']);
const FACED = /Slipstream|Downburst|Mistral Song|寒風之歌|Incinerate|Landslide|地裂|擴散射線|深紅旋風|Cyclone|山崩|碎岩/;
const HOWL = /灼熱咆哮/;
const off = (a, b) => Math.abs(U.angDiff(a, b));
const seen = {}, bad = {};
const check = (rule, ok, where) => { seen[rule] = (seen[rule] || 0) + 1; if (!ok) (bad[rule] = bad[rule] || []).push(where); };

for (const phase of ['p1', 'p2', 'p2d', 'p3', 'p4', 'p5']) for (let seed = 1; seed <= N; seed++) {
  const S = new U.Sim({ phase, seed, playerSlot: 0, autoPlayer: true, stopOnDeath: false });
  const start = new Map();
  while (S.status === 'running' && S.t < LEN[phase]) {
    S.step(DT);
    const at = (what) => `${phase} 種子 ${seed} ${S.t.toFixed(2)} 秒 ${what}`;
    for (const a of S.actors) {
      if (!a.visible) start.delete(a);   // 不在畫面上（泰坦跳到空中）：再出現時重新記方向
      if (a.dead || !a.visible || !LOOKS.has(a.look)) continue;
      const dx = a.pos.x - a.prev.x, dz = a.pos.z - a.prev.z, v = Math.hypot(dx, dz) / DT;
      if (v > 60 && v < 200 && /ifrit/.test(a.look)) check('衝刺朝正前方', off(Math.atan2(dx, dz), a.rot) < TOL, at(a.name));
      // 從 Boss 身上放出去的扇形、直線：至少有一條和身體同方向
      const own = S.fx.filter((f) => (f.kind === 'cone' || f.kind === 'rect') && FACED.test(f.label) && Math.hypot(f.x - a.pos.x, f.z - a.pos.z) < 0.05 && S.t > f.t0 + 0.05 && S.t < f.t1 - 0.05);
      if (own.length) check('正面招式和身體同方向', own.some((f) => off(f.rot, a.rot) < TOL), at(`${a.name} ${own[0].label}`));
      const cast = S.activeCasts().find((c) => c.who === a.name);
      if (!cast) { start.delete(a); continue; }
      if (HOWL.test(cast.name) && S.t > cast.t0 + 0.05) {
        const who = S.chars.filter((c) => c.alive && !U.isTank(c.slot)).some((c) => off(Math.atan2(c.pos.x - a.pos.x, c.pos.z - a.pos.z), a.rot) < TOL);
        check('灼熱咆哮看著被點名的人', who, at(a.name));
      }
      const s0 = start.get(a);
      if (!s0 || s0.cast !== cast) { start.set(a, { cast, rot: a.rot, t: S.t }); continue; }
      if (S.t - s0.t > 0.1 && !(a.aims && a.aims.length)) check('讀條中不轉身', off(s0.rot, a.rot) < TOL, at(`${a.name} ${cast.name}`));
    }
  }
}
// 看著別人放完招，要停一下才轉回坦克（影片核對 6.1：判定後約 1.5～2 秒）
for (const [phase, label, look, least] of [['p1', /^Mistral Song（寒風之歌）$/, 'garuda', 1.4], ['p2', /灼熱咆哮|Inferno Howl/, 'ifrit', 1.4], ['p3', /^Landslide/, 'titan', 1.4], ['p4', /誘導射線/, 'ultima', 1.8]]) {
  const S = new U.Sim({ phase, seed: 3, playerSlot: 0, autoPlayer: true, stopOnDeath: false }), ends = new Map();
  while (S.status === 'running' && S.t < LEN[phase]) {
    S.step(DT);
    const a = S.actors.find((x) => x.look === look); if (!a) continue;
    for (const f of [...S.fx, ...S.casts]) if (label.test(f.label || f.name) && S.t >= f.t1 + 0.6 && S.t < f.t1 + 0.6 + DT * 1.5 && !ends.has(f)) ends.set(f, { rot: a.rot, x: a.pos.x, z: a.pos.z });
    for (const [f, e] of ends) if (S.t > f.t1 + 0.65 && S.t < f.t1 + least && !S.activeCasts().some((c) => c.who === a.name && c.t0 > f.t1) && !a.aims.some((x) => x.t1 > f.t1 + 1) && a.visible && Math.hypot(a.pos.x - e.x, a.pos.z - e.z) < 0.05) check('放完點名招停一下才轉回坦克', off(e.rot, a.rot) < TOL, `${phase} ${S.t.toFixed(2)} 秒 ${label}`);
  }
}
let fail = 0;
for (const rule of Object.keys(seen)) {
  const b = bad[rule] || []; if (b.length) fail++;
  console.log(`${b.length ? 'FAIL' : 'OK  '} ${rule}：檢查 ${seen[rule]} 次，不符 ${b.length} 次`);
  const uniq = [...new Map(b.map((x) => [x.replace(/種子 \d+ |[\d.]+ 秒 /g, ''), x])).values()];
  for (const x of uniq.slice(0, 14)) console.log('     ' + x);
}
if (Object.keys(seen).length !== 5) { console.log('FAIL 有規則沒檢查到'); fail++; }
process.exit(fail ? 1 : 0);
