/* 音效：全部用 WebAudio 即時合成，不需要音檔。第一次按鍵／點擊後才會啟動（瀏覽器限制）。
   每個音效由幾層疊成（低頻撞擊、噪音質地、殘響），再依照發聲位置放到左右聲道。 */
(function (root) {
'use strict';
const PI = Math.PI;

class Sfx {
  constructor() { this.ctx = null; this.master = null; this.vol = 0.6; this.muted = false; this.lastPlay = {}; }

  /** 由使用者手勢呼叫：建立或喚醒 AudioContext。 */
  unlock() {
    if (this.ctx) { if (this.ctx.state === 'suspended') this.ctx.resume(); return; }
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return;
    this.setup(new AC());
  }
  /** 建立共用的節點與噪音素材。c 也可以是 OfflineAudioContext（檢查音效用）。 */
  setup(c) {
    const comp = c.createDynamicsCompressor(), limit = c.createDynamicsCompressor(), wet = c.createGain(), conv = c.createConvolver();
    comp.threshold.value = -18; comp.ratio.value = 4; comp.attack.value = 0.004; comp.release.value = 0.18;
    limit.threshold.value = -4; limit.knee.value = 2; limit.ratio.value = 20; limit.attack.value = 0.001; limit.release.value = 0.08;
    comp.connect(limit); limit.connect(c.destination);
    this.master = c.createGain(); this.master.connect(comp);
    // 殘響：空曠場地的回音，用遞減的噪音當脈衝響應
    const ir = c.createBuffer(2, Math.floor(c.sampleRate * 1.9), c.sampleRate);
    for (let ch = 0; ch < 2; ch++) { const d = ir.getChannelData(ch); let lp = 0; for (let i = 0; i < d.length; i++) { const u = i / d.length; lp += ((Math.random() * 2 - 1) - lp) * (0.75 - 0.6 * u); d[i] = lp * Math.pow(1 - u, 3.2) * (i < c.sampleRate * 0.012 ? 0 : 1); } }
    conv.buffer = ir; this.wet = wet; wet.connect(conv); conv.connect(this.master);
    // 噪音素材：白（空氣）、粉紅（風、火）、棕（地鳴）、火星爆裂、碎石滾落
    const make = (sec, fn) => { const b = c.createBuffer(1, Math.floor(c.sampleRate * sec), c.sampleRate); fn(b.getChannelData(0), c.sampleRate); return b; }, rnd = () => Math.random() * 2 - 1;
    this.buf = {
      white: make(2, (d) => { for (let i = 0; i < d.length; i++) d[i] = rnd(); }),
      pink: make(3, (d) => { let a = 0, b = 0, e = 0; for (let i = 0; i < d.length; i++) { const w = rnd(); a = 0.99765 * a + w * 0.099046; b = 0.963 * b + w * 0.2965164; e = 0.57 * e + w * 1.0526913; d[i] = (a + b + e + w * 0.1848) * 0.2; } }),
      brown: make(3, (d) => { let a = 0; for (let i = 0; i < d.length; i++) { a = (a + rnd() * 0.02) / 1.02; d[i] = a * 3.5; } }),
      crackle: make(3, (d, sr) => { for (let k = 0; k < 190; k++) { const at = Math.floor(Math.random() * (d.length - 900)), v = Math.pow(Math.random(), 2.2), len = sr * (0.0012 + 0.005 * Math.random()); for (let i = 0; i < len * 4 && at + i < d.length; i++) d[at + i] += rnd() * v * Math.exp(-i / len); } }),
      debris: make(3, (d, sr) => { for (let k = 0; k < 150; k++) { const at = Math.floor((k + Math.random()) / 150 * (d.length - 6000)), v = 0.25 + 0.4 * Math.random(), len = sr * (0.006 + 0.02 * Math.random()), f = 180 + Math.random() * 900; for (let i = 0; i < len * 5 && at + i < d.length; i++) d[at + i] += (Math.sin(i / sr * 2 * PI * f) * 0.6 + rnd() * 0.5) * v * Math.exp(-i / len); } }),
    };
    this.curve = (() => { const n = 1024, a = new Float32Array(n); for (let i = 0; i < n; i++) { const x = i / (n - 1) * 2 - 1; a[i] = Math.tanh(x * 5) * 0.75; } return a; })();
    this.ctx = c; this.newBus(); this.applyVol();
  }
  setVolume(vol, muted) { this.vol = vol; this.muted = muted; this.applyVol(); }
  applyVol() { if (this.master) this.master.gain.value = this.muted ? 0 : this.vol * 1.1; }
  ready() { return !!this.ctx && this.ctx.state === 'running' && !this.muted && this.vol > 0; }

  /** 正在響的聲音快速淡出（暫停、倒回時，長的蓄力聲才不會繼續響）。 */
  hush() {
    if (!this.ctx) return;
    for (const g of [this.bus, this.busWet]) g.gain.setTargetAtTime(0, this.ctx.currentTime, 0.04);
    this.newBus();
  }
  newBus() { this.bus = this.ctx.createGain(); this.busWet = this.ctx.createGain(); this.bus.connect(this.master); this.busWet.connect(this.wet); }

  // ---------------------------------------------------------------- 積木
  /** 音量包絡：a 秒升到 v，維持到 hold 秒，再遞減到 dur 結束。 */
  env(g, t0, dur, v, a, hold) {
    g.gain.setValueAtTime(0.0001, t0); g.gain.exponentialRampToValueAtTime(v, t0 + a);
    if (hold > a) g.gain.setValueAtTime(v, t0 + hold);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
  }
  /** 音：slide 到幾 Hz；dirt：加一點破音（低頻在小喇叭上也聽得到）。 */
  tone(freq, dur, o) {
    const c = this.ctx, t0 = c.currentTime + (o.delay || 0), osc = c.createOscillator(), g = c.createGain();
    osc.type = o.type || 'sine'; osc.frequency.setValueAtTime(freq, t0);
    if (o.slideTo) osc.frequency.exponentialRampToValueAtTime(o.slideTo, t0 + dur * (o.slideAt || 1));
    if (o.vib) { const l = c.createOscillator(), d = c.createGain(); l.frequency.value = o.vib; d.gain.value = freq * (o.vibAmt || 0.02); l.connect(d); d.connect(osc.frequency); l.start(t0); l.stop(t0 + dur + 0.05); }
    this.env(g, t0, dur, o.vol, o.attack || 0.006, o.hold || 0);
    if (o.dirt) { const w = c.createWaveShaper(); w.curve = this.curve; osc.connect(w); w.connect(g); } else osc.connect(g);
    g.connect(this.out); osc.start(t0); osc.stop(t0 + dur + 0.05);
  }
  /** 噪音：kind 素材、filter 濾波器從 freq 掃到 freqTo；am：音量抖動的頻率（火焰、狂風）。 */
  noise(kind, dur, o) {
    const c = this.ctx, t0 = c.currentTime + (o.delay || 0), src = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain(), b = this.buf[kind];
    src.buffer = b; src.loop = true; src.playbackRate.value = o.rate || 1;
    f.type = o.filter || 'lowpass'; f.Q.value = o.q || 0.7; f.frequency.setValueAtTime(o.freq, t0);
    if (o.freqTo) f.frequency.exponentialRampToValueAtTime(o.freqTo, t0 + dur * (o.sweep || 1));
    if (o.back) f.frequency.exponentialRampToValueAtTime(o.back, t0 + dur);
    this.env(g, t0, dur, o.vol, o.attack || 0.008, o.hold || 0);
    src.connect(f); f.connect(g);
    if (o.am) { const l = c.createOscillator(), d = c.createGain(), m = c.createGain(); l.frequency.value = o.am; d.gain.value = o.amAmt || 0.35; m.gain.value = 1; l.connect(d); d.connect(m.gain); g.connect(m); m.connect(this.out); l.start(t0); l.stop(t0 + dur + 0.05); } else g.connect(this.out);
    src.start(t0, Math.random() * (b.duration - 0.5)); src.stop(t0 + dur + 0.05);
  }
  /** 撞擊：短促的低頻下滑＋一下悶響，所有重擊的底。 */
  thump(v, f, dur, delay) {
    this.tone(f * 2.6, 0.09, { vol: v * 0.7, slideTo: f, delay }); this.tone(f, dur, { vol: v, slideTo: f * 0.45, delay, dirt: true });
    this.noise('brown', dur * 0.7, { freq: 420, freqTo: 70, vol: v * 0.9, delay });
    this.noise('pink', 0.16, { filter: 'bandpass', freq: 1100, freqTo: 420, q: 0.6, vol: v * 0.9, attack: 0.002, delay });      // 中頻的敲擊聲：筆電喇叭放不出低頻時也聽得到
  }
  /** 野獸吼聲：帶粗糙抖動的低鋸齒波，通過像喉嚨的三個共鳴。base：基本頻率。 */
  roar(base, dur, v, delay) {
    const c = this.ctx, t0 = c.currentTime + (delay || 0), g = c.createGain(), sh = c.createWaveShaper(), am = c.createGain(), l1 = c.createOscillator(), d1 = c.createGain(), l2 = c.createOscillator(), d2 = c.createGain();
    sh.curve = this.curve; l1.frequency.value = 34; d1.gain.value = base * 0.11; l1.connect(d1); l2.frequency.value = 21; d2.gain.value = 0.4; am.gain.value = 0.7; l2.connect(d2); d2.connect(am.gain);
    for (const [k, w] of [[1, 0.5], [1.013, 0.4], [0.5, 0.5]]) {
      const o = c.createOscillator(), og = c.createGain(); o.type = 'sawtooth'; og.gain.value = w;
      o.frequency.setValueAtTime(base * k * 0.75, t0); o.frequency.exponentialRampToValueAtTime(base * k * 1.3, t0 + dur * 0.18); o.frequency.exponentialRampToValueAtTime(base * k * 0.62, t0 + dur);
      d1.connect(o.frequency); o.connect(og); og.connect(sh); o.start(t0); o.stop(t0 + dur + 0.05);
    }
    sh.connect(am); this.env(g, t0, dur, v, 0.05, dur * 0.5);
    for (const [f0, f1, q, w] of [[360, 620, 2.2, 1], [900, 1350, 3, 0.55], [2300, 2700, 3.5, 0.22]]) { const f = c.createBiquadFilter(), fg = c.createGain(); f.type = 'bandpass'; f.Q.value = q; fg.gain.value = w; f.frequency.setValueAtTime(f0, t0); f.frequency.exponentialRampToValueAtTime(f1, t0 + dur * 0.25); f.frequency.exponentialRampToValueAtTime(f0 * 0.8, t0 + dur); am.connect(f); f.connect(fg); fg.connect(g); }
    g.connect(this.out); for (const l of [l1, l2]) { l.start(t0); l.stop(t0 + dur + 0.05); }
    this.noise('pink', dur * 0.9, { filter: 'bandpass', freq: 700, freqTo: 1300, back: 500, sweep: 0.3, q: 0.8, vol: v * 0.5, attack: 0.06, hold: dur * 0.4, am: 21, delay });
    this.tone(base * 0.5, dur, { vol: v * 0.5, slideTo: base * 0.32, attack: 0.05, dirt: true, delay });
  }
  /** 一陣風：頻率掃上去再掉下來。 */
  gust(dur, v, lo, hi, o) { this.noise('pink', dur, Object.assign({ filter: 'bandpass', freq: lo, freqTo: hi, back: lo * 0.8, sweep: 0.35, q: 1.1, vol: v, attack: dur * 0.12 }, o)); this.noise('white', dur * 0.8, Object.assign({ filter: 'bandpass', freq: lo * 2.4, freqTo: hi * 2.2, back: lo * 2, sweep: 0.3, q: 1.6, vol: v * 0.22, attack: dur * 0.1 }, o)); }
  /** 火焰：低沉的轟＋呼呼的燃燒＋劈啪。 */
  flames(dur, v, o) { this.noise('pink', dur, Object.assign({ filter: 'lowpass', freq: 1500, freqTo: 380, vol: v, attack: 0.03, hold: dur * 0.25, am: 13, amAmt: 0.3 }, o)); this.noise('brown', dur, Object.assign({ freq: 300, freqTo: 90, vol: v * 0.9, attack: 0.02, hold: dur * 0.2 }, o)); this.noise('crackle', dur * 1.15, Object.assign({ filter: 'highpass', freq: 1200, vol: v * 0.8, attack: 0.02, hold: dur * 0.4 }, o)); }
  /** 岩石：裂開的脆響＋碎石滾落。 */
  stones(dur, v, o) { this.noise('white', 0.07, Object.assign({ filter: 'bandpass', freq: 1900, q: 0.8, vol: v * 0.8, attack: 0.002 }, o)); this.noise('debris', dur, Object.assign({ filter: 'lowpass', freq: 3200, freqTo: 900, vol: v * 1.3, attack: 0.004, hold: dur * 0.2, rate: 0.8 }, o)); this.noise('brown', dur * 0.7, Object.assign({ freq: 500, freqTo: 120, vol: v * 0.8 }, o)); }
  /** 蓄力上升音：越來越高、越來越亮，在 dur 秒停住。 */
  rise(dur, v, f0, f1, type) { for (const k of [1, 1.503, 2.01]) this.tone(f0 * k, dur + 0.1, { type: type || 'sawtooth', vol: v / (k * 1.6), slideTo: f1 * k, slideAt: 0.92, attack: dur * 0.7, hold: dur * 0.94, vib: 7, vibAmt: 0.012 }); }

  /** 鷹嘯：高頻滑音（先上揚再下滑）＋快速顫音＋氣聲，兩段「咿——啊」。 */
  eagle(delay, len, f0, f1, f2, vol) {
    const c = this.ctx, t0 = c.currentTime + delay, out = c.createGain(), bp = c.createBiquadFilter(), lfo = c.createOscillator(), depth = c.createGain();
    this.env(out, t0, len, vol, 0.04, len * 0.55);
    bp.type = 'bandpass'; bp.Q.value = 2.5; bp.frequency.setValueAtTime(f1 * 1.1, t0); bp.frequency.exponentialRampToValueAtTime(f2 * 1.2, t0 + len); bp.connect(out); out.connect(this.out);
    lfo.frequency.value = 28; depth.gain.value = f1 * 0.035; lfo.connect(depth);
    for (const [type, mult, w] of [['sawtooth', 1, 0.55], ['triangle', 2.01, 0.25]]) {
      const o = c.createOscillator(), og = c.createGain(); o.type = type; og.gain.value = w;
      o.frequency.setValueAtTime(f0 * mult, t0); o.frequency.exponentialRampToValueAtTime(f1 * mult, t0 + len * 0.18); o.frequency.exponentialRampToValueAtTime(f2 * mult, t0 + len);
      depth.connect(o.frequency); o.connect(og); og.connect(bp); o.start(t0); o.stop(t0 + len + 0.05);
    }
    lfo.start(t0); lfo.stop(t0 + len + 0.05);
    this.noise('white', len * 0.9, { filter: 'bandpass', freq: f1 * 1.2, freqTo: f2, q: 3, vol: vol * 0.25, delay });
  }

  /** 播放。power：0～1，影響音量與長度；pan：-1 左～1 右；dur：蓄力類音效要持續幾秒。同一音效 90ms 內只播一次，避免同時判定時爆音。 */
  play(name, power, opt) {
    if (!this.ready()) return;
    const c = this.ctx, now = c.currentTime, o = opt || {}, S = SOUNDS[name];
    if (this.lastPlay[name] !== undefined && now - this.lastPlay[name] < 0.09) return;
    this.lastPlay[name] = now;
    const pan = c.createStereoPanner(), send = c.createGain(), g = c.createGain(); pan.pan.value = o.pan || 0; send.gain.value = S.wet || 0; g.gain.value = (o.gain || 1) * LEVEL[name];
    g.connect(pan); pan.connect(this.bus); pan.connect(send); send.connect(this.busWet); this.out = g;
    S.play.call(this, power === undefined ? 0.6 : power, o.dur || 1);
  }
}

/** 音效表：play(p 強度, d 秒數)，this＝Sfx。wet：殘響多寡。 */
const SOUNDS = {
  // ---- 介面與提示（乾淨、短，不加殘響，戰鬥聲中也聽得出來）
  count: { play() { this.tone(880, 0.13, { type: 'square', vol: 0.09 }); } },
  go: { play() { this.tone(1320, 0.3, { type: 'square', vol: 0.11 }); this.tone(660, 0.3, { type: 'triangle', vol: 0.12 }); } },
  markMe: { play() { this.tone(988, 0.14, { type: 'triangle', vol: 0.34 }); this.tone(1480, 0.26, { type: 'triangle', vol: 0.32, delay: 0.11 }); this.tone(2960, 0.2, { vol: 0.07, delay: 0.11 }); } },
  mark: { play() { this.tone(784, 0.12, { type: 'triangle', vol: 0.06 }); } },
  target: { play() { this.tone(1175, 0.05, { type: 'square', vol: 0.045 }); this.tone(1568, 0.07, { type: 'triangle', vol: 0.05, delay: 0.04 }); } },
  skill: { play() { this.tone(1046, 0.07, { type: 'triangle', vol: 0.07 }); } },
  charge: { play() { [660, 880, 1175].forEach((f, i) => this.tone(f, 0.28, { vol: 0.12, delay: i * 0.08 })); } },
  clear: { wet: 0.2, play() { [523, 659, 784, 1047].forEach((f, i) => this.tone(f, i === 3 ? 0.7 : 0.22, { type: 'triangle', vol: 0.16, delay: i * 0.12 })); } },
  fail: { wet: 0.2, play() { [440, 370, 311].forEach((f, i) => this.tone(f, 0.4, { type: 'triangle', vol: 0.13, delay: i * 0.18 })); } },
  phase: { wet: 0.3, play() { [392, 523, 784].forEach((f, i) => this.tone(f, 0.5, { vol: 0.12, delay: i * 0.15 })); } },
  raised: { wet: 0.3, play() { [784, 988, 1319].forEach((f, i) => this.tone(f, 0.35, { vol: 0.12, delay: i * 0.09 })); } },
  death: { play() { this.tone(523, 0.5, { type: 'sawtooth', vol: 0.05, slideTo: 130 }); } },
  deathMe: { wet: 0.2, play() { this.tone(392, 0.9, { type: 'sawtooth', vol: 0.12, slideTo: 82 }); this.tone(55, 0.7, { vol: 0.3, slideTo: 30 }); } },
  lb: { wet: 0.4, play() { [262, 330, 392, 523, 659].forEach((f, i) => this.tone(f, 0.9, { type: 'triangle', vol: 0.1, delay: i * 0.05 })); this.gust(1.1, 0.25, 500, 2600); this.thump(0.4, 60, 0.9, 0.25); } },
  knock: { wet: 0.2, play() { this.gust(0.45, 0.4, 500, 1700); } },
  cast: { play() { this.noise('pink', 0.55, { filter: 'bandpass', freq: 500, freqTo: 2600, q: 1.4, vol: 0.12, attack: 0.15 }); this.tone(392, 0.45, { type: 'triangle', vol: 0.04, slideTo: 587, attack: 0.08 }); } },

  // ---- 共用的判定聲
  boom: { wet: 0.25, play(p) { this.thump(0.25 + 0.3 * p, 62, 0.35 + 0.35 * p); this.noise('pink', 0.35 + 0.4 * p, { freq: 2200, freqTo: 180, vol: 0.2 + 0.3 * p }); } },
  stack: { wet: 0.2, play() { this.thump(0.42, 70, 0.45); this.noise('white', 0.12, { filter: 'bandpass', freq: 1500, q: 0.7, vol: 0.2, attack: 0.002 }); this.tone(196, 0.5, { type: 'triangle', vol: 0.12, slideTo: 98 }); this.noise('pink', 0.5, { freq: 1400, freqTo: 220, vol: 0.25 }); } },
  raidwide: { wet: 0.5, play(p) { this.thump(0.3 + 0.25 * p, 50, 1.2); this.noise('pink', 1.4, { freq: 3000, freqTo: 110, vol: 0.3 + 0.2 * p, hold: 0.15 }); } },
  erupt: { wet: 0.25, play(p) { this.thump(0.25 + 0.2 * p, 58, 0.5); this.flames(0.75 + 0.35 * p, 0.3 + 0.2 * p); } },          // 地火噴發、光輝炎柱
  flare: { wet: 0.15, play() { this.flames(0.55, 0.3); } },      // 灼熱咆哮在補師身上的週期傷害
  gust: { wet: 0.25, play(p) { this.gust(0.6 + 0.4 * p, 0.4 + 0.3 * p, 380, 1500); this.noise('brown', 0.4, { freq: 300, freqTo: 90, vol: 0.2 * p }); } },
  feathers: { wet: 0.15, play() { for (let i = 0; i < 6; i++) { const d = i * 0.035 + Math.random() * 0.02; this.noise('white', 0.09, { filter: 'bandpass', freq: 3200 + Math.random() * 1800, freqTo: 1400, q: 2, vol: 0.16, attack: 0.002, delay: d }); this.tone(190 + Math.random() * 60, 0.08, { type: 'triangle', vol: 0.12, slideTo: 90, delay: d + 0.02 }); } } },   // 羽毛插進地面
  spikes: { wet: 0.25, play(p) { this.thump(0.22 + 0.2 * p, 56, 0.45); this.stones(0.7 + 0.4 * p, 0.26 + 0.16 * p); } },         // 大地之重
  zap: { wet: 0.3, play(p) { this.tone(1900, 0.32, { type: 'sawtooth', vol: 0.09 + 0.05 * p, slideTo: 210, dirt: true }); this.noise('white', 0.3, { filter: 'bandpass', freq: 4200, freqTo: 900, q: 0.8, vol: 0.16 + 0.1 * p, attack: 0.002 }); this.thump(0.18 + 0.2 * p, 66, 0.4); } },
  rock: { wet: 0.3, play() { this.thump(0.4, 52, 0.55); this.stones(1.1, 0.4); this.noise('brown', 0.9, { freq: 700, freqTo: 140, vol: 0.4, am: 17 }); } },   // 地裂、岩石落地

  // ---- 迦樓羅：風
  windup: { wet: 0.2, play(p, d) { this.noise('pink', Math.min(1.6, d), { filter: 'bandpass', freq: 320, freqTo: 900, q: 1.6, vol: 0.13, attack: Math.min(1.1, d * 0.7), am: 6 }); } },
  slash: { wet: 0.25, play() { this.gust(0.7, 0.75, 480, 2300, { attack: 0.03 }); this.noise('white', 0.22, { filter: 'bandpass', freq: 5200, freqTo: 1700, q: 1.6, vol: 0.2, attack: 0.012 }); this.noise('brown', 0.45, { freq: 380, freqTo: 90, vol: 0.32 }); } },
  spin: { wet: 0.2, play() { for (let i = 0; i < 3; i++) this.gust(0.26, 0.34 + i * 0.12, 420 + i * 120, 1500 + i * 450, { delay: i * 0.13 }); this.gust(0.95, 0.65, 420, 1900, { delay: 0.4 }); this.noise('brown', 0.5, { freq: 340, freqTo: 80, vol: 0.35, delay: 0.42 }); } },
  song: { wet: 0.5, play(p, d) { for (const [f, k] of [[415, 1], [622, 0.6], [830, 0.4]]) this.tone(f, d + 0.25, { type: 'triangle', vol: 0.085 * k, slideTo: f * 1.19, attack: d * 0.5, hold: d * 0.9, vib: 5.5, vibAmt: 0.02 }); this.noise('pink', d + 0.2, { filter: 'bandpass', freq: 620, freqTo: 1500, q: 7, vol: 0.4, attack: d * 0.6, hold: d * 0.9, am: 5 }); } },   // 寒風之歌：像吹過縫隙的風鳴
  flap: { wet: 0.2, play() { this.noise('pink', 0.2, { filter: 'lowpass', freq: 900, freqTo: 220, vol: 0.55, attack: 0.03 }); this.gust(0.75, 0.75, 360, 1500, { delay: 0.08 }); this.noise('brown', 0.45, { freq: 320, freqTo: 80, vol: 0.4, delay: 0.1 }); } },
  stormRise: { wet: 0.4, play(p, d) { this.noise('pink', d + 0.15, { filter: 'bandpass', freq: 260, freqTo: 1500, q: 2.4, vol: 0.42, attack: d * 0.85, am: 7 }); this.noise('brown', d + 0.1, { freq: 160, freqTo: 420, vol: 0.4, attack: d * 0.8 }); } },
  storm: { wet: 0.55, play() { this.thump(0.42, 48, 1.1); this.gust(1.7, 0.95, 420, 2300, { attack: 0.03 }); this.gust(1.4, 0.5, 300, 1200, { delay: 0.3, am: 9 }); } },
  wings: { wet: 0.15, play() { for (let i = 0; i < 2; i++) this.noise('pink', 0.2, { filter: 'lowpass', freq: 750, freqTo: 200, vol: 0.34, attack: 0.05, delay: i * 0.2 }); } },
  eagle: { wet: 0.35, play() { this.eagle(0, 0.55, 2100, 3300, 2500, 0.32); this.eagle(0.5, 0.95, 2600, 3100, 1500, 0.36); } },

  // ---- 伊弗利特：火與獸吼
  growl: { wet: 0.2, play(p, d) { this.roar(46, Math.min(1.5, d * 0.7), 0.2); } },
  dash: { wet: 0.3, play() { this.noise('pink', 0.75, { filter: 'bandpass', freq: 380, freqTo: 1900, back: 260, sweep: 0.25, q: 0.8, vol: 0.85, attack: 0.05 }); this.flames(0.85, 0.42, { delay: 0.06 }); this.thump(0.45, 55, 0.6, 0.12); this.roar(74, 0.55, 0.22); } },
  inhale: { wet: 0.1, play() { this.noise('pink', 0.3, { filter: 'bandpass', freq: 500, freqTo: 1500, q: 1.4, vol: 0.3, attack: 0.22 }); } },
  breath: { wet: 0.25, play() { this.flames(1.15, 0.72); this.noise('white', 0.9, { filter: 'bandpass', freq: 2400, freqTo: 1100, q: 0.6, vol: 0.12, attack: 0.04, hold: 0.4 }); this.thump(0.25, 60, 0.4, 0.1); } },
  gasp: { wet: 0.15, play(p, d) { this.noise('pink', d, { filter: 'bandpass', freq: 320, freqTo: 1200, q: 1.3, vol: 0.32, attack: d * 0.8 }); } },
  roar: { wet: 0.5, play() { this.roar(82, 1.35, 0.62); this.roar(61, 1.1, 0.3, 0.05); } },
  slam: { wet: 0.3, play() { this.thump(0.55, 50, 0.6); this.stones(0.5, 0.26); } },
  fireRise: { wet: 0.35, play(p, d) { this.noise('brown', d + 0.1, { freq: 140, freqTo: 620, vol: 0.6, attack: d * 0.85, am: 11 }); this.noise('pink', d + 0.1, { filter: 'bandpass', freq: 300, freqTo: 1100, q: 1, vol: 0.3, attack: d * 0.85 }); this.noise('crackle', d, { filter: 'highpass', freq: 1500, vol: 0.3, attack: d * 0.6 }); } },
  hellfire: { wet: 0.55, play() { this.thump(0.62, 46, 1.4); this.flames(2.0, 0.8); this.roar(58, 1.2, 0.26, 0.05); } },

  // ---- 泰坦：岩石與地鳴
  rumble: { wet: 0.25, play(p, d) { this.noise('brown', d + 0.05, { freq: 130, freqTo: 300, vol: 0.45, attack: d * 0.75, am: 13 }); this.noise('debris', d, { filter: 'lowpass', freq: 1500, vol: 0.16, attack: d * 0.5, rate: 0.7 }); } },
  stomp: { wet: 0.3, play() { this.thump(0.6, 46, 0.6); this.stones(0.55, 0.2); } },
  swing: { play() { this.noise('pink', 0.24, { filter: 'bandpass', freq: 260, freqTo: 900, q: 0.9, vol: 0.45, attack: 0.1 }); } },
  punch: { wet: 0.25, play() { this.thump(0.65, 58, 0.5); this.noise('white', 0.06, { filter: 'bandpass', freq: 1300, q: 0.6, vol: 0.4, attack: 0.001 }); this.stones(0.8, 0.36); } },
  grind: { wet: 0.25, play(p, d) { this.noise('brown', d + 0.05, { freq: 170, freqTo: 520, vol: 0.55, attack: d * 0.8, am: 19, amAmt: 0.5 }); this.noise('debris', d, { filter: 'bandpass', freq: 600, q: 0.6, vol: 0.3, attack: d * 0.5, rate: 0.55 }); } },
  heave: { wet: 0.45, play() { this.noise('pink', 0.5, { filter: 'bandpass', freq: 240, freqTo: 1500, q: 0.8, vol: 0.5, attack: 0.28 }); this.thump(0.62, 44, 1.0, 0.3); this.stones(1.5, 0.42, { delay: 0.3 }); } },
  fury: { wet: 0.55, play() { this.thump(0.65, 42, 1.6); this.stones(1.9, 0.5); this.noise('brown', 2.1, { freq: 520, freqTo: 90, vol: 0.7, am: 9 }); this.noise('pink', 1.0, { freq: 2800, freqTo: 200, vol: 0.32 }); } },
  jump: { wet: 0.2, play() { this.thump(0.35, 60, 0.4); this.gust(0.9, 0.45, 260, 1300, { delay: 0.05 }); } },
  quake: { wet: 0.5, play() { this.thump(0.7, 40, 1.6); this.stones(1.6, 0.48); this.noise('brown', 2.3, { freq: 300, freqTo: 70, vol: 0.6, attack: 0.05, am: 8 }); } },     // 泰坦落地
  stone: { wet: 0.2, play(p, d) { this.noise('brown', Math.min(1.4, d), { freq: 260, freqTo: 700, vol: 0.35, attack: 0.5, am: 23, amAmt: 0.5 }); this.noise('debris', Math.min(1.4, d), { filter: 'bandpass', freq: 900, q: 0.8, vol: 0.25, attack: 0.3 }); } },

  // ---- 究極神兵：機械與能量
  power: { wet: 0.3, play(p, d) { this.rise(d, 0.07 + 0.03 * p, 82, 330); this.noise('white', d + 0.05, { filter: 'bandpass', freq: 900, freqTo: 5200, q: 3, vol: 0.05, attack: d * 0.85 }); this.tone(52, d, { vol: 0.2, attack: d * 0.4, hold: d * 0.8, slideTo: 74, dirt: true }); } },
  laser: { wet: 0.4, play() { this.tone(2300, 0.75, { type: 'sawtooth', vol: 0.12, slideTo: 170, dirt: true }); this.tone(236, 0.7, { type: 'square', vol: 0.1, slideTo: 104, hold: 0.25, vib: 38, vibAmt: 0.05 }); this.noise('white', 0.75, { filter: 'bandpass', freq: 5200, freqTo: 800, q: 0.7, vol: 0.32, attack: 0.003, hold: 0.12 }); this.thump(0.45, 54, 0.7); } },
  shot: { wet: 0.25, play() { this.tone(620, 0.3, { type: 'sawtooth', vol: 0.12, slideTo: 1500, dirt: true }); this.noise('white', 0.28, { filter: 'bandpass', freq: 1600, freqTo: 4200, q: 1.4, vol: 0.18, attack: 0.02 }); } },
  summon: { wet: 0.55, play(p, d) { for (const f of [98, 116.5, 147, 233]) this.tone(f, d + 0.4, { type: 'sawtooth', vol: 0.045, attack: d * 0.35, hold: d * 0.8, vib: 4.2, vibAmt: 0.01 }); this.noise('pink', d + 0.2, { filter: 'bandpass', freq: 380, freqTo: 1300, q: 2.5, vol: 0.25, attack: d * 0.7 }); } },
  ultimaRise: { wet: 0.55, play(p, d) { this.rise(d, 0.11, 55, 440); for (const f of [110, 164.8, 220, 261.6]) this.tone(f, d + 0.1, { type: 'triangle', vol: 0.05, attack: d * 0.6, hold: d * 0.94 }); this.noise('brown', d + 0.1, { freq: 120, freqTo: 700, vol: 0.55, attack: d * 0.9, am: 12 }); this.noise('white', d, { filter: 'bandpass', freq: 700, freqTo: 6500, q: 2.5, vol: 0.08, attack: d * 0.95 }); } },
  ultima: { wet: 0.8, play() { this.thump(0.85, 38, 2.2); this.noise('pink', 2.6, { freq: 5200, freqTo: 120, vol: 0.8, hold: 0.3 }); this.tone(1800, 1.3, { type: 'sawtooth', vol: 0.09, slideTo: 60, dirt: true }); for (const f of [110, 164.8, 220]) this.tone(f, 2.4, { type: 'triangle', vol: 0.12, slideTo: f * 0.5, hold: 0.4 }); } },
  dark: { wet: 0.7, play(p, d) { const L = Math.min(5, d); for (const f of [73.4, 77.8, 110, 155.6]) this.tone(f, L, { type: 'sawtooth', vol: 0.04, attack: L * 0.3, hold: L * 0.6, vib: 3.1, vibAmt: 0.015 }); this.noise('pink', L, { filter: 'bandpass', freq: 420, freqTo: 260, q: 6, vol: 0.2, attack: L * 0.3, am: 4.3, amAmt: 0.5 }); } },   // 拉哈布雷亞詠唱
};

/** 每個音效的音量校準（倍率）：判定聲最大、蓄力聲次之、介面聲最小；自己被點名的提示聲要蓋得過戰鬥聲。 */
const LEVEL = { ultima: 0.98, hellfire: 0.88, fury: 1.40, storm: 2.11, heave: 1.15, quake: 1.19, raidwide: 1.23, roar: 1.26, lb: 1.76, breath: 0.73, dash: 1.06, laser: 1.02, eagle: 0.95, punch: 1.92, rock: 1.59, erupt: 1.00, flare: 0.79, stack: 6.22, spin: 1.24, slash: 1.93, flap: 1.15, boom: 3.24, stomp: 3.85, spikes: 1.06, zap: 3.02, slam: 1.51, gust: 1.22, feathers: 2.45, jump: 1.30, knock: 1.90, ultimaRise: 1.06, song: 0.86, fireRise: 0.87, stormRise: 1.11, grind: 1.24, shot: 2.47, power: 0.88, summon: 1.23, rumble: 1.84, growl: 1.39, gasp: 0.96, inhale: 1.53, wings: 1.83, stone: 1.45, swing: 1.23, dark: 1.44, windup: 1.80, markMe: 1.06, deathMe: 3.29, clear: 0.91, fail: 1.87, phase: 0.95, raised: 0.98, charge: 0.99, go: 2.00, count: 4.62, death: 2.96, cast: 1.76, mark: 4.91, target: 1.92, skill: 6.41 };

Sfx.SOUNDS = SOUNDS; Sfx.LEVEL = LEVEL;
root.Sfx = Sfx;
if (typeof module !== 'undefined') module.exports = Sfx;
})(typeof window !== 'undefined' ? window : globalThis);
