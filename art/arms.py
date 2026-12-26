"""武器、盾牌、書、帽子：都是獨立的一片片，綁在手（wp.*）、前臂或頭上。武器一律直立建模，角度由動作決定。"""
import numpy as np
from kit import *

FULL = lambda c: np.ones_like(c.s)
rnd = lambda u, e=0.06: np.sqrt(np.clip(1.0004 - np.clip((np.abs(2 * u - 1) - 1 + 2 * e) / (2 * e), 0, 1) ** 2, 0, 1))   # 管子兩端收圓


def tube(s, W, path, R, paint, n=14, squash=1.0, up=None, closed=False, **a):
    path = np.asarray(path, float); up = up if up is not None else (1, 0, 0) if abs(np.ptp(path[:, 0])) < 0.05 else (0, 0, 1); G = sweep(path, R, n, up=up, squash=squash, closed=closed)
    if closed: G[-1] = G[0]
    return s.add(outward(G, path, True), W, paint, 0.001, 0.0008, 0.0006, closed=True, **({} if a.get('open_') else OPEN), **{k: v for k, v in a.items() if k != 'open_'})


def curve(pts, n): pts = np.asarray(pts, float); from scipy.interpolate import CubicSpline; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]; return CubicSpline(d, pts)(np.linspace(0, d[-1], n))


def ball(s, W, cen, r, paint, n=14, m=11, stretch=1.0, **a): q = np.linspace(-1, 1, m); q = np.sin(q * PI / 2); path = np.asarray(cen, float) + np.stack([0 * q, q * r * stretch, 0 * q], -1); return tube(s, W, path, r * np.sqrt(np.maximum(1 - q ** 2, 0)) + 0.0003, paint, n, up=(1, 0, 0), **a)


def leather(col): return lambda c, o: (put(o, FULL(c), rgb(col) * (0.55 + 0.7 * np.sin(PI * ((c.t / 0.017 + c.u) % 1))[..., None]), 0.65, 0), o.__setitem__('height', o['height'] + 0.0015 * np.sin(PI * ((c.t / 0.017 + c.u) % 1))))


def wood(dark, light, rough=0.45): return lambda c, o: put(o, FULL(c), mix(rgb(dark), rgb(light), np.clip(0.45 + 0.35 * np.sin(c.u * 19 + np.sin(c.t * 9) * 1.4) + 0.3 * np.sin(c.u * 2 * PI + 0.8), 0, 1)[..., None]), rough, 0)


def crystal(col): return lambda c, o: (put(o, FULL(c), rgb(col) * (0.35 + 0.75 * (np.floor(c.u * 6) % 2))[..., None] + 0.03, 0.06, 0), o['emi'].__iadd__(rgb(col) * (0.45 + 0.35 * np.sin(c.v * PI))[..., None]))


def orb(col): return lambda c, o: (put(o, FULL(c), mix(rgb(col) * 0.5, np.minimum(rgb(col) * 1.3 + 0.25, 1), smooth(0.55, 0.1, c.v)[..., None]), 0.06, 0), o['emi'].__iadd__(rgb(col) * 0.6))


# ---------------------------------------------------------------- 刀劍
def sword(s, q, L, w, grip=0x4a1512, guard=0.17, thick=1.0, big=True, handle=0.17, curl=0.055, au=None, curved=0.0, gem=True, fuller=0.8):
    """劍：血槽、開刃斜面、護手、纏皮握把。q：'L'／'R' 手的骨頭；curved：往前彎多少。"""
    x, y, z = s.b.grip({'L': 'R', 'R': 'L'}[q]); W = {f'wp.{q}': 1}; y0 = y + (0.12 if big else 0.075); st, au = s.steel, au or s.au; r_ = 1.0 if big else 0.62
    v = np.r_[0, 0.02, 0.05, np.linspace(0.1, 0.84, 12), 0.88, 0.92, 0.95, 0.975, 0.99, 1.0]; hw = w * (1 - 0.14 * v) * np.where(v < 0.86, 1, np.sqrt(np.maximum(1 - ((v - 0.86) / 0.14) ** 2 * 0.985, 0))) * (1 - 0.18 * np.exp(-(v / 0.03) ** 2)); yy = y0 + L * v; bend = curved * v ** 2
    k = np.array([1, 0.985, 0.62, 0.6, 0.24, 0.2, 0, -0.2, -0.24, -0.6, -0.62, -0.985, -1]); th = np.array([0.0006, 0.0014, 0.0085, 0.0088, 0.0095, 0.0062, 0.006, 0.0062, 0.0095, 0.0088, 0.0085, 0.0014, 0.0006]) * thick; zz = np.r_[k, k[::-1][1:-1], k[:1]]; xx = np.r_[th, -th[::-1][1:-1], th[:1]] * 1.15
    P = np.stack([x + xx[None] * (1 - 0.35 * v[:, None]) * np.ones_like(hw)[:, None], np.broadcast_to(yy[:, None], (len(v), len(zz))), z + bend[:, None] + hw[:, None] * zz[None]], -1)[::-1]
    def blade(c, o):
        Y = c.P[..., 1]; z0 = np.abs(c.P[..., 2] - z - np.interp(Y, yy, bend)); zc = z0 / np.interp(Y, yy, hw).clip(1e-3); g = np.clip(0.45 + 0.35 * np.sin(Y * 3 + c.P[..., 2] * 7), 0, 1)[..., None]; put(o, FULL(c), mix(rgb(0x8d98aa), rgb(0xe9eef6), g), 0.2, 1.0); put(o, smooth(0.6, 0.64, zc), rgb(0xf4f8ff), 0.12, 1.0); put(o, smooth(0.23, 0.2, zc) * (Y < y0 + L * fuller), rgb(st[0]) * 0.8, 0.35, 1.0)
        yb = Y - y0; gold(c, o, band(zc, 0.215, 0.25, 0.008) * (yb < L * fuller), au, 0.0005)
        if big: k = np.abs(yb - 0.17 + z0 * 1.6); gold(c, o, (band(k, 0, 0.0045) + band(np.abs(yb - 0.195 + z0 * 1.6), 0, 0.002)) * (zc < 0.6), au, 0.0006); put(o, (yb + z0 * 1.6 < 0.165) * (zc < 0.6), rgb(0x2c2a33), 0.35, 1.0); gold(c, o, band(np.hypot(yb - 0.085, z0 * 1.35), 0.019, 0.0235) + band(np.abs(yb - 0.085) + z0 * 1.35, 0, 0.0075), au, 0.0006)
        else: gold(c, o, band(yb + z0 * 1.2, -1, 0.045 * w / 0.036) * (zc < 0.62), au, 0.0005); put(o, band(yb + z0 * 1.2, -1, 0.034 * w / 0.036) * (zc < 0.45), rgb(st[0]) * 0.6, 0.4, 1.0)
        put(o, band(zc, 0.6, 0.625, 0.006), rgb(st[0]), 0.3, 1.0)
    s.add(outward(P, P.mean(1), True), W, blade, 0.001, 0.0005, 0.0004, closed=True, **OPEN, gain=0.75, name='blade')
    gild = lambda c, o: gold(c, o, FULL(c), au); m = 33; zs = guard * np.sin(np.linspace(-PI / 2, PI / 2, m)); u = np.abs(zs) / guard
    tube(s, W, np.stack([np.full(m, x), y0 + 0.002 + curl * u ** 2.4, z + zs], -1), r_ * (0.021 * (1 - 0.42 * u ** 0.8) + 0.009 * np.exp(-((u - 0.9) / 0.07) ** 2) + 0.008 * np.exp(-(u / 0.14) ** 2)) * np.sqrt(np.clip(1.0004 - np.clip((u - 0.88) / 0.12, 0, 1) ** 2, 0, 1)), gild, 12, gain=0.9, fine=1.8, name='guard')
    ys = np.linspace(y0 - 0.005, y - handle, 30); tube(s, W, np.stack([np.full(30, x), ys, np.full(30, z)], -1), (0.0145 if big else 0.0125) + 0.0012 * np.sin(np.linspace(0, 30, 30)), leather(grip), 12, gain=0.9, name='grip')
    ball(s, W, (x, y - handle - 0.02 * r_ - 0.004, z), 0.024 * (r_ ** 0.7), gild, gain=0.9, name='pommel')
    if gem:
        for sx in (1, -1): s.disc((x + sx * 0.017 * r_, y0 + 0.006, z), (sx, 0, 0), 0.017 * r_, 0.007, W, s.jewel, gain=0.9, name='grip')


# ---------------------------------------------------------------- 照外框做的板子：盾、斧刃、方帽頂
def slab(s, W, cen, n, up, pts, height, paint, inset=(0.004, 0.011, 0.014, 0.022), rings=7, thick=0.008, rim=None, N=56, mid=(0, 0), **a):
    """pts：外框 [(橫, 直)…]，尖角重複寫兩次就會是尖的；height(橫, 直, 離邊距離)：鼓起多少。"""
    n, up = unit(np.asarray(n, float)), np.asarray(up, float); x = unit(np.cross(up, n)); up = np.cross(n, x); p = np.asarray(pts, float); p = np.vstack([p, p[:1]]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; q = np.linspace(0, d[-1], N + 1); key = np.unique(d)
    for v in key: q[np.argmin(np.abs(q - v))] = v
    O = np.column_stack([np.interp(q, d, p[:, i]) for i in (0, 1)]); mid = np.asarray(mid, float); t = np.gradient(O, axis=0); t[0] = t[-1] = (O[1] - O[0]) + (O[-1] - O[-2]); nn = unit(np.column_stack([-t[:, 1], t[:, 0]])); ray = unit(mid - O); slow = np.maximum(np.abs((nn * ray).sum(1, keepdims=True)), 0.4); far = np.linalg.norm(mid - O, axis=1, keepdims=True) * 0.85; go = lambda e: O + ray * np.minimum(e / slow, far); I = go(inset[-1]); v = np.linspace(0, 1, rings)[1:] * 0.985
    rows = [O] + [go(e) for e in inset] + [I + (mid - I) * k for k in v]; e = [0, *inset, *(inset[-1] + k * np.linalg.norm(mid - I, axis=1).mean() for k in v)]; G = np.stack(rows); H = np.stack([height(g[:, 0], g[:, 1], np.full(len(g), k)) for g, k in zip(rows, e)]); P = np.asarray(cen, float) + x * G[..., :1] + up * G[..., 1:] + n * H[..., None]
    def f(c, o): r = c.P - np.asarray(cen, float); c.a, c.b = r @ x, r @ up; paint(c, o)
    return s.add(outward(P, np.asarray(cen, float) - n * 0.3 + up * mid[1], True), W, f, thick, 0.004, 0.0015, rim, closed=True, open_ends=(True, False), **a)


def kite(s, cen, W, w=0.2, h=0.46):
    """鳶盾：掛在左前臂外側，藍底金紋。"""
    b = np.linspace(0, 1, 13); side = [(w * (1 - 0.06 * (1 - t) ** 2) if t < 0.32 else w * np.cos((t - 0.32) / 0.68 * PI / 2) ** 0.72, h * (0.5 - t * 1.12)) for t in b]; top = [(-w * 0.94, h * 0.5), (-w * 0.94, h * 0.5), (-w * 0.5, h * 0.535), (0, h * 0.62), (0, h * 0.62), (w * 0.5, h * 0.535), (w * 0.94, h * 0.5), (w * 0.94, h * 0.5)]; pts = top + side[1:-1] + [(0, -h * 0.66), (0, -h * 0.66)] + [(-a, y) for a, y in side[1:-1][::-1]]
    ht = lambda a, y, d: 0.055 * (1 - (a / w) ** 2) - 0.02 * (y / h) ** 2 + 0.012 * np.exp(-(a / 0.016) ** 2) * smooth(0.0, 0.05, d)
    def f(c, o):
        a, y = np.abs(c.a), c.b; d = c.dt; cloth_ = rgb(s.cloth); put(o, FULL(c), cloth_ * (0.55 + 0.55 * np.clip(0.5 + y / h, 0, 1)[..., None]) * (0.85 + 0.3 * (c.a > 0))[..., None], 0.32, 0.55); steel_ = dict(o); st = {k: v.copy() for k, v in o.items()}; c2 = c; steel(c2, st, *s.steel, edge=False); m = smooth(0.036, 0.0345, d)
        for k in ('col',): o[k] = o[k] * (1 - m[..., None]) + st[k] * m[..., None]
        o['rough'] = o['rough'] * (1 - m) + 0.36 * m; o['metal'] = o['metal'] * (1 - m) + 0.95 * m; gold(c, o, band(d, -0.01, 0.0125) + band(d, 0.034, 0.039) + band(d, 0.047, 0.0485), s.au, 0.0008); inn = smooth(0.05, 0.054, d); gold(c, o, band(a, 0, 0.0045) * inn, s.au, 0.0008)
        yy = y - 0.05 * h; r = np.hypot(a, yy); th = np.arctan2(yy, a); wing = sum(band(np.abs(r - 0.062 - 0.024 * i - 0.018 * np.sin(np.clip((th + 0.2) / 1.5, 0, 1) * PI)), 0, 0.0032) * smooth(-0.62 + 0.12 * i, -0.55 + 0.12 * i, th) * smooth(1.18 - 0.12 * i, 1.1 - 0.12 * i, th) for i in range(4)); gold(c, o, wing * inn, s.au, 0.0008); gold(c, o, (band(a + np.abs(y + 0.27 * h) * 0.55, 0.017, 0.0215) + band(a + np.abs(y + 0.27 * h) * 0.55, 0, 0.008)) * inn, s.au, 0.0008)
    n = V3(1, 0, 0.12); slab(s, W, cen, n, (0, 1, 0), pts, ht, f, thick=0.012, rim=(0.0125, 0.004), N=64, mid=(0, 0.02), gain=0.85, name='shield'); s.brooch(np.asarray(cen) + unit(n) * 0.068 + V3(0, 0.05 * h, 0), n, 0.032, W)


def axe(s, q='L', y0=0.5, y1=1.86):
    """雙刃巨斧。"""
    x, y, z = s.b.grip({'L': 'R', 'R': 'L'}[q]); W = {f'wp.{q}': 1}; yc = y1 - 0.11; m = 36; ys = np.linspace(y0, y1 + 0.02, m); L = lambda yy: np.stack([np.full(len(yy), x), yy, np.full(len(yy), z)], -1)
    tube(s, W, L(ys), 0.0155 * rnd(np.linspace(0, 1, m), 0.02), wood(0x2a1810, 0x6b4428), 12, gain=0.6, name='grip')
    for a, b in ((y - 0.13, y + 0.13),): yy = np.linspace(a, b, 24); tube(s, W, L(yy), 0.0178 * rnd(np.linspace(0, 1, 24), 0.05), leather(0x3a1a16), 12, gain=0.8, name='grip')
    for yy, r in ((y0 + 0.02, 0.024), (y0 + 0.09, 0.02), (y - 0.14, 0.021), (y + 0.14, 0.021), (yc - 0.17, 0.022)): t = np.linspace(0, 1, 7); tube(s, W, L(yy - 0.014 + 0.028 * t), r * rnd(t, 0.3), s.gild, 12, gain=0.7, name='guard')
    t = np.linspace(0, 1, 15); tube(s, W, L(yc - 0.135 + 0.27 * t), (0.034 + 0.006 * np.cos((t - 0.5) * 9)) * rnd(t, 0.12), s.lame(0.006), 12, gain=0.9, name='guard'); t = np.linspace(0, 1, 12); tube(s, W, L(yc + 0.13 + 0.17 * t), 0.02 * (1 - t) ** 0.8 + 0.0004, s.gild, 8, gain=0.7, name='blade')
    arc = np.linspace(-1, 1, 15); edge = [(0.1 + 0.17 * np.cos(t * 0.92) ** 0.8 + 0.012 * (abs(t) > 0.95), 0.245 * t) for t in arc]; pts = [(0.02, 0.07), (0.02, 0.07), (0.02, -0.07), (0.02, -0.07), (0.07, -0.085), (0.13, -0.135)] + [edge[0]] + edge + [edge[-1]] + [(0.13, 0.135), (0.07, 0.085)]
    def paint(c, o):
        steel(c, o, *s.steel, edge=False); u, b = np.abs(c.a), np.abs(c.b); cut = (np.hypot(u - 0.02, b * 0.86) > 0.205) ; e = smooth(0.036, 0.034, c.dt) * cut; put(o, e, mix(rgb(0xb8c2d2), rgb(0xf4f8ff), smooth(0.034, 0.0, c.dt)[..., None]), 0.16, 1.0, -0.001); put(o, band(c.dt, 0.034, 0.0365) * cut, rgb(s.steel[0]) * 0.4)
        gold(c, o, band(c.dt, 0.046, 0.0505) * (u > 0.05), s.au, 0.0006); r = np.hypot(u - 0.13, b); gold(c, o, (band(r, 0.036, 0.0395) + band(np.abs(b) + np.abs(u - 0.13) * 0.8, 0.012, 0.0155) + band(np.abs(b - 0.045 - (u - 0.13) * 0.6), 0, 0.0016) * (u < 0.19) * (r > 0.04)) * (c.dt > 0.055), s.au, 0.0006); put(o, (r < 0.034) * 0.65, rgb(s.cloth) * 0.7, 0.35, 0.8)
    for sx in (1, -1):
        for sz in (1, -1): slab(s, W, (x, yc, z), (sx, 0, 0), (0, 1, 0), [(a * -sx * sz, b) for a, b in pts], lambda a, b, d: 0.0012 + 0.0145 * np.clip(d / 0.036, 0, 1) ** 0.8 + 0.006 * smooth(0.036, 0.09, d), paint, (0.006, 0.02, 0.034, 0.04), 6, 0.001, N=52, mid=(0.13 * -sx * sz, 0), gain=0.62, name='blade')
        s.brooch((x + sx * 0.034, yc, z), (sx, 0, 0), 0.026, W)


# ---------------------------------------------------------------- 法杖、弓、書
def shaft(s, q, y0, y1, dark, light, r=0.0125, collars=True):
    x, y, z = s.b.grip({'L': 'R', 'R': 'L'}[q]); W = {f'wp.{q}': 1}; ys = np.linspace(y0, y1, 34); L = lambda yy: np.stack([np.full(len(yy), x), yy, np.full(len(yy), z)], -1); tube(s, W, L(ys), r * (0.85 + 0.25 * np.linspace(0, 1, 34)) * rnd(np.linspace(0, 1, 34), 0.015), wood(dark, light), 12, gain=0.55, name='grip')
    yy = np.linspace(y - 0.1, y + 0.1, 22); tube(s, W, L(yy), (r + 0.0025) * rnd(np.linspace(0, 1, 22), 0.05), leather(s.lea), 12, gain=0.75, name='grip')
    for a, rr, h in ((y0 + 0.02, r + 0.007, 0.03), (y0 + 0.08, r + 0.004, 0.012), (y - 0.11, r + 0.006, 0.016), (y + 0.11, r + 0.006, 0.016), (y1 - 0.18, r + 0.005, 0.012), (y1 - 0.03, r + 0.011, 0.05)): t = np.linspace(0, 1, 9); tube(s, W, L(a - h / 2 + h * t), rr * rnd(t, 0.35), s.gild, 12, gain=0.7, name='guard')
    return x, z, W


def ring_staff(s, q='L', y0=0.5, y1=1.7, R=0.115):
    """白魔杖：金環抱著寶珠，兩側有羽翼。"""
    x, z, W = shaft(s, q, y0, y1, 0x8a6a4a, 0xe8d8b8); c = V3(x, y1 + R + 0.015, z); a = np.linspace(-0.55, PI + 0.95, 44); t = np.linspace(0, 1, 44); r = R * (1 - 0.1 * t); tube(s, W, c + np.stack([0 * a, -np.cos(a - 0.2) * r, np.sin(a - 0.2) * r], -1) * (1, 1, 1), (0.0165 * (1 - 0.75 * t) + 0.003) * rnd(t, 0.04), s.gild, 10, squash=0.8, gain=0.8, name='guard')
    a = np.linspace(-0.55, PI + 0.95, 44); tube(s, W, c + np.stack([0 * a, -np.cos(a - 0.2) * r * 0.74, -np.sin(a - 0.2) * r * 0.74], -1), (0.0095 * (1 - 0.7 * t) + 0.002) * rnd(t, 0.04), s.gild, 8, gain=0.7, name='guard'); ball(s, W, c, 0.044, orb(s.gem), 16, 12, gain=0.9, name='blade')
    for sz in (1, -1):
        for i, (ln, up_) in enumerate(((0.15, 0.17), (0.125, 0.11), (0.095, 0.055))):
            p = curve([(x, y1 - 0.01 - 0.014 * i, z + sz * 0.012), (x, y1 + 0.012 - 0.01 * i, z + sz * ln * 0.55), (x, y1 + up_ * 0.55, z + sz * ln), (x, y1 + up_, z + sz * (ln + 0.028))], 18); t = np.linspace(0, 1, 18); tube(s, W, p, (0.0155 - 0.003 * i) * np.sin(np.clip(t * 0.86 + 0.14, 0, 1) * PI) ** 0.7 + 0.0008, self_feather(s), 8, squash=0.42, up=(1, 0, 0), gain=0.7, name='guard')


def self_feather(s): return lambda c, o: (put(o, FULL(c), rgb(0xf4f0e6) * (0.75 + 0.25 * np.cos(c.t * 420)[..., None]), 0.55, 0), gold(c, o, band(c.v, -1, 0.14), s.au))


def crystal_staff(s, q='L', y0=0.5, y1=1.7, dark=0x1c1622, light=0x54466a):
    """黑魔杖：四根爪子托著大水晶，周圍繞著碎晶。"""
    x, z, W = shaft(s, q, y0, y1, dark, light); c = V3(x, y1 + 0.13, z); t = np.array([0, 0.03, 0.34, 0.62, 0.97, 1.0]); path = c + np.stack([0 * t, (t - 0.42) * 0.25, 0 * t], -1); G = sweep(path, np.array([0.001, 0.008, 0.046, 0.04, 0.006, 0.0008]), 6, up=(1, 0, 0)); s.add(outward(G, path, True), W, crystal(s.gem), 0.001, 0.0008, 0.0006, closed=True, **OPEN, gain=1.0, fine=9, name='blade')
    for i in range(4):
        a = PI / 4 + i * PI / 2; d = V3(np.sin(a), 0, np.cos(a)); b = V3(x, y1 - 0.03, z); p = curve([b + d * 0.012, b + d * 0.062 + (0, 0.028, 0), b + d * 0.082 + (0, 0.1, 0), b + d * 0.064 + (0, 0.17, 0), b + d * 0.078 + (0, 0.215, 0)], 22); t = np.linspace(0, 1, 22); tube(s, W, p, 0.0125 * (1 - t) ** 0.55 + 0.001, s.gild, 8, up=(np.cos(a), 0, -np.sin(a)), gain=0.65, name='guard')
        e = b + V3(np.sin(a + PI / 4), 0, np.cos(a + PI / 4)) * 0.092 + (0, 0.2 + 0.03 * (i % 2), 0); path = e + np.stack([0 * np.arange(4.), np.array([-0.026, -0.003, 0.003, 0.026]), 0 * np.arange(4.)], -1); G = sweep(path, np.array([0.0006, 0.009, 0.009, 0.0006]), 4, up=(1, 0, 0)); s.add(outward(G, path, True), W, crystal(s.gem), 0.001, 0.0006, 0.0005, closed=True, **OPEN, gain=0.7, fine=9, name='blade')


def bow(s, q='R', H=0.66):
    """長弓：反曲弓臂、金色葉片、弓弦。"""
    x, y, z = s.b.grip({'L': 'R', 'R': 'L'}[q]); W = {f'wp.{q}': 1}; pts = [(0, -0.13), (0.055, -0.02), (0.085, 0.045), (0.32, 0.055), (0.56, 0.0), (0.82, -0.105), (0.95, -0.165), (1.0, -0.13)]
    k = [(x, y + H * a, z + b) for a, b in pts[2:]]; full = [(x, y - H * a, z + b) for a, b in pts[2:][::-1]] + [(x, y - 0.05 * H, z + 0.012), (x, y + 0.05 * H, z + 0.012)] + k; p = curve(full, 64); u = np.abs(np.linspace(-1, 1, 64)); r = 0.0155 * (1 - 0.72 * u ** 2.2) * rnd(np.linspace(0, 1, 64), 0.008)
    def limb(c, o): wood(0x3a1710, 0x9a4a2c, 0.35)(c, o); e = np.abs(c.v - 0.5) * c.h; gold(c, o, band(e, 0.082, 0.095) + band(e, 0.36, 0.366) + band(e, 0.375, 0.378) + band(e, 0.58, 0.588) + smooth(c.h * 0.475, c.h * 0.48, e), s.au, 0.0008); w = np.abs(((c.u * 2) % 1) - 0.5 - 0.16 * np.sin(e * 70)); gold(c, o, band(w, 0, 0.03, 0.01) * (e > 0.11) * (e < 0.35), s.au, 0.0004)
    tube(s, W, p, r, limb, 12, squash=1.35, up=(1, 0, 0), gain=0.75, fine=1.4, name='grip'); ys = np.linspace(-0.075, 0.075, 18); tube(s, W, np.stack([np.full(18, x), y + ys, z + 0.0125 + 0 * ys], -1), 0.0185 * rnd(np.linspace(0, 1, 18), 0.06), leather(s.lea), 12, squash=1.25, up=(1, 0, 0), gain=0.8, name='grip')
    for sg in (1, -1):
        tip = V3(x, y + sg * H * 0.945, z - 0.16)
        for i, (a, b, ln) in enumerate(((0.1, 0.3, 0.075), (0.14, 0.4, 0.055))): t = np.linspace(0, 1, 16); q_ = curve([(x, y + sg * H * a, z + 0.045), (x, y + sg * H * (a + b) / 2, z + 0.055 + ln * 0.55), (x, y + sg * H * b, z + 0.05 + ln)], 16); tube(s, W, q_, 0.012 * np.sin(np.clip(t * 0.9 + 0.1, 0, 1) * PI) ** 0.8 + 0.0008, s.gild, 8, squash=0.4, up=(1, 0, 0), gain=0.7, name='guard')
        s.disc((x + 0.016, y + sg * 0.095, z + 0.02), (1, 0, 0), 0.011, 0.006, W, s.jewel, gain=0.8, name='grip'); s.disc((x - 0.016, y + sg * 0.095, z + 0.02), (-1, 0, 0), 0.011, 0.006, W, s.jewel, gain=0.8, name='grip')
    a, b = p[np.argmin(np.abs(p[:, 1] - (y - H * 0.94)))], p[np.argmin(np.abs(p[:, 1] - (y + H * 0.94)))]; t = np.linspace(0, 1, 5)[:, None]; tube(s, W, a + (b - a) * t, 0.0022, lambda c, o: put(o, FULL(c), rgb(0xf2ead8), 0.6, 0), 5, gain=0.35, fine=3, name='grip')


def quiver(s, a=(0.075, 1.09, -0.165), b=(-0.125, 1.5, -0.18), n=6):
    a, b = V3(*a), V3(*b); d = unit(b - a); W = dict(chest=1); x = unit(np.cross(d, (0, 0, 1))); y = np.cross(x, d); t = np.linspace(0, 1, 22)
    def f(c, o): put(o, FULL(c), rgb(s.lea) * (0.65 + 0.5 * np.sin(c.u * 2 * PI + 1)[..., None] ** 2), 0.55, 0); gold(c, o, band(c.dt, -1, 0.012) + band(c.dt, 0.02, 0.0225), s.au, 0.0008); k = np.abs(((c.u * 3) % 1) - 0.5) + np.abs(((c.t / 0.09) % 1) - 0.5) * 0.9; gold(c, o, band(k, 0.4, 0.44, 0.02) * (c.dt > 0.045), s.au, 0.0004)
    G = sweep(a + (b - a) * t[:, None], (0.04 + 0.012 * t) * np.clip(t * 9 + 0.05, 0, 1) ** 0.5, 16, up=(0, 0, 1)); s.add(outward(G, a + (b - a) * t[:, None], True), W, f, 0.005, 0.03, 0.0015, closed=True, open_ends=(False, True), gain=0.75, name='quiver')
    for i in range(n):
        g = i * 2.4; r = 0.013 + 0.017 * (i % 3) / 2; o = b + x * np.cos(g) * r + y * np.sin(g) * r - d * 0.06; e = o + d * (0.2 + 0.022 * np.sin(i * 5)) + x * np.cos(g) * 0.012; k = np.linspace(0, 1, 4)[:, None]; tube(s, W, o + (e - o) * k, 0.0034, wood(0x6b4a2c, 0xc09a68), 6, gain=0.4, name='quiver')
        for j in range(3): h = g + j * 2 * PI / 3; m = x * np.cos(h) + y * np.sin(h); v = np.linspace(0, 1, 6); P = np.stack([e - d * (0.075 * (1 - v))[:, None] + m * 0.002, e - d * (0.082 * (1 - v) - 0.004)[:, None] + m * (0.016 * np.sin(np.clip(v * 0.85 + 0.15, 0, 1) * PI) ** 0.5 + 0.002)[:, None]], 1); s.add(P, W, lambda c, o, i=i: put(o, FULL(c), rgb(0xf6f0e6 if i % 2 else s.cloth) * (0.8 + 0.2 * np.sin(c.t * 900)[..., None]), 0.7, 0), 0.0008, 0.0004, 0.0003, gain=0.5, fine=2, name='quiver')


def tome(s, q='R', cover=0x5b2a22):
    """攤開的魔導書，上方浮著光珠。"""
    x, y, z = s.b.grip({'L': 'R', 'R': 'L'}[q]) + V3(0.02, 0.035, 0.085); W = {f'wp.{q}': 1}; u = np.linspace(0, 1, 13); zz = np.linspace(-1, 1, 9)
    for sx in (1, -1):
        a = np.r_[0.0, u[1:]] * 0.115; U, Z_ = np.meshgrid(a, zz); C = np.stack([x + sx * U, y + 0.004 + 0.32 * U, z + Z_ * 0.088], -1); C = C if (normals(C)[..., 1]).sum() < 0 else C[:, ::-1]
        def cov(c, o): put(o, FULL(c), rgb(cover) * (0.7 + 0.5 * np.clip(c.d / 0.02, 0, 1)[..., None]), 0.5, 0); gold(c, o, band(c.d, 0.006, 0.009) + smooth(0.03, 0.028, c.ds + c.dt), s.au, 0.0008); m = np.abs(c.s - c.w / 2) + np.abs(c.t - c.h / 2) * 0.8; gold(c, o, band(m, 0.02, 0.0235) + band(m, 0, 0.009), s.au, 0.0008)
        s.add(C, W, cov, 0.005, 0.03, 0.0015, gain=0.7, name='book'); a = u * 0.106; U, Z_ = np.meshgrid(a, zz); h = 0.32 * U + 0.03 * np.sin(np.clip(U / 0.106 * 1.05, 0, 1) * PI * 0.78 + 0.25) * (1 - 0.25 * U / 0.106); G = np.stack([x + sx * U, y + 0.006 + h, z + Z_ * 0.08], -1); G = G if (normals(G)[..., 1]).sum() > 0 else G[:, ::-1]
        def page(c, o, sx=sx):
            put(o, FULL(c), rgb(0xf3e9cf) * (0.72 + 0.28 * np.clip(c.ds / 0.03, 0, 1)[..., None]), 0.85, 0); e = np.abs(c.t / 0.0085 % 1 - 0.5); row = np.floor(c.t / 0.0085); ink = (e < 0.16) * (np.sin(c.s * 900 + row * 7) + np.sin(c.s * 370 + row * 3) > -0.5) * (c.d > 0.014)
            if sx > 0: put(o, ink * 0.75, rgb(0x5a4632))
            else: r = np.hypot(c.s - c.w / 2, c.t - c.h * 0.5); th = np.arctan2(c.t - c.h * 0.5, c.s - c.w / 2); g = band(r, 0.034, 0.036) + band(r, 0.0275, 0.0288) + band(np.abs(r * np.cos(((th + PI / 2) % (2 * PI / 3)) - PI / 3) - 0.0135), 0, 0.0009) * (r < 0.0275); put(o, g, rgb(s.gem) * 0.7, 0.5, 0); o['emi'][:] += rgb(s.gem) * (np.clip(g, 0, 1) * 0.6)[..., None]
        s.add(G, W, page, 0.02, 0.002, 0.0008, gain=1.0, name='book')
    ball(s, W, (x, y + 0.165, z), 0.021, orb(s.gem), gain=0.8, name='blade'); a = np.linspace(0, 2 * PI, 33)
    for r, k in ((0.042, 0.35), (0.036, -0.5)): p = np.stack([x + np.cos(a) * r, y + 0.165 + np.sin(a) * r * k, z + np.sin(a) * r], -1); tube(s, W, p, 0.0028, s.gild, 6, up=(0, 1, 0), closed=True, gain=0.6, name='guard')


# ---------------------------------------------------------------- 頭上戴的
HW = dict(head=1)


def brim(s, cen, r0, r1, height, paint, tilt=(0, 0), rim=(0.009, 0.002), thick=0.005, cols=49, gain=0.75, oval=1.0):
    """帽簷：height(角度, 0～1) 高低起伏。"""
    a = np.linspace(-PI, PI, cols); v = np.linspace(0, 1, 13)[:, None]; r = r0 + (r1 - r0) * v; X, Zz = np.sin(a) * r, np.cos(a) * r * oval; P = np.stack([X, height(a[None], v) + X * tilt[0] + Zz * tilt[1], Zz], -1) + np.asarray(cen, float); P = P if (normals(P, True)[..., 1]).sum() > 0 else P[:, ::-1]; return s.add(P, HW, paint, thick, 0.01, 0.0015, rim, closed=True, open_ends=(False, True), gain=gain, name='hat')


def crown(s, path, R, paint, n=28, squash=1.0, gain=0.8, end=False, **a): path = np.asarray(path, float); G = sweep(path, R, n, up=(0, 0, 1), squash=squash); return s.add(outward(G, path, True), HW, paint, 0.004, 0.006, 0.0015, closed=True, open_ends=(True, end), gain=gain, name='hat', **a)


def plume(s, pts, w, col, W=HW, up=(0, 1, 0.2), curl=0.3, name='hat', edge=None):
    """一根羽毛：中間有梗、兩側往下捲。"""
    p = curve(pts, 26); t = np.linspace(0, 1, 26); d = unit(np.gradient(p, axis=0)); side = unit(np.cross(d, up)); nn = np.cross(side, d); q = np.linspace(-1, 1, 9); hw = w * np.sin(np.clip(t * 0.93 + 0.07, 0, 1) * PI) ** 0.62 * (0.75 + 0.35 * t) + 0.0008
    P = p[:, None] + side[:, None] * (q[None] * hw[:, None])[..., None] - nn[:, None] * ((q[None] ** 2) * hw[:, None] * curl)[..., None]
    def f(c, o): x = np.abs(c.u - 0.5) * 2; b = 0.5 + 0.5 * np.sin((c.t + x * 0.018) * 700); k = np.clip(0.55 + 0.35 * b - 0.18 * x, 0, 1)[..., None]; base = rgb(col); put(o, FULL(c), mix(base * 0.55, np.minimum(base * 1.1, 1), k), 0.75, 0); put(o, band(x, 0, 0.05, 0.03), base * 0.65, 0.6); (put(o, smooth(0.8, 0.95, c.v), rgb(edge), 0.7) if edge else None)
    s.add(P, W, f, 0.0015, 0.001, 0.0005, gain=0.7, name=name)


HC = np.array([0.0, 1.64, -0.006])   # 頭關節；VRoid 的眉毛約在 +0.10、頭頂 +0.225、頭皮半徑約 0.098


def hatband(s, y0, y1, r0, r1, paint, tilt=0.0, off=0.004, name='hat'):
    a = np.linspace(-PI, PI, 41); v = np.linspace(0, 1, 5)[:, None]; r = r0 + (r1 - r0) * v + off; P = HC + np.stack([np.sin(a) * r, y0 + (y1 - y0) * v + tilt * np.cos(a) * r, np.cos(a) * r], -1); s.add(outward(P, HC + V3(0, y0, 0), True), HW, paint, 0.004, 0.004, 0.0015, closed=True, gain=0.8, name=name)


def witch(s, col, dark):
    """尖帽：寬帽簷、皺起來往後彎的帽尖。"""
    tl = 0.13; brim(s, HC + V3(0, 0.152, 0), 0.1, 0.255, lambda a, v: -0.035 * v ** 2 + 0.02 * v ** 1.5 * np.sin(3 * a + 0.6) + 0.012 * v * np.cos(2 * a), s.hem(col, dark, 0.02, sides=False), (0.03, tl), thick=0.006, gain=0.8)
    p = curve([(0, 0.15, 0), (0, 0.23, -0.012), (0.004, 0.31, -0.03), (0.016, 0.385, -0.066), (0.034, 0.435, -0.13), (0.05, 0.43, -0.205)], 40); t = np.linspace(0, 1, 40); R = 0.119 * (1 - t) ** 0.82 * (1 - 0.22 * np.sin(np.clip(t * 1.5, 0, 1) * PI)) + 0.002
    crown(s, HC + p, lambda A, U: np.interp(U, t, R) * (1 + 0.05 * np.sin(U * 42 + 1.3 * np.sin(A + 0.6)) * smooth(0.12, 0.3, U)), s.plain(col, 1.1), 30, end=False, gain=0.8)
    hatband(s, 0.163, 0.2, 0.122, 0.112, s.hem(dark, dark, 0.004, sides=False, top=True, pattern=False), tl, 0.003); c = HC + V3(0, 0.181 + 0.016, 0.121); s.frame(c, 0.022, 0.019, 0.0042, HW, gain=0.9, name='hat'); s.brooch(c + V3(0, 0, -0.003), (0, -0.1, 1), 0.014, HW)
    e = HC + p[-1]; ball(s, HW, e + V3(0.002, -0.022, -0.004), 0.0125, s.gild, gain=0.7, name='hat')


def cavalier(s, col, dark):
    """寬簷帽：一側翹起，插三根羽毛。"""
    tl = 0.1; brim(s, HC + V3(0, 0.15, 0), 0.1, 0.235, lambda a, v: 0.085 * v ** 2 * np.clip(np.sin(a), 0, 1) ** 1.5 - 0.03 * v ** 2 * np.clip(-np.sin(a), 0, 1) + 0.022 * v ** 2 * np.cos(2 * a) - 0.006 * v, s.hem(col, dark, 0.018, sides=False), (-0.04, tl), thick=0.006, gain=0.85)
    t = np.linspace(0, 1, 20); p = np.stack([0 * t, 0.148 + 0.112 * t, -0.012 * t], -1); R = 0.121 * np.sqrt(np.maximum(1 - (np.clip((t - 0.35) / 0.65, 0, 1)) ** 2.4, 0)) * (1 - 0.05 * t) + 0.0015; crown(s, HC + p, lambda A, U: np.interp(U, t, R) * (1 - 0.07 * np.exp(-(np.sin(A) / 0.4) ** 2) * smooth(0.5, 0.95, U)), s.plain(col, 0.8), 30, end=False, gain=0.8)
    hatband(s, 0.158, 0.19, 0.121, 0.12, s.hem(dark, dark, 0.004, sides=False, top=True, pattern=False), tl, 0.003); r = HC + V3(0.108, 0.19, 0.045)
    for i, (dx, dy, dz) in enumerate(((0.05, 0.13, -0.3), (0.075, 0.085, -0.25), (0.045, 0.17, -0.22))): plume(s, [r + V3(0, 0, -0.01 * i), r + V3(0.035 + 0.01 * i, 0.075 + dy * 0.35, -0.06), r + V3(dx + 0.02, dy + 0.045, dz * 0.62), r + V3(dx, dy - 0.03, dz)], 0.036 - 0.004 * i, (0xf6f1e8, 0xf3dbe4, 0xf6f1e8)[i], up=(1, 0.35, 0), edge=(None, 0xb83a72, None)[i])
    s.brooch(r + V3(0.004, 0, 0.0), (0.92, 0.1, 0.38), 0.018, HW)


def mortarboard(s, dark=0x2c3326):
    """學士帽：帽圈、方板、金流蘇。"""
    tl = 0.1; trim = s.hem(dark, 0x1c2218, 0.012, sides=False, pattern=False); a = np.linspace(-PI, PI, 41); v = np.linspace(0, 1, 9)[:, None]; r = 0.1195 - 0.008 * v; P = HC + np.stack([np.sin(a) * r, 0.142 + 0.078 * v + tl * np.cos(a) * r * (1 - 0.6 * v), np.cos(a) * r], -1); s.add(outward(P, HC + V3(0, 0.15, 0), True), HW, lambda c, o: (cloth(c, o, dark, 0.4), gold(c, o, band(np.abs(c.P[..., 1] - (HC[1] + 0.142 + tl * (c.P[..., 2] - HC[2]))), -1, 0.007) + band(np.abs(c.P[..., 1] - (HC[1] + 0.142 + tl * (c.P[..., 2] - HC[2]))), 0.012, 0.0145), s.au, 0.0008)), 0.004, 0.006, 0.0015, closed=True, gain=0.8, name='hat')
    n = unit(V3(0.05, 1, -0.045)); b = 0.182; pts = [(0, b), (0, b), (b, 0), (b, 0), (0, -b), (0, -b), (-b, 0), (-b, 0)]; c = HC + V3(0, 0.226, -0.004)
    def top(c_, o): cloth(c_, o, dark, 0.3); gold(c_, o, band(c_.dt, 0.004, 0.0075) + band(c_.dt, 0.0125, 0.0138), s.au, 0.0006); k = np.abs(c_.a) + np.abs(c_.b); gold(c_, o, band(k, 0.045, 0.0475) + band(k, 0.028, 0.0295), s.au, 0.0005)
    slab(s, HW, c + n * 0.006, n, (0, 0, 1), pts, lambda a, y, d: 0 * a, top, (0.004, 0.012, 0.016), 4, 0.004, N=40, gain=0.8, name='hat'); slab(s, HW, c - n * 0.003, -n, (0, 0, 1), pts, lambda a, y, d: 0 * a, lambda c_, o: cloth(c_, o, dark, 0.3), (0.004, 0.012), 3, 0.004, N=40, gain=0.5, name='hat')
    q = c + n * 0.012; ball(s, HW, q, 0.011, s.gild, stretch=0.6, gain=0.7, name='hat'); e = c + V3(-0.128, -0.004, 0.052); tube(s, HW, curve([q, (q + e) / 2 + V3(0, 0.004, 0.01), e, e + V3(-0.006, -0.03, 0.004), e + V3(-0.006, -0.07, 0.004)], 24), 0.0036, s.gild, 6, up=(0.3, 1, 0.2), gain=0.5, name='hat')
    g = e + V3(-0.006, -0.07, 0.004); ball(s, HW, g, 0.009, s.gild, gain=0.6, name='hat'); t = np.linspace(0, 1, 10); tube(s, HW, g - np.stack([0 * t, 0.075 * t, 0 * t], -1), 0.006 + 0.0065 * t ** 0.7, lambda c_, o: gold(c_, o, FULL(c_), 0xe0b050) or put(o, (np.sin(c_.u * 2 * PI * 14) > 0.3) * 0.5, rgb(0x8a5a1e), 0.6, 0.4), 12, gain=0.8, name='hat')


def glasses(s, k=0.95, col=None):
    y, z = 0.0555 * k, 0.108 * k; g = s.gild
    for sx in (1, -1):
        a = np.linspace(0, 2 * PI, 25); c = V3(0.0375 * k * sx, y, z - 0.004); p = HC + (0, 0, 0.001) + c + np.stack([np.cos(a) * 0.0235, np.sin(a) * 0.0205, -0.006 * np.cos(a) * sx - 0.002], -1); tube(s, HW, p, 0.0013, g, 6, up=(0, 0, 1), closed=True, gain=0.6, fine=1.6, name='hat'); q = [HC + c + V3(0.0235 * sx, 0.004, -0.006), HC + V3(0.088 * k * sx, y + 0.006, 0.05), HC + V3(0.1 * k * sx, y + 0.006, 0.0)]; tube(s, HW, curve(q, 10), 0.0013, g, 5, up=(0, 1, 0), gain=0.5, name='hat')
    tube(s, HW, HC + V3(0, y + 0.003, z + 0.001) + np.stack([np.linspace(-0.0145, 0.0145, 9), 0.004 * np.cos(np.linspace(-1.4, 1.4, 9)), 0.002 * np.cos(np.linspace(-1.4, 1.4, 9))], -1), 0.0014, g, 6, up=(0, 1, 0), gain=0.5, name='hat')


def facemask(s, col):
    """蒙面布：照臉的形狀往外一點，從鼻樑到下巴。"""
    import head
    t = tree(*head.placed(s.job)); ph = np.linspace(-1.42, 1.42, 33); q = np.abs(ph) / 1.42; v = np.linspace(0, 1, 15)[:, None]; y = 0.031 - 0.012 * smooth(0.0, 0.5, q) + 0.022 * smooth(0.45, 1.0, q) + (-0.062 - 0.031 + 0.03 * q) * v; A, B = HC + V3(0, 0.1, -0.012), HC + V3(0, -0.1, -0.012); P = wrap(t, A, B, ph, (0.1 - y) / 0.2, lambda a, u: 0.005 + 0.0085 * np.exp(-(a / 0.16) ** 2) * np.exp(-((0.1 - 0.2 * u - 0.018) / 0.018) ** 2), (0.6, 0.8))
    s.add(P, dict(head=1), lambda c, o: (cloth(c, o, col, 0.9), put(o, band(c.t, -1, 0.005), rgb(col) * 1.7, 0.7, 0, 0.0008)), 0.002, 0.004, 0.0008, gain=1.0, name='mask')


def headband(s, col=0x2a2c36):
    """額帶與金屬護額。"""
    a = np.linspace(-PI, PI, 41); v = np.linspace(-1, 1, 5)[:, None]; y = 0.132 + 0.014 * np.cos(a); r = 0.1065 + 0.004 * np.abs(np.sin(a)); P = HC + np.stack([np.sin(a) * r * np.ones_like(v), y + 0.0135 * v, np.cos(a) * (r + 0.004) * np.ones_like(v)], -1); s.add(outward(P, HC + V3(0, 0.13, 0), True), HW, s.plain(col, 0.5), 0.003, 0.004, 0.001, closed=True, gain=0.9, name='hat')
    ph = np.linspace(-0.55, 0.55, 15); q = np.abs(ph) / 0.55; v = lines(0.036, 0.008, (0.002, 0.005))[:, None]; P = HC + np.stack([np.sin(ph) * 0.1135 * np.ones_like(v), 0.146 + 0.018 - 0.006 * q - (0.036 - 0.01 * q) * v, np.cos(ph) * 0.1185 * np.ones_like(v)], -1); s.add(outward(P, HC + V3(0, 0.13, 0)), HW, lambda c, o: (steel(c, o, *s.steel), s.trim(c, o, 0.004), gold(c, o, band(np.abs(np.hypot(c.s - c.w / 2, c.t - c.h / 2) - 0.0075), 0, 0.0012) + band(np.hypot(c.s - c.w / 2, c.t - c.h / 2), -1, 0.003), s.au, 0.0008)), 0.003, 0.004, 0.0012, (0.004, 0.0012), gain=1.3, name='hat')
