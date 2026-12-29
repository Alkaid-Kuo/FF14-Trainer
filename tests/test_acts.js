// 每隻 Boss 的招式都要對應到自己的動作，而且動作的「判定瞬間」要跟判定範圍對得上。
const path = require('path'), src = (f) => path.join(__dirname, '..', 'src', f);
const U = require(src('core.js')); for (const f of ['frames.js', 'p1.js', 'p2.js', 'p3.js', 'p4.js', 'p5.js']) require(src(f));
const AC = require(src('acts.js'));
const WANT = {
  p1: { garuda: ['slash', 'wheel', 'song', 'blast', 'flap'], sister: ['song'] },
  p2: { ifrit: ['dash', 'breath', 'howl', 'quake', 'hellfire'], ifrit_clone: ['dash'] },
  p2d: { ifrit: ['howl'], ifrit_clone: ['dash'] },
  p3: { titan: ['slide', 'slide2', 'stomp', 'weight', 'upheaval', 'fury', 'punch'] },
  p4: { ultima: ['laser', 'beam', 'ultima', 'summon', 'thrust', 'slam', 'cast'], lahabrea: ['cast'], garuda: ['wheel'], sister: ['wheel'], ifrit: ['dash'], titan: ['slide', 'stomp'] },
  p5: { ultima: ['ultima', 'thrust', 'summon'], garuda: ['wheel', 'blast'], ifrit: ['quake', 'hellfire'], ifrit_clone: ['dash'], titan: ['weight', 'fury'] },
};
const SFX = require(src('audio.js')).SOUNDS;
let bad = 0; const fail = (m) => { bad++; if (bad < 20) console.log('BAD', m); };
for (const k in AC.CUES) for (const c of AC.CUES[k]) if (!SFX[c[2]]) fail(`${k} 的音效 ${c[2]} 不存在`);
for (const n of [...Object.values(AC.CAST_CUE), ...Object.values(AC.RAID)]) if (n && !SFX[n]) fail(`音效 ${n} 不存在`);
for (const phase in WANT) for (const seed of [1, 7, 23]) {
  const S = new U.Sim({ phase, seed, playerSlot: 0, autoPlayer: true, stopOnDeath: false }), seen = {}, ends = new Map();
  while (S.status === 'running' && S.t < 330) {
    S.step(1 / 60);
    for (const a of S.actors) for (const x of AC.of(S, a)) {
      (seen[a.look] = seen[a.look] || new Set()).add(x.style);
      if (!(x.style in AC.TAIL)) fail(`${phase} ${a.look} ${x.style} 沒有收尾時間`);
      if (!(x.t1 > x.t0) || x.t1 - x.t0 > 20) fail(`${phase} ${a.look} ${x.name} 時間不對 ${x.t0} ${x.t1}`);
      const k = a.id + x.style + x.t0; if (x.guess) continue; if (S.t < x.t1) ends.set(k, x.t1); else if (ends.has(k) && Math.abs(ends.get(k) - x.t1) > 0.45) fail(`${phase} ${a.look} ${x.name} 判定時間中途改變 ${ends.get(k)} → ${x.t1}`);
    }
  }
  for (const look in WANT[phase]) for (const st of WANT[phase][look]) if (!seen[look] || !seen[look].has(st)) fail(`${phase} seed ${seed} ${look} 沒有做 ${st}`);
}
console.log('acts bad', bad); process.exit(bad ? 1 : 0);
