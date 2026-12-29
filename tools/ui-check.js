// 新介面的瀏覽器檢查：HTML=<檔案> node tools/ui-check.js <part>；part＝flow kb layout net themes p4（layout 後面加 0 或 2 選解析度；net 測的是 server/public/index.html）
const { chromium } = require('playwright'); const { fileUrl } = require('./file-url'); const { spawn } = require('child_process');
const sleep = (ms) => new Promise((r) => setTimeout(r, ms)); const FILE = process.env.HTML || (() => { throw new Error('要指定 HTML=<檔案>'); })(), H = fileUrl(FILE);
let bad = 0; const ok = (n, v, x) => { if (!v) bad++; if (!v || process.env.V) console.log((v ? 'PASS ' : 'FAIL ') + n + (x === undefined ? '' : '  ' + JSON.stringify(x))); else count++; }; let count = 0;
(async () => {
  const part = process.argv[2];
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const errs = []; const page = async (url, w = 1280, h = 640, no3d) => { const p = await (await b.newContext({ viewport: { width: w, height: h } })).newPage(); p.on('pageerror', (e) => errs.push(e.stack.split('\n').slice(0, 3).join(' '))); if (no3d) await p.addInitScript(() => { localStorage.setItem('uwu-trainer-prefs', JSON.stringify({ pid: 'p1', role: 0, view: '2d', mode: 'guide', party: 'multi' })); }); await p.goto(url); await p.waitForFunction(() => window.__uwu, null, { timeout: 60000 }); await sleep(300); if (no3d) await p.evaluate(() => { __uwu.r3d.renderCine = () => {}; }); return p; };
  const st = (p) => p.evaluate(() => { const S = __uwu.S; return { scr: S.screen, ph: S.phase, hold: +S.hold.toFixed(2), t: +S.sim.t.toFixed(2), ci: S.ci, cp: S.cp, role: S.role, pid: S.pid, seed: S.seed, menu: __uwu.menu.open, card: document.getElementById('overlay').classList.contains('show'), auto: S.sim.pc.auto }; });
  // 用測試時鐘推進：每次 tick 0.1 秒（畫面 rAF 停掉），不受軟體繪圖速度影響
  const clock = (p) => p.evaluate(() => { const U = __uwu; U.r3d && (U.r3d.render = () => {}, U.r3d.renderCine = () => {}); window.requestAnimationFrame = () => 0; let now = performance.now() + 1e6; window.__run = (sec) => { for (let i = 0; i < sec * 20; i++) { now += 50; U.tick(now); } }; });
  const run = (p, s) => p.evaluate((s) => window.__run(s), s);
  const near = (a, x, d = 0.12) => Math.abs(a - x) < d;
  if (part === 'flow') {
    const p = await page(H, 1280, 640, true); await clock(p); await sleep(400);
    let s = await st(p); ok('一開始在準備畫面', s.scr === 'lobby' && s.ph === 'ready', s);
    const marks = () => p.evaluate(() => __uwu.wm.list.map((w) => [w.k, w.x, w.z].join()).join('|')), m0 = await marks(); ok('預設標點有 A～D、1～4', m0.split('|').map((w) => w[0]).join('') === 'ABCD1234', m0);
    for (const id of ['p1', 'p2', 'p3', 'p4', 'p5', 'full']) { await p.click(`#seg-phase [data-v=${id}]`); await run(p, 0.1); ok('標點不隨階段改變 ' + id, await marks() === m0, await marks()); }
    await p.click('#seg-phase [data-v=p2]'); await p.click('#roles [data-slot="2"]'); await p.click('#l-demo'); s = await st(p); ok('看 AI 示範：直接開始且 AI 代打', s.scr === 'fight' && s.ph === 'running' && s.auto && s.pid === 'p2' && s.role === 2, s);
    await run(p, 63); s = await st(p); ok('打到約 1:00', near(s.t, 60), s);
    const pos0 = await p.evaluate(() => __uwu.S.sim.chars.map((c) => [c.pos.x.toFixed(4), c.pos.z.toFixed(4), c.alive, Math.round(c.hp)].join()).join('|')), t0 = s.t;
    await p.keyboard.press('Escape'); await run(p, 0.2); s = await st(p); ok('Esc＝暫停並開選單', s.menu && s.ph === 'paused' && s.t === t0, s);
    await p.keyboard.press('Escape'); s = await st(p); ok('沒移動就關閉＝直接繼續', !s.menu && s.ph === 'running' && s.hold === 0, s);
    await p.keyboard.press('Escape'); await p.click('[data-j="-10"]'); await run(p, 0.1); s = await st(p); ok('−10 秒：場上回到 10 秒前', near(s.t, t0 - 10, 0.2) && s.menu, s);
    ok('主按鈕寫出接續的時間', /從 0:(49|50) 繼續/.test(await p.$eval('#m-go', (e) => e.textContent)), await p.$eval('#m-go', (e) => e.textContent));
    await p.click('#m-nw small'); await run(p, 0.1); s = await st(p); const pos1 = await p.evaluate(() => __uwu.S.sim.chars.map((c) => [c.pos.x.toFixed(4), c.pos.z.toFixed(4), c.alive, Math.round(c.hp)].join()).join('|')); ok('點「剛才打到」回到原本那一刻', s.t === t0 && pos0 === pos1, s);
    await p.evaluate(() => { const r = document.getElementById('m-range'); r.value = 31.4; r.dispatchEvent(new Event('input')); }); await run(p, 0.1); s = await st(p); ok('拖時間軸到 0:31', near(s.t, 31.4), s);
    await p.click('#m-go'); s = await st(p); ok('繼續前倒數 3 秒', s.ph === 'paused' && near(s.hold, 3) && !s.menu, s); await run(p, 1.1); ok('倒數大字', (await p.$eval('#banner', (e) => e.textContent)).trim() === '2', await p.$eval('#banner', (e) => e.textContent));
    await run(p, 2.3); s = await st(p); ok('倒數完接著打', s.ph === 'running' && near(s.t, 31.7, 0.3), s);
    await run(p, 28); const pos2 = await p.evaluate(() => { const U = __uwu; return U.S.sim.t; }); ok('接著打到約 0:59', near(pos2, 59.7, 0.6), pos2);
    // 上一招／下一招
    await p.keyboard.press('Escape'); const seq = []; for (const j of ['next', 'next', 'prev']) { await p.click(`[data-j="${j}"]`); await run(p, 0.1); seq.push((await st(p)).t); } ok('上一招／下一招', seq[0] > pos2 && seq[1] > seq[0] && near(seq[2], seq[0]), seq);
    // 換職位
    await p.click('#m-roles [data-slot="6"]'); await run(p, 0.1); s = await st(p); ok('選單換職位：停在同一刻', s.role === 6 && near(s.t, seq[2]) && s.menu, s); await p.click('#m-go'); await run(p, 3.3); s = await st(p); ok('換職位後接著打', s.ph === 'running' && !s.auto, s);
    // 改設定不重開
    await p.click('#bar [data-seg="view"] [data-v="2d"]'); await p.keyboard.press('Escape'); const t1 = (await st(p)).t; await p.click('#menu [data-seg="mode"] [data-v="sim"]'); await p.click('#menu [data-seg="death"] [data-v="continue"]'); s = await st(p); ok('切換提示、倒地模式不重開', s.t === t1 && s.menu, s); ok('實戰模式隱藏速度', !(await p.isVisible('.m-speed')));
    await p.click('#menu [data-seg="mode"] [data-v="guide"]'); await p.click('#menu [data-seg="speed"] [data-v="0.5"]'); await p.keyboard.press('Space'); await run(p, 2); s = await st(p); ok('0.5 倍速', near(s.t, t1 + 1, 0.15), [t1, s.t]); await p.evaluate(() => { document.querySelector('#menu [data-seg="speed"] [data-v="1"]').click(); });
    ok('繼續打模式有放棄鈕', await p.evaluate(() => { __uwu.openMenu(); return document.getElementById('b-giveup').offsetParent !== null; })); await p.click('#b-giveup'); s = await st(p); ok('放棄＝看結算', s.ph === 'ended' && s.card && !s.menu, s);
    await p.click('#r-lobby'); await p.click('#lobby [data-seg="death"] [data-v="stop"]');
    // 失敗 → 倒回 10 秒
    await p.keyboard.press('Space'); await run(p, 1); await p.evaluate(() => { const U = __uwu; U.S.sim.setPlayerAuto(true); U.S.tape.op('auto', true); }); await run(p, 25); await p.evaluate(() => { const U = __uwu; U.S.sim.setPlayerAuto(false); U.S.tape.op('auto', false); }); await p.keyboard.down('d'); for (let i = 0; i < 12 && (await st(p)).ph !== 'ended'; i++) await run(p, 1); await p.keyboard.up('d'); s = await st(p); const tf = s.t; ok('走出場外＝失敗結算', s.ph === 'ended' && s.card, s);
    await p.keyboard.press('Space'); ok('結算剛出現時 Space 不會誤按', (await st(p)).card); await sleep(700); await p.keyboard.press('Space'); s = await st(p); ok('Space＝倒回 10 秒', !s.card && s.ph === 'paused' && near(s.t, tf - 10, 0.2) && s.hold > 0, s); await run(p, 3.5); s = await st(p); ok('倒回後可以接著打', s.ph === 'running', s);
    // 結算按 Esc
    await p.keyboard.down('d'); for (let i = 0; i < 14 && (await st(p)).ph !== 'ended'; i++) await run(p, 1); await p.keyboard.up('d'); await p.keyboard.press('Escape'); await run(p, 0.1); s = await st(p); ok('結算時按 Esc＝選單，預設停在 10 秒前', s.menu && !(await p.isVisible('#card')), s); await p.evaluate(() => __uwu.menuGo(1e9)); await run(p, 0.1); await p.click('#m-nw small', { timeout: 1500 }).catch(() => {}); await run(p, 0.1); await p.click('#m-go'); s = await st(p); ok('回到原本那一刻＝再看結算', s.ph === 'ended' && s.card && await p.isVisible('#card'), s);
    await p.keyboard.press('r'); s = await st(p); ok('R＝同一組重打', s.ph === 'running' && s.t < 0 && !s.card, s); const sd = s.seed; await p.keyboard.press('n'); s = await st(p); ok('N＝換一組', s.seed !== sd && s.ph === 'running', s);
    // 回準備畫面再繼續
    await run(p, 9); const t2 = (await st(p)).t; await p.click('#b-back'); s = await st(p); ok('回準備畫面', s.scr === 'lobby', s); ok('有「繼續剛才的」', await p.isVisible('#l-resume'), await p.$eval('#l-resume', (e) => e.textContent)); await p.click('#l-resume'); await run(p, 3.2); s = await st(p); ok('繼續剛才的', s.scr === 'fight' && s.ph === 'running' && near(s.t, t2 + 0.2, 0.3), [t2, s]);
    // 完整體驗：跨階段倒回
    await p.click('#b-back'); await p.click('#seg-phase [data-v=full]'); await p.click('#l-demo'); await run(p, 180); s = await st(p); ok('完整體驗進到 P2', s.ci === 1 && s.ph === 'running', s); ok('完整體驗換階段標點不變', await marks() === m0, await marks()); await p.keyboard.press('Escape'); await p.evaluate(() => __uwu.menuGo(100)); await run(p, 0.1); s = await st(p); ok('跨階段倒回 P1 1:40', s.ci === 0 && near(s.t, 100), s); await p.evaluate(() => __uwu.menuGo(600)); await run(p, 0.1); s = await st(p); ok('往後跳到 P4', s.ci === 3 && near(s.t, 600 - 168.5 - 167.5 - 166), s); await p.click('#m-go'); await run(p, 3.5); s = await st(p); ok('從 P4 接著打', s.ci === 3 && s.ph === 'running', s);
    // 起始點
    await p.click('#b-back'); await p.click('#seg-phase [data-v=p3]'); await p.click('#cp [data-cp="4"]'); s = await st(p); ok('選起始點', s.cp === 4 && s.t > 30, s); await p.click('#b-start'); s = await st(p); ok('從中途開始先倒數', s.hold > 2.9 && s.scr === 'fight', s);
    ok('P3 打法選項', await p.evaluate(() => { __uwu.toLobby(); return getComputedStyle(document.querySelector('.seg.p3v')).display !== 'none'; })); await p.click('[data-seg="p3v"] [data-v="suicide"]'); ok('切換自殺流', await p.evaluate(() => __uwu.S.sim.variant === 'suicide'));
    // P2 四連衝連續重練
    ok('其他階段看不到 P2 練法', !(await p.isVisible('.seg.p2v'))); await p.click('#seg-phase [data-v=p2]'); await p.click('#roles [data-slot="3"]'); await p.click('[data-seg="p2v"] [data-v="dash"]');
    ok('P2 練法：四連衝連續重練', await p.evaluate(() => __uwu.S.sim.pid === 'p2d' || __uwu.S.sim.phase.id === 'p2d') && (await p.$$('#cp [data-cp]')).length === 2, await st(p));
    await p.click('#b-start'); s = await st(p); const seeds = [s.seed], auto = (v) => p.evaluate((v) => { const U = __uwu; U.S.sim.setPlayerAuto(v); U.S.tape.op('auto', v); }, v), toast = () => p.$eval('#toast', (e) => e.textContent);
    ok('重練開始', s.scr === 'fight' && s.ph === 'running' && s.t < 0, s); await auto(true); await run(p, 23.3); await auto(false); await run(p, 3); s = await st(p); ok('打完一輪不看結算，換一組接著打', s.ph === 'running' && !s.card && s.t < 2 && s.seed !== seeds[0] && !s.auto && /全對，連續 1 輪/.test(await toast()), [s, await toast()]);
    await auto(true); await run(p, 23.3); await auto(false); await run(p, 2.5); ok('第二輪：連續 2 輪', /全對，連續 2 輪/.test(await toast()), await toast());
    await run(p, 23); s = await st(p); ok('站著不動會失敗，結算可以同一組再打', s.ph === 'ended' && s.card && await p.isVisible('#r-again') && (await p.$('#r-rw')) === null && await p.$eval('#r-again', (e) => e.classList.contains('primary')), s);
    if (process.env.SHOT) await p.screenshot({ path: process.env.SHOT + '/drill_result.png' }); await sleep(700); await p.keyboard.press('Space'); const s2 = await st(p); ok('Space＝同一組再打一次', s2.seed === s.seed && s2.ph === 'running' && s2.t < 0, s2);
    await run(p, 12); await p.keyboard.press('Escape'); await p.evaluate(() => __uwu.menuGo(6)); await run(p, 0.1); s = await st(p); ok('重練也能倒回', s.menu && near(s.t, 6), s); await p.click('#m-back');
    await p.click('#l-demo'); await run(p, 27); s = await st(p); ok('AI 示範也會接下一輪', s.auto && s.ph === 'running' && s.t < 3, s); await p.click('#b-back'); await p.click('[data-seg="p2v"] [data-v="full"]'); ok('切回整段', await p.evaluate(() => __uwu.S.sim.phase.id === 'p2') && (await p.$$('#cp [data-cp]')).length > 5); await p.click('#seg-phase [data-v=p3]');
    const pref = await p.evaluate(() => localStorage.getItem('uwu-trainer-prefs')); ok('偏好有存', /"pid":"p3"/.test(pref) && /"view":"2d"/.test(pref), pref);
  } else if (part === 'kb') {
    const p = await page(H, 1280, 640, true);
    await p.evaluate(() => { __uwu.r3d.renderCine = () => {}; }); await p.keyboard.press('Tab'); ok('準備畫面 Tab 正常移動焦點', await p.evaluate(() => document.activeElement.closest('#lobby') !== null), await p.evaluate(() => document.activeElement.id));
    await p.focus('#b-new'); const s0 = (await st(p)).seed; await p.keyboard.press('Space'); ok('焦點在「換一組」時 Space＝按那顆', (await st(p)).seed !== s0 && (await st(p)).scr === 'lobby');
    await p.click('#seg-phase [data-v=p1]'); await p.keyboard.press('Space'); await sleep(150); ok('滑鼠點階段後 Space＝開始', (await st(p)).ph === 'running', await st(p));
    await p.keyboard.press('Tab'); ok('戰鬥中 Tab＝選 Boss', await p.evaluate(() => __uwu.S.btarget !== null)); await p.mouse.click(640, 90); ok('點空地取消選取', await p.evaluate(() => __uwu.S.btarget === null));
    await p.keyboard.press('Space'); ok('Space＝暫停', (await st(p)).ph === 'paused'); ok('暫停提示', /已暫停/.test(await p.$eval('#banner', (e) => e.textContent)) || (await sleep(400), /已暫停/.test(await p.$eval('#banner', (e) => e.textContent)))); await p.keyboard.press('Space'); ok('Space＝繼續', (await st(p)).ph === 'running');
    await p.click('#wm-open'); await p.click('[data-wm="A"]'); await p.keyboard.press('Escape'); ok('放標點中 Esc＝只取消放置', await p.evaluate(() => __uwu.wm.tool === null && !__uwu.menu.open)); await p.click('[data-wm="1"]'); await p.mouse.click(700, 300); const one = () => p.evaluate(() => { const w = __uwu.wm.list.find((q) => q.k === '1'); return Math.hypot(w.x, w.z); }); ok('放標點', await one() > 1, await one()); await p.click('#wm-reset'); ok('還原攻略預設', await one() === 0, await one());
    await p.keyboard.press('h'); ok('H＝隱藏介面', !(await p.isVisible('#bar')) && !(await p.isVisible('#slots'))); await p.keyboard.press('h'); ok('再按 H＝顯示', await p.isVisible('#bar'));
    await p.keyboard.press('Escape'); await p.click('#m-set'); await p.focus('#vol'); const v0 = await p.$eval('#vol', (e) => e.value); await p.keyboard.press('ArrowRight'); ok('滑桿方向鍵', v0 !== await p.$eval('#vol', (e) => e.value)); await p.keyboard.press('Escape'); ok('Esc 先關視窗、選單還在', await p.evaluate(() => __uwu.menu.open && !document.getElementById('dlg').classList.contains('show')));
    const t0 = await p.evaluate(() => __uwu.menu.at); await p.keyboard.press('ArrowLeft'); ok('選單左鍵＝−5 秒', Math.abs(await p.evaluate(() => __uwu.menu.at) - Math.max(0, t0 - 5)) < 0.01); await p.click('#m-back'); await p.click('#l-net'); await p.focus('#net-name'); await p.keyboard.type('r n p'); ok('打字不觸發快捷鍵', (await p.$eval('#net-name', (e) => e.value)).includes('r n p')); await p.keyboard.press('Escape'); ok('打字時 Esc 關視窗', !(await p.isVisible('#dlg')));
    const q = await page(H + '?room=ABCD', 1280, 640, true); ok('邀請連結：直接開連線視窗', await q.isVisible('#net-join') && await q.$eval('#net-room', (e) => e.value) === 'ABCD');
    const m0 = await p.evaluate(() => { document.getElementById('b-mute').click(); return document.getElementById('mute').checked; }); ok('靜音鈕', m0);
  } else if (part === 'layout') {
    for (const [w, h] of [[1280, 640], [1440, 810], [1920, 1080], [1366, 768]].slice(+process.argv[3], +process.argv[3] + 2)) {
      const p = await page(H, w, h, true); await clock(p);
      const r = await p.evaluate(async () => {
        const U = __uwu, out = [], box = (q) => { const e = document.querySelector(q); if (!e) return null; const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0 && getComputedStyle(e).visibility !== 'hidden' ? r : null; };
        const hit = (names, tag) => { const L = names.map((n) => [n, box(n)]).filter((x) => x[1]); for (let i = 0; i < L.length; i++) { const a = L[i][1]; if (a.left < -1 || a.top < -1 || a.right > innerWidth + 1 || a.bottom > innerHeight + 1) out.push(tag + ' 超出畫面 ' + L[i][0]); for (let j = i + 1; j < L.length; j++) { const c = L[j][1]; if (a.left < c.right - 1 && c.left < a.right - 1 && a.top < c.bottom - 1 && c.top < a.bottom - 1) out.push(`${tag} 重疊 ${L[i][0]}×${L[j][0]}`); } } };
        const over = (sel, tag) => document.querySelectorAll(sel).forEach((e) => { if (e.offsetParent && e.textContent.trim() && e.scrollWidth > e.clientWidth + 1) out.push(`${tag} 文字超出 ${e.textContent.slice(0, 16)}`); });
        const fr = () => new Promise((f) => setTimeout(f, 0));
        for (const pid of ['p1', 'p2', 'p3', 'p4', 'p5', 'full']) { document.querySelector(`#seg-phase [data-v=${pid}]`).click(); for (let r = 0; r < 8; r++) { document.querySelector(`#roles [data-slot="${r}"]`).click(); hit(['.lh', '.hero', '#seg-phase', '#roles', '#roledesc', '.opts', '.st p', '#cp', '.lf'], `準備 ${pid} ${r}`); } over('#lobby button, #lobby .seg', '準備 ' + pid); }
        for (const [pid, role] of [['p1', 0], ['p2', 2], ['p3', 1], ['p4', 6], ['p5', 3]]) for (const v of ['2d', '3d', 'both']) {
          U.S.pid = pid; U.S.cp = 0; U.S.role = role; U.S.death.solo = 'continue'; U.rebuildCp(); U.setView(v); U.restart(7); U.toggleDemo(); await fr(); U.r2d.resize();
          const sim = U.S.sim; let n = 0;
          while (sim.status === 'running' && n < 400) { sim.fastForward(sim.t + 1.7); U.tick(performance.now() + 2e6 + n * 60); n++; hit(['#bar', '#left', '#feed', '#mid', '#mapring', '#charge', '#aether', '#wmbar', '#keys', '#slots', '#mycast', '.hb-row', '#mystatus'], `${pid} ${v}`); }
          over('.pm .st, .nx span, .cast .nm b, .sn', `${pid} ${v}`);
          if (sim.status !== 'running') U.S.phase = 'running';
        }
        U.toLobby(); document.querySelector('#seg-phase [data-v=p2]').click(); document.querySelector('[data-seg="p2v"] [data-v="dash"]').click();
        for (let r = 0; r < 8; r++) { document.querySelector(`#roles [data-slot="${r}"]`).click(); hit(['.lh', '.hero', '#seg-phase', '#roles', '#roledesc', '.opts', '.st p', '#cp', '.lf'], `準備 四連衝 ${r}`); } over('#lobby button, #lobby .seg', '準備 四連衝');
        for (const v of ['2d', '3d', 'both']) { U.S.role = 3; U.setView(v); U.restart(7); U.toggleDemo(); await fr(); U.r2d.resize(); const sim = U.S.sim; for (let n = 0; sim.t < 21; n++) { sim.fastForward(sim.t + 0.7); U.tick(performance.now() + 3e6 + n * 60); hit(['#bar', '#left', '#feed', '#mid', '#mapring', '#charge', '#aether', '#wmbar', '#keys', '#slots', '#mycast', '.hb-row', '#mystatus'], `四連衝 ${v}`); } over('.pm .st, .nx span, .cast .nm b, .sn', `四連衝 ${v}`); }
        U.toLobby(); document.querySelector('[data-seg="p2v"] [data-v="full"]').click();
        return [...new Set(out)];
      });
      ok(`${w}×${h} 沒有重疊`, r.length === 0, r.slice(0, 14));
      const m = await p.evaluate(async () => { const U = __uwu, out = []; for (const pid of ['p1', 'p2', 'p3', 'p4', 'p5', 'full']) { U.S.pid = pid; U.S.cp = 0; U.rebuildCp(); U.restart(7); U.openMenu(); const ls = [...document.querySelectorAll('#m-cps button:not(.bare) span')].map((e) => e.getBoundingClientRect()); for (let i = 1; i < ls.length; i++) if (ls[i].left < ls[i - 1].right + 1) out.push(pid + ' 時間軸標籤重疊 ' + i); if (ls[ls.length - 1].right > innerWidth) out.push(pid + ' 標籤超出'); const s = document.querySelector('.sheet').getBoundingClientRect(); if (s.height > innerHeight * 0.5) out.push('選單太高 ' + Math.round(s.height)); const a = document.getElementById('m-go').getBoundingClientRect(), z = document.getElementById('m-back').getBoundingClientRect(); if (Math.abs(a.top - z.top) > 4 || z.right > innerWidth) out.push('選單按鈕換行'); U.closeMenu(true); } return out; });
      ok(`${w}×${h} 選單`, m.length === 0, m.slice(0, 6)); await p.close();
    }
  } else if (part === 'net') {
    const port = 18791, sv = spawn('node', ['node-server.js'], { cwd: require('path').join(__dirname, '..', 'server'), env: { ...process.env, PORT: String(port) } }); await sleep(1200);
    const u = `http://127.0.0.1:${port}/`, a = await page(u, 1280, 640, true); await a.click('#l-net'); await a.fill('#net-name', '甲'); await a.click('#net-create'); await sleep(900);
    const code = await a.$eval('#net-code', (e) => e.textContent); const g = await page(u + '?room=' + code, 1280, 640, true); await g.fill('#net-name', '乙'); await g.click('#net-join'); await sleep(1200);
    const both = async (f) => Promise.all([a, g].map((q) => q.evaluate(f))), ss = async () => [await st(a), await st(g)];
    let s = await both(() => ({ role: __uwu.N.role, n: __uwu.N.members.length, slot: __uwu.S.role })); ok('兩人進同一房', s[0].role === 'host' && s[1].role === 'guest' && s[0].n === 2, s);
    await a.keyboard.press('Escape'); await g.keyboard.press('Escape'); ok('隊員：開始鈕顯示等待房主', /等待房主/.test(await g.$eval('#b-start', (e) => e.textContent)) && await g.isDisabled('#b-start')); if (process.env.SHOT) await g.screenshot({ path: process.env.SHOT + '/net_guest_lobby.png' });
    await g.click('#roles [data-slot="4"]'); await sleep(500); ok('隊員換職位', (await st(g)).role === 4, await st(g));
    await a.keyboard.press('Space'); await sleep(2500); s = await ss(); ok('房主開始、隊員同步進戰鬥', s[1].scr === 'fight' && s[1].ph === 'running' && Math.abs(s[0].t - s[1].t) < 0.6, s); ok('隊伍列表顯示名字', (await a.$eval('#party', (e) => e.textContent)).includes('乙'));
    await g.keyboard.press('Escape'); await sleep(300); s = await ss(); ok('隊員選單不暫停', s[1].menu && s[0].ph === 'running' && !(await g.isVisible('#m-rw')) && !(await g.isVisible('#m-restart')), s); if (process.env.SHOT) await g.screenshot({ path: process.env.SHOT + '/net_guest_menu.png' }); await g.click('#menu [data-seg="mode"] [data-v="sim"]'); await g.click('#m-go'); ok('隊員只改自己的畫面', (await a.evaluate(() => __uwu.S.mode)) === 'guide' && !(await g.evaluate(() => __uwu.menu.open)));
    await a.keyboard.press('Escape'); await sleep(500); s = await ss(); ok('房主選單＝全房暫停', s[0].menu && s[1].ph === 'paused', s); ok('隊員看到房主暫停中', /房主暫停中/.test(await g.$eval('#banner', (e) => e.textContent))); ok('房主戰鬥中不能換職位', !(await a.isVisible('#m-roles')));
    await a.click('[data-j="next"]'); await a.click('[data-j="next"]'); const mc = await a.evaluate(() => __uwu.menu.cp); await a.click('#m-go'); await sleep(700); s = await ss(); ok('房主跳到固定起始點，隊員看到倒數', mc !== null && s[0].cp === mc && s[1].hold > 0 && s[1].scr === 'fight' && Math.abs(s[0].t - s[1].t) < 0.3, [mc, s]); await sleep(3600); s = await ss(); ok('倒數後一起開始', s[0].ph === 'running' && s[1].ph === 'running', s);
    await a.click('#b-back'); await sleep(500); s = await ss(); ok('房主回準備畫面，隊員跟著回', s[0].scr === 'lobby' && s[1].scr === 'lobby', s);
    await a.evaluate(() => __uwu.S.death); await a.click('#lobby [data-seg="death"] [data-v="stop"]'); await a.click('#b-start'); await sleep(3600); await a.evaluate(() => { const c = __uwu.S.sim.pc; c.pos.x = 30; c.prev.x = 30; }); await sleep(900); s = await ss(); ok('失敗：兩邊都看到結算', s[0].card && s[1].card, s); ok('房主沒有倒回 10 秒', (await a.$('#r-rw')) === null && (await a.$('#card .btn.primary')) !== null);
    await a.click('#r-again'); await sleep(3700); s = await ss(); ok('重打：兩邊同步', s.every((x) => x.ph === 'running' && x.scr === 'fight' && !x.card), s);
    // 四連衝重練：隊員跟著換練法、一輪打完一起接下一輪
    await a.click('#b-back'); await sleep(400); await a.click('#seg-phase [data-v=p2]'); await a.click('[data-seg="p2v"] [data-v="dash"]'); await sleep(600); ok('隊員跟著換成四連衝重練', await g.evaluate(() => __uwu.S.p2v === 'dash' && __uwu.S.sim.phase.id === 'p2d'));
    await a.click('#b-start'); await sleep(1200); const sa = (await st(a)).seed; await a.evaluate(() => __uwu.S.sim.fastForward(23.2)); await sleep(1800); s = await ss(); ok('一輪打完：兩邊一起接下一輪', s.every((x) => x.ph === 'running' && !x.card && x.seed !== sa && x.t < 3) && s[0].seed === s[1].seed, [sa, s]); ok('隊員看到自己上一輪的結果', /上一輪/.test(await g.$eval('#toast', (e) => e.textContent)));
    await a.close(); await sleep(900); s = await st(g); ok('房主離開：隊員接手成為房主、回準備畫面', (await g.evaluate(() => __uwu.N.role)) === 'host' && s.scr === 'lobby', s); await g.click('#b-start'); await sleep(400); ok('接手後可以開始', (await st(g)).scr === 'fight', await st(g));
    await g.click('#b-back'); await g.click('#l-net'); await g.click('#net-leave'); await sleep(500); ok('離開後回到單機', await g.evaluate(() => __uwu.N.role === 'off' && __uwu.S.tape !== null && __uwu.S.screen === 'lobby')); sv.kill();
  } else if (part === 'themes') {
    const p = await page(H, 720, 405);
    for (const [ph, ts] of [['p1', [40, 150]], ['p2', [12, 16.3, 118]], ['p3', [50, 140]], ['p4', [22, 130, 235]], ['p5', [7.6, 57, 100]]]) for (const t of ts) {
      const c = await p.evaluate(async ([ph, t]) => { const U = __uwu; U.toLobby(); document.querySelector(`#seg-phase [data-v="${ph}"]`).click(); U.setView('both'); U.newRun(11); await new Promise((f) => setTimeout(f, 500)); const cine = U.r3d.cine.look; U.S.sim.setPlayerAuto(true); U.S.sim.fastForward(t); U.startPause(); U.S.sim.setPlayerAuto(true); await new Promise((f) => setTimeout(f, 900)); return { cine, th: U.r3d.themeId, ph: U.S.phase, calls: U.r3d.perfInfo().calls, back: U.r3d.wall.visible && U.r3d.wmGroup.visible && !U.r3d.cine.hidden && !U.r3d.cine.infos[0].m.group.visible }; }, [ph, t]);
      ok(`${ph} ${t}s 畫面`, c.th === ph && c.ph === 'running' && c.back, c);
    }
  } else if (part === 'p4') {
    const p = await page(H, 720, 405);
    const r = await p.evaluate(async () => {
      const U = __uwu, wait = (ms) => new Promise((f) => setTimeout(f, ms)), out = {};
      document.querySelector('#seg-phase [data-v="p4"]').click(); U.setView('3d'); U.newRun(7);
      const goto = async (t) => { U.newRun(7); U.S.sim.setPlayerAuto(true); U.S.sim.fastForward(t); U.startPause(); U.S.sim.setPlayerAuto(true); await wait(700); U.startPause(); await wait(400); };
      const find = (fn) => { U.newRun(7); const s = U.S.sim; s.setPlayerAuto(true); s.stopOnDeath = false; for (let i = 0; i < 60 * 330 && s.status === 'running'; i++) { s.step(1 / 60); const t = fn(s); if (t !== undefined) return t; } return null; };
      for (const k of ['erupt', 'pillar']) { const t = find((s) => { const m = s.activeMarks().find((x) => x.type === k); return m && m.t0 + 0.2; }); await goto(t); out[k] = { t, shown: U.r3d.charObjs.some((o) => o.markers[k].visible) }; }
      const tw = find((s) => { const f = s.fx.find((x) => x.label === '大龍捲風'); return f && Math.max(s.t, f.t0) + 0.3; });
      await goto(tw); out.tornado = { t: tw, n3: U.r3d.tornados.size }; U.setView('2d'); U.startPause(); await wait(500); out.tornado.n2 = U.r2d.tornados.size;
      U.setView('3d'); out.q = {}; for (const q of ['high', 'smooth', 'normal']) { document.querySelector(`#seg-quality [data-v="${q}"]`).click(); await wait(700); out.q[q] = { gold: U.r3d.goldRing.visible, wall: U.r3d.wall.visible }; }
      return out;
    });
    ok('P4 地火點名 3D 看得到', r.erupt.shown, r.erupt); ok('P4 光柱點名 3D 看得到', r.pillar.shown, r.pillar); ok('P4 大龍捲風 3D／2D 都有龍捲', r.tornado.n3 > 0 && r.tornado.n2 > 0, r.tornado); ok('流暢畫質：關金牆、保留邊界電網', r.q.high.gold && r.q.normal.gold && !r.q.smooth.gold && r.q.smooth.wall, r.q);
  }
  ok('沒有頁面錯誤', errs.length === 0, errs.slice(0, 3)); await b.close(); console.log(part, bad ? `BAD ${bad}` : 'ALL OK', count + ' 項通過');
})().catch((e) => { console.log('CRASH', process.argv[2], e.message.split('\n').slice(0, 3).join(' ')); process.exit(1); });
