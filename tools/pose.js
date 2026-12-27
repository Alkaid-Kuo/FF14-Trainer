// node tools/pose.js <html> <out.png> <欄> <寬,高> <json: [[pose, camPos, camTarget, fov], …]>：究極神兵擺姿勢近拍（用遊戲自己的光與後製）
const { chromium } = require('playwright'); const { fileUrl } = require('./file-url'); const fs = require('fs');
(async () => {
  const [,, html, out, cols, wh, js] = process.argv, [w, h] = wh.split(',').map(Number), cells = JSON.parse(js);
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 1000, height: 640 } }); p.on('pageerror', (e) => console.log('ERR', e.stack.slice(0, 400)));
  await p.goto(fileUrl(html)); await p.waitForFunction(() => window.__uwu && !document.getElementById('loading'), null, { timeout: 60000 });
  const png = await p.evaluate(async ({ cells, cols, w, h }) => {
    const u = __uwu, T = THREE, MD = UWU_MODELS; u.S.pid = 'p4'; u.rebuildCp(); u.newRun(7); u.setView('3d'); u.startPause(); u.S.phase = 'paused'; await new Promise((r) => setTimeout(r, 1500));
    const R = u.r3d, sc = R.scene; R.render = () => {}; await new Promise((r) => setTimeout(r, 200));
    R.charObjs.forEach((c) => { c.m.group.visible = c.blob.visible = c.castRing.visible = c.ring.visible = false; }); for (const [, i] of R.actorObjs) i.m.group.visible = false; R.wmGroup.visible = false; R.guideObjs.forEach((g) => { g.visible = false; });
    R.renderer.setPixelRatio(1); R.renderer.setSize(w, h, false); R.post.resize(w, h, 4, true);
    const info = R.makeActor({ look: 'ultima', name: '', tint: '#e0b25a' }); if (info.label) info.label.visible = false; sc.add(info.m.group); info.m.snap = true; const g = info.m.group; g.visible = true; g.position.set(0, 0, 0); g.rotation.set(0, 0, 0);
    const cam = new T.PerspectiveCamera(30, w / h, 0.5, 600), cv = document.createElement('canvas'); cv.width = w * cols; cv.height = h * Math.ceil(cells.length / cols); const cx = cv.getContext('2d');
    cells.forEach(([pose, pos, tgt, fov], i) => {
      const acts = {}; for (const [k, v] of Object.entries(pose.acts || {})) acts[k] = Object.assign({ w: 1, a: 0, rel: -9, D: 3 }, v); const zero = new Proxy(acts, { get: (o, k) => o[k] || undefined });
      MD.animateUltima(info.m, Object.assign({ t: 1.2, walk: 0, cast: 0, strike: 0, raise: 0, phase: 0, laser: 0 }, pose, { acts: pose.acts ? zero : {} }));
      cam.position.set(...pos); cam.fov = fov; cam.lookAt(...tgt); cam.updateProjectionMatrix(); cam.updateMatrixWorld(); g.updateMatrixWorld(true); R.sky.position.copy(cam.position);
      R.post.render(sc, cam); cx.drawImage(R.renderer.domElement, (i % cols) * w, Math.floor(i / cols) * h);
    });
    return cv.toDataURL('image/png');
  }, { cells, cols: +cols, w, h });
  fs.writeFileSync(out, Buffer.from(png.split(',')[1], 'base64')); await b.close();
})();
