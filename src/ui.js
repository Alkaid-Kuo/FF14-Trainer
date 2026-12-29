/* UI 控制。畫面流程：準備畫面（選階段、職位、起始點）→ 戰鬥（全螢幕，Esc 開選單：暫停、倒回、改設定）→ 結算。 */
(function () {
'use strict';
const { Sim, C, ROLES, zh, PHASES, STATUS_DEF, WAYMARKS, WM_COLOR, SKILLS, LOADOUT, GCD, skillCheck, bossOf, bossList, hitboxR, meleeReach, raiseTarget, cdOf, Tape } = window.UWU;
const ART = window.UWU_ART;
const $ = (id) => document.getElementById(id);
const STEP = 1 / 60;
const PHASE_ORDER = ['p1', 'p2', 'p3', 'p4', 'p5'];  // 已完成的階段（依戰鬥順序）
const FULL_CHAIN = ['p1', 'p2', 'p3', 'p4', 'p5'];   // 完整體驗：連續挑戰的階段

const S = {
  screen: 'lobby',                             // lobby（準備畫面）／fight（戰鬥）
  pid: 'p1', mode: 'guide', party: 'multi', role: 0, view: 'both', cp: 0, speed: 1,
  phase: 'ready', hold: 0,                     // hold > 0：繼續前的倒數（此時 phase 是 paused）
  seed: 0, sim: null, tape: null,              // tape：這一局的操作紀錄（倒回用，見 tape.js）
  keys: new Set(), acc: 0, dismissed: false, p3v: 'regular',
  p2v: 'full', streak: 0,                      // P2 練法：full 整段／dash 四連衝重練；streak：重練連續站對幾輪
  ci: 0, offset: 0, chainLog: [],
  death: { solo: 'stop', net: 'continue' },   // 有人倒地時：單人預設立即重來、連線預設繼續打
  target: null, btarget: null, held: null,    // 隊友目標（復活用：點隊伍列表或角色）、Boss 目標（Tab／點擊；actor id）、按住的技能鍵
};
const deathMode = () => (netOn() ? S.death.net : S.death.solo);
let r2d = null, r3d = null;
const sfx = new window.Sfx();
const stage = $('stage');
const chain = () => (S.pid === 'full' ? FULL_CHAIN : [S.pid === 'p2' && S.p2v === 'dash' ? 'p2d' : S.pid]);
const curPid = () => chain()[S.ci];
const PH = () => PHASES[curPid()];
const fullMode = () => S.pid === 'full';
/** 場景、亂數沿用哪個階段（四連衝重練用 P2 的）。 */
const sceneOf = (pid) => PHASES[pid].scene || pid;

function randSeed() { return (Math.random() * 4294967296) >>> 0; }
const fmtTime = (t) => {
  if (t < 0) return '-0:0' + Math.ceil(-t);
  const m = Math.floor(t / 60), s = t - m * 60;
  return m + ':' + (s < 10 ? '0' : '') + s.toFixed(1);
};
const mmss = (t) => { const s = Math.max(0, Math.floor(t + 1e-6)); return Math.floor(s / 60) + ':' + String(s % 60).padStart(2, '0'); };
const phaseTag = (pid) => PHASES[pid].name.split(' ')[0];
// 時間軸：完整體驗把各階段接在一起；at＝整條時間軸上的秒數，(ci, t)＝第幾個階段的第幾秒
const chainAt = (ci) => chain().slice(0, ci).reduce((sum, pid) => sum + PHASES[pid].end, 0);
const chainLen = () => chainAt(chain().length);
function splitAt(at) {
  let ci = 0;
  while (ci < chain().length - 1 && at >= chainAt(ci + 1)) ci++;
  return { ci, t: Math.min(at - chainAt(ci), PHASES[chain()[ci]].end - 1) };
}
/** 每個階段用不同但固定的隨機種子（同一組隨機重來時結果一樣）。 */
const seedFor = (seed, pid) => (seed + Math.imul(PHASE_ORDER.indexOf(sceneOf(pid)), 0x9E3779B1)) >>> 0;

// ------------------------------------------------------------------ 準備畫面
/** 同名的分段選擇可能出現在好幾個地方（準備畫面、頂列、選單），點任何一個都一起更新。 */
const segButtons = (name) => document.querySelectorAll(`[data-seg="${name}"] button`);
function seg(name, cb) {
  segButtons(name).forEach((b) => b.addEventListener('click', () => { setSeg(name, b.dataset.v); cb(b.dataset.v); }));
}
function setSeg(name, v) { segButtons(name).forEach((x) => { const on = x.dataset.v === String(v); x.classList.toggle('on', on); x.setAttribute('aria-pressed', on); }); }

/** 起始點清單：完整體驗時把各階段的檢查點串起來。 */
function cpList() {
  const out = [];
  chain().forEach((pid, ci) => PHASES[pid].checkpoints.forEach((c) => {
    out.push({ ci, t: c.t, at: chainAt(ci) + c.t, name: c.name, label: (fullMode() ? phaseTag(pid) + ' ' : '') + mmss(c.t) + ' ' + c.name });
  }));
  return out;
}
/** 起始點：時間軸上的圓點。 */
function rebuildCp() {
  const cp = $('cp'), len = chainLen();
  cp.innerHTML = '<i class="on2"></i>';
  cp.classList.toggle('full', fullMode());
  for (let ci = 1; ci < chain().length; ci++) { const d = document.createElement('span'); d.style.left = (chainAt(ci) / len * 100) + '%'; cp.appendChild(d); }
  cpList().forEach((c, i) => {
    const b = document.createElement('button');
    b.style.left = (c.at / len * 100) + '%'; b.title = c.label; b.dataset.cp = i; b.setAttribute('role', 'radio'); b.setAttribute('aria-label', c.label);
    b.addEventListener('click', () => { S.cp = i; newRun(S.seed); });
    b.addEventListener('pointerenter', () => { $('cp-name').textContent = c.label; });
    b.addEventListener('pointerleave', () => { $('cp-name').textContent = cpList()[S.cp].label; });
    cp.appendChild(b);
  });
  $('tk-cps').innerHTML = (fullMode() ? chain().map((_, ci) => chainAt(ci)) : cpList().map((c) => c.at)).map((at) => `<i style="left:${at / len * 100}%"></i>`).join('');
  $('tend').textContent = mmss(len);
}

function buildLobby() {
  ART.fill(document);
  for (const box of [$('roles'), $('m-roles')]) ROLES.forEach((r) => {
    const b = document.createElement('button');
    b.className = 'role'; b.innerHTML = `${ART.role(r.slot)}${r.key}<small></small>`; b.style.setProperty('--rc', r.color); b.style.setProperty('--ink2', r.ink); b.title = r.name; b.dataset.slot = r.slot;
    b.addEventListener('click', () => (box.id === 'roles' ? pickRole(r.slot) : menuRole(r.slot)));
    box.appendChild(b);
  });
  const pf = loadSetting(PREF_STORE, { pid: 'p1', role: 0, view: 'both', mode: 'guide', party: 'multi' });
  if (PHASES[pf.pid] || pf.pid === 'full') S.pid = pf.pid;
  if (ROLES[pf.role]) S.role = pf.role;
  if (['2d', '3d', 'both'].includes(pf.view)) S.view = pf.view;
  if (!r3d) S.view = '2d';
  S.mode = pf.mode === 'sim' ? 'sim' : 'guide'; S.party = pf.party === 'solo' ? 'solo' : 'multi';
  rebuildCp();

  seg('phase', (v) => { S.pid = v; S.cp = 0; rebuildCp(); newRun(S.seed); savePrefs(); });
  seg('mode', (v) => { S.mode = v; syncUi(); savePrefs(); });       // 隨時可切換，不用重開
  seg('party', (v) => { S.party = v; syncUi(); savePrefs(); });
  seg('view', (v) => setView(v));
  seg('speed', (v) => { S.speed = +v; });
  const p3v = loadSetting(P3V_STORE, { v: 'regular' });
  S.p3v = p3v.v === 'suicide' ? 'suicide' : 'regular';
  seg('p3v', (v) => { S.p3v = v; saveSetting(P3V_STORE, { v }); newRun(S.seed); });
  const p2v = loadSetting(P2V_STORE, { v: 'full' });
  S.p2v = p2v.v === 'dash' ? 'dash' : 'full'; rebuildCp();
  seg('p2v', (v) => { S.p2v = v; S.cp = 0; saveSetting(P2V_STORE, { v }); rebuildCp(); newRun(S.seed); });
  const dm = loadSetting(DEATH_STORE, S.death);
  S.death = { solo: dm.solo === 'continue' ? 'continue' : 'stop', net: dm.net === 'stop' ? 'stop' : 'continue' };
  seg('death', (v) => {
    S.death[netOn() ? 'net' : 'solo'] = v; saveSetting(DEATH_STORE, S.death);
    // 打到一半切換：直接套用到這一局；還沒開始就重新建立
    if (fighting()) { if (S.tape) S.tape.op('death', v); S.sim.keepGoing = v === 'continue'; S.sim.stopOnDeath = v !== 'continue'; syncUi(); }
    else if (S.phase === 'ready') newRun(S.seed); else syncUi();
    if (isHost()) sendCfg();
  });
  const on = (id, fn) => $(id).addEventListener('click', fn);
  on('b-start', startFight); on('l-demo', () => startFight(true)); on('l-resume', resumeFight);
  on('b-new', () => { newRun(randSeed()); toast('已換一組隨機'); });
  on('l-net', () => openDlg('net')); on('l-set', () => openDlg('set')); on('l-help', () => openDlg('help'));
  on('b-back', toLobby); on('b-pause', startPause); on('b-restart', () => restart(S.seed)); on('b-demo', toggleDemo); on('b-menu', openMenu);
  on('b-mute', () => { $('mute').checked = !$('mute').checked; $('mute').dispatchEvent(new Event('change')); });
  $('track').addEventListener('click', (e) => { const r = $('track').getBoundingClientRect(); openMenu(); if (menu.open && !netOn()) menuGo((e.clientX - r.left) / r.width * chainLen()); });
  on('b-giveup', giveUp); on('raise', acceptRaise);
}
function savePrefs() { saveSetting(PREF_STORE, { pid: S.pid, role: S.role, view: S.view, mode: S.mode, party: S.party }); }

const PREF_STORE = 'uwu-trainer-prefs';
const P2V_STORE = 'uwu-trainer-p2v';
const P3V_STORE = 'uwu-trainer-p3v';
const DEATH_STORE = 'uwu-trainer-death';
// 3D 鏡頭限制：預設為 FF14 近似值，可調整並存在瀏覽器
const CAM_DEFAULT = { maxDist: 20, fov: 45, maxPitchDeg: 80 };
const CAM_STORE = 'uwu-trainer-cam';
function loadSetting(key, def) {
  try {
    const o = JSON.parse(localStorage.getItem(key));
    if (o && Object.keys(def).every((k) => typeof o[k] === typeof def[k])) return o;
  } catch (_) { /* 無法讀取就用預設 */ }
  return Object.assign({}, def);
}
function saveSetting(key, o) { try { localStorage.setItem(key, JSON.stringify(o)); } catch (_) { /* 存不了也沒關係 */ } }
function buildCamSettings() {
  if (!r3d) { $('camset').style.display = 'none'; return; }
  const cur = loadSetting(CAM_STORE, CAM_DEFAULT);
  const rows = [['cam-dist', 'maxDist', ' yalm'], ['cam-fov', 'fov', '°'], ['cam-pitch', 'maxPitchDeg', '°']];
  const apply = () => {
    rows.forEach(([id, key, unit]) => { cur[key] = +$(id).value; $('o-' + id).textContent = cur[key] + unit; });
    r3d.setLimits(cur);
    saveSetting(CAM_STORE, cur);
  };
  rows.forEach(([id, key]) => { $(id).value = cur[key]; $(id).addEventListener('input', apply); });
  $('cam-reset').addEventListener('click', (e) => {
    rows.forEach(([id, key]) => { $(id).value = CAM_DEFAULT[key]; });
    apply();
  });
  apply();
}
// 畫質（3D）：高／標準／流暢
const QUALITY_STORE = 'uwu-trainer-quality';
function buildQualitySetting() {
  if (!r3d) { $('qualsec').style.display = 'none'; return; }
  const cur = loadSetting(QUALITY_STORE, { q: 'normal' });
  const apply = (q) => { cur.q = q; setSeg('quality', q); r3d.setQuality(q); saveSetting(QUALITY_STORE, cur); };
  seg('quality', apply);
  $('perf-copy').addEventListener('click', (e) => {
    const text = perfText();
    navigator.clipboard.writeText(text).then(() => toast('效能資訊已複製，貼給隊友或開發者即可'), () => toast('無法存取剪貼簿：請直接截圖設定裡的效能資訊'));
  });
  apply(cur.q);
}
// 音效設定
const AUDIO_DEFAULT = { vol: 60, muted: false };
const AUDIO_STORE = 'uwu-trainer-audio';
function buildAudioSettings() {
  const cur = loadSetting(AUDIO_STORE, AUDIO_DEFAULT);
  const apply = () => {
    cur.vol = +$('vol').value; cur.muted = $('mute').checked;
    $('o-vol').textContent = cur.muted ? '靜音' : cur.vol + '%';
    sfx.setVolume(cur.vol / 100, cur.muted);
    const quiet = cur.muted || cur.vol === 0;
    $('b-mute').innerHTML = ART.glyph(quiet ? 'mute' : 'snd'); $('b-mute').classList.toggle('on', quiet); $('b-mute').title = quiet ? '取消靜音' : '靜音';
    saveSetting(AUDIO_STORE, cur);
  };
  $('vol').value = cur.vol; $('mute').checked = cur.muted;
  $('vol').addEventListener('input', apply);
  $('mute').addEventListener('change', apply);
  apply();
  $('b-test-sfx').addEventListener('click', () => { sfx.unlock(); setTimeout(() => sfx.play('markMe'), 30); });
}

// 場地標點：五個階段共用一組，換階段不會變；沒自訂過就用攻略預設，自訂過就存在瀏覽器
const WM_KEYS = ['A', 'B', 'C', 'D', '1', '2', '3', '4'];
const WM_STORE = 'uwu-trainer-waymarks';
const wm = { list: [], ver: 0, tool: null };   // tool：要放的標點、'del'（移除）或 null
/** 攻略預設標點：A～D、1～4。 */
const wmDefault = () => WAYMARKS.map((w) => ({ k: w.k, x: w.x, z: w.z }));
/** 存過的自訂標點；沒存過回傳 null。 */
function loadWaymarks() {
  let o = null;
  try { o = JSON.parse(localStorage.getItem(WM_STORE)); } catch (_) { /* 讀不到就用預設 */ }
  if (!o || typeof o !== 'object') return null;
  return WM_KEYS.filter((k) => Array.isArray(o[k]) && o[k].length === 2 && o[k].every(Number.isFinite)).map((k) => ({ k, x: o[k][0], z: o[k][1] }));
}
/** 改標點並告訴全隊。custom：自訂（存起來）；否則回到攻略預設（清掉存檔）。 */
function setWaymarks(list, custom) {
  applyWaymarks(list);
  if (custom) { const o = {}; for (const w of list) o[w.k] = [w.x, w.z]; saveSetting(WM_STORE, o); }
  else { try { localStorage.removeItem(WM_STORE); } catch (_) { /* 存不了也沒關係 */ } }
  if (netOn() && N.link) N.link.send({ t: 'wm', to: 'all', list });   // 標點全隊共用
}
function applyWaymarks(list) { wm.list = list; wm.ver++; }
function setWmTool(t) {
  wm.tool = t;
  document.querySelectorAll('.wmrow button').forEach((b) => b.classList.toggle('on', b.dataset.wm === t));
  stage.classList.toggle('placing', !!t);
  $('wmhint').textContent = !t ? '' : t === 'del' ? '點場上的標點移除，Esc 或右鍵結束' : `點場地放置 ${t}，Esc 或右鍵取消`;
}
/** 在場地座標 p 放置目前選的標點（或移除最近的標點）。點到場外不處理。 */
function useWmTool(p) {
  const r = Math.hypot(p.x, p.z), lim = C.ARENA_R - 0.5;
  if (r > C.ARENA_R + 1) return;
  const q = r > lim ? { x: p.x * lim / r, z: p.z * lim / r } : p;
  if (wm.tool === 'del') {      // 移除模式保持開著，可以連續移除
    let best = null, bd = 3;
    for (const w of wm.list) { const d = Math.hypot(w.x - q.x, w.z - q.z); if (d < bd) { bd = d; best = w; } }
    if (best) setWaymarks(wm.list.filter((w) => w !== best), true);
    return;
  }
  const k = wm.tool;
  setWaymarks(wm.list.filter((w) => w.k !== k).concat([{ k, x: Math.round(q.x * 100) / 100, z: Math.round(q.z * 100) / 100 }]), true);
  setWmTool(null);
}
function openWaymarks(on) { $('wmbar').classList.toggle('open', on); $('wm-open').classList.toggle('on', on); $('wm-open').setAttribute('aria-expanded', on); if (!on) setWmTool(null); }
function buildWaymarks() {
  const row = $('wmbar').querySelector('.wmrow');
  for (const k of WM_KEYS.concat(['del'])) {
    const b = document.createElement('button');
    b.dataset.wm = k;
    if (k === 'del') { b.textContent = '✕'; b.title = '移除標點：選這個再點地圖上的標點'; }
    else { b.textContent = k; b.className = /\d/.test(k) ? 'num' : 'let'; b.style.setProperty('--c', WM_COLOR[k]); b.title = `放置 ${k}：選這個再點地圖`; }
    b.addEventListener('click', () => { setWmTool(wm.tool === k ? null : k); });
    row.appendChild(b);
  }
  $('wm-open').addEventListener('click', () => openWaymarks(!$('wmbar').classList.contains('open')));
  $('wm-reset').addEventListener('click', () => { setWmTool(null); setWaymarks(wmDefault(), false); });
  $('wm-clear').addEventListener('click', () => { setWmTool(null); setWaymarks([], true); });
  const saved = loadWaymarks();
  applyWaymarks(saved || wmDefault());
}

const HERO = { p1: 'Garuda', p2: 'Ifrit', p3: 'Titan', p4: 'Ultima Weapon', p5: 'Primal Roulette', full: 'Phase 1 - 5' };
/** 把目前的狀態反映到所有介面（準備畫面、頂列、選單）。 */
function syncUi() {
  if (isGuest()) S.screen = !N.mirror || S.phase === 'ready' ? 'lobby' : 'fight';   // 隊員的畫面跟著房主
  const was = stage.dataset.screen, name = PH().name.split(' ');
  stage.dataset.screen = S.screen; stage.dataset.view = S.view; stage.dataset.phase = S.phase; stage.dataset.assist = S.mode === 'guide' ? '1' : '0';
  stage.classList.toggle('can-giveup', S.sim !== null && S.sim.keepGoing && !isGuest() && fighting());
  if (was !== S.screen) { if (S.screen === 'lobby') closeMenu(true); resizeAll(); }
  setSeg('phase', S.pid); setSeg('mode', S.mode); setSeg('party', S.party); setSeg('view', S.view); setSeg('speed', S.speed); setSeg('death', deathMode()); setSeg('p3v', S.p3v); setSeg('p2v', S.p2v);
  document.querySelectorAll('.role').forEach((b) => { const on = +b.dataset.slot === S.role; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); });
  document.title = '絕神兵練習器・' + (fullMode() ? '完整體驗' : PH().name);

  // 準備畫面
  $('lobby').classList.toggle('p2', S.pid === 'p2'); $('lobby').classList.toggle('p3', S.pid === 'p3' || fullMode());
  $('hero-no').textContent = fullMode() ? '' : name[0]; $('hero-nm').textContent = fullMode() ? '完整體驗' : name[1]; $('hero-en').textContent = HERO[S.pid];
  const pid0 = chain()[cpList()[S.cp].ci], rd = PHASES[pid0].roleDescFor ? PHASES[pid0].roleDescFor(S.p3v) : PHASES[pid0].roleDesc;
  $('roledesc').textContent = (fullMode() ? phaseTag(pid0) + '：' : '') + rd[S.role];
  const cps = cpList();
  document.querySelectorAll('#cp button').forEach((b) => { const on = +b.dataset.cp === S.cp; b.classList.toggle('on', on); b.setAttribute('aria-checked', on); });
  $('cp').querySelector('.on2').style.width = `calc(${cps[S.cp].at / chainLen() * 100}% + 10px)`;
  $('cp-name').textContent = cps[S.cp].label;
  $('seedline').textContent = '隨機組 ' + S.seed;
  const lock = isGuest(), wait = lock || N.role === 'pending';
  $('b-start').disabled = wait;
  $('b-start').innerHTML = wait ? `<b>${N.role === 'pending' ? '連線中…' : N.spectate ? '觀戰中，等待房主開始' : '等待房主開始'}</b>` : '<b>開始</b><small>Space</small>';
  $('l-demo').style.display = netOn() ? 'none' : ''; $('b-new').disabled = lock;
  $('l-resume').classList.toggle('show', S.screen === 'lobby' && fighting() && !lock);
  if (fighting()) $('l-resume').querySelector('span').textContent = `繼續剛才的 ${mmss(S.offset + S.sim.t)}`;
  document.querySelectorAll('[data-seg="phase"] button, [data-seg="p3v"] button, [data-seg="p2v"] button, [data-seg="death"] button, #cp button').forEach((b) => { b.disabled = lock; });
  $('l-net').querySelector('span').textContent = N.role === 'host' || N.role === 'guest' ? `房號 ${N.room}（${N.members.length} 人）` : '和朋友連線';

  // 頂列
  $('ttl').textContent = PH().name;
  const paused = S.phase !== 'running', demo = S.sim !== null && S.sim.pc.auto;
  $('b-pause').innerHTML = ART.glyph(paused ? 'play' : 'pause');
  for (const id of ['b-back', 'b-pause', 'b-restart']) $(id).disabled = lock;
  $('b-demo').classList.toggle('on', demo); $('b-demo').title = demo ? '目前由 AI 代打，點一下接手（P）' : '由 AI 代打（P）'; $('b-demo').querySelector('span').textContent = demo ? 'AI 代打中' : 'AI 代打';
  $('charge').style.display = PH().maxCharges ? '' : 'none';   // P4、P5 沒有覺醒充能，改顯示以太槽
  $('aether').style.display = PH().aether ? '' : 'none';
  syncMenu();
}

function setView(v) {
  S.view = r3d ? v : '2d';
  syncUi(); savePrefs();
  resizeAll();   // 要馬上量：畫布大小跟著視角變，下一格就會用到
}
function resizeAll() { if (r2d) r2d.resize(); if (r3d) r3d.resize(); if (menu.open) menu.sheet = $('menu').querySelector('.sheet').offsetHeight; }

// ------------------------------------------------------------------ 視窗（連線、設定、說明）
const DLG = { net: '連線', set: '設定', help: '操作與規則', src: '資料來源與限制' };
function openDlg(tab) {
  $('dlg').classList.add('show'); $('dlg-t').textContent = DLG[tab];
  document.querySelectorAll('#dlg [data-tab]').forEach((b) => b.classList.toggle('on', b.dataset.tab === tab));
  document.querySelectorAll('#dlg [data-pane]').forEach((x) => x.classList.toggle('on', x.dataset.pane === tab));
  $('dlg').querySelector('.body').scrollTop = 0;
}
const dlgOpen = () => $('dlg').classList.contains('show');
function closeDlg() { $('dlg').classList.remove('show'); if (document.activeElement) document.activeElement.blur(); }
function buildDlg() {
  document.querySelectorAll('#dlg [data-tab]').forEach((b) => b.addEventListener('click', () => openDlg(b.dataset.tab)));
  $('dlg-x').addEventListener('click', closeDlg);
  $('dlg').addEventListener('pointerdown', (e) => { if (e.target === $('dlg')) closeDlg(); });
}

// ------------------------------------------------------------------ 連線（房間、房主／隊員）
const NET = window.UWU_NET;
const NET_STORE = 'uwu-trainer-net';
const ROOM_CHARS = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
/** role：off（單機）／pending（連線中）／host（房主：跑模擬並廣播）／guest（隊員：顯示房主的狀態，自己的角色在本機移動）。 */
const N = {
  role: 'off', link: null, me: null, host: null, members: [], roles: {}, room: '', cfg: null,
  rep: null, ep: 0, lastSim: null, lastSend: 0, lastMe: 0, sentMe: '',
  mirror: null, spectate: false, acc: 0, kb: null, kbSeq: 0, drift: 0,
};
const isHost = () => N.role === 'host';
const isGuest = () => N.role === 'guest';
const netOn = () => N.role !== 'off';
const escapeHtml = (t) => String(t).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const memberName = (id) => { const m = N.members.find((x) => x.id === id); return m ? m.name : '？'; };
const slotOwner = (slot) => Object.keys(N.roles).find((id) => N.roles[id] === slot);
const remoteSlots = () => Object.keys(N.roles).filter((id) => id !== N.me).map((id) => N.roles[id]);
let toastTimer = 0;
function toast(text) { const el = $('toast'); el.textContent = text; el.classList.add('show'); clearTimeout(toastTimer); toastTimer = setTimeout(() => el.classList.remove('show'), 2600); }
function hostOk() { if (isGuest()) { toast('只有房主可以控制開始、暫停與設定'); return false; } return true; }
const served = () => location.protocol === 'http:' || location.protocol === 'https:';
/** WebSocket 位址：用網址開練習器時就是同一個網站；單機檔要填部署後的網址。 */
function serverBase() {
  if (served()) return (location.protocol === 'https:' ? 'wss://' : 'ws://') + location.host + '/ws';
  const v = ($('net-srv').value || '').trim().replace(/\/+$/, '').replace(/\/ws$/, '');
  if (!v) return null;
  return v.replace(/^http/, 'ws').replace(/^(?!wss?:\/\/)/, 'wss://') + '/ws';
}

function netConnect(room) {
  const base = serverBase();
  if (!base) { $('net-msg').textContent = '請先填伺服器網址（部署到 Cloudflare 後拿到的網址）。'; return; }
  const name = ($('net-name').value || '').trim().slice(0, 16) || '玩家';
  saveSetting(NET_STORE, { name, server: $('net-srv').value || '' });
  if (N.link) netLeave(true);
  N.room = room; N.role = 'pending'; N.ep = 0;
  $('net-msg').textContent = '';
  N.link = new NET.Link(`${base}?room=${room}&name=${encodeURIComponent(name)}`, onNetMessage, onNetClose);
  syncNet();
}
function netLeave(silent) {
  if (N.link) N.link.close();
  Object.assign(N, { role: 'off', link: null, me: null, host: null, members: [], roles: {}, room: '', cfg: null, rep: null, mirror: null, lastSim: null, spectate: false, hostAway: false });
  $('hostaway').classList.remove('show');
  if (S.sim) { S.screen = 'lobby'; newRun(S.seed); }   // 回到單機：重新建立自己的模擬
  if (!silent) syncNet();
  buildParty(); syncUi(); syncNet();
}
function onNetClose(e) {
  const why = e.code === 4001 ? '房間已滿（最多 10 人）' : N.role === 'pending' ? '連不上伺服器（網址或網路有問題）' : '連線中斷';
  netLeave(true);
  $('net-msg').textContent = why + '，已回到單機。';
}
function onNetMessage(m) {
  if (m.t === 'welcome') { N.me = m.id; return; }
  if (m.t === 'roomfull') { $('net-msg').textContent = '房間已滿（最多 10 人）。'; return; }
  if (m.t === 'roster') { onRoster(m); return; }
  if (m.t === 'wm') { applyWaymarks(m.list); return; }
  if (isHost()) hostMessage(m);
  else if (isGuest()) guestMessage(m);
}
function onRoster(m) {
  const prevHost = N.host;
  N.members = m.members; N.host = m.host;
  if (m.host === N.me && !isHost()) becomeHost();
  else if (m.host !== N.me && !isGuest()) becomeGuest();
  else if (isHost()) hostRosterChanged();
  if (prevHost && prevHost !== m.host) { toast(`房主改為 ${memberName(m.host)}`); N.hostAway = false; $('hostaway').classList.remove('show'); }
  buildParty(); syncNet(); syncUi();
}

// ---------------- 房主
function becomeHost() {
  const fromGuest = isGuest(), mir = N.mirror;
  N.role = 'host'; N.rep = new NET.Replicator(); N.mirror = null; N.lastSim = null;
  if (fromGuest && N.cfg) {
    // 接手房主：沿用原本的設定，從目前時間附近的檢查點重新開始
    S.pid = N.cfg.pid; S.p3v = N.cfg.p3v; S.p2v = N.cfg.p2v; S.seed = N.cfg.seed;
    rebuildCp();
    const t = mir ? mir.t : 0, ci = N.cfg.ci;
    let best = 0;
    cpList().forEach((c, i) => { if (c.ci < ci || (c.ci === ci && c.t <= t)) best = i; });
    S.cp = best;
    N.roles = Object.assign({}, N.cfg.roles);
  } else N.roles = {};
  if (S.role === undefined || Object.keys(N.roles).some((id) => id !== N.me && N.roles[id] === S.role)) S.role = [0, 1, 2, 3, 4, 5, 6, 7].find((k) => !Object.values(N.roles).includes(k));
  N.roles[N.me] = S.role;
  for (const id of Object.keys(N.roles)) if (!N.members.some((x) => x.id === id)) delete N.roles[id];
  assignNewMembers();
  S.screen = 'lobby';
  newRun(S.seed);
  toast(fromGuest ? '你現在是房主：按開始，從最近的起始點重新打' : '房間已建立：把房號給隊友');
}
function becomeGuest() {
  const fresh = N.role === 'pending';
  N.role = 'guest'; N.rep = null; N.mirror = null; N.lastSim = null;
  S.phase = 'ready'; S.dismissed = false;
  $('overlay').classList.remove('show');
  if (fresh) N.link.send({ t: 'role', slot: S.role, join: true });   // 進房時想要的職位（自己畫面上選的）
}
/** 新進房的人：分配第一個沒人用的職位（8 個都有人就觀戰）。 */
function assignNewMembers() {
  const fresh = [];
  for (const m of N.members) {
    if (N.roles[m.id] !== undefined) continue;
    const used = new Set(Object.values(N.roles));
    const slot = [0, 1, 2, 3, 4, 5, 6, 7].find((k) => !used.has(k));
    if (slot === undefined) continue;
    N.roles[m.id] = slot; fresh.push(m.id);
    if (S.sim && isHost()) { S.sim.humans.add(slot); S.sim.setRemoteAuto(slot, false); }
  }
  return fresh;
}
function hostRosterChanged() {
  const ids = new Set(N.members.map((m) => m.id));
  let changed = false;
  for (const id of Object.keys(N.roles)) {
    if (ids.has(id)) continue;
    const slot = N.roles[id]; delete N.roles[id]; changed = true;
    S.sim.setRemoteAuto(slot, true);   // 離開的人改由 AI
    toast(`${ROLES[slot].key} 的玩家離開，改由 AI 操作`);
  }
  const fresh = assignNewMembers();
  if (!fresh.length && !changed) return;
  sendCfg();
  if (fresh.length) { sendTick(); for (const id of fresh) sendFull(id); }
}
const cfgMsg = () => ({ t: 'cfg', pid: S.pid, ci: S.ci, cp: S.cp, seed: S.seed, p3v: S.p3v, p2v: S.p2v, death: deathMode(), roles: N.roles, wm: wm.list });
function sendCfg() { N.link.send(cfgMsg()); }
function sendFull(to) {
  const m = { t: 'full', ep: N.ep, ph: S.phase, hold: Math.ceil(S.hold), off: S.offset, pid: curPid(), ci: S.ci, variant: S.sim.variant, cfg: cfgMsg(), snap: N.rep.snapshot(S.sim, true) };
  if (to) m.to = to;
  N.link.send(m);
}
function sendTick() {
  if (!N.rep || !S.sim || N.lastSim !== S.sim) return;
  N.link.send({ t: 'tk', ep: N.ep, ph: S.phase, hold: Math.ceil(S.hold), off: S.offset, snap: N.rep.snapshot(S.sim, false) });
  N.lastSend = performance.now();
}
function netHostTick(now) {
  if (N.me === null) return;
  if (S.sim !== N.lastSim) { N.lastSim = S.sim; N.ep++; sendCfg(); sendFull(); N.lastSend = now; return; }   // 新的一局／下一階段
  if (now - N.lastSend >= (S.phase === 'running' ? 50 : 250)) sendTick();
}
function sendEnd(r) {
  const recs = {};
  for (const slot of S.sim.humans) recs[slot] = S.chainLog.map((x) => x[slot]).filter(Boolean).concat([phaseRecord(S.sim, slot)]);
  sendTick();
  N.link.send({ t: 'end', ep: N.ep, ok: r.ok, full: r.full, total: r.total, phaseName: r.phaseName, pid: r.pid, fail: r.fail, recs });
}
function hostMessage(m) {
  const slot = N.roles[m.from];
  if (m.t === 'me') { if (slot !== undefined && S.sim.chars[slot].remote) S.sim.setRemote(slot, m.x, m.z, m.r); return; }
  if (m.t === 'act') {
    if (slot === undefined) return;
    if (m.a === 'raise' && S.phase === 'running') S.sim.acceptRaise(slot);
    if (m.a === 'skill' && S.phase === 'running' && SKILLS[m.id]) {
      const c = S.sim.chars[slot];
      if (c.remote && m.x !== undefined) c.net = { x: m.x, z: m.z, rot: m.r };   // 按技能時的位置（不算移動）
      S.sim.useSkill(slot, m.id, m.tg, m.bt);
    }
    if (m.a === 'auto') S.sim.setRemoteAuto(slot, !!m.on);
    return;
  }
  if (m.t === 'role') {
    const err = assignRole(m.from, m.slot, !!m.join);
    if (err) N.link.send({ t: 'deny', to: m.from, msg: err });
  }
}
const fighting = () => S.phase === 'running' || S.phase === 'paused';
/** 房主：把職位 want 給成員 id。有人用就跟他互換；戰鬥中不能換。
    join：進房時帶來的想要職位（有人用就維持系統分配，不搶別人的）。回傳要告訴對方的訊息，成功為 null。 */
function assignRole(id, want, join) {
  const owner = slotOwner(want), cur = N.roles[id];
  if (owner === id) return null;
  const now = cur === undefined ? '先觀戰' : `先分配到 ${ROLES[cur].key}`;
  if (fighting()) return join ? `戰鬥進行中：${now}，結束後可以點職位換` : '戰鬥中不能換職位（結束、放棄或重來後再換）';
  if (owner) {
    if (join) return `${ROLES[want].key} 已經是 ${memberName(owner)} 的職位：${now}（可以點他的職位跟他互換）`;
    if (cur === undefined) return `${ROLES[want].key} 已經是 ${memberName(owner)} 的職位（觀戰中不能互換）`;
    N.roles[owner] = cur;   // 互換
    const msg = `${memberName(id)} 跟你交換職位：你現在是 ${ROLES[cur].name}`;
    if (owner === N.me) toast(msg); else N.link.send({ t: 'deny', to: owner, msg });
  }
  N.roles[id] = want;
  S.role = N.roles[N.me];
  newRun(S.seed);   // 重開這一局；下一次房主更新會把新的分配與狀態送給所有人
  syncNet();
  return null;
}
function pickRole(slot) {
  if (isGuest()) {
    if (slot === S.role && !N.spectate) return;
    if (fighting()) { toast('戰鬥中不能換職位（結束、放棄或重來後再換）'); return; }
    N.link.send({ t: 'role', slot });
    return;
  }
  if (isHost()) { const err = assignRole(N.me, slot, false); if (err) toast(err); return; }
  S.role = slot; savePrefs(); newRun(S.seed);
}

// ---------------- 隊員
function guestMessage(m) {
  if (m.t === 'cfg') applyCfg(m);
  else if (m.t === 'full') { applyCfg(m.cfg); loadMirror(m); }
  else if (m.t === 'tk') { if (N.mirror && m.ep === N.ep) { N.mirror.apply(m.snap, m.ph === 'running'); S.offset = m.off; S.hold = m.hold; if (m.ph !== S.phase && !(S.phase === 'ended' && m.ph !== 'ready' && m.ph !== 'running')) { S.phase = m.ph; syncUi(); } } }
  else if (m.t === 'end') { if (m.ep === N.ep) guestResult(m); }
  else if (m.t === 'deny') toast(m.msg);
  else if (m.t === 'away') { N.hostAway = !!m.on; $('hostaway').classList.toggle('show', N.hostAway); }
}
function applyCfg(c) {
  N.cfg = c; N.roles = c.roles;
  const mine = N.roles[N.me];
  const roleChanged = mine !== undefined && mine !== S.role;
  S.pid = c.pid; S.ci = c.ci; S.cp = c.cp; S.seed = c.seed; S.p3v = c.p3v; S.p2v = c.p2v; S.death.net = c.death;
  if (mine !== undefined) S.role = mine;
  if (JSON.stringify(c.wm) !== JSON.stringify(wm.list)) applyWaymarks(c.wm);
  rebuildCp();
  if (roleChanged) buildParty();
  syncUi(); syncNet(); buildParty();
}
function loadMirror(m) {
  N.ep = m.ep;
  const mine = N.roles[N.me];
  N.spectate = mine === undefined;
  N.mirror = new NET.Mirror(m.pid, m.variant, N.spectate ? 0 : mine, m.snap);
  N.mirror.spectator = N.spectate;
  S.sim = N.mirror; S.offset = m.off; S.ci = m.ci; S.phase = m.ph; S.hold = m.hold; S.dismissed = false; S.btarget = null;
  N.acc = 0; N.kb = null; N.kbSeq = 0; N.drift = 0; N.sentMe = '';
  snapMe();
  $('overlay').classList.remove('show');
  audioReset(); buildParty(); syncUi();
}
/** 自己的角色直接放到房主那邊的位置（新的一局、復活、位置差太多時）。 */
function snapMe() {
  const me = N.mirror.pc;
  me.pos.x = me.prev.x = me.host.x; me.pos.z = me.prev.z = me.host.z; me.rot = me.prevRot = me.host.rot;
}
function guestTick(now, dt) {
  const mir = N.mirror;
  if (!mir) return;
  mir.frame(now, dt);
  const me = mir.pc;
  if (mir.teleport || mir.statuses.some((x) => x.slot === me.slot && x.id === 'lifted')) { mir.teleport = false; snapMe(); }   // 復活、狂暴時被抓走：照房主的位置
  const mine = !N.spectate && me.alive && !me.auto;
  if (!mine || S.phase !== 'running') { N.acc = 0; if (mine) { me.prev.x = me.pos.x; me.prev.z = me.pos.z; me.walk = 0; } return; }
  N.acc = Math.min(0.25, N.acc + dt);
  while (N.acc >= STEP) {
    me.prev.x = me.pos.x; me.prev.z = me.pos.z; me.prevRot = me.rot;
    const x0 = me.pos.x, z0 = me.pos.z;
    // 擊退：照房主給的方向與總距離，在剩下的時間內補完（訊息有延遲）
    if (me.kb && me.kb.seq !== N.kbSeq) {
      N.kbSeq = me.kb.seq;
      const total = me.kb.until - me.kb.t0, remain = Math.max(0.25, me.kb.until - mir.t);
      N.kb = { vx: me.kb.vx * total / remain, vz: me.kb.vz * total / remain, left: remain };
    }
    if (N.kb && N.kb.left > 0) { me.pos.x += N.kb.vx * STEP; me.pos.z += N.kb.vz * STEP; N.kb.left -= STEP; }
    else if (mir.t >= me.stunUntil) {
      const inp = readInput(), l = Math.hypot(inp.x, inp.z);
      const v = C.SPEED * (mir.statuses.some((x) => x.slot === me.slot && x.id === 'sprint' && (x.t1 === null || mir.t <= x.t1)) ? 1.3 : 1);   // 衝刺
      if (l > 0.01) { me.pos.x += inp.x * v * STEP; me.pos.z += inp.z * v * STEP; me.rot = Math.atan2(inp.x, inp.z); }
    }
    me.walk = Math.hypot(me.pos.x - x0, me.pos.z - z0) / STEP;
    N.acc -= STEP;
  }
  // 跟房主那邊差太多（例如房主快轉）就直接對齊
  N.drift = Math.hypot(me.pos.x - me.host.x, me.pos.z - me.host.z) > 10 ? N.drift + dt : 0;
  if (N.drift > 1.5) { snapMe(); N.drift = 0; }
  // 位置有變才送，最多每秒 15 次（免費方案的請求額度主要花在這裡）
  if (now - N.lastMe >= 66) {
    const m = { t: 'me', x: Math.round(me.pos.x * 100) / 100, z: Math.round(me.pos.z * 100) / 100, r: Math.round(me.rot * 1000) / 1000 };
    const key = m.x + ',' + m.z + ',' + m.r;
    if (key !== N.sentMe) { N.link.send(m); N.sentMe = key; N.lastMe = now; }
  }
}
function guestResult(m) {
  S.phase = 'ended'; S.dismissed = false; syncUi();
  sfx.play(m.ok ? 'clear' : 'fail');
  const slot = N.roles[N.me];
  let h = slot === undefined ? `<div class="hdr ${m.ok ? 'ok' : 'bad'}"><h2>${m.ok ? '通過' : '失敗'}</h2></div>` : resultHtml(Object.assign({}, m, { recs: m.recs[slot] || [] }), slot);
  showCard(h, '<button class="btn big" id="r-close">看場景</button><span class="note">等待房主開始下一局</span>');
}

// ---------------- 連線面板
function buildNet() {
  const st = loadSetting(NET_STORE, { name: '', server: '' });
  $('net-name').value = st.name; $('net-srv').value = st.server;
  $('net-srv-row').style.display = served() ? 'none' : '';
  const q = new URLSearchParams(location.search).get('room');
  if (q) { $('net-room').value = q.toUpperCase().slice(0, 4); openDlg('net'); }
  $('net-create').addEventListener('click', (e) => {
    let c = ''; for (let i = 0; i < 4; i++) c += ROOM_CHARS[Math.floor(Math.random() * ROOM_CHARS.length)];
    netConnect(c);
  });
  $('net-join').addEventListener('click', (e) => {
    const c = ($('net-room').value || '').trim().toUpperCase();
    if (!/^[A-Z0-9]{4}$/.test(c)) { $('net-msg').textContent = '房號是 4 個英數字。'; return; }
    netConnect(c);
  });
  $('net-leave').addEventListener('click', () => netLeave());
  $('net-copy').addEventListener('click', (e) => {
    const text = served() ? `${location.origin}${location.pathname}?room=${N.room}` : N.room;
    navigator.clipboard.writeText(text).then(() => toast(served() ? '已複製邀請連結' : '已複製房號'), () => toast('房號：' + N.room));
  });
  $('net-members').addEventListener('click', (e) => { const b = e.target.closest('[data-xfer]'); if (b && isHost()) N.link.send({ t: 'xfer', to: b.dataset.xfer }); });
  syncNet();
}
function syncNet() {
  const on = netOn();
  $('net-off').style.display = on ? 'none' : '';
  $('net-on').style.display = on ? '' : 'none';
  if (!on) { syncRoleButtons(); return; }
  $('net-code').textContent = N.room;
  $('net-members').innerHTML = N.members.map((m) => {
    const slot = N.roles[m.id];
    const role = slot === undefined ? '<span class="nk none">觀戰</span>' : `<span class="nk" style="background:${ROLES[slot].color};color:${ROLES[slot].ink}">${ROLES[slot].key}</span>`;
    const tags = (m.id === N.host ? '<em>房主</em>' : '') + (m.id === N.me ? '<em class="me">你</em>' : '');
    const xfer = isHost() && m.id !== N.me ? `<button class="btn mini" data-xfer="${m.id}">轉讓房主</button>` : '';
    return `<div class="nm-row">${role}<span class="nn">${escapeHtml(m.name)}</span>${tags}${xfer}</div>`;
  }).join('');
  $('net-note').textContent = N.role === 'pending' ? '連線中…'
    : isHost() ? '你是房主：開始、暫停、階段、起始點、打法由你控制。關掉視窗後在準備畫面點職位可以換，有人用就跟他互換（戰鬥中不能換）。'
      : '房主控制開始與階段。關掉視窗後在準備畫面點職位可以換，有人用就跟他互換（戰鬥中不能換）；教學／實戰、視角、只顯示自己只影響你的畫面。';
  syncRoleButtons();
}
/** 職位按鈕：連線時標出誰在用（點別人的職位＝跟他互換）。 */
function syncRoleButtons() {
  document.querySelectorAll('#roles .role').forEach((b) => {
    const slot = +b.dataset.slot, owner = netOn() ? slotOwner(slot) : undefined, other = owner !== undefined && owner !== N.me;
    b.classList.toggle('taken', other);
    b.querySelector('small').textContent = owner === undefined ? '' : owner === N.me ? '你' : memberName(owner);
    b.title = ROLES[slot].name + (other ? `：${memberName(owner)}（點擊跟他互換職位）` : '');
  });
}

// ------------------------------------------------------------------ run control
function makeSim(pid, extra) {
  return new Sim(Object.assign({ phase: pid, seed: seedFor(S.seed, pid), playerSlot: S.role, stopOnDeath: true, onDeath: deathMode(), variant: pid === 'p3' ? S.p3v : null,
    remote: isHost() ? remoteSlots() : [] }, extra || {}));
}
/** 這一局的設定（倒回時照著重建模擬）。 */
const tapeOpts = () => { const seeds = S.seed, p3v = S.p3v; return { chain: chain(), role: S.role, death: deathMode(), seedOf: (pid) => seedFor(seeds, pid), variant: (pid) => (pid === 'p3' ? p3v : null) }; };
/** 建立新的一局，停在起始點還沒開始。 */
function newRun(seed) {
  if (isGuest()) return;
  S.seed = seed >>> 0; S.streak = 0;
  const cp = cpList()[S.cp];
  S.ci = cp.ci; S.chainLog = []; S.offset = chainAt(cp.ci);
  if (netOn()) { S.tape = null; S.sim = makeSim(curPid()); if (cp.t > 0) S.sim.fastForward(cp.t); }
  else { const r = Tape.begin(tapeOpts(), cp.ci, cp.t); S.tape = r.tape; S.sim = r.sim; }
  S.btarget = null;
  S.phase = 'ready'; S.hold = 0; S.acc = 0; S.dismissed = false;
  buildParty();
  $('overlay').classList.remove('show');
  audioReset();
  syncUi();
}
function phaseRecord(sim, slot) {
  return {
    name: sim.phase.name, objectives: sim.objectives(slot), roll: sim.phase.rollSummary(sim.roll),
    hits: sim.notes.filter((n) => n.type === 'hit' && n.slot === slot).slice(0, 6),
    dmg: sim.notes.filter((n) => n.type === 'dmg' && n.slot === slot).slice(0, 12),
    skills: sim.skillSummary(slot),
  };
}
/** 本階段每位真人的檢查（連線時每個人看自己的）。 */
function phaseRecords(sim) { const r = {}; for (const slot of sim.humans) r[slot] = phaseRecord(sim, slot); return r; }
/** 完整體驗：本階段通過 → 位置延續，下一階段立刻從 0:00 開始（無倒數）。 */
function advanceChain() {
  const prev = S.sim;
  S.chainLog.push(phaseRecords(prev));
  S.offset += prev.t;
  S.ci++;
  // 位置、倒地者、極限技量表、技能冷卻、以太槽都延續到下一階段
  const extra = {
    startPos: prev.chars.map((c) => [c.pos.x, c.pos.z]), preRoll: 0,
    dead: prev.chars.filter((c) => !c.alive).map((c) => c.slot), lb: prev.lb, aether: prev.aetherCarry,
    carry: prev.chars.map((c) => { const o = {}; for (const k of Object.keys(c.cd)) if (c.cd[k] > prev.t) o[k] = c.cd[k] - prev.t; return o; }),
  };
  if (S.tape) S.tape.next(extra);
  S.sim = S.tape ? S.tape.make(S.tape.seg) : makeSim(curPid(), extra);
  if (prev.pc.auto) { S.sim.setPlayerAuto(true); if (S.tape) S.tape.op('auto', true); }
  for (const slot of remoteSlots()) if (prev.chars[slot].auto) S.sim.setRemoteAuto(slot, true);   // 開著 AI 代打的隊員維持 AI
  audioReset();
  sfx.play('phase');
  syncUi();
}
/** 開始這一局。從中途的起始點開始時先倒數 3 秒（從頭開始的階段自己有倒數）。 */
function begin() {
  S.screen = 'fight'; S.dismissed = false;
  if (S.sim.t > 0) countIn(); else S.phase = 'running';
  syncUi();
  if (isHost()) sendTick();
}
const HOLD = 3;
function countIn() { S.phase = 'paused'; S.hold = HOLD; S.acc = 0; }
/** 準備畫面按「開始」；demo：看 AI 示範。 */
function startFight(demo) {
  sfx.unlock();
  if (!hostOk() || N.role === 'pending') return;
  if (S.phase !== 'ready') newRun(S.seed);
  if (demo === true) toggleDemo();
  begin();
}
/** 回到準備畫面。單人打到一半會先暫停，可以再回來接著打。 */
function toLobby() {
  if (!hostOk()) return;
  closeMenu(true);
  S.screen = 'lobby';
  if (fighting() && !netOn()) { S.phase = 'paused'; S.hold = 0; syncUi(); } else newRun(S.seed);
}
function resumeFight() { sfx.unlock(); S.screen = 'fight'; countIn(); syncUi(); }
/** 從起始點重新打（同一組隨機或換一組），直接開始。 */
function restart(seed) {
  if (!hostOk()) return;
  sfx.unlock(); closeMenu(true); newRun(seed); begin();
}
/** 連續重練（四連衝）：打完一輪不看結算，說一句這輪的結果，換一組隨機馬上接著打。 */
function nextRound() {
  const sim = S.sim, auto = sim.pc.auto, miss = (slot) => sim.objectives(slot).find((o) => !o.ok), mine = miss(S.role);
  const say = (m) => (m ? `上一輪沒做到──${m.text}` : '上一輪全對');
  const streak = auto ? S.streak : mine ? 0 : S.streak + 1;
  if (isHost()) for (const id of Object.keys(N.roles)) if (id !== N.me) N.link.send({ t: 'deny', to: id, msg: say(miss(N.roles[id])) });   // 隊員各看各的（deny＝跳提示）
  restart(randSeed()); S.streak = streak;
  if (auto) { toggleDemo(); return; }
  toast(say(mine) + (mine ? '' : `，連續 ${streak} 輪`));
  sfx.play(mine ? 'fail' : 'charge');
}
/** 暫停／繼續（Space）。還沒開始就開始。 */
function startPause() {
  sfx.unlock();
  if (!hostOk()) return;
  if (S.phase === 'ready') { S.screen = 'fight'; S.phase = 'running'; }
  else if (S.phase === 'running') S.phase = 'paused';
  else if (S.hold > 0) S.hold = 0;            // 倒數中再按一次＝先停住
  else if (S.phase === 'paused') S.phase = 'running';
  syncUi();
  if (isHost()) sendTick();
}

// ------------------------------------------------------------------ 戰鬥選單（Esc）與倒回
/** base：打開選單時的那一局；now：當時的時間；cur：目前預覽的那一刻（沒移動就是 null）；want：等待下一幀處理的時間。 */
const menu = { open: false, base: null, now: 0, at: 0, cur: null, want: null, cp: null, sheet: 0, casts: new Map() };
const runNow = () => chainAt(S.ci) + Math.max(0, S.sim.t);
function openMenu() {
  if (S.screen !== 'fight' || menu.open || S.sim === null) return;
  if (!isGuest() && S.phase === 'running') S.phase = 'paused';
  if (!isGuest()) S.hold = 0;
  S.keys.clear(); S.held = null; setWmTool(null);
  menu.open = true; menu.casts.clear();
  setMenuBase({ sim: S.sim, tape: S.tape, ci: S.ci, offset: S.offset, chainLog: S.chainLog });
  buildMenuTrack();
  stage.dataset.menu = '1';
  syncUi(); resizeAll();
  if (isHost()) sendTick();
  if (S.phase === 'ended' && !netOn()) menuGo(menu.now - 10);   // 打完才開：直接停在 10 秒前
}
function setMenuBase(run) { menu.base = run; menu.cur = null; menu.want = null; menu.cp = null; menu.now = menu.at = Math.min(chainLen() - 1, chainAt(run.ci) + Math.max(0, run.sim.t)); }
/** 關閉選單。discard：不繼續（回準備畫面、重來）；否則從目前選的那一刻接著打。 */
function closeMenu(discard) {
  if (!menu.open) return;
  const { cur, cp, base } = menu;
  menu.open = false; menu.want = null; delete stage.dataset.menu;
  if (document.activeElement) document.activeElement.blur();
  if (discard || isGuest()) { if (cur) Object.assign(S, base); return; }
  if (cp !== null) { S.cp = cp; restart(S.seed); return; }        // 房主：回到固定的起始點
  if (cur) { S.dismissed = false; $('overlay').classList.remove('show'); audioReset(); if (S.sim.t < 0) S.phase = 'running'; else countIn(); }
  else if (S.phase === 'paused') S.phase = 'running';
  else if (S.phase === 'ended') { S.dismissed = false; $('overlay').classList.add('show'); }
  S.acc = 0;
  syncUi();
  if (isHost()) sendTick();
}
const resumeMenu = () => { closeMenu(false); syncUi(); };
/** 把時間軸移到 at 秒（實際重跑在下一幀做，拖曳時不會每個事件都算）。 */
function menuGo(at) {
  const x = Math.max(0, Math.min(chainLen() - 1, at));
  if (netOn()) {     // 連線：只能選固定的起始點，不預覽
    let best = 0;
    cpList().forEach((c, i) => { if (Math.abs(c.at - x) < Math.abs(cpList()[best].at - x)) best = i; });
    menu.cp = x === menu.now ? null : best; menu.at = menu.cp === null ? menu.now : cpList()[best].at;
    syncMenu(); return;
  }
  menu.at = x; menu.want = x;
  syncMenu();
}
/** 顯示 menu.want 那一刻的場上狀況：打過的照紀錄重跑，沒打到的由 AI 代打。 */
function previewMenu() {
  const at = menu.want; menu.want = null;
  if (Math.abs(at - menu.now) < 0.05) { menu.cur = null; Object.assign(S, menu.base); }
  else {
    const { ci, t } = splitAt(at), r = ci === 0 && t < 0.05 ? Object.assign(Tape.begin(menu.base.tape.o, 0, 0), { mine: true }) : menu.base.tape.seek(ci, t);
    // 倒回到以前 AI 代打的那一段時，由誰操作照打開選單時的狀態（剛才是自己打，倒回後就還是自己打）
    const auto = menu.base.sim.pc.auto;
    if (r.sim.pc.auto !== auto) { r.sim.setPlayerAuto(auto); r.tape.op('auto', auto); }
    menu.cur = r;
    Object.assign(S, { sim: r.sim, tape: r.tape, ci, offset: chainAt(ci), chainLog: menu.base.chainLog.slice(0, r.tape.segs.length - 1) });
  }
  S.acc = 0;
  if (S.btarget !== null && !bossList(S.sim).some((a) => a.id === S.btarget)) S.btarget = null;
  audioReset(); syncMenu();
}
/** 在選單換職位：同一刻換人接著打，前面改由 AI 打（自己剛才那一局就放掉）。 */
function menuRole(slot) {
  if (slot === S.role || netOn()) return;
  const { ci, t } = splitAt(menu.at), r = menu.base.tape.as(slot, ci, Math.max(0, t));
  S.role = slot; savePrefs();
  setMenuBase({ sim: r.sim, tape: r.tape, ci, offset: chainAt(ci), chainLog: [] });
  Object.assign(S, menu.base); if (S.phase === 'ended') S.phase = 'paused';
  menu.cur = r; menu.casts.clear();
  buildParty(); audioReset(); syncUi();
  toast(`換成 ${ROLES[slot].key}：前面由 AI 代打，從 ${mmss(menu.at)} 接手`);
}
/** 這個階段的詠唱時間表（用 AI 跑一次取得；同一組隨機結果固定）。 */
function castsOf(ci) {
  if (menu.casts.has(ci)) return menu.casts.get(ci);
  const seen = new Set(), out = [], sim = Tape.begin(menu.base.tape.o, ci, 0).sim;
  sim.setPlayerAuto(true);
  while (sim.status === 'running') { sim.step(STEP); for (const c of sim.casts) if (!seen.has(c)) { seen.add(c); out.push({ at: chainAt(ci) + c.t0, name: castName(c.name)[0] }); } }
  out.sort((a, b) => a.at - b.at);
  const list = out.filter((c, i) => i === 0 || c.at - out[i - 1].at > 0.5);
  menu.casts.set(ci, list);
  return list;
}
const LEAD = 1;   // 跳到「某一招」時停在它開始讀條前 1 秒
function menuJump(j) {
  if (j !== 'prev' && j !== 'next') { menuGo(menu.at + +j); return; }
  if (netOn()) { const c = cpList(), i = c.findIndex((x) => x.at >= menu.at - 0.05); menuGo(c[Math.max(0, Math.min(c.length - 1, j === 'prev' ? (i < 0 ? c.length : i) - 1 : (c[i] && c[i].at > menu.at + 0.05 ? i : i + 1)))].at); return; }
  const { ci } = splitAt(menu.at), list = castsOf(ci).map((c) => Math.max(chainAt(ci), c.at - LEAD));
  if (j === 'prev') { const x = list.filter((v) => v < menu.at - 0.05); menuGo(x.length ? x[x.length - 1] : chainAt(ci) - (ci > 0 ? LEAD : 0)); }
  else { const x = list.find((v) => v > menu.at + 0.05); menuGo(x !== undefined ? x : chainAt(ci + 1)); }
}
function buildMenuTrack() {
  const len = chainLen(), marks = fullMode() ? chain().map((pid, ci) => ({ at: chainAt(ci), name: PHASES[pid].name })) : cpList().map((c) => ({ at: c.at, name: c.name.split(/[：／＋]/)[0].replace(/^覺醒後$/, c.name) }));
  $('m-range').max = len - 1;
  const w = $('m-cps').clientWidth || Math.min(1156, stage.clientWidth - 80);
  let right = -1;
  $('m-cps').innerHTML = marks.map((c, i) => {
    const x = c.at / (len - 1) * w, half = c.name.length * 6 + 5, a = i === 0 ? 0 : x - half, b = i === 0 ? half * 2 : x + half, room = a > right && b < w + 12;   // 標籤放得下才顯示
    if (room) right = b;
    return `<button class="${i === 0 ? 'first' : ''}${room ? '' : ' bare'}" data-at="${c.at}" tabindex="-1" style="left:${x / w * 100}%"><span>${c.name}</span></button>`;
  }).join('');
  $('m-cps').querySelectorAll('span').forEach((el) => el.addEventListener('click', () => menuGo(+el.parentNode.dataset.at)));
}
function syncMenu() {
  if (!menu.open) return;
  const guest = isGuest(), len = chainLen() - 1, moved = Math.abs(menu.at - menu.now) > 0.05 || menu.cp !== null, ended = S.phase === 'ended', el = $('menu');
  el.classList.toggle('guest', guest); el.classList.toggle('net', netOn()); el.classList.toggle('sim', S.mode !== 'guide');
  $('m-title').textContent = guest ? '選單' : '已暫停';
  $('m-sub').textContent = PH().name + (guest ? '・戰鬥照常進行' : isHost() ? '・全房暫停中' : '');
  $('m-back').querySelector('span').textContent = guest ? '離開房間' : '回準備畫面';
  if (guest) { $('m-go').querySelector('span').textContent = '回到戰鬥'; $('m-go').disabled = false; return; }
  const pct = (x) => (x / len * 100).toFixed(2) + '%', c = cpList().filter((x) => x.at <= menu.at + 0.05).pop(), { ci } = splitAt(menu.at);
  $('m-range').value = menu.at; $('m-range').setAttribute('aria-valuetext', mmss(menu.at));
  $('m-t').textContent = mmss(menu.at - (fullMode() ? 0 : chainAt(ci)));
  $('m-cp').textContent = (fullMode() ? phaseTag(chain()[ci]) + ' ' : '') + c.name;
  $('m-se').style.width = pct(menu.at); $('m-pl').style.width = pct(menu.now);
  $('m-nw').style.left = pct(menu.now); $('m-nw').classList.toggle('r', menu.now / len > 0.93); $('m-nw').style.display = moved ? '' : 'none'; $('m-nw').firstChild.textContent = '剛才打到 ' + mmss(menu.now);
  $('m-hint').textContent = netOn() ? '連線時只能回到固定的起始點' : !moved ? '拖曳時間軸，場上會顯示那一刻' : menu.cur && !menu.cur.mine ? '這一段還沒打過，由 AI 代打到這裡' : '回到你剛才打的那一局';
  document.querySelectorAll('#m-cps button').forEach((b) => b.classList.toggle('on', fullMode() ? +b.dataset.at === chainAt(ci) : +b.dataset.at === c.at));
  $('m-go').querySelector('span').textContent = moved ? `從 ${mmss(menu.at)} 繼續` : ended ? '看結算' : '繼續';
}
function buildMenu() {
  $('m-range').addEventListener('input', () => menuGo(+$('m-range').value));
  document.querySelectorAll('.jp button').forEach((b) => b.addEventListener('click', () => menuJump(b.dataset.j)));
  $('m-go').addEventListener('click', resumeMenu); $('m-nw').firstChild.addEventListener('click', () => menuGo(menu.now));
  $('m-restart').addEventListener('click', () => restart(S.seed)); $('m-new').addEventListener('click', () => restart(randSeed()));
  $('m-set').addEventListener('click', () => openDlg('set')); $('m-back').addEventListener('click', () => { if (isGuest()) { closeMenu(true); netLeave(); } else toLobby(); });
}
/** 倒回 sec 秒接著打（結算畫面用）。 */
function rewind(sec) { openMenu(); menuGo(runNow() - sec); previewMenu(); resumeMenu(); }

/** 接受復活（倒地且收到復活時）。 */
function acceptRaise() {
  const sim = S.sim;
  if (S.phase !== 'running' || sim.pc.alive || !sim.pc.raise) return;
  if (isGuest()) { N.link.send({ t: 'act', a: 'raise' }); return; }
  if (S.tape) S.tape.op('raise');
  sim.acceptRaise(sim.pc.slot);
}
/** 放棄這一局（房主／單人）：直接看結算。 */
function giveUp() {
  if (!hostOk() || S.screen !== 'fight' || !fighting()) return;
  closeMenu(true);
  S.sim.giveUp();
  S.phase = 'ended'; S.hold = 0; syncUi(); showResult();
}
// ---------------- 技能
const hot = { slots: [], castKey: '', lbKey: '', sendT: {} };
function buildHotbar() {
  const box = $('slots'); box.innerHTML = ''; hot.slots = [];
  LOADOUT[S.role].forEach((id, i) => {
    const sk = SKILLS[id];
    const b = document.createElement('button');
    b.className = 'sk' + (sk.gcd ? ' gcd' : '') + (sk.lb ? ' lbk' : '');
    b.innerHTML = `<span class="ic">${ART.skill(id)}<i class="cd"></i><span class="ct"></span></span><span class="kb">${i + 1}</span><span class="sn">${sk.short}</span>`;
    b.title = `${sk.name}（${i + 1}）：${sk.tip}` + (sk.cd ? `；冷卻 ${cdOf(S.role, id)} 秒` : '');
    b.addEventListener('click', () => { trySkill(id, true); });
    box.appendChild(b);
    hot.slots.push({ id, el: b, cd: b.querySelector('.cd'), ct: b.querySelector('.ct'), key: '' });
  });
  hot.castKey = ''; hot.lbKey = '';
}
/** 使用技能。fresh：這次是按下（不是按住重複），失敗時才跳提示。 */
function trySkill(id, fresh) {
  sfx.unlock();
  const sim = S.sim;
  if (!sim || S.phase !== 'running') { if (fresh) toast(S.phase === 'paused' ? '暫停中' : '還沒開始'); return; }
  if (isGuest()) {
    if (N.spectate) return;
    const chk = skillCheck(sim, sim.playerSlot, id, S.target, S.btarget);
    if (chk.why === undefined || (chk.gcdWait !== undefined && chk.gcdWait <= 0.15)) {
      const now = performance.now();
      if (now - (hot.sendT[id] || 0) < 200) return;   // 按住時不要一直送
      hot.sendT[id] = now;
      // 連同目前位置一起送：剛停下來就讀條時，房主不會把「最後一次位置更新」誤判成讀條中移動
      const me = sim.pc, x = Math.round(me.pos.x * 100) / 100, z = Math.round(me.pos.z * 100) / 100, r = Math.round(me.rot * 1000) / 1000;
      N.link.send({ t: 'act', a: 'skill', id, tg: S.target, bt: S.btarget, x, z, r });
      N.sentMe = x + ',' + z + ',' + r;
      if (chk.why === undefined) skillFlash(id);
    } else if (fresh && chk.why) toast(chk.why);
    return;
  }
  const r = sim.useSkill(sim.playerSlot, id, S.target, S.btarget);
  if (r.why === undefined) { if (S.tape) S.tape.op('skill', id, S.target, S.btarget); if (!r.queued) skillFlash(id); } else if (fresh && r.why) toast(r.why);
}
function skillFlash(id) {
  const s = hot.slots.find((x) => x.id === id);
  if (s) { s.el.classList.remove('fl'); void s.el.offsetWidth; s.el.classList.add('fl'); }
  sfx.play('skill');
}
/** Boss 目標（actor id；null＝取消）：攻擊打它，腳下出現紅色目標圈。 */
function setBossTarget(id) {
  if (id === S.btarget) return;
  S.btarget = id;
  if (id !== null) sfx.play('target');
}
/** Tab：依距離輪流選可以選中的 Boss（Shift+Tab 反向）。 */
function cycleBoss(dir) {
  const sim = S.sim;
  if (!sim) return;
  const list = bossList(sim).sort((a, b) => Math.hypot(a.pos.x - sim.pc.pos.x, a.pos.z - sim.pc.pos.z) - Math.hypot(b.pos.x - sim.pc.pos.x, b.pos.z - sim.pc.pos.z));
  if (!list.length) { toast('沒有可以選中的目標'); return; }
  const i = list.findIndex((a) => a.id === S.btarget);
  setBossTarget(list[i < 0 ? 0 : (i + dir + list.length) % list.length].id);
}
/** 點擊畫面選目標：Boss → Boss 目標；隊友 → 隊友目標（自己不算）。 */
function pickAt(clientX, clientY, canvasId) {
  const sim = S.sim;
  if (S.screen !== 'fight' || menu.open) return;
  let hit = null;
  if (canvasId === 'c3d') hit = r3d.pick(clientX, clientY, sim);
  else {
    const p = r2d.screenToWorld(clientX, clientY), scale = r2d.view.scale;
    let bd = 1e9;
    for (const a of bossList(sim)) { const d = Math.hypot(a.pos.x - p.x, a.pos.z - p.z); if (d <= hitboxR(sim, a) + 0.6 && d < bd) { bd = d; hit = { actor: a }; } }
    for (const c of sim.chars) {
      if (S.party === 'solo' && c.slot !== sim.playerSlot) continue;
      const d = Math.hypot(c.pos.x - p.x, c.pos.z - p.z);
      if (d <= Math.max(1.1, 12 / scale) && d < bd) { bd = d; hit = { slot: c.slot }; }
    }
  }
  if (!hit) { setBossTarget(null); if (S.target !== null) setTarget(S.target); return; }   // 點空地：取消選取
  if (hit.actor) { if (bossList(sim).includes(hit.actor)) setBossTarget(hit.actor.id); return; }
  if (hit.slot !== sim.playerSlot && S.target !== hit.slot) setTarget(hit.slot);
}
function setTarget(slot) {
  S.target = S.target === slot ? null : slot;
  if (S.target !== null) sfx.play('target');
  partyRows.forEach((row, i) => row.el.classList.toggle('tg', i === S.target));
}
function toggleDemo() {
  if (!S.sim || S.phase === 'ended') return;
  if (isGuest()) { if (!N.spectate) N.link.send({ t: 'act', a: 'auto', on: !S.sim.pc.auto }); return; }
  const on = !S.sim.pc.auto;
  S.sim.setPlayerAuto(on); if (S.tape) S.tape.op('auto', on);
  syncUi();
}

function readInput() {
  const k = S.keys;
  let ix = (k.has('d') || k.has('arrowright') ? 1 : 0) - (k.has('a') || k.has('arrowleft') ? 1 : 0);
  let iy = (k.has('w') || k.has('arrowup') ? 1 : 0) - (k.has('s') || k.has('arrowdown') ? 1 : 0);
  if (!ix && !iy) return { x: 0, z: 0 };
  const l = Math.hypot(ix, iy); ix /= l; iy /= l;
  const yaw = S.view === '2d' || !r3d ? 0 : r3d.cam.yaw;
  const fx = -Math.sin(yaw), fz = -Math.cos(yaw), rx = Math.cos(yaw), rz = -Math.sin(yaw);
  return { x: rx * ix + fx * iy, z: rz * ix + fz * iy };
}

// ------------------------------------------------------------------ 音效（比對模擬狀態的變化）
const ACT = window.UWU_ACTS;
const au = { cues: new Set(), live: false, casts: new WeakSet(), fx: new Set(), marks: new WeakSet(), screen: new WeakSet(), alive: [], charges: 0, lastT: 0, sim: null };
function audioReset() {
  const sim = S.sim;
  au.sim = sim; au.cues = new Set(); sfx.hush();
  au.casts = new WeakSet(sim.casts); au.marks = new WeakSet(sim.marks); au.screen = new WeakSet(sim.screenFx); au.sounds = new WeakSet(sim.sounds);
  au.fx = new Set(sim.fx.filter((f) => sim.t >= f.t1).map((f) => f.id));
  au.alive = sim.chars.map((c) => c.alive); au.charges = sim.charges; au.lastT = sim.t;
}
/** 聲音來自左邊或右邊（-1～1）：依照鏡頭方向與玩家的相對位置。 */
function panOf(p) {
  const me = S.sim.pc.pos, yaw = S.view === '2d' || !r3d ? 0 : r3d.cam.yaw, dx = p.x - me.x, dz = p.z - me.z;
  return Math.max(-0.7, Math.min(0.7, (dx * Math.cos(yaw) - dz * Math.sin(yaw)) / 24));
}
function audioTick() {
  const sim = S.sim;
  if (sim !== au.sim) audioReset();
  if (S.phase !== 'running') { if (au.live) { au.live = false; if (S.phase === 'paused') sfx.hush(); } au.lastT = sim.t; return; }
  au.live = true;
  const t = sim.t, me = sim.playerSlot, solo = S.party === 'solo';
  for (let k = -5; k <= 0; k++) if (au.lastT < k && t >= k && !(fullMode() && S.ci > 0 && k < -3)) sfx.play(k < 0 ? 'count' : 'go');
  // 招式：每個動作有自己的起手聲與判定聲（對照表在 acts.js）
  const acts = [];
  for (const a of sim.actors) for (const x of ACT.of(sim, a)) {
    acts.push(x);
    for (const q of ACT.cues(a, x)) if (q.t <= t && q.t > t - 0.25 && !au.cues.has(q.key)) { au.cues.add(q.key); sfx.play(q.name, 0.6, { pan: panOf(a.pos), dur: q.dur, gain: q.gain }); }
  }
  for (const c of sim.casts) if (!au.casts.has(c) && t >= c.t0) { au.casts.add(c); const name = ACT.castSound(sim, c); if (name) sfx.play(name, 0.6, { dur: c.t1 - c.t0 }); }
  // 判定範圍：同一瞬間同一種聲音只發一次，取範圍最大的
  const hits = new Map();
  for (const f of sim.fx) {
    if (t < f.t1 || au.fx.has(f.id)) continue;
    au.fx.add(f.id);
    const name = ACT.hitSound(f, acts), p = Math.max(0.25, Math.min(1, (f.len ? f.len / 2 : f.r) / 12));
    if (name && !(hits.has(name) && hits.get(name)[0] >= p)) hits.set(name, [p, f]);
  }
  for (const [name, [p, f]] of hits) sfx.play(name, p, { pan: panOf(f) });
  for (const m of sim.marks) {
    if (au.marks.has(m) || t < m.t0) continue;
    au.marks.add(m);
    if (m.slot === me) sfx.play('markMe'); else if (!solo) sfx.play('mark');
  }
  for (const f of sim.screenFx) if (!au.screen.has(f)) { au.screen.add(f); const name = f.type === 'lb' ? 'lb' : sim.sounds.some((q) => q.name === 'quake' && Math.abs(q.t - f.t) < 0.1) ? null : ACT.raidSound(acts, f.t); if (name) sfx.play(name, f.power); }
  if (!sim.pc.alive && sim.pc.raise && !au.raised) sfx.play('raised');
  au.raised = !sim.pc.alive && !!sim.pc.raise;
  for (const f of sim.sounds) if (!au.sounds.has(f)) { au.sounds.add(f); sfx.play(f.name); }
  sim.chars.forEach((c, i) => {
    if (au.alive[i] && !c.alive) { if (i === me) sfx.play('deathMe'); else if (!solo) sfx.play('death'); if (c.kb) sfx.play('knock'); }
    au.alive[i] = c.alive;
  });
  if (sim.charges > au.charges) sfx.play('charge');
  au.charges = sim.charges;
  au.lastT = t;
}

// ------------------------------------------------------------------ HUD
/** 只有英文的技能名（其餘在模擬裡寫成「English（中文）」）。 */
/** 詠唱名稱拆成 [中文, 英文]：中文大字、英文小字。 */
function castName(name) {
  const m = /^([A-Za-z' ]+)(?:（.+）)?$/.exec(name);
  return m ? [zh(name), m[1]] : [zh(name), ''];
}
let partyRows = [];
/** 隊伍列表（含自己，自己有白框）：血量、狀態與倒數、讀條；點隊友選為復活目標。 */
function buildParty() {
  const box = $('party'); box.innerHTML = '';
  partyRows = ROLES.map((r) => {
    const d = document.createElement('div'), mine = r.slot === S.role;
    d.className = 'pm' + (mine ? ' me' : ''); d.style.setProperty('--rc', r.color); d.style.setProperty('--ink2', r.ink);
    const owner = netOn() ? slotOwner(r.slot) : null;
    d.innerHTML = `<span class="k">${ART.role(r.slot)}${r.key}</span><span class="hp"><i></i></span><span class="st"></span>` + (netOn() ? `<span class="who${owner ? '' : ' ai'}">${mine ? '你' : owner ? escapeHtml(memberName(owner)) : 'AI'}</span>` : '') + '<span class="cb"><i></i></span>';
    if (mine) d.title = '你';
    else { d.title = '點一下選為目標（復活用），再點一次取消'; d.addEventListener('click', () => setTarget(r.slot)); }
    if (S.target === r.slot && !mine) d.classList.add('tg');
    box.appendChild(d);
    return { el: d, hp: d.querySelector('.hp i'), st: d.querySelector('.st'), cb: d.querySelector('.cb'), cbi: d.querySelector('.cb i'), cbKey: '', html: null, dead: null, hw: '', hc: '' };
  });
  if (S.target === S.role) S.target = null;
  buildHotbar();
  hud.solo = null; lastMyHtml = null;
}
const remText = (s, t) => {
  if (s.t1 === null) return '';
  const r = Math.max(0, s.t1 - t);
  return r >= 10 ? String(Math.ceil(r)) : r.toFixed(1);
};
function statusIcons(list, t) {
  return list.map((s) => {
    const d = STATUS_DEF[s.id];
    return `<span class="sti${d.mark ? ' mk' : ''}" style="--c:${d.color}" title="${d.name}"><b>${d.icon}</b>${s.stacks ? `<em>${s.stacks}</em>` : ''}<small>${remText(s, t)}</small></span>`;
  }).join('');
}
function myStatusHtml(list, t) {
  return list.map((s) => {
    const d = STATUS_DEF[s.id];
    const rem = remText(s, t);
    return `<div class="msi${d.mark ? ' mk' : ''}" style="--c:${d.color}"><b>${d.icon}${s.stacks ? `<em>${s.stacks}</em>` : ''}</b><span>${d.name}${s.stacks ? ` ×${s.stacks}` : ''}</span><small>${rem ? rem + ' 秒' : '持續中'}</small></div>`;
  }).join('');
}

/** 隊伍列表裡倒地者的狀態：陣亡／誰正在救／已收到復活。 */
function deadHtml(sim, c) {
  if (c.raise) return `<span class="rz">收到復活（${ROLES[c.raise.by].key}）</span>`;
  const r = raiserOf(sim, c);
  if (r) return `<span class="rz">${r.key} 復活 ${raisePct(sim, r)}%</span>`;
  return `<span class="dead-x">${c.planned ? '倒地' : '陣亡'}</span>`;
}
const raiserOf = (sim, c) => sim.chars.find((x) => x.cast && x.cast.id === 'raise' && x.cast.tg === c.slot);
const raisePct = (sim, r) => Math.round(Math.min(1, (sim.t - r.cast.t0) / (r.cast.t1 - r.cast.t0)) * 100);
/** 技能列上方的目標列：隊友目標（倒地、誰在救、進度）與 Boss 目標。 */
function targetLine(sim) {
  const out = [];
  if (S.target !== null) {
    const c = sim.chars[S.target];
    let st = '';
    if (!c.alive) { const r = raiserOf(sim, c); st = c.raise ? '（倒地・已收到復活）' : r ? `（倒地・${r.key} 復活中 ${raisePct(sim, r)}%）` : '（倒地）'; }
    out.push(`目標 <b>${c.key}</b>${st}`);
  }
  const b = S.btarget === null ? null : bossList(sim).find((a) => a.id === S.btarget);
  if (b) out.push(`Boss <b class="boss">${escapeHtml(b.name)}</b>`);
  return out.join('　');
}
/** 技能列：冷卻、GCD、不能用（倒地、距離太遠、沒有目標）、排隊中；自己的讀條；極限技量表。 */
function updateHotbar(sim) {
  const pc = sim.pc, t = sim.t, run = S.phase === 'running' && t >= 0;
  const b = bossOf(sim, pc.pos, S.btarget), far = !b || Math.hypot(b.pos.x - pc.pos.x, b.pos.z - pc.pos.z) > meleeReach(sim);
  const blocked = !pc.alive || t < pc.stunUntil;
  const tl = targetLine(sim);
  if (tl !== hot.tl) { $('tgline').innerHTML = tl; $('tgline').classList.toggle('show', !!tl); hot.tl = tl; }
  for (const sl of hot.slots) {
    const sk = SKILLS[sl.id];
    let p = 0, txt = '';
    if (sk.gcd) { const rem = pc.gcdUntil - t; if (rem > 0 && run) p = Math.min(1, rem / GCD); }
    else if (!sk.lb && pc.cd[sl.id] !== undefined) { const rem = pc.cd[sl.id] - t; if (rem > 0) { p = rem / cdOf(pc.slot, sl.id); txt = String(Math.ceil(rem)); } }
    const off = !!(!run || blocked || (sk.lb && sim.lb < 1) || (sk.melee && far) || (sk.gcd && !sk.raise && !b) || (sk.raise && !raiseTarget(sim, pc, S.target)));
    // 選中的倒地隊友救得到：復活鍵亮綠框（按下去就是救他）
    const aim = !!(sk.raise && S.target !== null && !off && raiseTarget(sim, pc, S.target) === sim.chars[S.target]);
    if (aim !== sl.aim) { sl.el.classList.toggle('aim', aim); sl.aim = aim; }
    const q = !!(pc.queued && pc.queued.id === sl.id);
    const due = !!(sk.lb && run && sim.phase.lbDue && sim.phase.lbDue(sim, pc.slot));   // 輪到你用極限技（P4 拉哈布雷亞）
    const key = `${p.toFixed(2)}|${txt}|${off}|${q}|${due}`;
    if (key === sl.key) continue;
    sl.key = key;
    sl.cd.style.setProperty('--p', p.toFixed(3)); sl.ct.textContent = txt;
    sl.el.classList.toggle('off', off); sl.el.classList.toggle('cding', !!txt); sl.el.classList.toggle('q', q); sl.el.classList.toggle('due', due);
  }
  const k = pc.cast, ck = k ? `${k.id}|${k.tg}|${Math.min(1, (t - k.t0) / (k.t1 - k.t0)).toFixed(3)}` : '';
  if (ck !== hot.castKey) {
    const el = $('mycast');
    el.classList.toggle('show', !!k); el.classList.toggle('raise', !!k && k.id === 'raise');
    if (k) {
      $('mycast-nm').textContent = SKILLS[k.id].name + (k.id === 'raise' && k.tg >= 0 ? ` → ${ROLES[k.tg].key}` : '') + `　${Math.max(0, k.t1 - t).toFixed(1)}`;
      $('mycast-bar').style.width = (Math.min(1, (t - k.t0) / (k.t1 - k.t0)) * 100).toFixed(1) + '%';
    }
    hot.castKey = ck;
  }
  const lk = sim.lb.toFixed(2);
  if (lk !== hot.lbKey) {
    $('lbbar').querySelectorAll('i').forEach((el, i) => {
      const f = Math.max(0, Math.min(1, sim.lb - i));
      el.firstChild.style.transform = `scaleX(${f.toFixed(2)})`; el.classList.toggle('full', f >= 1);
    });
    hot.lbKey = lk;
  }
}

let lastCastHtml = '', lastFeedHtml = '', lastMyHtml = '', lastBanner = '', lastFlash = null;
const hud = { timer: '', charge: '', solo: null, raise: null, raiseHint: null, track: '', passed: -1, next: ['', '', ''], guide: '' };
/** 接下來 14 秒：下一個站位與會發生的事，照時間排，最多 3 則。 */
const AHEAD = 14;
function upcoming(sim) {
  const t = sim.t, nx = sim.guide.next, out = [];
  if (nx && nx.t > t) out.push({ t: nx.t, text: zh(nx.title), spot: true });
  for (const c of (sim.phase.cuesFor ? sim.phase.cuesFor(sim.variant) : sim.phase.cues)) if (c[0] > t - 0.3 && c[0] < t + AHEAD) out.push({ t: c[0], text: zh(c[1]), spot: false });
  return out.sort((a, b) => a.t - b.t).slice(0, 3);
}
/** 中上（2D 在右側）的指引：現在要做什麼。回傳 [標題, 說明, 攻略圖編號]。 */
function guideText(sim) {
  const pc = sim.pc, cur = sim.guide.cur;
  if (!pc.alive && !pc.planned) {   // 繼續打：倒地等復活
    if (!sim.keepGoing) return ['陣亡', '', ''];
    return ['倒地：等待復活', pc.raise ? `${ROLES[pc.raise.by].key} 已經復活你：按 F（或畫面上的按鈕）起身，起身後 5 秒無敵，先回到自己的位置。` : '等補師／D4 復活你（AI 補師會自動救人）。可以看看隊友的處理。', ''];
  }
  if (!pc.alive) return ['倒地（照自殺流）：等待復活', pc.raise   // 自殺流倒地中
    ? `${ROLES[pc.raise.by].key} 已經復活你。${pc.slot === 6 ? '收到就按 F 起身，回到人群。' : '三顆石牢形成後（0:50）～開始踩地板前（0:55）按 F 起身，起身後先普通移動到泰坦旁集合。'}`
    : '照分配等隊友復活（H1→OT、H2→D1、D4→D2、D4 10 秒詠唱→D3）；收到後先別起身。', ''];
  return cur ? [zh(cur.title), zh(cur.tip || ''), cur.frame || ''] : ['準備', '黃色虛線圈是建議站位；1～7 使用技能。', ''];
}
const pill = (title, rest) => `<div class="pill"><b>${title}</b>${rest}</div>`;
function bannerHtml(sim) {
  if (menu.open) return '';
  if (S.phase === 'paused' && S.hold > 0) return `<div class="big">${Math.ceil(S.hold)}</div>`;
  if (S.phase === 'running' && sim.t < 0) return `<div class="big">${Math.ceil(-sim.t)}</div>`;
  if (S.phase === 'paused') return isGuest() ? pill('房主暫停中', '') : pill('已暫停', '<kbd>Space</kbd>繼續<kbd>Esc</kbd>選單、倒回');
  if (S.phase !== 'ended' || !S.dismissed) return '';
  return isGuest() ? pill('等待房主開始下一局', '') : pill(sim.status === 'cleared' ? '通過' : '失敗', '<kbd>R</kbd>再打一次<kbd>N</kbd>換一組<kbd>Esc</kbd>倒回');
}
function updateHud() {
  const sim = S.sim;
  // 只有數值改變時才寫入 DOM（每幀改 DOM 會觸發版面重算，造成掉幀）
  const at = S.offset + Math.max(0, sim.t), tm = mmss(at);
  if (tm !== hud.timer) {
    $('timer').textContent = tm; hud.timer = tm;
    const len = chainLen(), p = Math.min(1, at / len), marks = [...$('tk-cps').children], passed = marks.filter((el) => parseFloat(el.style.left) <= p * 100 + 0.01).length;
    $('tk-on').style.transform = `scaleX(${p.toFixed(4)})`; $('tk-now').style.left = (p * 100).toFixed(2) + '%';
    marks.forEach((el, i) => el.classList.toggle('p', i < passed));
  }
  const chk = sim.charges + (sim.woken ? 'w' : '');
  if (chk !== hud.charge) {
    const ch = $('charge');
    ch.querySelectorAll('i').forEach((el, i) => el.classList.toggle('on', i < sim.charges));
    ch.classList.toggle('woken', sim.woken);
    ch.querySelector('span').textContent = sim.woken ? '已覺醒' : '覺醒充能';
    hud.charge = chk;
  }

  // 以太槽 0～100：P4 每一人撞球 +1、P5 吸收蠻神與倒地會增加，最後每秒增加；P5 另外顯示究極神兵剩下的血量
  if (PH().aether) {
    const g = sim.gauge, u = PH().aether === 'gauge' ? sim.actors.find((a) => a.look === 'ultima') : null, hp = u ? Math.ceil(u.hp * 100) : -1, n = Math.floor(sim.aether + 1e-6), key = `${n}|${g === null}|${hp}`;
    if (key !== hud.aether) {
      hud.aether = key;
      $('ae-n').textContent = n + '／100';
      $('ae-g').style.transform = `scaleX(${n / 100})`; $('aether').classList.toggle('hot', g !== null);
      $('ae-boss').hidden = !u;
      if (u) { $('ae-hp').textContent = hp + '%'; $('ae-h').style.transform = `scaleX(${u.hp})`; }
    }
  }

  // 全體攻擊閃光：沒有閃光時整層不顯示（全畫面圖層每幀合成很吃效能）
  const sf = sim.screenFx[sim.screenFx.length - 1];
  const fop = sf ? Math.max(0, 0.7 * sf.power * (1 - (sim.t - sf.t) / 0.7)) : 0;
  const fs = fop > 0.005 ? fop.toFixed(2) : '';
  if (fs !== lastFlash) {
    const el = $('flash');
    el.style.display = fs ? 'block' : 'none';
    if (fs) el.style.opacity = fs;
    lastFlash = fs;
  }

  const solo = S.party === 'solo', pc = sim.pc;
  if (solo !== hud.solo) { $('party').classList.toggle('hide', solo); hud.solo = solo; }
  // 接受復活按鈕（自殺流的計畫倒地另外提示起身時機）
  const canRaise = S.phase === 'running' && !pc.alive && !!pc.raise;
  const rh = !canRaise ? '' : !pc.planned ? `${ROLES[pc.raise.by].key} 復活了你：起身後 5 秒無敵`
    : pc.slot === 6 && sim.t > 60 ? '收到 D4 的復活：馬上起身' : sim.t < 50.2 ? '先別起身：等三顆石牢形成（0:50 之後）' : sim.t <= 55.5 ? '現在可以起身（三牢已形成，踩地板前）' : '踩地板開始了，盡快起身';
  if (canRaise !== hud.raise) { $('raise').classList.toggle('show', canRaise); hud.raise = canRaise; }
  if (rh !== hud.raiseHint) { $('raise-hint').textContent = S.mode === 'guide' || !pc.planned ? rh : ''; hud.raiseHint = rh; }
  updateHotbar(sim);
  const my = pc.alive ? myStatusHtml(sim.statusesOf(pc), sim.t) : '';
  if (my !== lastMyHtml) { $('mystatus').innerHTML = my; lastMyHtml = my; }
  sim.chars.forEach((c, i) => {
    if (solo && i !== pc.slot) return;
    const row = partyRows[i];
    if (c.alive !== row.dead) { row.el.classList.toggle('dead', !c.alive); row.dead = c.alive; }
    const hw = (c.alive ? Math.round(c.hp) : 0) + '%', hc = c.hp > 50 ? '' : c.hp > 25 ? 'mid' : 'low';
    if (hw !== row.hw) { row.hp.style.width = hw; row.hw = hw; }
    if (hc !== row.hc) { row.hp.className = hc; row.hc = hc; }
    const html = c.alive ? statusIcons(sim.statusesOf(c), sim.t) : deadHtml(sim, c);
    if (html !== row.html) { row.st.innerHTML = html; row.html = html; }
    const k = c.cast, ck = k ? `${k.id}|${Math.min(1, (sim.t - k.t0) / (k.t1 - k.t0)).toFixed(2)}` : '';
    if (ck !== row.cbKey) {
      row.cb.classList.toggle('on', !!k); row.cb.classList.toggle('raise', !!k && k.id === 'raise');
      if (k) row.cbi.style.width = (Math.min(1, (sim.t - k.t0) / (k.t1 - k.t0)) * 100).toFixed(0) + '%';
      row.cbKey = ck;
    }
  });

  let castHtml = '';
  const assist = S.mode === 'guide';
  for (const c of sim.activeCasts().filter((x) => assist || !x.bare).slice(-3)) {
    const p = Math.max(0, Math.min(1, (sim.t - c.t0) / (c.t1 - c.t0)));
    const [big, en] = castName(c.name);
    castHtml += `<div class="cast${p >= 1 ? ' done' : ''}"><div class="bar"><i style="width:${(p * 100).toFixed(1)}%"></i></div><div class="nm"><b>${big}</b><small>${zh(c.who)}${en ? '　' + en : ''}</small><em>${Math.max(0, c.t1 - sim.t).toFixed(1)}</em></div></div>`;
  }
  if (castHtml !== lastCastHtml) { $('casts').innerHTML = castHtml; lastCastHtml = castHtml; }

  const lines = sim.feed.filter((f) => sim.t - f.t < 7 && sim.t >= f.t && (assist || !f.hint) && (!solo || f.slot === -1 || f.slot === sim.playerSlot)).slice(-3);
  const fh = lines.map((f) => `<div class="${f.slot === sim.playerSlot ? 'me' : ''}${/死亡/.test(f.text) ? ' bad' : ''}">${zh(f.text)}</div>`).join('');
  if (fh !== lastFeedHtml) { $('feed').innerHTML = fh; lastFeedHtml = fh; }

  const gt = assist || !pc.alive ? guideText(sim) : null, gk = gt ? gt.join('|') : '';
  if (gk !== hud.guide) {
    $('guide').classList.toggle('show', gt !== null);
    if (gt) { $('g-title').textContent = gt[0]; $('g-tip').textContent = gt[1]; $('g-frame').textContent = gt[2]; }
    hud.guide = gk;
  }
  if (assist) {
    const list = upcoming(sim);
    [...$('g-next').children].forEach((el, i) => {
      const c = list[i], left = c ? Math.max(0, c.t - sim.t) : 0, key = c ? `${left < 10 ? left.toFixed(1) : Math.ceil(left)}|${c.text}|${c.spot}` : '';
      if (key === hud.next[i]) return;
      hud.next[i] = key; el.hidden = !c;
      if (!c) return;
      el.classList.toggle('spot', c.spot);
      el.children[0].textContent = left < 10 ? left.toFixed(1) : Math.ceil(left);
      if (el.children[1].textContent !== c.text) el.children[1].textContent = c.text;
      el.children[2].style.transform = `scaleX(${Math.min(1, left / AHEAD).toFixed(3)})`;
    });
  }

  const bh = bannerHtml(sim);
  if (bh !== lastBanner) { $('banner').innerHTML = bh; lastBanner = bh; }
}

/** 結算的技能區：GCD 使用率、死刑／大範圍攻擊的減傷時機、倒地與復活、極限技。 */
function skillHtml(k) {
  const li = [];
  const cnt = (a) => a.filter((x) => x.ok).length;
  if (k.uptime !== null) li.push(`<li class="info">GCD 使用率 ${k.uptime}%${k.interrupts ? `（讀條被打斷 ${k.interrupts} 次）` : ''}</li>`);
  else if (k.interrupts) li.push(`<li class="info">讀條被打斷 ${k.interrupts} 次</li>`);
  if (k.busters.length) {
    const miss = k.busters.filter((x) => !x.ok).map((x) => `${fmtTime(x.t)} ${zh(x.name)}`);
    li.push(`<li class="${miss.length ? 'no' : ''}">死刑有開減傷／無敵：${cnt(k.busters)}/${k.busters.length}${miss.length ? `（沒開：${miss.join('、')}）` : ''}</li>`);
  }
  if (k.raids.length) li.push(`<li class="info">大範圍攻擊有團隊減傷覆蓋（全隊）：${cnt(k.raids)}/${k.raids.length}</li>`);
  if (k.deaths) li.push(`<li class="no">倒地 ${k.deaths} 次${k.raisedBy.length ? '，被 ' + k.raisedBy.map((r) => `${r.lb ? r.by + ' 的 LB3' : r.by}（${fmtTime(r.t)}）`).join('、') + ' 救起' : ''}</li>`);
  if (k.raises.length) li.push(`<li class="info">復活了 ${k.raises.map((r) => `${r.who}（${fmtTime(r.t)}）`).join('、')}</li>`);
  if (k.lb) li.push(`<li class="info">使用極限技 ${k.lb} 次</li>`);
  return li.length ? '<h5>技能</h5><ul>' + li.join('') + '</ul>' : '';
}
function recordHtml(rec, rl, heading) {
  let h = `<h5>${heading}</h5><ul>` + rec.objectives.map((o) => `<li class="${o.ok ? '' : 'no'}">${zh(o.text)}</li>`).join('') + '</ul>';
  if (rec.skills) h += skillHtml(rec.skills);
  if (rec.hits.length) h += '<h5>失誤</h5><ul>' + rec.hits.map((n) => `<li class="no">${fmtTime(n.t)}　${zh(n.text)}</li>`).join('') + '</ul>';
  if (rec.dmg.length) h += '<h5>受到的大傷害</h5><p class="note">' + rec.dmg.map((n) => `${fmtTime(n.t)} ${zh(n.text)}`).join('、') + '</p>';
  h += '<h5>本局隨機</h5><p class="note">' + rec.roll.map(zh).join('<br>') + '</p>';
  return h;
}
/** 結算卡片（單機、房主、隊員共用）。r：{ ok, full, total, phaseName, pid, fail, recs }；slot：看誰的檢查。 */
function resultHtml(r, slot) {
  const rl = ROLES[slot];
  let h = '';
  const deaths = r.recs.reduce((n, x) => n + (x.skills ? x.skills.deaths : 0), 0);
  const dn = r.ok && deaths ? `（你倒地 ${deaths} 次）` : '';
  h = `<div class="hdr ${r.ok ? 'ok' : 'bad'}"><h2>${r.ok ? (r.full ? `完整體驗通過${dn}` : `${r.phaseName} 通過${dn}`) : `失敗${r.full ? `：${r.phaseName}` : ''}`}</h2>`;
  if (!r.ok && r.fail) {
    const f = r.fail, who = f.slot < 0 ? '隊伍' : (f.slot === slot ? '你（' + rl.key + '）' : '隊友 ' + ROLES[f.slot].key + (netOn() && slotOwner(f.slot) ? `（${escapeHtml(memberName(slotOwner(f.slot)))}）` : ''));
    h += `<p class="why">${r.full ? phaseTag(r.pid) + ' ' : ''}${fmtTime(Math.max(0, f.t))}　${who}：${zh(f.cause)}</p>`;
  }
  if (r.full) h += `<p class="note">總時間 ${fmtTime(r.total)}</p>`;
  h += '</div><div class="scroll">';
  for (const rec of r.recs) h += recordHtml(rec, rl, r.full ? `${rec.name}：${rl.name} 的檢查` : `${rl.name} 的檢查`);
  return h + '</div>';
}
let endedAt = 0;
function showCard(html, btns) {
  $('card').innerHTML = html + `<div class="btns">${btns}</div>`;
  $('overlay').classList.add('show'); $('card').focus(); endedAt = performance.now();
  $('r-close').onclick = () => { S.dismissed = true; $('overlay').classList.remove('show'); };
}
function showResult() {
  const sim = S.sim, ok = sim.status === 'cleared', full = fullMode();
  sfx.play(ok ? 'clear' : 'fail');
  const loop = !!PH().loop;   // 連續重練：一輪很短，直接重打，不用倒回或找起始點
  const r = { ok, full, total: S.offset + sim.t, phaseName: sim.phase.name, pid: curPid(), fail: sim.failure, recs: S.chainLog.map((x) => x[S.role]).concat([phaseRecord(sim, S.role)]) };
  if (isHost()) sendEnd(r);
  let retry = -1;   // 失敗時：最近的起始點（和這次的起點不同才有意義）
  if (!ok && sim.failure) cpList().forEach((c, i) => { if (c.ci === S.ci && c.t <= sim.failure.t - 1) retry = i; });
  if (retry === S.cp || loop) retry = -1;
  const nextId = ok && !full ? PHASE_ORDER[PHASE_ORDER.indexOf(S.pid) + 1] : undefined;
  // 主按鈕只有一個：失敗＝倒回 10 秒（連線不能倒回，改成最近的起始點），通過＝下一階段
  const list = [];
  if (!ok && !netOn() && !loop) list.push(['r-rw', '倒回 10 秒再試', () => rewind(10)]);
  if (retry >= 0) list.push(['r-cp', `從 ${mmss(cpList()[retry].t)} ${cpList()[retry].name} 重打`, () => { S.cp = retry; restart(S.seed); }]);
  if (nextId) list.push(['r-next', `下一階段：${PHASES[nextId].name}`, () => { S.pid = nextId; S.cp = 0; rebuildCp(); savePrefs(); restart(randSeed()); }]);
  list.push(['r-again', '同一組再打一次', () => restart(S.seed)], ['r-new', '換一組隨機', () => restart(randSeed())]);
  showCard(resultHtml(r, S.role), list.map(([id, text], i) => `<button class="btn big${i === 0 ? ' primary' : ''}" id="${id}">${text}</button>`).join('') + '<button class="btn big" id="r-close">看場景</button><button class="btn big" id="r-lobby">回準備畫面</button>');
  for (const [id, , fn] of list) $(id).onclick = fn;
  $('r-lobby').onclick = toLobby;
}

// ------------------------------------------------------------------ main loop
let last = performance.now();
// 幀率顯示（每 0.5 秒更新；最慢一幀超過 40ms 時一併顯示）
const fpsMeter = { t0: 0, n: 0, worst: 0, text: '' };
function meterFps(now, rawDt) {
  if (!fpsMeter.t0) fpsMeter.t0 = now;
  fpsMeter.n++; fpsMeter.worst = Math.max(fpsMeter.worst, rawDt);
  if (now - fpsMeter.t0 < 500) return;
  const fps = fpsMeter.n * 1000 / (now - fpsMeter.t0);
  const text = `FPS ${Math.round(fps)}` + (fpsMeter.worst > 40 ? `・最慢 ${Math.round(fpsMeter.worst)}ms` : '');
  if (text !== fpsMeter.text) { $('fps').textContent = text; fpsMeter.text = text; $('fps').classList.toggle('bad', fps < 45 || fpsMeter.worst > 40); }
  fpsMeter.fps = fps; fpsMeter.last = fpsMeter.worst;
  fpsMeter.t0 = now; fpsMeter.n = 0; fpsMeter.worst = 0;
  updatePerfInfo();
}
/** 設定裡的效能資訊（每 0.5 秒）：給隊友回報卡頓時用。 */
function perfText() {
  const lines = [`FPS ${Math.round(fpsMeter.fps || 0)}（最慢一幀 ${Math.round(fpsMeter.last || 0)}ms）・視角 ${S.view}`];
  if (r3d && S.view !== '2d') {
    const p = r3d.perfInfo();
    lines.push(`3D 繪圖呼叫 ${p.calls}・三角形 ${p.tris}`, `畫面 ${p.w}×${p.h}（像素比 ${p.pr}，畫質 ${p.quality}）`, `顯示卡：${p.gpu}`);
  }
  lines.push(`瀏覽器：${navigator.userAgent.replace(/^Mozilla\/5\.0 /, '')}`);
  return lines.join('\n');
}
function updatePerfInfo() {
  const el = $('perfinfo');
  if (!el.offsetParent) return;   // 設定收起來時不更新
  el.textContent = perfText();
}

/** 一幀：推進模擬（固定步長）＋繪製。now 為 requestAnimationFrame 的時間戳。 */
function tick(now) {
  meterFps(now, now - last);
  const dt = Math.min(0.1, (now - last) / 1000); last = now;
  if (S.held) trySkill(S.held, false);   // 按住 GCD 鍵：冷卻快好時自動排隊
  if (menu.open && menu.want !== null) previewMenu();
  if (S.hold > 0 && !isGuest() && !document.hidden) { S.hold = Math.max(0, S.hold - dt); if (S.hold === 0) { S.phase = 'running'; syncUi(); if (isHost()) sendTick(); } }
  if (isGuest()) { guestTick(now, dt); audioTick(); }
  else if (S.phase === 'running' && !document.hidden) {
    S.acc = Math.min(0.25, S.acc + dt * (S.mode === 'guide' && !netOn() ? S.speed : 1));   // 連線時固定 1 倍速
    let n = 0;
    while (S.acc >= STEP && n < 15) {
      const sim = S.sim;
      sim.input = readInput();
      if (S.tape) S.tape.step(sim.input);
      sim.step(STEP);
      S.acc -= STEP; n++;
      if (sim.status === 'cleared' && fullMode() && S.ci < FULL_CHAIN.length - 1) { audioTick(); advanceChain(); continue; }
      if (sim.status !== 'running') break;
    }
    audioTick();
    if (S.sim.status === 'cleared' && PH().loop) nextRound();
    else if (S.sim.status !== 'running') { S.phase = 'ended'; syncUi(); showResult(); }
  } else if (au.live) audioTick();   // 剛暫停：讓還在響的聲音淡出
  if (isHost()) netHostTick(now);
  const sim = S.sim;
  const alpha = isGuest() ? Math.min(1, N.acc / STEP) : S.phase === 'running' && sim.status === 'running' ? Math.min(1, S.acc / STEP) : 1;
  if (S.screen === 'lobby') { if (r3d) { const pid = fullMode() ? chain()[cpList()[S.cp].ci] : S.pid; r3d.renderCine({ pid, look: LOOK[pid], now }); } return; }
  const sheet = menu.open ? menu.sheet : 0, side = stage.clientWidth < 1000 ? 0 : 296;
  const o = { assist: S.mode === 'guide', solo: S.party === 'solo', mini: S.view === 'both', pid: sceneOf(curPid()), now, alpha, wm, btarget: S.btarget, atarget: S.target, lift: sheet,
    pad: menu.open ? { l: 0, r: 0, t: 14, b: sheet + 10 } : { l: side, r: side, t: 52, b: 118 } };   // 2D 場地：避開左右欄、頂列與技能列
  if (S.view !== '3d') r2d.draw(sim, o);
  if (S.view !== '2d') r3d.render(sim, o);
  updateHud();
}
const LOOK = { p1: 'garuda', p2: 'ifrit', p3: 'titan', p4: 'ultima', p5: 'trio' };
function frame(now) { tick(now); requestAnimationFrame(frame); }

// ------------------------------------------------------------------ input
// 用滑鼠點過的按鈕、滑桿不留焦點，否則 Space 會變成再按一次那顆按鈕；用鍵盤操作時保留焦點
let viaPointer = false;
const dropFocus = (e) => { if (viaPointer && e.target.closest('button, summary, select, input[type=range], input[type=checkbox]')) document.activeElement.blur(); };
window.addEventListener('pointerdown', () => { viaPointer = true; }, { capture: true });
document.addEventListener('click', dropFocus);
document.addEventListener('change', dropFocus);
window.addEventListener('keydown', (e) => {
  if (e.ctrlKey || e.metaKey || e.altKey) return;
  viaPointer = false;
  const el = e.target, k = e.key.toLowerCase();
  if (el.matches('select, input:not([type=range]):not([type=checkbox])')) { if (k === 'escape') closeDlg(); return; }
  if (el.type === 'range' && k.startsWith('arrow')) return;
  sfx.unlock();
  if ((k === ' ' || k === 'enter') && el.matches('button, input')) return;
  // Esc：取消放標點 → 關視窗 → 開關戰鬥選單
  if (k === 'escape') {
    e.preventDefault();
    if (e.repeat) return;
    if (wm.tool) setWmTool(null); else if (dlgOpen()) closeDlg(); else if (menu.open) resumeMenu(); else openMenu();
    return;
  }
  if (dlgOpen()) return;
  if (k === 'v') { if (!r3d) return; const order = ['2d', '3d', 'both']; setView(order[(order.indexOf(S.view) + 1) % 3]); toast({ '2d': '2D 地圖', '3d': '3D', both: '3D＋小地圖' }[S.view]); return; }
  if (S.screen === 'lobby') {
    if (k === ' ') { e.preventDefault(); if (!e.repeat && hostOk()) startFight(); }
    else if (k === 'n' && hostOk()) { newRun(randSeed()); toast('已換一組隨機'); }
    return;
  }
  if (menu.open) {
    if (k === ' ') { e.preventDefault(); if (!e.repeat) resumeMenu(); }
    else if (isGuest()) return;
    else if (k === 'arrowleft' || k === 'arrowright') { e.preventDefault(); if (netOn()) menuJump(k === 'arrowleft' ? 'prev' : 'next'); else menuGo(menu.at + (k === 'arrowleft' ? -5 : 5)); }
    else if (k === 'r') restart(S.seed);
    else if (k === 'n') restart(randSeed());
    else if (k === 'g') giveUp();
    return;
  }
  const card = $('overlay').classList.contains('show');
  if (k === 'tab') { if (card) return; e.preventDefault(); if (!e.repeat) cycleBoss(e.shiftKey ? -1 : 1); return; }
  if (['w', 'a', 's', 'd', 'arrowup', 'arrowdown', 'arrowleft', 'arrowright'].includes(k)) { if (!card) { S.keys.add(k); e.preventDefault(); } return; }
  if (k === ' ') {
    e.preventDefault();
    if (e.repeat) return;
    if (!card) startPause(); else if (performance.now() - endedAt > 600) { const b = $('card').querySelector('.btn.primary'); if (b) b.click(); }   // 結算剛跳出來時不要誤按
  }
  else if (k === 'r') restart(S.seed);
  else if (k === 'n') restart(randSeed());
  else if (k === 'p') toggleDemo();
  else if (k === 'h') { if (stage.classList.toggle('nohud')) toast('介面已隱藏，再按 H 顯示'); }
  else if (k === 'f') acceptRaise();
  else if (k === 'g') giveUp();
  else if (/^[1-9]$/.test(k) && +k <= LOADOUT[S.role].length) {   // 技能列
    e.preventDefault();
    const id = LOADOUT[S.role][+k - 1];
    if (!e.repeat) trySkill(id, true);
    S.held = SKILLS[id].gcd ? id : null;
  }
});
window.addEventListener('keyup', (e) => {
  const k = e.key.toLowerCase();
  S.keys.delete(k);
  if (/^[1-9]$/.test(k)) S.held = null;
});
window.addEventListener('blur', () => { S.keys.clear(); S.held = null; });
// 房主切到背景：瀏覽器會暫停畫面更新（房間跟著停住），告訴隊員是房主切走了、不是連線問題
document.addEventListener('visibilitychange', () => { if (isHost() && N.link) N.link.send({ t: 'away', to: 'all', on: document.hidden }); });
window.addEventListener('pointerdown', () => sfx.unlock(), { capture: true });

// 放標點：點 2D 地圖／小地圖／3D 地面（攔在轉鏡頭之前）
stage.addEventListener('pointerdown', (e) => {
  if (!wm.tool) return;
  if (e.button === 2) { setWmTool(null); return; }
  const id = e.target.id;
  if (e.button !== 0 || (id !== 'c2d' && id !== 'c3d')) return;
  e.stopPropagation();
  const p = id === 'c2d' ? r2d.screenToWorld(e.clientX, e.clientY) : r3d.groundAt(e.clientX, e.clientY);
  if (p) useWmTool(p);
}, { capture: true });

let drag = null;
stage.addEventListener('pointerdown', (e) => {
  // 只有在 3D 畫面本身按下才轉鏡頭：按在隊伍列表、技能列等介面上不能搶走（pointer capture 會讓 click 送不到介面）
  if (S.screen !== 'fight' || S.view === '2d' || e.target.id !== 'c3d') return;
  drag = { x: e.clientX, y: e.clientY };
  stage.classList.add('dragging');
  try { stage.setPointerCapture(e.pointerId); } catch (_) { /* ignore */ }
});
stage.addEventListener('pointermove', (e) => {
  if (!drag || !r3d) return;
  r3d.orbit(-(e.clientX - drag.x) * 0.006, (e.clientY - drag.y) * 0.005);
  drag.x = e.clientX; drag.y = e.clientY;
});
const endDrag = () => { drag = null; stage.classList.remove('dragging'); };
stage.addEventListener('pointerup', endDrag);
// 點擊（按下到放開幾乎沒移動）＝選目標；拖曳是轉鏡頭
let tap = null;
stage.addEventListener('pointerdown', (e) => {
  const id = e.target.id;
  tap = e.button === 0 && !wm.tool && (id === 'c3d' || id === 'c2d') ? { x: e.clientX, y: e.clientY, t: performance.now(), id } : null;
});
stage.addEventListener('pointerup', (e) => {
  const tp = tap; tap = null;
  if (!tp || Math.hypot(e.clientX - tp.x, e.clientY - tp.y) > 6 || performance.now() - tp.t > 450) return;
  pickAt(e.clientX, e.clientY, tp.id === 'c3d' && r3d ? 'c3d' : 'c2d');
});
stage.addEventListener('pointercancel', endDrag);
stage.addEventListener('contextmenu', (e) => e.preventDefault());
stage.addEventListener('wheel', (e) => {
  if (S.screen !== 'fight' || S.view === '2d' || (e.target.id !== 'c3d' && e.target.id !== 'c2d')) return;
  e.preventDefault();
  r3d.zoom(Math.sign(e.deltaY));
}, { passive: false });

// ------------------------------------------------------------------ boot
r2d = new window.Renderer2D($('c2d'));
try { r3d = new window.Renderer3D($('c3d')); } catch (err) {
  console.error(err); r3d = null;
  segButtons('view').forEach((b) => { if (b.dataset.v !== '2d') { b.disabled = true; b.title = '此瀏覽器無法使用 WebGL'; } });
}
// 模型貼圖解碼、上傳顯示卡之前先蓋一層「載入中」（之後第一次出現的 Boss 才不會卡頓或沒有貼圖）
if (r3d) window.UWU_ASSETS.ready().then(() => { r3d.upload(); $('loading').remove(); }); else $('loading').remove();
$('g-next').innerHTML = '<div class="nx" hidden><b></b><span></span><i></i></div>'.repeat(3);
buildLobby();
buildMenu();
buildDlg();
buildWaymarks();
buildCamSettings();
buildQualitySetting();
buildAudioSettings();
buildNet();
new ResizeObserver(resizeAll).observe(stage);
S.seed = randSeed();
newRun(S.seed);
syncUi();
resizeAll();
requestAnimationFrame(frame);

window.__uwu = { S, N, netConnect, netLeave, wm, setWmTool, useWmTool, acceptRaise, trySkill, setTarget, giveUp, tick, newRun, restart, startFight, toLobby, openMenu, closeMenu, menuGo, menuJump, menuRole, rewind, menu, openDlg, closeDlg, setView, startPause, toggleDemo, rebuildCp, advanceChain, sfx, get sim() { return S.sim; }, get r3d() { return r3d; }, get r2d() { return r2d; }, get r2d() { return r2d; }, readInput };
})();
