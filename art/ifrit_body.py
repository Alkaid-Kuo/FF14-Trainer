"""伊弗利特的軀幹：駝峰、胸腹、肩甲、背刺、尾巴。"""
from ifrit_rig import *


def core(s):
    """底下的肉：中軸、肋骨籠、兩側斜方肌、骨盆、尾巴。"""
    for i in range(0, 80, 5): a, b = ax[i], ax[i + 5]; s.add(limb((0, a[0], a[1]), (0, b[0], b[1]), a[2], b[2], bone=bone_at((a[1] + b[1]) / 2), k=0.18))
    s.add(blob((0, 4.75, 0.62), (0.95, 0.86, 1.05), (0.25, 0, 0), bone='chest', k=0.3), blob((0, 4.2, 1.02), (0.42, 0.42, 0.72), (0.4, 0, 0), bone='chest', k=0.3),      # 肋骨籠、龍骨突
          blob((0.8, 5.3, 0.3), (0.62, 0.62, 0.78), (0, 0, -0.45), bone='chest', k=0.25, **S), limb((0, 4.42, -0.2), (0, 3.66, -1.3), 0.6, 0.42, bone='spine', k=0.3), blob((0, 3.5, -1.75), (0.66, 0.56, 0.66), bone='hips', k=0.25))
    for x, y, z, r, b, e in ((0.55, 4.45, 0.75, 0.13, 'chest', 1), (0.72, 4.5, 0.35, 0.14, 'chest', 1), (0.74, 4.54, -0.05, 0.13, 'chest', 1), (0.62, 4.32, -0.5, 0.12, 'spine', 0.4), (0.52, 4.0, -0.9, 0.11, 'spine', 0.2)): mus(s, [(x + 0.5 * e, y + 0.55, z - 0.35), (x + 0.32 * e, y + 0.15, z - 0.1), (x - 0.02, y - 0.25, z + 0.12), (x - 0.35, y - 0.46, z + 0.3)], [0.07, r, r * 0.85, 0.05], b, 0.07)      # 從腋下往胸口扇形散開的筋
    s.add(*chain(TAIL, (0.6, 0.55, 0.47, 0.39, 0.31, 0.22), 20, lambda i: f'tail{min(3, i // 5) + 1}', k=0.06)[0])


def arch(c, n, f, w, L, t, seed=0, **kw):
    """中排的背甲：橫切面是圓拱、正中一道凸脊，兩邊一路往下包；前緣翹起來壓在前一片上。n 朝外、f 朝前緣；w 半寬、L 半長、t 拱頂高。T 是離前後邊緣的距離。"""
    c, n = V(c), U(n); f = U(V(f) - n * (V(f) @ n)); u = np.cross(n, f); q = np.random.RandomState(seed).uniform(-1, 1, 6); g = 0.45 * w; e = 0.2 * w
    def go(X, Y_, Z_):
        x, y, z = X - c[0], Y_ - c[1], Z_ - c[2]; a, b, h = (x * k[0] + y * k[1] + z * k[2] for k in (u, f, n)); s = np.clip(b / L, -1.2, 1.2); m = np.abs(a) / w
        H = (t + g) * (0.86 + 0.14 * s) + 0.1 * w * np.exp(-(m / 0.2) ** 2) * (0.75 + 0.35 * s) - 0.05 * w * np.exp(-((m - 0.42) / 0.12) ** 2); W = w * (0.97 + 0.07 * s)      # 中脊、脊兩旁的淺溝
        r = ((np.abs(a) / W) ** 2.15 + (np.maximum(h + g, 0) / H) ** 2.15) ** (1 / 2.15); d = (r - 1) * min(w, t + g) * 0.85
        end = b - L * (1.08 - 0.2 * np.minimum(m, 1.3) ** 2 + 0.05 * q[0]) + 0.3 * (t - h) + 0.05 * w * np.sin(m * 7 + q[1] * 3); back = -b - L * (1.1 + 0.05 * q[2]); k = np.maximum(end, back)
        for v in (end, back, -h - g): d = np.maximum(d, v) + np.maximum(e - np.abs(d - v), 0) ** 2 / (4 * e)
        return d, np.clip(-k / (0.55 * L), 0, 1)
    m = np.linalg.norm((w, L * 1.4, t + g)) * 1.1; return Prim(go, c - m, c + m, **{'mat': 'red', 'k': 0.02, **kw})


def hump(s):
    """駝峰：中線一列圓拱帶脊的厚甲，由頸到背越來越大、前緣壓在前一塊上；兩側兩排較小較低的交錯補位、順著弧度往下包，中間的溝裡嵌發光的圓瘤，最下面一圈大塊收邊。"""
    top = np.column_stack([0 * ax[:, 0], ax[:, 0], ax[:, 1]]); g = np.gradient(top, axis=0); g /= np.linalg.norm(g, axis=1, keepdims=True); up = np.cross(g, (1, 0, 0)); up *= np.sign(up[:, 1:2] + 1e-9); base = Sculpt(); base.prims = [p for p in s.prims if p.mat != 'cap' and p.op == 'add']
    rim = hit(base, top, up)[0]; arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(rim, axis=0), axis=1))]; wide = lambda u: np.interp(u, (3, 10, 20, 30, 40, 50, 62, 80), (0.15, 0.19, 0.3, 0.43, 0.52, 0.45, 0.31, 0.26))      # 中線甲塊的半寬
    def find(q, side):
        """離頸端 q、離中線 side（都沿表面量）的那一點。回傳 (點, 法線, 往頸的方向, 中軸位置)。"""
        u = np.interp(q, arc, np.arange(81)); i = min(int(u), 79); f = u - i; o, n0, t0, r = (k[i] * (1 - f) + k[i + 1] * f for k in (top, up, g, np.linalg.norm(rim - top, axis=1))); a = side / (r + 0.1); d = n0 * np.cos(a) + np.array((1.0, 0, 0)) * np.sin(a); p, n = hit(base, o, d); return p[0], U(n[0] + 0.5 * d), -t0, u
    for row, (seed, fat, off) in enumerate(((0, 1.0, 0.0), (20, 0.72, 0.5), (40, 0.68, 0.1))):
        q, i = 0.1, 0
        while q < arc[-1] - 0.1:
            w = wide(np.interp(q, arc, np.arange(81))); L = 0.8 * w; at_ = q + off * L * 1.5; x = (0, 1.62 * w + 0.07, 2.9 * w + 0.12)[row]; i += 1; q += 1.68 * L
            if at_ > arc[-1] - 0.1: break
            p, n, f, u = find(at_, x)
            if row and not (4, 9)[row - 1] < u < (62, 47)[row - 1]: continue
            k = fat * w; b = bone_at(p[2])
            if row == 0: s.add(arch(p - n * 0.05 * w, n, f, 1.25 * w, L * 1.04, 0.94 * w, i, bone=b, side=False))
            else: s.add(rock(p + n * 0.1 * w, n, f + 0.4 * np.cross(n, f), k * 1.0, k * 0.95, k * 0.72, seed + i, r=0.22, ridge=0.42, lip=1.0, wall=0.15, bone=b, **S))
            if row == 0 and 5 < u < 40 or row == 1 and u < 30 and i % 2: p, n, f, _ = find(at_ + L * 0.75, x + (1.18 if row == 0 else 0.72) * k + 0.02); r = 0.045 + 0.08 * w; s.add(blob(p + n * r * 0.5, (r * 1.15, r * 1.15, r), axes(n, f), bone=b, mat='gem', k=0.012, **S))
    for i, (c, (w, L, d), n) in enumerate((((0.86, 5.0, 1.1), (0.27, 0.32, 0.22), (0.9, -0.1, 0.5)), ((1.02, 5.24, 0.74), (0.3, 0.36, 0.24), (1, 0.2, 0.4)), ((0.66, 4.84, 1.54), (0.22, 0.27, 0.19), (0.8, -0.2, 0.6)), ((0.48, 4.78, 2.0), (0.18, 0.24, 0.15), (0.8, -0.2, 0.4)), ((1.02, 5.64, 0.34), (0.32, 0.36, 0.26), (0.8, 0.7, 0)))): s.add(rock(c, n, (0, -0.35, 1), w, L, d, 50 + i, r=0.35, ridge=0.28, bone=bone_at(c[2]), k=0.04, **S))      # 紅殼的下緣：一圈圓一點的大塊


CAP, CR = SHO + (0.13, 0.1, 0.02), euler(-0.3, 0.12, -0.42)
def cap(s):
    """肩甲：橄欖形的長殼罩住肩頭，前端圓、往後下方收成尖，下緣一圈厚唇、裡面是空的。要最先加進去（先挖空，手臂再從裡面長出來）。自己一根骨頭，只跟著上臂轉一半，抬手時才不會把背後的皮扯過去。"""
    q = lambda *p: CAP + CR @ V(p); s.add(blob(q(0, -0.04, 0.12), (0.58, 0.5, 0.72), CR, bone='cap', mat='cap', **S), blob(q(0.04, -0.06, -0.4), (0.5, 0.42, 0.66), CR, bone='cap', mat='cap', k=0.24, **S), limb(q(0.04, -0.04, -0.6), q(0.12, -0.27, -1.3), 0.36, 0.05, bone='cap', mat='cap', k=0.24, **S))
    s.add(blob(q(0.02, -0.62, 0.0), (0.66, 0.44, 0.9), CR, op='sub', k=0.05, **S))
    a = np.linspace(0, 2 * np.pi, 17); s.add(tube([q(0.53 * np.cos(k) * (1 - 0.25 * (np.sin(k) < -0.3)), -0.25 - 0.06 * np.cos(k - 0.6), -0.08 + 0.78 * np.sin(k)) for k in a], (0.085, 0.085), 32, bone='cap', mat='cap', k=0.05, **S))


def spurs(s):
    """背刺：從肩胛長出來的「第二對手臂」。黑色肌肉的粗根 → 束起 → 帶節紋的膨大 → 光滑的尖角。"""
    P = [SPUR + d for d in ((-0.1, -0.1, 0.25), (0.3, 0.12, -0.5), (0.72, 0.1, -1.1), (1.15, 0.38, -1.62), (1.5, 0.52, -2.05), (2.0, 0.72, -2.7), (2.5, 1.08, -3.45))]
    for o, r in (((0, 0.12, 0), 0.2), ((0.16, -0.08, 0.02), 0.19), ((-0.14, -0.1, 0), 0.18), ((0.02, -0.22, -0.02), 0.17)): mus(s, [P[0] + V(o) * 0.6, P[1] + V(o), P[2] + V(o) * 0.45, P[3] + V(o) * 0.3], [r * 0.9, r * 1.15, r * 0.72, r * 0.5], 'spur', 0.05, 10, mat='sinew')
    spike(s, P[1:], [0.2, 0.18, 0.34, 0.28, 0.16, 0.006], [0.2, 0.16, 0.29, 0.19, 0.1, 0.006], (0.35, 1, 0.2), 'spur', n=18, k=0.08)
    Q = [V(p) for p in ((1.0, 5.0, -0.45), (1.42, 4.9, -1.0), (1.72, 4.95, -1.45), (2.05, 5.2, -1.85), (2.55, 5.52, -2.5))]; mus(s, [Q[0] + (-0.05, 0.05, 0.1), Q[1], Q[2]], [0.2, 0.2, 0.1], 'chest', 0.06, mat='sinew'); spike(s, Q, [0.2, 0.19, 0.14, 0.19, 0.006], [0.2, 0.17, 0.12, 0.12, 0.006], (0.35, 1, 0.2), 'chest')


def tail(s):
    """尾巴：背面三排由大到小的厚甲珠，末端一根彎下來的長骨刺。"""
    t = np.gradient(tc, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); rad = np.interp(np.linspace(0, 1, 21), np.linspace(0, 1, 6), (0.6, 0.55, 0.47, 0.39, 0.31, 0.22)); tb = lambda u: f'tail{min(3, int(u) // 5) + 1}'; u = 1.0; i = 0
    while u < 20.4:
        k = min(int(u), 19); f = u - k; c, d = tc[k] * (1 - f) + tc[k + 1] * f, U(t[k] * (1 - f) + t[k + 1] * f); r = float(np.interp(u, np.arange(21), rad)); n = U(np.cross(d, (1, 0, 0))); n = n * np.sign(n[1] + 0.5 * (-n[2]) + 1e-6)
        for a, w, o in ((0.0, 0.64, 1.02), (0.95, 0.44, 0.9), (1.6, 0.3, 0.86)): m = n * np.cos(a) + np.array((1.0, 0, 0)) * np.sin(a); s.add(rock(c + m * r * o, m, d, r * w, r * w * 0.8, r * w * 0.78, 60 + i, r=0.3, ridge=0.35, lip=1.0, wall=0.15, bone=tb(u), side=a > 0)); i += 1
        u += 1.0 * r / 0.262
    e = tc[20]; s.add(blade([e + (0, -0.12, 0.05), e + (0, 0.2, -0.2), e + (0, 0.28, -0.62), e + (0, 0.02, -1.05), e + (0, -0.5, -1.35), e + (0, -1.15, -1.5)], [0.16, 0.2, 0.19, 0.16, 0.12, 0.006], [0.18, 0.15, 0.12, 0.09, 0.06, 0.006], (0, 1, -0.4), 16, 1.7, bone='tail4', mat='tail', k=0.05))


def rump(s):
    for i, (x, y, z, w, n) in enumerate(((0.42, 4.05, -1.35, 0.26, (0.6, 1, 0)), (0.4, 4.0, -1.95, 0.27, (0.6, 1, -0.2)), (0.66, 3.7, -1.7, 0.27, (1, 0.6, 0)), (0.6, 3.62, -2.2, 0.24, (1, 0.5, -0.3)))): s.add(rock((x, y, z), n, (0.3, 0, -1), w, w * 1.1, w * 0.6, 90 + i, r=0.5, ridge=0.2, bone='hips', **S))


def build(s): cap(s); core(s); hump(s); spurs(s); tail(s); rump(s)
