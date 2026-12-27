"""伊弗利特的共用部分：關節位置、骨頭、雕刻用的小工具、起伏與上色。各部位在 ifrit_*.py。
比例從參考圖量：全高 7（肩胛隆起頂），肩高約七成、臀高約五成，身體很短，手腳又長又大。建模姿勢左右對稱，一手撐地、一手懸著的站姿在 rigs.js 用反向運動學擺。"""
import numpy as np
from sculpt import *

V = v3; S = dict(side=True); Y = V((0, 1, 0))
U = lambda q: V(q) / np.linalg.norm(V(q))
# ---------------------------------------------------------------- 關節（+x 側）
SHO, ELB, WRI = V((1.5, 5.05, 0.35)), V((2.15, 3.15, -0.1)), V((2.2, 0.98, 2.1))
HIP, KNE, ANK, FOO = V((0.75, 3.4, -1.6)), V((1.5, 2.4, -0.5)), V((1.62, 1.2, -2.3)), V((1.66, 0.3, -1.8))
SPUR = V((0.8, 5.62, -0.25))      # 背刺的根
# 頸到臀的中軸：(y, z, 半徑)
AX = np.array([(4.76, 2.6, 0.34), (4.82, 2.15, 0.42), (4.96, 1.62, 0.54), (5.24, 1.08, 0.7), (5.62, 0.48, 0.82), (5.36, -0.24, 0.72), (4.5, -0.98, 0.55), (3.74, -1.6, 0.56), (3.55, -2.1, 0.55)])
ax = catmull(AX, 80)
TAIL = [V(p) for p in ((0, 3.55, -2.1), (0, 3.4, -2.95), (0, 3.52, -3.8), (0, 3.95, -4.55), (0, 4.6, -5.05), (0, 5.25, -5.3))]; tc = catmull(TAIL, 20)
HEAD, HP, HK = V((0, 4.78, 2.72)), 0.14, 1.02      # 頭的位置、低頭角度、大小
HR = euler(HP, 0, 0); at = lambda *q: HEAD + HR @ (V(q) * HK); dr = lambda *q: HR @ V(q)
bone_at = lambda z: 'neck' if z > 1.85 else 'chest' if z > -0.35 else 'spine' if z > -1.2 else 'hips'
PR = ('armU', 'armL', 'hand', 'legU', 'legL')
BONES = [('root', None, (0, 0, 0)), ('hips', 'root', (0, 3.5, -1.6)), ('spine', 'hips', (0, 4.1, -1.0)), ('chest', 'spine', (0, 4.8, -0.25)), ('neck', 'chest', (0, 4.95, 1.75)), ('head', 'neck', at(0, 0, -0.35)), ('jaw', 'head', at(0, -0.17, 0.02))]
BONES += pair('armU', 'chest', SHO) + pair('cap', 'chest', SHO) + pair('armL', 'armU', ELB, PR) + pair('hand', 'armL', WRI, PR) + pair('fing', 'hand', WRI + (0.02, -0.23, 1.07), PR) + pair('spur', 'chest', SPUR)
BONES += pair('legU', 'hips', HIP) + pair('legL', 'legU', KNE, PR) + pair('foot', 'legL', ANK, PR) + [(f'tail{i + 1}', f'tail{i}' if i else 'hips', tc[i * 5]) for i in range(4)]
BONES = [(a, b, tuple(float(x) for x in c)) for a, b, c in BONES]; NAMES = [b[0] for b in BONES]


# ---------------------------------------------------------------- 雕刻小工具
def mus(s, pts, r, bone, k=0.1, n=8, **q): s.add(tube(pts, r, n, bone=bone, k=k, **{**S, **q}))      # 一束肌肉：兩端細、中間粗，順著骨頭走


def spike(s, pts, w, th, up, bone, mat='spur', n=12, p=1.7, k=0.05): s.add(blade(pts, w, th, up, n, p, bone=bone, mat=mat, k=k, **S))


def rock(c, n, f, w, L, t, seed=0, lip=0.5, r=0.2, ridge=0.36, wall=0.32, **kw):
    """有稜角的厚甲塊：n 朝外、f 朝翹起的唇邊；w 半寬、L 半長、t 半厚。頂面兩個斜面夾一道中脊，唇邊是鈍 V 形、底下往內凹。T 是離周圍邊線的距離（0 在邊上、1 在中間）。lip：唇邊多翹；r：稜角磨圓的程度；ridge：頂面兩側多斜；wall：側壁多斜。"""
    c, n = V(c), U(n); f = U(V(f) - n * (V(f) @ n)); u = np.cross(n, f); q = np.random.RandomState(seed); j = lambda: q.uniform(-0.09, 0.09, 3)
    P = [((1, 0, wall), w), ((-1, 0, wall), w), ((0.5, 1, -0.45), L), ((-0.5, 1, -0.45), L), ((0, -1, 0.3), L), ((ridge, -0.3 * lip, 1), t), ((-ridge, -0.3 * lip, 1), t), ((0, 0.55, 1), t + 0.42 * L), ((0, 0, -1), t)]
    P = [(U(V(a) + j() * (i < 8)), o * (1 + q.uniform(-0.07, 0.07))) for i, (a, o) in enumerate(P)]; e = r * min(w, L, t)
    def g(X, Y_, Z_):
        x, y, z = X - c[0], Y_ - c[1], Z_ - c[2]; a, b, h = (x * k[0] + y * k[1] + z * k[2] for k in (u, f, n)); d = edge = None
        for i, (m, o) in enumerate(P):
            v = a * m[0] + b * m[1] + h * m[2] - o
            if i < 5: edge = v if edge is None else np.maximum(edge, v)
            d = v if d is None else np.maximum(d, v) + np.maximum(e - np.abs(d - v), 0) ** 2 / (4 * e)
        return d, np.clip(-edge / (0.7 * min(w, L)), 0, 1)
    m = np.linalg.norm((w, L, t)) * 1.1; return Prim(g, c - m, c + m, **{'mat': 'red', 'k': 0.02, **kw})


def hit(s, o, d, far=2.5):
    """從外面沿 -d 往 o 走，回傳碰到雕刻體 s 的 (點, 法線)。"""
    o, d = np.atleast_2d(V(o)), np.atleast_2d(V(d)); d = d / np.linalg.norm(d, axis=1, keepdims=True); t = np.full(len(o), far)
    for _ in range(40): t = np.maximum(t - 0.8 * s.dist((o + d * t[:, None]).astype(F)), -0.2)
    p = o + d * t[:, None]; e = np.eye(3) * 0.03; n = np.column_stack([s.dist((p + k).astype(F)) - s.dist((p - k).astype(F)) for k in e]); return p, n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6)


# ---------------------------------------------------------------- 起伏與上色
# 筋肉纖維的走向：(中線, 上方, 大約半徑, 每單位長度扭幾弧度)
FLOW = [([SHO, (SHO + ELB) / 2, ELB], (0, 0, 1), 0.32, 0.8), ([ELB + (0.35, 0.3, -1.3), ELB, (ELB + WRI) / 2, WRI], (0, 1, 1), 0.34, 0.7), ([WRI, WRI + (0, -0.45, 0.6), WRI + (0, -0.5, 1.9)], (0, 1, 0), 0.3, 0.3), ([HIP, (HIP + KNE) / 2, KNE], (0, 1, 1), 0.5, 0.6), ([KNE, (KNE + ANK) / 2, ANK], (0, 1, 0), 0.28, 0.6), ([ANK, FOO, FOO + (0, -0.05, 1.3)], (0, 1, 1), 0.24, 0.2),
        ([(0.95, 5.1, -0.2), (0.9, 4.65, 0.35), (0.6, 4.15, 0.9)], (1, 0, 0), 0.4, 0), ([SPUR, SPUR + (0.7, 0.2, -1.2), SPUR + (2.1, 0.9, -3.0)], (0, 1, 0), 0.26, 0.4), ([(0, a, b) for a, b, _ in AX[::-1]], (0, 1, 0), 0.75, 0), (tc[::4], (0, 1, 0), 0.42, 0), ([at(0, 0, -0.6), at(0, 0, 0.2), at(0, -0.05, 1.1)], (0, 1, 0), 0.4, 0)]
DOTS = []      # 前臂、上臂的發光圓點：(位置, 半徑)，ifrit_limbs 填
GET = lambda f: (lambda k: f.get(k, 0 * f['T']))
half = lambda P: P * (np.where(P[:, :1] < 0, -1, 1) * (1, 0, 0) + (0, 1, 1))


def folds(P):
    """喉到腹一節節的皺褶：中線是往下收的 V，兩側往後上方掃。回傳 (一節裡的位置 0～1, 離中線的程度)。"""
    a = np.abs(P[:, 0]); s = -P[:, 2] + 0.55 * np.minimum(a, 0.5) + 0.25 * a - 0.35 * np.maximum(P[:, 1] - 4.2, 0); w = np.interp(P[:, 2], [0.0, 1.6, 2.4], [5.2, 6.0, 9.0]); return (s * w + 0.5 * noise(P * 1.5)) % 1.0, a


def spots(P):
    """圓點與它周圍的暈：(0～1, 0～1)。"""
    from scipy.spatial import cKDTree
    c = np.array([d[0] for d in DOTS]); r = np.array([d[1] for d in DOTS]); d, j = cKDTree(c).query(half(P), k=2); d = ((d + 0.02 * noise(P * 12)[:, None]) / r[j]).min(1); return smooth(1.1, 0.6, d), smooth(2.6, 1.0, d)


def strand(P, q=1.0, soft=False):
    """順著 FLOW 走的乾枯筋肉：繞著骨頭扭、時粗時細、會分叉合併。回傳 (粗稜 -1～1, 細紋 -1～1, 深溝 0～1)；soft 是推幾何用的：只留網格刻得出來的寬度，免得鋸齒。"""
    from scipy.spatial import cKDTree
    C, A, B, D, K = [], [], [], [], []
    for i, (p, up, rad, tw) in enumerate(FLOW):
        c = catmull(p, 80); d = c[1:] - c[:-1]; g = d / np.linalg.norm(d, axis=1, keepdims=True); n = V(up) - g * (g @ V(up))[:, None]; n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6); C.append(c[:-1]); D.append(d); A.append(n); B.append(np.column_stack([np.r_[0, np.cumsum(np.linalg.norm(d, axis=1))][:-1], np.linalg.norm(d, axis=1)])); K.append(np.tile((i, rad / 0.34, tw), (80, 1)))
    C, D, A, B, K = map(np.concatenate, (C, D, A, B, K)); Q = warp(warp(half(P), 0.09 / q, 1.3 * q), 0.025 / q, 4.5 * q); j = cKDTree(C + D / 2).query(Q, k=6, workers=-1)[1]; r = Q[:, None] - C[j]; s = np.clip((r * D[j]).sum(2) / (D[j] ** 2).sum(2), 0, 1); r = r - D[j] * s[..., None]; b = (r ** 2).sum(2).argmin(1); w = np.arange(len(P)); j, r, s = j[w, b], r[w, b], s[w, b]      # 離最近那一段中線的垂足
    al = B[j, 0] + s * B[j, 1]; k, sd = K[j, 1], K[j, 0] * 7.31; an = np.arctan2((r * np.cross(D[j] / B[j, 1:], A[j])).sum(1), (r * A[j]).sum(1)) + K[j, 2] * al; u, v = np.sin(an), np.cos(an)
    c = lambda f, g, o: noise(np.column_stack([u * f * k + sd + o, v * f * k, al * g * q])); on = np.clip(0.55 + 0.9 * c(1.2, 0.9, 21), 0, 1)
    return c(1.9, 0.75, 0), 0.65 * c(4.2, 1.1, 3) + (0 if soft else 0.35 * c(11, 1.9, 5)), np.maximum(smooth(0.05 + 0.1 * on + 0.2 * soft, 0.0, np.abs(c(1.6, 0.6, 9))), on * 0.75 * smooth(0.4 if soft else 0.11, 0.0, np.abs(c(3.4, 0.95, 12))))


def under(P):
    """軀幹底側（喉、胸、腹）：0～1。"""
    o = np.argsort(ax[:, 1]); y, r = (np.interp(P[:, 2], ax[o, 1], ax[o, k]) for k in (0, 2)); return smooth(0.45, 0.85, (y - P[:, 1]) / r) * smooth(1.05, 0.8, np.abs(P[:, 0])) * smooth(-2.3, -1.9, P[:, 2])


def swirl(P, q=1.0):
    """紅甲上從脊往兩側垂的粗皺：回傳 (起伏 -1～1, 溝 0～1)。中線附近淡掉，免得左右鏡射湊出對稱的圖案。"""
    w = warp(P, 0.1 / q, 2.2 * q); a = noise(w * (1.6, 1.9, 5.2) * q + 7) + 0.5 * noise(w * (3.4, 3.8, 11) * q + 31); k = smooth(0.06, 0.34, np.abs(P[:, 0])); return np.clip(a * 1.3, -1, 1) * k, smooth(0.1, 0.0, np.abs(a + 0.12)) * k


def slabs(P):
    """大腿順著骨頭走、一大片一大片的肌肉：回傳 (起伏 -1～1, 塊與塊之間的深縫 0～1)。"""
    d = U(KNE - HIP); w = warp(half(P), 0.2, 1.1) - HIP; al = (w @ d)[:, None]; w = (w - al * d) * 1.75 + (al * 0.62) * d; a = noise(w + 41) + 0.22 * noise(w * 3 + 3); return np.clip(a * 1.5, -1, 1), smooth(0.13, 0.0, np.abs(a + 0.1))


KNOB = [(ELB, 0.42), (WRI + (0.02, 0.08, 0.02), 0.36), (KNE, 0.4), (ANK + (0, 0.1, -0.1), 0.32)]
def knob(P):
    """關節的骨結：0～1。這裡沒有筋肉，是磨得發白的骨頭。"""
    return np.max([smooth(r * 1.15, r * 0.55, np.linalg.norm(half(P) - c, axis=1)) for c, r in KNOB], 0)


def rings(P, T):
    """骨刺中段三四圈節紋，靠尖端三分之一是光滑的。回傳 (起伏 -1～1, 亮條 0～1)。"""
    w = np.sin(T * 44 + 2.0 * noise(P * 1.5)); on = smooth(0.16, 0.26, T) * smooth(0.66, 0.54, T); return w * on, smooth(0.2, 0.85, w) * on


def push(q=1.0):
    head = q > 1
    def go(k):
        P, T, m = k.V, k.T, k.g; red, skin, meat = m('red'), m('skin'), m('meat'); big, fine, gr = strand(P, q, True); u = 0 * T if head else under(P) * skin; l, _ = folds(P); w = warp(P, 0.05 / q, 2.5 * q); sw, cut = swirl(P, q); ms, mc = slabs(P); kn = 0 * T if head else knob(P)
        k.V = facet(P, k.N, cells(w * (1, 1.1, 1), 0.27 / q, 9, ids=True)[3], red * 0.14); k.N = normals(k.V, k.F)
        d = (skin - u + 0.7 * m('sinew')) * (1 - 0.7 * kn) * (0.03 * big + 0.013 * fine - 0.03 * gr) + (skin + meat) * kn * 0.02 * noise(P * 5) + meat * (0.034 * ms - 0.045 * mc + 0.008 * fine) + u * (0.036 * l * smooth(1.0, 0.86, l) - 0.01 + 0.012 * fine) + red * (0.014 * sw - 0.014 * cut + 0.014 * noise(P * 6 * q))
        d = d + m('spur') * (0.014 * noise(P * (5, 5, 3)) + 0.016 * rings(P, T)[0])
        if head:
            from ifrit_head import plates
            _, seam, zone, ln = plates(P); d = d + m('horn') * (0.03 * zone * (0.45 - seam) - 0.018 * ln) + m('keel') * 0.01 * noise(P * 14)
        else: d = d + skin * 0.018 * spots(P)[0]
        k.push(d / q)
    return go


def pieces(k):
    """展貼圖的分塊（給 bake.charts）：把表面切成小格，四成的格子各自攤平，剩下的照朝向分。整個駝峰攤成一大塊的話，甲片的陡坡、長出去的骨刺和爪會被壓得很小，表面就糊掉。"""
    S_, N = smoother(len(k.V), k.F), k.N
    for _ in range(25): N = N + 0.7 * (S_ @ N - N)
    a = np.abs(N).argmax(1); r = cells(k.V, 0.4, 2, ids=True)[2]; return {'id': np.where(r < 0.4, (np.unique(r, return_inverse=True)[1] + 1) * 6 + a * 2 + (N[np.arange(len(N)), a] > 0), 0).astype(float)}


def look(q=1.0):
    head = q > 1
    def go(P, N, f):
        from ifrit_head import plates
        m = GET(f); T, cv = f['T'], np.clip(f['cv'], -1, 1); skin, meat, red, cap, sinew, spur, tail, horn, keel, claw, sheath, tooth, gem, gum, eye = (m(k) for k in ('skin', 'meat', 'red', 'cap', 'sinew', 'spur', 'tail', 'horn', 'keel', 'claw', 'sheath', 'tooth', 'gem', 'gum', 'eye')); hu, seam, zone, ln = plates(P) if head else (0 * T,) * 4; w2 = warp(P, 0.02 / q, 9 * q); H = half(P)
        mid, fin, grit = fbm(P * 2.6 * q, 3), fbm(P * 24 * q, 3), noise(P * 75 * q); big, fib, gr = strand(P, q); hair = noise(np.column_stack([fib * 9, big * 14, P.sum(1) * 3 * q])); sw, cut = swirl(P, q); ms, mc = slabs(P); kn = 0 * T if head else knob(P); k2 = crease(w2 * 6 * q + 60, 0.06); grain_ = noise(w2 * (38, 6, 38) * q); lam = noise(np.column_stack([T * 260, P[:, 0] * 3, P[:, 2] * 3])); wood = noise(warp(P, 0.03 / q, 3 * q) * (22, 5, 9) * q)
        bel = 0 * T if head else under(P) * skin; body = skin - bel; l, _ = folds(P); limb_ = 0 * T if head else np.clip(smooth(1.05, 1.4, H[:, 0]) + smooth(2.7, 2.2, P[:, 1]), 0, 1); foot = 0 * T if head else smooth(1.9, 1.2, P[:, 1]) * smooth(-0.9, -1.4, P[:, 2]); pale = 0 * T if head else limb_ * smooth(-0.6, -0.1, P[:, 2]) * smooth(3.7, 1.6, P[:, 1]); dot, halo = (0 * T,) * 2 if head else (k * skin for k in spots(P))      # 前臂到手越來越灰白
        CP = (H - SHO) @ euler(-0.22, 0.12, -0.4); cw = warp(CP, 0.09, 1.7); cr = np.linalg.norm(cw[:, :2], axis=1, keepdims=True); cp = np.hstack([cw[:, :2] / np.maximum(cr, 1e-3) * (0.35 + 0.4 * cr), cw[:, 2:]]); silk = noise(cp * (9, 9, 0.9)) * 0.7 + 0.5 * noise(cp * (24, 24, 1.8)); vein = smooth(0.12, 0.0, np.abs(noise(cp * (6, 6, 0.6) + 5)))      # 肩甲：從前端順著長軸往後收的木紋
        h = body * (1 - 0.6 * kn) * (0.011 * fib + 0.005 * hair - 0.016 * gr + 0.0018 * grit) + sinew * (0.008 * fib - 0.014 * gr + 0.0015 * grit) + bel * (0.006 * fib + 0.003 * hair) + meat * (0.006 * fib - 0.014 * mc + 0.004 * fin + 0.0015 * grit) + red * (0.004 * fin + 0.003 * wood - 0.01 * cut - 0.007 * k2 + 0.0015 * grit) + cap * (0.008 * silk - 0.012 * vein + 0.003 * fin + 0.0015 * grit) + (spur + tail) * (0.007 * grain_ + 0.004 * lam) + horn * (0.0035 * grain_ + 0.002 * lam - 0.012 * seam * zone - 0.008 * ln) + (keel + sheath) * 0.005 * grain_ + claw * 0.002 * grain_
        # 皮：軀幹深褐、溝裡透橘；四肢是冷一點的灰褐，腳近黑
        t = 0.34 + 0.24 * big + 0.34 * fib + 0.12 * hair + 0.2 * mid + 0.36 * cv + 0.24 * kn; arm = mix(ramp(t, 0x080607, 0x2a1e20, 0x5e4c4c, 0xa89c98), ramp(t + 0.12, 0x070506, 0x2c2227, 0x71686e, 0xcdc9c6), pale[:, None]); arm = arm * (1 + (smooth(0.0, 0.5, noise(P * 1.6 + 60)) * (1 - 0.5 * foot))[:, None] * V((0.14, -0.14, -0.14))); arm = mix(arm, ramp(t, 0x070707, 0x201f23, 0x504d52, 0xa6a2a0), foot[:, None]); c_skin = mix(ramp(t, 0x100807, 0x371d17, 0x6e4636, 0xb08c74), arm, limb_[:, None])
        hot = gr * smooth(0.0, 0.45, noise(P * 0.9 * q + 17) + 0.12) * (1 - 0.85 * limb_); c_skin = mix(c_skin * (1 - (0.7 + 0.16 * limb_) * gr)[:, None], ramp(0.5 + 0.5 * fib, 0x7a2408, 0xe0701c), (hot * 0.65)[:, None])
        c_skin = mix(mix(c_skin, ramp(0.5 + 0.5 * fib, 0x3a1c12, 0x8e5c34), (halo * 0.5)[:, None]), ramp(0.45 + 0.4 * fin + 0.3 * grit + 0.2 * cv, 0x9a6230, 0xe0b070, 0xffecc4), (dot * 0.85)[:, None]); c_sin = ramp(t, 0x070708, 0x18181b, 0x3a3b40, 0x84868a) * (1 - 0.5 * gr)[:, None]
        c_bel = ramp(0.22 + 0.42 * l + 0.2 * fib + 0.16 * mid + 0.25 * cv, 0x1c0b07, 0x55301e, 0x9a6a48, 0xd8b088) * (1 - 0.6 * smooth(0.88, 1.0, l) - 0.4 * smooth(0.1, 0.0, l))[:, None]
        # 甲：深紅、稜邊磨出粉橘、縫裡近黑；肩甲像上過漆的老木頭，深色木紋、邊緣發黑、帶一點橘黃斑
        Tr = 0.75 - 0.1 * T if head else T; c_red = ramp(0.22 + 0.24 * mid + 0.28 * cv + 0.1 * fin + 0.09 * sw + 0.12 * wood + 0.26 * Tr + 0.09 * N[:, 1], 0x0d0506, 0x3c0e0f, 0x80241f, 0xba5442, 0xecb69c) * (1 - 0.5 * cut - 0.35 * k2)[:, None]; c_meat = ramp(0.42 + 0.26 * ms + 0.16 * fib + 0.2 * mid + 0.34 * cv, 0x120506, 0x4a1413, 0x963026, 0xd88a70) * (1 - 0.82 * mc)[:, None]
        fleck = smooth(0.1, 0.5, noise(cp * (17, 17, 1.6) + 12)) * smooth(-0.05, 0.4, noise(cp * (5, 5, 1.5) + 7)); c_cap = mix(ramp(0.36 + 0.36 * silk + 0.3 * mid + 0.3 * cv, 0x0e0405, 0x360c0c, 0x76201a, 0xa8432f, 0xd8906c), rgb(0xc88440), (0.55 * fleck)[:, None]) * (1 - 0.7 * vein)[:, None] * (1 - 0.55 * smooth(-0.02, -0.3, CP[:, 1] + 0.05 * silk) - 0.3 * smooth(-0.5, -1.0, CP[:, 2]))[:, None]
        ring = rings(P, T)[1] * smooth(0.45, -0.25, N[:, 1] + 0.4 * noise(P * 2.5)); c_spur = mix(ramp(T * 0.97 + 0.07 * mid + 0.1 * grain_ + 0.03 * lam, 0x0e0c0d, 0x1a1413, 0x2e1f1a, 0x553220, 0x8e5c2e, 0xc6924c, 0xf0dca6, 0xfaf4de), rgb(0xc89a5c), (0.55 * ring)[:, None]) * (1 - 0.3 * (grain_ < -0.25))[:, None]
        c_horn = mix(ramp(0.08 + 0.95 * hu + 0.12 * grain_ + 0.05 * lam, 0x120807, 0x240d09, 0x3a150c, 0x662c13, 0xb88448, 0xf2e6c0, 0xfbf8ec), ramp(0.02 + 0.98 * hu + 0.18 * fin + 0.16 * grain_ + 0.16 * (1 - seam) - 0.05, 0x1a0906, 0x451509, 0x86350f, 0xbe6420, 0xe4b468, 0xfaf4dc) * (1 - 0.82 * seam)[:, None], (zone * 0.95)[:, None]) * (1 - 0.6 * ln)[:, None]
        col = sum(c * k[:, None] for c, k in ((c_skin, body), (c_sin, sinew), (c_bel, bel), (c_meat, meat), (c_red, red), (c_cap, cap), (c_spur, spur), (c_horn, horn), (ramp(0.3 + 0.7 * T + 0.14 * grain_, 0x5a1e10, 0xb0561e, 0xdc9a4c, 0xf8e4b0), tail), (ramp(0.3 + 0.25 * mid + 0.5 * cv + 0.3 * smooth(0.55, 0.85, hu), 0x0c0605, 0x24100c, 0x4c2618, 0x8a5a38), keel), (ramp(T * 1.05 + 0.1 * grain_, 0x2a1a14, 0x7e5c3c, 0xd2be90, 0xf4e8c4, 0xfaf2d8), claw), (ramp(0.4 + 0.4 * cv + 0.2 * grain_, 0x050405, 0x171112, 0x43342f), sheath),
            (ramp(T + 0.1 * grain_, 0xb88a50, 0xf0deb0, 0xfff8e4), tooth), (ramp(0.5 + 0.3 * mid + 0.3 * cv, 0xc0480e, 0xf08a28, 0xffd070), gem), (ramp(0.5 + fin, 0x2c0706, 0x7a1a14), gum))) + rgb(0xffb020) * eye[:, None]
        col = np.clip(col * (1 + (0.5 - 0.25 * red) * np.clip(cv, 0, 1) - 0.8 * np.clip(-cv, 0, 1))[:, None], 0, 1)
        ember = np.clip(-cv - 0.25, 0, 1) * red * smooth(0.0, 0.5, noise(P * 0.9 * q + 11) + 0.1)      # 甲縫裡透出餘燼
        emi = rgb(0xff5a14) * (ember * 0.14 + hot * body * 0.08)[:, None] + rgb(0xff8a30) * (dot * 0.06 + gem * 0.22 + ring * spur * 0.02)[:, None] + mix(rgb(0xff7a08), rgb(0xffe88a), smooth(0.35, 0.95, eye)[:, None]) * (eye * 0.8)[:, None] + rgb(0xff3a10) * (gum * 0.04)[:, None]
        rough = 0.6 * body + 0.54 * meat + 0.52 * sinew + 0.55 * bel + 0.47 * red + 0.62 * cap + 0.42 * (spur + tail) + 0.4 * (horn + keel + sheath) + 0.36 * claw + 0.28 * tooth + 0.3 * (eye + gem) + 0.35 * gum + 0.1 * fin + 0.25 * gr * body + 0.25 * cut * red - 0.1 * np.clip(cv, 0, 1); return col, np.clip(rough, 0.2, 1), 0 * T, emi, h
    return go
