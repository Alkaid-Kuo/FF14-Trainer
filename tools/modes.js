// 同一瞬間：教學 vs 實戰。node tools/modes.js <html> <outdir> <名稱>
const { chromium } = require('playwright'); const { fileUrl } = require('./file-url');
const [,, html, out, want] = process.argv;
const SHOTS = { incHit: { pid: 'p2', role: 4, view: '3d', t: 26.5 }, slideHit: { pid: 'p3', role: 5, view: '3d', t: 48.55 },
  up2d: { pid: 'p3', role: 4, view: '2d', t: 42.6 }, up2dland: { pid: 'p3', role: 4, view: '2d', t: 43.85 },
  slide: { pid: 'p3', role: 5, view: '3d', t: 48.0 }, inc: { pid: 'p2', role: 4, view: '3d', t: 26.0 }, dash: { pid: 'p2', role: 4, view: '2d', t: 126.0 },
  laser: { pid: 'p4', role: 5, view: '3d', t: 61 + 208.4 }, slip: { pid: 'p1', role: 0, view: '3d', t: 22.6 }, crush: { pid: 'p2', role: 4, view: '3d', t: 113.5 },
};
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1.5 });
  const errs = []; p.on('pageerror', (e) => errs.push(e.message)); p.on('console', (m) => { if (m.type() === 'error') errs.push('console ' + m.text()); });
  await p.goto(fileUrl(html)); await p.waitForFunction(() => window.__uwu && !document.getElementById('loading'), null, { timeout: 90000 });
  for (const n of want.split(',')) for (const mode of ['guide', 'sim']) {
    const o = Object.assign({ mode }, SHOTS[n]);
    await p.evaluate((o) => { const u = __uwu; u.closeMenu(true); u.S.pid = o.pid; u.S.cp = 0; u.S.role = o.role; u.S.mode = o.mode; u.rebuildCp(); u.newRun(7); u.setView(o.view); u.startPause(); u.S.sim.setPlayerAuto(true); u.S.sim.fastForward(o.t); u.S.phase = 'paused'; u.S.hold = 0; if (u.syncUi) u.syncUi(); }, o);
    await p.waitForTimeout(3500); await p.screenshot({ path: `${out}/${n}_${mode}.png` });
    console.log(n, mode, JSON.stringify(await p.evaluate(() => ({ t: __uwu.S.sim.t, scr: __uwu.S.screen, ph: __uwu.S.phase, casts: [...document.querySelectorAll('#casts .nm b')].map((e) => e.textContent) }))));
  }
  console.log(errs.length ? [...new Set(errs)].slice(0, 6) : 'no errors'); await b.close();
})();
