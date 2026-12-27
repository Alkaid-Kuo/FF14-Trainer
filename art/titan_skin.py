"""泰坦的岩石皮膚：大中小三層龜裂岩板。每塊板先壓成平面，再有自己的高低與傾斜（下緣翹起、壓在下一塊上面），折邊銳利、縫窄而深，最深處透出熔光。
圖樣只由「推擠前的座標」決定（存成每個頂點的 px、py、pz），雕高模與畫貼圖用的是同一份，裂縫的顏色才會剛好落在溝裡。"""
import numpy as np
from scipy.spatial import cKDTree
from sculpt import *
from titan_body import SHO, ELB, WRI
import titan_head as head

REG = dict(trunk=('root', 'hips', 'spine', 'chest', 'neck', 'head', 'jaw', 'mane', 'mane2', 'mane3'), armU=('armU',), fore=('armL', 'hand'), leg=('legU', 'legL', 'foot'))
frame = lambda d: axes(-np.asarray(d) / np.linalg.norm(d), (0, 0, 1)).T      # 轉成「y 朝肢體根部」的座標
FRAMES = [(np.eye(3), (0.8, 1.7, 0.9)), (frame(ELB - SHO), (1.05, 0.62, 1.05)), (frame(WRI - ELB), (1.35, 0.72, 1.35)), (np.eye(3), (1.3, 0.8, 1.3))]


def region(bones):
    """每個頂點屬於哪一段（0 軀幹、1 上臂、2 前臂與手、3 腿）的權重。"""
    get = lambda ks: sum(np.maximum(bones.get(k, 0), np.maximum(bones.get(k + '.R', 0), bones.get(k + '.L', 0))) for k in ks); W = [np.asarray(get(v), F) for v in REG.values()]; n = max(np.size(w) for w in W); W = np.stack([np.broadcast_to(w, n) for w in W]); return W / np.maximum(W.sum(0), 1e-6)


def plates(P, reg, size, seed, amp=0.12, freq=1.2, jitter=0.95):
    """龜裂岩板。回傳 dict：id 第幾塊、e 離縫多遠（以板子大小為 1）、n 離岔口多遠、r／s 每塊板的亂數、t 板內沿走向的位置（往下／往肢體末端為正）、x 橫向位置。"""
    out = {k: np.zeros(len(P), F) for k in 'enrstx'}; out['id'] = np.zeros(len(P), np.int64); W = warp(P, amp, freq); W = np.where((reg == 0)[:, None], slope(W), W)
    for g, (M, sc) in enumerate(FRAMES):
        i = np.flatnonzero(reg == g)
        if not len(i): continue
        side = np.where(P[i, :1] < 0, -1.0, 1.0) if g else 1.0; Q = (W[i] * (side * (1, 0, 0) + (0, 1, 1)) if g else W[i]) @ M.T * sc / size + (side < 0) * 31.7 + g * 7.3
        for a in range(0, len(i), 150000):
            q = Q[a:a + 150000].astype(F); j = i[a:a + 150000]; c = np.floor(q).astype(np.int64); o = np.stack(np.meshgrid(*[(-1, 0, 1)] * 3, indexing='ij'), -1).reshape(-1, 3); k = c[:, None] + o[None]
            h = (k[..., 0] * 73856093 ^ k[..., 1] * 19349663 ^ k[..., 2] * 83492791 ^ seed * 2654435761) & 0xffffffff; h = (h ^ h >> 15) * 2246822519 & 0xffffffff; h = (h ^ h >> 13) * 3266489917 & 0xffffffff; h = h ^ h >> 16
            rnd = lambda b: (h >> b & 1023).astype(F) / 1023; s = k + 0.5 + (np.stack([rnd(0), rnd(10), rnd(20)], -1) - 0.5) * jitter; d = s - q[:, None]; near = (d * d).sum(2).argmin(1); w = np.arange(len(q)); p = d[w, near]
            m = d - p[:, None]; L = np.sqrt((m * m).sum(2)); L[w, near] = 1e9; b = ((d + p[:, None]) * 0.5 * m).sum(2) / np.maximum(L, 1e-6); b[w, near] = 1e9; b = np.partition(b, 1, axis=1)[:, :2]
            hh = h[w, near]; out['id'][j] = hh * 4 + g; out['e'][j], out['n'][j] = b[:, 0], b[:, 1]; out['r'][j] = (hh * 7919 >> 5 & 1023) / 1023; out['s'][j] = (hh * 104729 >> 7 & 1023) / 1023; out['t'][j] = p[:, 1]; out['x'][j] = p[:, 0]
    return out


def relief(c, tilt=0.45):
    """一塊板的高低：亂數高度＋往末端翹起＋左右歪一點，邊緣圓下去、縫是一道窄溝。約 -0.6～0.6。"""
    return 0.4 * (c['r'] - 0.5) + tilt * c['t'] + 0.5 * (c['s'] - 0.5) * c['x'] - 0.3 * np.exp(-c['e'] * 9) - 0.22 * smooth(0.07, 0.0, c['e'])


def slab(c, tilt=0.5):
    """切平的岩塊：每塊一個斜面，塊與塊之間直接落差（沒有圓角）。約 -0.5～0.5。"""
    return 0.45 * (c['r'] - 0.5) + tilt * c['t'] + 0.6 * (c['s'] - 0.5) * c['x']


CREST = 5.0      # 胸口紋章的高度
BIG, MID, SMALL = (0.7, 3, 0.16, 1.1), (0.3, 11, 0.055, 2.4), (0.1, 23, 0.015, 5.0)      # 大中小三層：(板子大小, 亂數種子, 扭曲幅度, 頻率)


def slope(P):
    """軀幹的岩層走向：從前後中線往兩側斜下去。回傳把斜面攤平後的座標。"""
    a = np.arctan2(np.abs(P[:, 0]), np.abs(P[:, 2]) + 0.4); return P + np.column_stack([0 * a, 0.62 * a, 0 * a])


def pleats(P):
    """胸口的岩褶：從紋章往外放射，越遠越往下垂，寬窄不一。回傳 (高低 -0.5～0.5, 強度 0～1)。"""
    x, y, z = np.abs(P[:, 0]), P[:, 1] - CREST, P[:, 2]; u = np.arctan2(x, z + 0.3) * 1.75; r = np.hypot(u, y) + 1e-4; th = np.arctan2(y + 0.15 * r * r, u) + 0.13 * noise(P * (0.9, 1.3, 0.9) + 4) + 0.03 * noise(P * (2.6, 4, 2.6)); v = th * 5.2 + 0.3 * np.sin(th * 7 + 1) + 0.3
    saw = lambda v: (lambda f: smooth(0.0, 0.13, f) * (1 - 0.85 * f) - 0.32)(v - np.floor(v)); far = smooth(0.9, 1.35, r + 0.25 * noise(P * 1.3 + 9)); on = smooth(0.12, 0.3, r) * smooth(2.9, 1.9, r) * smooth(-0.4, 0.3, z) * smooth(-0.78, -0.52, th) * smooth(1.5, 1.2, th)
    return mix(saw(v), 0.8 * saw(v * 2 + 0.2) + 0.25 * saw(v), far), on


def abdomen(P):
    """腹肌：中線一道深溝，幾道橫溝往兩側淡掉，外側兩條直溝斷斷續續。回傳 (溝兩側的凹陷 0～1, 溝底的細縫 0～1, 範圍 0～1, 第幾塊)。"""
    W = warp(warp(P, 0.07, 1.2), 0.025, 3.6); x, y, z = np.abs(W[:, 0]), W[:, 1], W[:, 2]; s = np.arctan2(x, z + 0.25) * 1.75; side = np.interp(y, [2.4, 3.2, 3.9, 4.5], [0.5, 0.6, 0.62, 0.74]); rim = side + np.interp(y, [2.4, 3.3, 4.4], [0.42, 0.44, 0.3]); o = (s > side) * 1.0; brk = lambda c, lo=0.25: lo + (1 - lo) * smooth(-0.35, 0.3, noise(P * 1.5 + c)); g, n, k = 0 * s, 0 * s, 0 * s
    def cut(d, w): nonlocal g, n; g = np.maximum(g, w * np.exp(-np.abs(d) * 11)); n = np.maximum(n, w * smooth(0.045, 0.0, np.abs(d)))
    cut(s, 1.0); cut(s - side, 0.55 * brk(11)); cut(s - rim, 0.6 * brk(23)); fade = smooth(rim + 0.1, side * 0.7, s)
    for y0, y1, bow in ((4.74, 4.66, 0.1), (4.17, 4.08, 0.06), (3.69, 3.54, 0.03), (3.18, 3.06, -0.02), (2.4, 2.36, -0.08)): ln = y - ((1 - o) * (y0 + bow * (1 - (s / side * 2 - 1) ** 2) - 0.05) + o * (y1 - 0.45 * (s - side))); cut(ln, (0.55 + 0.4 * fade) * brk(y0 * 7, 0.6)); k += ln > 0
    return g, n, smooth(rim + 0.12, rim - 0.12, s) * smooth(-0.1, 0.4, z) * smooth(4.9, 4.66, y) * smooth(2.28, 2.42, y), (k * 4 + o * 2 + (W[:, 0] > 0)).astype(np.int64)


def folds(P, reg, f=1.0):
    """順著肢體（軀幹則是橫著斜下去）的長岩褶：平緩的脊、窄而深的谷。0（谷底）～1。"""
    Q = np.where((reg == 0)[:, None], slope(P) * (0.95, 2.3, 0.95), 0)
    for i, m in ((1, (1.9, 0.75, 1.9)), (2, (2.0, 0.85, 2.0)), (3, (1.7, 1.0, 1.7))): Q = np.where((reg == i)[:, None], (P * (np.where(P[:, :1] < 0, -1, 1) * (1, 0, 0) + (0, 1, 1))) @ FRAMES[i][0].T * m + i * 5.1, Q)
    return np.tanh(np.abs(noise(warp(Q * f, 0.22, 1.1) + f * 3)) * 5.5)


lot = lambda i: np.modf(np.sin((i + 2.0) * 12.9898) * 43758.5)[0] % 1.0      # 塊號 → 0～1 的亂數
cut_ = lambda P, reg: np.where(reg == 0, 0.8 * np.maximum(smooth(-0.35, 0.25, P[:, 2]), smooth(5.5, 5.9, P[:, 1]) * smooth(-1.0, -0.2, P[:, 2])) * smooth(0.7, 1.4, np.hypot(P[:, 0], P[:, 1] - CREST)), 1.0)      # 哪裡切成平面的岩塊：四肢全部、軀幹正面與側面；背後維持一層壓一層的圓潤岩層


def flat(k, ids, amount, most):
    """把每一塊壓成平面，最多移動 most（免得彎得太厲害的地方被拉破）。"""
    d = facet(k.V, k.N, np.unique(ids, return_inverse=True)[1], amount) - k.V; L = np.linalg.norm(d, axis=1, keepdims=True); k.V = (k.V + d * np.minimum(1, most / np.maximum(L, 1e-6))).astype(F); k.N = normals(k.V, k.F)


def push(k):
    P0 = k.V.copy(); reg = region(k.bones); hard = reg.argmax(0); skin = k.g('skin'); tip = sum(np.maximum(k.bones.get(b + '.R', 0), k.bones.get(b + '.L', 0)) for b in ('hand', 'foot')); tip = np.clip(tip * np.ones(len(P0)), 0, 1); S = smoother(len(P0), k.F); soft = lambda d, n=2: d if n == 0 else soft(S @ d, n - 1)
    g, n, calm, bid = abdomen(P0); calm = calm * (hard == 0); pl, on = pleats(P0); on = on * (hard == 0) * (1 - calm); quiet = np.maximum(0.7 * calm, 0.92 * on); rock = cut_(P0, hard) * (1 - quiet); a = plates(P0, hard, *BIG); b = plates(P0, hard, *MID)
    k.push(soft(skin * (0.14 * pl * on + 0.06 * (folds(P0, hard) - 0.6) * (1 - quiet) * (1 - 0.6 * rock) + 0.12 * relief(a) * (1 - quiet) * (1 - rock) * (1 - 0.65 * tip))))
    k.N = normals(k.V, k.F); n0, V0 = k.N, k.V; flat(k, a['id'], skin * 0.95 * rock * (1 - tip), 0.13); flat(k, b['id'], skin * rock * (0.6 + 0.3 * tip), 0.06); flat(k, np.where(calm > 0.5, bid, 99), skin * 0.5 * smooth(0.5, 0.9, calm), 0.05)      # 切平：先大塊、再中塊；腹肌一格一面
    crk = lambda c, w: smooth(w, 0.0, c['e']); k.push(soft(skin * (rock * (0.15 * slab(a, 0.42) * (1 - 0.7 * tip) - 0.05 * crk(a, 0.06) + 0.045 * slab(b) - 0.016 * crk(b, 0.08)) + calm * (0.035 - 0.11 * g - 0.05 * n + 0.05 * (lot(bid) - 0.5)) + (1 - quiet) * (1 - rock) * (0.013 * relief(b) + 0.02 * (folds(P0, hard, 2.3) - 0.6)) + 0.012 * fbm(P0 * 1.8, 3)), 1)); k.V = (V0 + soft(k.V - V0, 1)).astype(F); k.N = normals(k.V, k.F); k.P0, k.N0, k.reg, k.tip = P0, n0, reg, tip


def fields(k): return dict(px=k.P0[:, 0], py=k.P0[:, 1], pz=k.P0[:, 2], nx=k.N0[:, 0], ny=k.N0[:, 1], nz=k.N0[:, 2], tip=k.tip.astype(F), **{f'g{i}': k.reg[i] for i in range(4)})


def lava(P, N, reg, a, b, tip):
    """熔光的位置：前臂最多，往上爬到上臂末端；側腹、大腿次之，肩緣零星。粗的走大板的縫、順著走斷掉，旁邊再岔出細的；側腹的岔口積成一小灘。回傳 (亮線 0～1, 兩側烤紅的暈 0～1)。"""
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; d = ELB - SHO; down = (np.column_stack([x, y, z]) - SHO) @ d / (d @ d); flank = (reg == 0) * smooth(0.7, 1.15, x) * smooth(4.2, 3.6, y) * smooth(2.2, 2.6, y) * smooth(-0.9, 0.0, z); thigh = (reg == 3) * smooth(0.6, 1.0, y); fore = (reg == 2) * (1 - smooth(0.35, 0.8, tip)); edge = (reg == 1) * (0.25 + 0.75 * smooth(0.6, 1.0, down)) + 0.3 * (reg == 0) * smooth(5.7, 6.1, y)
    n = noise(P * 0.9 + 3) + 0.75 * noise(P * 1.9 + 8); on = np.clip(smooth(-0.15, 0.35, n + 0.3 * fore + 0.12 * flank - 0.05 * thigh - 0.3 * (edge > 0)) * np.clip(fore + flank + thigh + edge, 0, 1), 0, 1); fork = smooth(0.16, 0.03, a['n']); w = 0.021 * on * (1 + 0.6 * noise(P * 3.1 + 12)) * (1 - 0.6 * fork) + 0.045 * (flank > 0.5) * on * fork * smooth(0.0, 0.4, noise(P * 1.7 + 30))
    v = 0.034 * smooth(0.25, 0.6, on * np.exp(-a['e'] * 3.6) + 0.45 * noise(P * 2.2 + 21) - 0.2 - 0.12 * thigh); flat = []
    for c, (size, *more) in ((a, BIG), (b, MID)):      # 裂縫面剛好貼著表面時會亮成一大塊：往裡面再量一次，離縫越遠表示縫越平貼，連光暈一起淡掉
        i = np.flatnonzero((on > 0.02) & (c['e'] < 0.3)); far = 0 * i + 0.0; n = N[i] * (np.where(P[i, :1] < 0, -1, 1) * (1, 0, 0) + (0, 1, 1)); m = np.ones(len(P))
        for g, (M, sc) in enumerate(FRAMES): far += (reg[i] == g) * 0.18 * np.linalg.norm(n @ M.T * sc, axis=1)
        m[i] = 1 - smooth(0.5, 0.76, plates(P[i] - N[i] * 0.18 * size, reg[i], size, *more)['e'] / far); flat.append(m)
    return np.maximum(smooth(w, w * 0.3, a['e']) * smooth(0.15, 0.45, on) * flat[0], smooth(v, v * 0.3, b['e']) * (v > 0.004) * 0.8 * flat[1]), np.maximum(np.exp(-a['e'] * 10) * on * flat[0], 0.7 * np.exp(-b['e'] * 9) * v / 0.034 * flat[1])


def look(q=1.0):
    def go(V, N, f):
        z0 = 0 * f['T']; m = lambda k: f.get(k, z0); cv = np.clip(f['cv'], -1, 1); T = f['T']; skin = m('skin'); P = np.column_stack([f['px'], f['py'], f['pz']]) if 'px' in f else V; reg = np.stack([m(f'g{i}') for i in range(4)]).argmax(0) if 'g0' in f else z0.astype(int)
        a, b, c = plates(P, reg, *BIG), plates(P, reg, *MID), plates(P, reg, *SMALL); hd = 'px' not in f; body = (reg == 0) * (not hd); body_arm = (reg < 2) * (not hd); gab, dab, calm, bid = abdomen(P); rab = lot(bid); calm = calm * body; pl, on = pleats(P); on = on * body * (1 - calm); quiet = np.maximum(0.45 * calm, 0.65 * on); cv = cv * (1 - 0.5 * on); rock = cut_(P, reg) * (1 - quiet) * (not hd)
        crk = lambda k, w: smooth(w, 0.0, k['e']); ca, cb, cc = crk(a, 0.035) * (1 - quiet), crk(b, 0.06) * (1 - quiet) * smooth(-0.5, 0.0, noise(P * 1.9 + 7)), crk(c, 0.12) * (1 - 0.4 * quiet) * smooth(-0.35, 0.15, noise(P * 2.7 + 17))
        edg = lambda k, w: smooth(w * 3.4, w * 1.4, k['e']) * (1 - crk(k, w)) * smooth(-0.35, 0.3, k['t'] + 0.25 * noise(P * 4.3 + 9)); edge = np.clip(edg(a, 0.035) + 0.7 * edg(b, 0.06), 0, 1) * (1 - quiet) * (not hd)      # 岩塊的折邊：只有翹起來的那一側磨亮
        pit = body_arm * smooth(5.7, 5.2, P[:, 1]) * smooth(4.1, 4.5, P[:, 1]) * np.exp(-((np.abs(P[:, 0]) - 1.68) / 0.26) ** 2)      # 腋下：舉手時會拉長，做成沒有紋路的暗面才看不出來
        net, halo = lava(P, np.column_stack([f['nx'], f['ny'], f['nz']]) if 'px' in f else N, reg, a, b, m('tip')); net, halo = net * skin, halo * skin
        big, mid, fine, pore = fbm(P * 0.7, 3), fbm(P * 3.1, 4), fbm(P * 14, 3), noise(P * 60); w = warp(P, 0.07, 2.3); grain_ = noise(w * (15, 3.2, 15)) * 0.6 + noise(w * (34, 7, 34) + 5) * 0.4; ridge = 1 - np.abs(noise(warp(P, 0.05, 5) * (6, 11, 6))) * 2; fd, ff = (np.tanh(np.abs(noise(warp(V, 0.05, 5) * (8, 15, 8) * s)) * 5.5) for s in (1, 2.4)) if hd else (folds(P, reg, s) for s in (2.3, 6.5))
        t = 0.385 + 0.14 * big + 0.13 * mid + 0.17 * (mix(a['r'], rab, calm) - 0.5) + 0.13 * (b['r'] - 0.5) + 0.08 * (c['r'] - 0.5) + 0.07 * fine + 0.04 * pore + 0.06 * grain_ + (0.5 if hd else 0.34) * cv + 0.22 * edge; t = mix(t, 0.24, pit); dark = (1 - calm * np.clip(0.75 * dab + 0.35 * gab, 0, 0.85)) * (1 - 0.55 * (1 - quiet) * (1 - 0.8 * rock) * smooth(0.35, 0.0, fd)) * (1 - 0.6 * on * smooth(-0.1, -0.3, pl)) * (1 - 0.8 * ca) * (1 - 0.7 * cb) * (1 - 0.5 * cc)
        col = ramp(t, 0x070707, 0x161615, 0x302e2c, 0x5f5c58, 0xa8a29a); warm = smooth(-0.4, 0.5, noise(P * 0.8 + 50) + 0.5 * (a['s'] - 0.5) + 0.35 * smooth(4.0, 6.0, P[:, 1]) - 0.3 * smooth(2.6, 1.0, P[:, 1])); col = col * mix(np.array((0.94, 0.93, 1.08)), np.array((1.07, 1.02, 0.86)), warm[:, None]) * dark[:, None]
        col = mix(col, ramp(halo, 0x1a0b05, 0x5a200a, 0xc45a14), (halo * 0.6)[:, None]); col = mix(col, rgb(0xff9a30), net[:, None])
        if not hd: gx, gy = np.abs(P[:, 0]), P[:, 1] - CREST; rr = np.hypot(gx, gy); au = on * smooth(0.95, 0.3, rr + 0.25 * noise(P * 2.2 + 40)) * smooth(-0.02, 0.22, pl) * smooth(0.15, -0.1, np.abs(noise(P * (3, 9, 3) + 60)) - 0.25); col = mix(col, ramp(0.45 + 0.5 * cv + 0.3 * fine, 0x3a2408, 0x8a6020, 0xc89a3c), (0.75 * au)[:, None])      # 金絲從紋章沿著岩褶往外爬
        col = col * skin[:, None] + (ramp(1 - T + 0.15 * grain_ + 0.1 * cv, 0xcabb9c, 0x8f7f69, 0x443a31, 0x1c1614) * m('nail')[:, None]) + ramp(0.42 + 0.4 * mid + 0.4 * fine + 0.4 * cv, 0x3a2408, 0x8a6020, 0xd8a840, 0xffe090) * m('gold')[:, None] + rgb(0xffb020) * m('eye')[:, None] + rgb(0x3a0f0a) * m('gum')[:, None] + rgb(0xe0d0a0) * m('tooth')[:, None]
        if hd:      # 頭髮：雕出來的髮束與頭皮上往後梳的髮絲
            hr = m('hair'); st = z0.copy(); i = np.flatnonzero(hr > 0.02); ac, lf, al, _, ii = grain(V[i], head.LOCKS); st[i] = 0.25 * noise(np.column_stack([ac * 36, al * 0.9 + ii * 3.7, lf * 34])) + 0.55 * noise(np.column_stack([ac * 80 + 5, al * 1.4 + ii * 1.3, lf * 60])) + 0.5 * noise(np.column_stack([ac * 180 + 9, al * 2.2 + ii * 2.1, lf * 120]))
            d, ph, dist = head.scalp(V); s1, s2 = noise(np.column_stack([ph * 9, dist * 2.2, z0])), noise(np.column_stack([ph * 26, dist * 3.5, z0 + 7])); sc = smooth(-0.03, 0.09, d + 0.05 * s1 + 0.05 * s2) * skin * (1 - m('tooth')); st = st * hr + sc * (0.7 * s1 + 0.6 * s2)
            white = ramp(0.56 + 0.5 * st + 0.14 * cv, 0x6d686f, 0x918b91, 0xaea8ab, 0xc9c4c2); root = smooth(0.0, 0.34, d); col = mix(col, white * (0.45 + 0.55 * root)[:, None], (sc * (0.55 + 0.45 * root))[:, None]) + white * hr[:, None]
            L = head.local(V); x = np.abs(L[:, 0]); spot = lambda c, r: np.exp(-(((np.column_stack([x, L[:, 1], L[:, 2]]) - c) / r) ** 2).sum(1)); lit = spot((0.1, 0.14, 0.46), (0.1, 0.045, 0.12)) + spot((0.27, 0.23, 0.34), (0.1, 0.05, 0.14)) + spot((0, -0.02, 0.52), (0.05, 0.13, 0.12)) + 0.7 * spot((0.1, -0.1, 0.5), (0.06, 0.04, 0.08)) + spot((0.29, -0.05, 0.36), (0.1, 0.07, 0.14)) + 0.7 * spot((0, -0.35, 0.5), (0.2, 0.05, 0.12)) + 0.6 * spot((0, -0.54, 0.45), (0.12, 0.07, 0.12)); col = col * (1 + skin * (0.35 + 1.3 * np.clip(lit, 0, 1)))[:, None]      # 眉骨、鼻樑、顴骨、下唇提亮，遠看五官才分得出來
        col = np.clip(col * (1 + (0.5 if q == 1 else 0.5 * (1 - 0.7 * m('hair'))) * np.clip(cv, 0, 1) - 0.6 * np.clip(-cv, 0, 1) * (1 - 0.6 * m('hair')))[:, None], 0, 1)
        emi = mix(rgb(0xff6404), rgb(0xffb422), net[:, None]) * (net * 0.62 + halo ** 2 * 0.06)[:, None] + rgb(0xffb030) * (m('eye') * 0.6)[:, None]
        h = (1 - 0.9 * pit) * skin * (0.007 * fine + 0.0015 * pore + 0.004 * grain_ + (0.008 * ridge * (1 - 0.6 * calm) + (0.014 * (fd - 0.6) + 0.007 * (ff - 0.6)) * (1 - 0.6 * calm)) * (1 - 0.85 * rock) - 0.042 * ca - 0.028 * cb - 0.013 * cc + 0.02 * (slab(c) if q == 1 else 0) * (1 - 0.5 * quiet) - 0.012 * net) + m('nail') * 0.004 * grain_
        if hd: h = h + 0.011 * st + 0.006 * sc
        rough = skin * np.clip(0.8 + 0.06 * mid + 0.06 * fine - 0.3 * np.clip(cv, 0, 0.8) + 0.1 * (b['s'] - 0.5) - 0.22 * edge + 0.2 * pit, 0.42, 1) + 0.4 * (1 - skin); return col, np.clip(rough + (0.12 * hr if hd else 0), 0.25, 1), 0.9 * m('gold'), np.clip(emi, 0, 1), h / q
    return go


def push_head(k):
    """頭：額頭往上放射的皺紋、下巴一層層皺褶、頭皮上往後梳的髮溝、馬尾順著長的細溝。"""
    V, skin = k.V, k.g('skin'); L = head.local(V); d, ph, dist = head.scalp(V); th = np.arctan2(L[:, 0], np.abs(L[:, 1] + 0.05) + 0.03); face = smooth(0.0, 0.25, L[:, 2]) * smooth(0.08, -0.04, d); v = lambda n: np.tanh(np.abs(n) * 5) - 0.6; wr = v(noise(np.column_stack([th * 4.2, L[:, 1] * 1.3, 0 * th + 3]))); low = v(noise(warp(L, 0.05, 5) * (3.2, 11, 3.2)))
    j = cKDTree(head.TAIL).query(V)[1]; r = V - head.TAIL[j]; a = np.arctan2((r * head.TN[j]).sum(1), (r * head.TB[j]).sum(1)); s = j / 48; gr = v(noise(np.column_stack([np.cos(a) * 5, np.sin(a) * 5, s * 2.6]))) + 0.5 * v(noise(np.column_stack([np.cos(a) * 12, np.sin(a) * 12, s * 4 + 9])))
    k.push(skin * (0.03 * wr * face * smooth(0.12, 0.26, L[:, 1]) + 0.022 * low * face * smooth(-0.3, -0.45, L[:, 1]) + smooth(-0.02, 0.1, d) * (0.014 + 0.016 * v(noise(np.column_stack([ph * 5, dist * 1.5, 0 * d])))) + 0.004 * fbm(V * 6, 3)) + k.g('hair') * sum(k.bones.get(b, 0) for b in ('mane', 'mane2', 'mane3')) * 0.016 * gr)
