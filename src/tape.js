/* 一局的操作紀錄（倒回用）。模擬核心沒有亂數與時鐘：同一組隨機、同樣的操作重跑一次，結果完全相同。
   所以只記錄每一步的移動輸入與技能等操作；「倒回到某一刻」＝重新建立模擬、照紀錄重跑到那一刻。 */
(function (root) {
'use strict';
const { Sim } = root.UWU;
const STEP = 1 / 60;
const EPS = STEP / 2;
const clone = (o) => JSON.parse(JSON.stringify(o));

/** 操作套用到模擬。n 是「第幾步之前」發生的。 */
const OPS = {
  skill: (sim, id, tg, bt) => { sim.useSkill(sim.playerSlot, id, tg, bt); },
  raise: (sim) => { sim.acceptRaise(sim.playerSlot); },
  auto: (sim, on) => { sim.setPlayerAuto(on); },
  death: (sim, mode) => { sim.keepGoing = mode === 'continue'; sim.stopOnDeath = mode !== 'continue'; },
  skip: (sim, t) => { sim.fastForward(t - EPS); },   // 由 AI 代打到 t
};

class Tape {
  /** o：{ chain: 階段代號陣列, seedOf(pid), role, variant(pid), death }；segs 由 begin／next／seek 建立。 */
  constructor(o, segs) { this.o = o; this.segs = segs; }
  get seg() { return this.segs[this.segs.length - 1]; }
  get ci() { return this.seg.ci; }
  /** 從第 ci 階段的 t 秒開始一局（t＝0 從倒數開始；之前的部分由 AI 打完）。回傳 { tape, sim }。 */
  static begin(o, ci, t) {
    const tape = new Tape(o, [{ ci, extra: {}, inp: [], ops: t > 0 ? [[0, 'skip', t]] : [] }]);
    return { tape, sim: tape.play(tape.seg, Infinity).sim };
  }
  make(seg) {
    const pid = this.o.chain[seg.ci];
    return new Sim(Object.assign({ phase: pid, seed: this.o.seedOf(pid), playerSlot: this.o.role, stopOnDeath: true, onDeath: this.o.death, variant: this.o.variant(pid), remote: [] }, clone(seg.extra)));
  }
  /** 記錄一步的移動輸入（每次 sim.step 之前）。 */
  step(input) { this.seg.inp.push(input.x, input.z); }
  /** 記錄一個操作；要在實際套用的同時呼叫。 */
  op(kind, ...args) { this.seg.ops.push([this.seg.inp.length / 2, kind, ...args]); }
  /** 完整體驗進到下一階段：extra 是接續上一階段的位置、倒地者等。 */
  next(extra) { this.segs.push({ ci: this.ci + 1, extra: clone(extra), inp: [], ops: [] }); }

  /** 照紀錄重跑一段到 t 為止。回傳 { sim, seg }：seg 是剪到那一刻的紀錄。 */
  play(seg, t) {
    const sim = this.make(seg), n = seg.inp.length / 2, ops = [];
    let i = 0, k = 0;
    while (sim.t < t - EPS && sim.status === 'running') {
      if (k < seg.ops.length && seg.ops[k][0] === i) {
        const op = seg.ops[k][1] === 'skip' ? [i, 'skip', Math.min(seg.ops[k][2], t)] : seg.ops[k];
        k++; ops.push(op); OPS[op[1]](sim, ...op.slice(2));
      } else if (i < n) {
        sim.input = { x: seg.inp[i * 2], z: seg.inp[i * 2 + 1] };
        sim.step(STEP); i++;
      } else break;
    }
    return { sim, seg: { ci: seg.ci, extra: seg.extra, inp: seg.inp.slice(0, i * 2), ops } };
  }

  /** 倒回（或往後跳）到第 ci 階段的 t 秒。回傳 { tape, sim, mine }；mine：到那一刻為止是不是玩家自己打的那一局。
      打過的時間照紀錄重跑；沒打到的時間由 AI 接著打；接不下去（例如已經失敗）就從這個階段開頭全部由 AI 打。原本的紀錄不變。 */
  seek(ci, t) {
    const at = this.segs.findIndex((s) => s.ci === ci);
    if (at >= 0) {
      const r = this.play(this.segs[at], t), segs = this.segs.slice(0, at).concat([r.seg]), last = r.seg.ops[r.seg.ops.length - 1];
      const byAi = last !== undefined && last[1] === 'skip' && last[0] === r.seg.inp.length / 2;   // 停在 AI 代打的那一段裡
      if (r.sim.status === 'running' && Math.abs(r.sim.t - t) < STEP * 1.5) return { tape: new Tape(this.o, segs), sim: r.sim, mine: !byAi };
      if (r.sim.status === 'running' && r.sim.t < t) {
        const tape = new Tape(this.o, segs);
        tape.op('skip', t); OPS.skip(r.sim, t);
        if (r.sim.status === 'running') return { tape, sim: r.sim, mine: false };
      }
    }
    return Object.assign(Tape.begin(this.o, ci, t), { mine: false });
  }
  /** 換職位接著打：同一組隨機、同一刻，前面全部由 AI 打。 */
  as(role, ci, t) { return Tape.begin(Object.assign({}, this.o, { role }), ci, t); }
}

root.UWU.Tape = Tape;
})(typeof window !== 'undefined' ? window : globalThis);
