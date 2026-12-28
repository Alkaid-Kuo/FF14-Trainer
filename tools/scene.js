// 固定鏡頭連續截圖：node tools/scene.js <html> <out.jpg> <phase> <秒,…> [鏡頭 x,y,z] [看向 x,y,z] [模式 sim|guide] [seed 7] [職位 4] [每列幾張 3] [2d]
// 每一格都是真的一步一步跑到那個時間（特效、粒子都在）。最後加 2d 就改拍俯視圖。
// 環境變數 PRE：開始前先改模擬狀態的程式碼（S＝模擬），例如 PRE='S.keepGoing = true; S.s.aether = 78; S.s.work = -1e6' 讓 P5 走到狂暴處決（keepGoing：有人死也繼續）。
const { chromium } = require('playwright'); const { fileUrl } = require('./file-url');
const [,, html, out, pid, times, camS, lookS, mode, seedS, roleS, colS, flat] = process.argv;
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 640, height: 480 } });
  p.on('pageerror', (e) => console.log('ERR', e.message)); p.on('console', (m) => { if (m.type() === 'error') console.log('CON', m.text().slice(0, 300)); });
  await p.goto(fileUrl(html)); await p.waitForFunction(() => window.__uwu && !document.getElementById('loading'), null, { polling: 200, timeout: 90000 });
  const png = await p.evaluate(async (o) => {
    const u = __uwu; u.closeMenu(true); Object.assign(u.S, { pid: o.pid, cp: 0, role: o.role, mode: o.mode }); u.rebuildCp();
    const R = o.flat ? u.r2d : u.r3d, fn = o.flat ? 'draw' : 'render', orig = R[fn].bind(R); let O = null; R[fn] = (s, q) => { O = q; };
    u.newRun(o.seed); u.setView(o.flat ? '2d' : '3d'); u.startPause(); u.S.phase = 'paused'; const S = u.S.sim; S.setPlayerAuto(true); new Function('S', o.pre)(S);
    for (let i = 0; !O; i++) { if (i > 100) throw new Error('沒有畫面 ' + u.S.phase); await new Promise((r) => setTimeout(r, 30)); }
    const from = o.times[0] - 1.5; S.fastForward(from); while (S.t < from && S.status === 'running') S.step(1 / 60);
    const c = o.flat ? R.canvas : R.renderer.domElement, imgs = []; let now = 1e6 + from * 1000, draw = false, post = null;
    if (!o.flat) { post = R.post.render.bind(R.post); R.post.render = (sc, cam) => { cam.position.set(...o.cam); cam.lookAt(...o.look); cam.updateMatrixWorld(); if (draw) post(sc, cam); }; }
    for (let li = 0; li < o.times.length;) {
      if (S.status !== 'running') throw new Error('模擬在 ' + S.t.toFixed(1) + ' 秒就結束了：' + (S.failure ? S.failure.cause : '通過'));
      S.step(1 / 60); now += 1000 / 60; draw = S.t >= o.times[li]; orig(S, Object.assign({}, O, { now, alpha: 1, pid: o.pid, solo: false, assist: o.mode === 'guide' }));
      if (draw) { const cv = document.createElement('canvas'); cv.width = c.width; cv.height = c.height; const x = cv.getContext('2d'); x.drawImage(c, 0, 0); x.fillStyle = '#000a'; x.fillRect(0, 0, 90, 24); x.fillStyle = '#fff'; x.font = '16px sans-serif'; x.fillText(S.t.toFixed(2), 6, 17); imgs.push(cv); li++; }
    }
    const w = imgs[0].width, h = imgs[0].height, cv = document.createElement('canvas'); cv.width = w * Math.min(o.cols, imgs.length); cv.height = h * Math.ceil(imgs.length / o.cols); const x = cv.getContext('2d'); imgs.forEach((q, i) => x.drawImage(q, (i % o.cols) * w, Math.floor(i / o.cols) * h));
    return cv.toDataURL('image/jpeg', 0.86);
  }, { pre: process.env.PRE || '', pid, times: times.split(',').map(Number), cam: (camS || '0,16,24').split(',').map(Number), look: (lookS || '0,0,0').split(',').map(Number), mode: mode || 'sim', seed: +(seedS || 7), role: +(roleS || 4), cols: +(colS || 3), flat: flat === '2d' });
  require('fs').writeFileSync(out, Buffer.from(png.split(',')[1], 'base64')); await b.close();
})().catch((e) => { console.log('FAIL', e.message.slice(0, 600)); process.exit(1); });
