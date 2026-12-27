// node tools/acts.js <html> <out.jpg> <phase> <look> <style,…> [offsets rel s,…] [yaw相對 0.6] [pitch 0.3] [dist 17] [nth 0] [seed 7] ：每個動作一列、逐格截圖（鏡頭跟著 Boss）
const { chromium } = require('playwright'); const { fileUrl } = require('./file-url');
const [,, html, out, pid, look, styles, offs, yawS, pitchS, distS, nthS, seedS, sizeS] = process.argv;
const ZH = { slash: '螺旋氣流', wheel: '邪輪旋風', song: '寒風之歌', blast: '大氣爆發', flap: '下行突風', dash: '深紅旋風', breath: '烈焰焚燒', howl: '灼熱咆哮', quake: '地火噴發', hellfire: '地獄之火炎', slide: '地裂', weight: '大地之重', upheaval: '大怒震', fury: '大地之怒', punch: '碎岩', laser: '魔科學激光', beam: '誘導射線', ultima: '究極', summon: '究極幻想', slam: '地裂' };
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: +(sizeS || 420), height: +(sizeS || 420) * 0.8 | 0 } });
  p.on('pageerror', (e) => console.log('ERR', e.message)); p.on('console', (m) => { if (m.type() === 'error') console.log('CON', m.text().slice(0, 300)); });
  await p.goto(fileUrl(html)); await p.waitForFunction(() => window.__uwu && !document.getElementById('loading'), null, { polling: 200, timeout: 90000 });
  const r = await p.evaluate(async (o) => {
    const u = __uwu, AC = UWU_ACTS; { const f = UWU_MODELS.setFade; UWU_MODELS.setFade = (m) => f(m, 1); } u.closeMenu(true); Object.assign(u.S, { pid: o.pid, cp: 0, role: 4, mode: 'guide' }); u.rebuildCp();
    const R = u.r3d, orig = R.render.bind(R); let O = null; R.render = (s, q) => { O = q; }; R.resize && R.resize();
    const rows = [], log = [];
    for (const style of o.styles) {
      const mk = () => { u.newRun(o.seed); u.setView('3d'); u.startPause(); u.S.phase = 'paused'; u.S.sim.setPlayerAuto(true); return u.S.sim; };
      // 先找出這個動作第 nth 次發生的時間
      let S = mk(), hit = null, seen = new Set(), n = 0, rot;
      while (S.status === 'running' && !hit && S.t < 320) { S.step(1 / 30); for (const a of S.actors) if (a.look === o.look && a.visible) for (const x of AC.of(S, a)) if (x.style === style && !seen.has(a.id + ':' + x.t0)) { seen.add(a.id + ':' + x.t0); if (n++ === o.nth) hit = { id: a.id, name2: a.name, t0: x.t0, name: x.name }; } }
      if (!hit) { log.push(style + ' 沒找到'); continue; }
      let t1 = null; { const S2 = S; while (S2.t < hit.t0 + 0.5) S2.step(1 / 60); const a = S2.actors.find((q) => q.id === hit.id), x = AC.of(S2, a).find((q) => q.style === style); t1 = x ? x.t1 : hit.t0; }
      log.push(`${style} ${hit.name} t0=${hit.t0.toFixed(2)} t1=${t1.toFixed(2)}`);
      S = mk(); O = null; for (let i = 0; !O; i++) { if (i > 100) throw new Error('沒有畫面 ' + u.S.phase); await new Promise((r) => setTimeout(r, 30)); }
      const list = o.offs.map((k) => (k[0] === 's' ? hit.t0 + +k.slice(1) : t1 + +k)).sort((x, y) => x - y), from = Math.min(hit.t0, list[0]) - 1.2; S.fastForward ? S.fastForward(from) : 0; while (S.t < from) S.step(1 / 60);
      const c = R.renderer.domElement, imgs = []; let now = 1e6 + from * 1000, li = 0; const post = R.post.render.bind(R.post); let draw = false, last = null;
      R.post.render = (sc, cam) => {
        const a = (S.actors.find((q) => q.id === hit.id) || S.actors.find((q) => q.name === hit.name2) || { pos: { x: 0, z: 0 }, rot: 0, visible: true }), g = R.actorObjs.get(a), yaw = g ? g.yaw : a.rot, pos = a.visible || !last ? { x: a.pos.x, z: a.pos.z } : last; last = pos;
        const w = yaw + o.yaw, cp = Math.cos(o.pitch); cam.position.set(pos.x + Math.sin(w) * cp * o.dist, 3.2 + Math.sin(o.pitch) * o.dist, pos.z + Math.cos(w) * cp * o.dist); cam.lookAt(pos.x, 3.4, pos.z); cam.updateMatrixWorld();
        if (draw) post(sc, cam);
      };
      for (; li < list.length;) {
        S.step(1 / 60); now += 1000 / 60; draw = S.t >= list[li]; orig(S, Object.assign({}, O, { now, alpha: 1, pid: o.pid, solo: false }));
        if (draw) { const cv = document.createElement('canvas'); cv.width = c.width; cv.height = c.height; const x = cv.getContext('2d'); x.drawImage(c, 0, 0); x.fillStyle = '#000a'; x.fillRect(0, 0, 230, 23); x.fillStyle = '#fff'; x.font = '14px "WenQuanYi Zen Hei", sans-serif'; x.fillText(o.zh[style] ? `${o.zh[style]}　判定 ${(S.t - t1 >= 0 ? '+' : '−') + Math.abs(S.t - t1).toFixed(2)} 秒` : `${style} s${(S.t - hit.t0).toFixed(2)} r${(S.t - t1).toFixed(2)}`, 6, 16); imgs.push(cv); li++; }
      }
      R.post.render = post; rows.push(imgs);
    }
    const w = rows[0][0].width, h = rows[0][0].height, m = Math.max(...rows.map((q) => q.length)), cv = document.createElement('canvas'); cv.width = w * m; cv.height = h * rows.length; const x = cv.getContext('2d'); rows.forEach((q, i) => q.forEach((c, j) => x.drawImage(c, j * w, i * h)));
    return { log, png: cv.toDataURL('image/jpeg', 0.86) };
  }, { zh: process.env.ZH ? ZH : {}, pid, look, styles: styles.split(','), offs: (offs || 's0.4,-0.6,-0.1,0.05,0.3').split(','), yaw: +(yawS || 0.6), pitch: +(pitchS || 0.3), dist: +(distS || 17), nth: +(nthS || 0), seed: +(seedS || 7) });
  console.log(r.log.join('\n')); require('fs').writeFileSync(out, Buffer.from(r.png.split(',')[1], 'base64')); await b.close();
})().catch((e) => { console.log('FAIL', e.message.slice(0, 600)); process.exit(1); });
