// 像真人一樣切畫面（不碰內部的 resize）：每次切換後畫面都要繼續更新、沒有例外。node tools/views.js <html>
const { chromium } = require('playwright'); const { fileUrl } = require('./file-url'); const html = process.argv[2]; let n = 0, bad = 0;
const ok = (name, v) => { n++; if (!v) { bad++; console.log('BAD', name); } };
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const run = async (start) => {
    const p = await b.newPage({ viewport: { width: 1010, height: 520 } }), er = []; p.on('pageerror', (e) => er.push(e.message));
    await p.goto(fileUrl(html)); await p.waitForFunction(() => window.__uwu && !document.getElementById('loading'), null, { timeout: 60000 });
    const alive = async (tag) => {   // 畫面還活著：時間有在走、2D 地圖中央有東西、比例是正的
      const t0 = await p.evaluate(() => __uwu.S.sim.t); await p.evaluate(() => new Promise((q) => { let k = 0; const f = () => { if (++k > 4) q(); else requestAnimationFrame(f); }; requestAnimationFrame(f); setTimeout(q, 9000); }));
      const r = await p.evaluate(() => { const u = __uwu, c = document.getElementById('c2d'), v = u.S.view; let px = 1; if (v !== '3d') { const d = c.getContext('2d').getImageData(c.width / 2 | 0, c.height / 2 | 0, 8, 8).data; px = d.reduce((a, x) => a + x, 0); } return { t: u.S.sim.t, px, scale: v === '3d' ? 1 : u.r2d.view.scale, v }; });
      ok(`${start} ${tag}（${r.v}）時間在走 ${t0.toFixed(2)}→${r.t.toFixed(2)}`, r.t > t0); ok(`${start} ${tag}（${r.v}）有畫面`, r.px > 0 && r.scale > 0); if (er.length) { ok(`${start} ${tag} 例外：${er[0]}`, false); er.length = 0; } };
    await p.click(`#seg-view [data-v="${start}"]`); await p.waitForTimeout(400); await p.click('#b-start'); await p.waitForTimeout(4500); await alive('開打');
    for (let i = 0; i < 4; i++) { await p.keyboard.press('v'); await alive('按 V'); }
    await p.setViewportSize({ width: 900, height: 420 }); await alive('縮小視窗'); await p.setViewportSize({ width: 1010, height: 520 });
    await p.keyboard.press('Escape'); await p.waitForTimeout(400); await p.keyboard.press('Escape'); await p.waitForTimeout(3500); await alive('選單開關後');
    await p.close(); };
  await Promise.all((process.argv[3] || '2d,3d,both').split(',').map(run)); console.log(bad ? `views ${bad} BAD` : `views ALL OK ${n} 項通過`); await b.close();
})().catch((e) => { console.log('CRASH', e.message.split('\n')[0]); process.exit(1); });
