// 真的跑一段：記錄播了哪些音效、有沒有錯誤；暫停後聲音要停。再量同一段的平均繪製時間。node tools/live.js <html> <pid> <t> <秒>
const { chromium } = require('playwright'); const { fileUrl } = require('./file-url'); const [,, html, pid, t0, sec] = process.argv;
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required'] }), p = await b.newPage({ viewport: { width: 640, height: 360 } }), er = [];
  p.on('pageerror', (e) => er.push(e.message)); p.on('console', (m) => { if (m.type() === 'error') er.push(m.text().slice(0, 200)); });
  await p.goto(fileUrl(html)); await p.waitForFunction(() => window.__uwu && !document.getElementById('loading'), null, { timeout: 60000 });
  const r = await p.evaluate(async ({ pid, t0, sec }) => {
    const u = __uwu; u.closeMenu(true); Object.assign(u.S, { pid, cp: 0, role: 4, mode: 'guide' }); u.rebuildCp(); u.newRun(3); u.setView('3d'); u.startPause(); u.S.sim.setPlayerAuto(true); u.S.tape.op('auto', true); u.S.sim.fastForward(t0); u.sfx.unlock(); await new Promise((q) => setTimeout(q, 300));
    const log = [], play = u.sfx.play.bind(u.sfx); u.sfx.play = (n, pw, o) => { log.push(`${u.S.sim.t.toFixed(2)} ${n}${o && o.pan ? ' 左右' + o.pan.toFixed(2) : ''}`); play(n, pw, o); };
    const R = u.r3d, orig = R.render.bind(R); let ms = 0, n = 0; R.render = (s, o) => { const a = performance.now(); orig(s, o); R.renderer.getContext().finish(); ms += performance.now() - a; n++; };
    u.S.phase = 'running'; const end = performance.now() + sec * 1000; while (performance.now() < end) await new Promise((q) => setTimeout(q, 100));
    const an = u.sfx.ctx ? u.sfx.ctx.createAnalyser() : null; let after = null; if (an) { u.sfx.master.connect(an); const f = new Float32Array(an.fftSize), pk = () => { an.getFloatTimeDomainData(f); return Math.max(...f.map(Math.abs)); }; u.sfx.play('ultimaRise', 0.6, { dur: 5 }); await new Promise((q) => setTimeout(q, 1200)); const x = pk(); u.openMenu(); await new Promise((q) => setTimeout(q, 700)); after = [x, pk()]; }
    return { log, ms: ms / n, n, state: u.sfx.ctx && u.sfx.ctx.state, after, t: u.S.sim.t };
  }, { pid, t0: +t0, sec: +sec });
  console.log(pid, '錯誤', er.length ? [...new Set(er)] : 0, 'ctx', r.state, '平均', r.ms.toFixed(1), 'ms ×', r.n, '到', r.t.toFixed(1), '暫停前後', r.after); console.log(r.log.join('；')); await b.close();
})().catch((e) => { console.log('FAIL', e.message.slice(0, 500)); process.exit(1); });
