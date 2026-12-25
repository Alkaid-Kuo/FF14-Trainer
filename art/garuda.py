"""迦樓羅：修長的鳥人女王。四片大翼（羽毛一根根刻）、長腿利爪、羽冠與長髮。"""
import numpy as np
from sculpt import *

H, CAGE, VIEW = 0.02, 0.04, ((0, 3.4, 0), 15)
S = dict(side=True); R = np.random.RandomState(9)
s = Sculpt()
s.add(
    blob((0, 2.62, -0.02), (0.33, 0.27, 0.24), bone='hips', k=0.12),
    blob((0, 3.05, 0.0), (0.2, 0.34, 0.16), bone='spine', k=0.14),
    blob((0, 3.55, 0.0), (0.31, 0.36, 0.21), bone='chest', mat='armor', k=0.16),
    blob((0.14, 3.58, 0.14), (0.16, 0.17, 0.14), (0.1, 0.25, 0), bone='chest', mat='armor', k=0.09, **S),
    limb((0, 3.82, -0.02), (0, 4.18, 0.03), 0.1, 0.08, bone='neck', k=0.09),
    limb((0, 3.82, 0), (0.42, 3.82, -0.02), 0.11, 0.1, bone='chest', mat='armor', k=0.1, **S),
    # 臂：細長，前臂覆羽甲，長爪
    blob((0.46, 3.82, -0.02), (0.13, 0.12, 0.12), bone='armU', mat='armor', k=0.05, **S),
    limb((0.46, 3.8, -0.02), (0.78, 3.25, 0.02), 0.085, 0.06, bone='armU', k=0.06, **S),
    limb((0.78, 3.25, 0.02), (1.0, 2.68, 0.22), 0.07, 0.045, bone='armL', mat='dark', k=0.05, **S),
    blob((1.02, 2.6, 0.25), (0.06, 0.09, 0.05), (-0.3, 0, 0.3), bone='hand', mat='dark', k=0.04, **S),
    # 腿
    limb((0.17, 2.55, 0), (0.27, 1.62, 0.16), 0.185, 0.1, bone='legU', k=0.12, **S),
    blob((0.22, 2.2, 0.1), (0.14, 0.34, 0.13), (-0.15, 0, 0.1), bone='legU', k=0.06, **S),
    limb((0.27, 1.6, 0.16), (0.32, 0.72, -0.14), 0.095, 0.05, bone='legL', mat='dark', k=0.05, **S),
    blob((0.28, 1.35, 0.02), (0.075, 0.24, 0.09), (0.3, 0, 0), bone='legL', mat='dark', k=0.05, **S),
    blob((0.27, 1.64, 0.22), (0.1, 0.13, 0.07), bone='legL', mat='gold', k=0.02, **S),
    limb((0.32, 0.72, -0.14), (0.33, 0.52, -0.06), 0.055, 0.07, bone='foot', mat='dark', k=0.04, **S),
    # 頭
    blob((0, 4.42, 0.05), (0.19, 0.235, 0.2), bone='head', k=0.05), blob((0, 4.29, 0.13), (0.115, 0.13, 0.12), bone='head', k=0.06),
    blob((0, 4.36, 0.25), (0.03, 0.07, 0.035), bone='head', k=0.03),
    blob((0.082, 4.415, 0.235), (0.05, 0.028, 0.04), (0, 0.25, 0.3), op='sub', k=0.02, **S), blob((0.08, 4.415, 0.205), (0.042, 0.02, 0.028), (0, 0.25, 0.3), bone='head', mat='eye', k=0.003, **S),
    tube([(0, 4.56, 0.24), (0.12, 4.57, 0.2), (0.25, 4.7, 0.05), (0.42, 4.98, -0.2)], [0.045, 0.045, 0.035, 0.006], 10, ((0, 0, 1), 0.6), bone='head', mat='gold', k=0.015, **S),
    tube([(0, 4.6, 0.25), (0, 4.78, 0.2), (0, 5.05, 0.02)], [0.045, 0.035, 0.005], 7, bone='head', mat='gold', k=0.015),
    # 腰帶、項圈、腕環
    tube([(0, 2.74, 0.215), (0.2, 2.76, 0.17), (0.3, 2.8, 0), (0.2, 2.82, -0.18), (0, 2.82, -0.22)], [0.045] * 2, 14, bone='hips', mat='gold', k=0.01, **S),
    blob((0, 2.72, 0.24), (0.09, 0.1, 0.05), bone='hips', mat='gold', k=0.01),
    tube([(0, 3.86, 0.17), (0.14, 3.92, 0.1), (0.17, 3.97, -0.02), (0, 3.98, -0.13)], [0.04] * 2, 10, bone='chest', mat='gold', k=0.01, **S),
    limb((0.92, 2.88, 0.15), (0.97, 2.75, 0.195), 0.07, 0.075, bone='armL', mat='gold', k=0.01, **S),
)
for a in (-0.55, 0, 0.55): s.add(tube([(0.33 + np.sin(a) * 0.05, 0.52, -0.04 + np.cos(a) * 0.05), (0.33 + np.sin(a) * 0.24, 0.5, -0.04 + np.cos(a) * 0.24), (0.33 + np.sin(a) * 0.38, 0.3, -0.04 + np.cos(a) * 0.38), (0.33 + np.sin(a) * 0.4, 0.08, -0.04 + np.cos(a) * 0.38)], [0.055, 0.05, 0.035, 0.006], 9, bone='foot', mat='claw', k=0.02, **S))
s.add(tube([(0.33, 0.54, -0.12), (0.33, 0.5, -0.3), (0.33, 0.28, -0.42)], [0.05, 0.04, 0.006], 7, bone='foot', mat='claw', k=0.02, **S))
for i, a in enumerate((-0.35, -0.1, 0.15, 0.4)): s.add(tube([(1.02 + a * 0.1, 2.56, 0.26), (1.06 + a * 0.3, 2.38, 0.36), (1.06 + a * 0.38, 2.16, 0.4), (1.02 + a * 0.36, 1.98, 0.34)], [0.03, 0.028, 0.02, 0.004], 8, bone='hand', mat='claw', k=0.012, **S))

TH = 0.026   # 羽毛半厚


def feather(p, d, L, w, n, bone, mat, side=True, k=0.008, droop=0.0):
    """一根羽毛：從 p 往 d 長 L，半寬 w，扁平面的法線是 n；中間有羽軸，兩側微微下彎。"""
    p, d, n = v3(p), v3(d), v3(n); d = d / np.linalg.norm(d); n = n - d * (n @ d); n = n / np.linalg.norm(n); c = np.cross(d, n)
    def f(X, Y, Z):
        x, y, z = X - p[0], Y - p[1], Z - p[2]; u = (x * d[0] + y * d[1] + z * d[2]) / L; a = np.abs(x * c[0] + y * c[1] + z * c[2]); q = np.clip(u, 0, 1)
        wd = w * np.minimum(1, 0.35 + 2.6 * q) * np.sqrt(np.maximum(1 - (np.maximum(q - 0.5, 0) / 0.5) ** 2.4, 0)) + 0.004
        b = x * n[0] + y * n[1] + z * n[2] - droop * q * q + 0.25 * a * a / w; th = TH * (1.15 - 0.45 * q) + 0.014 * np.clip(1 - a / 0.022, 0, 1) * (1 - q)
        e = np.maximum(np.abs(u - 0.5) - 0.5, 0) * L; dx, dy = np.maximum(a - wd, 0), np.maximum(np.abs(b) - th, 0)
        return np.where((a < wd) & (np.abs(b) < th) & (e <= 0), np.maximum(a - wd, np.abs(b) - th), np.sqrt(dx * dx + dy * dy + e * e)), q
    ends = np.array([p, p + d * L, p + d * L + n * droop]); m = w + 0.05
    s.add(custom(f, ends.min(0) - m, ends.max(0) + m, bone=bone, mat=mat, k=k, side=side))


def wing(pts, bones, rows, face):
    c = catmull(pts, 24); arc = np.linspace(0, 1, 25)
    at = lambda u: np.array([np.interp(u, arc, c[:, k]) for k in range(3)]); mid = 0.5
    for i in range(12): s.add(limb(c[2 * i], c[2 * i + 2], 0.13 - 0.0095 * i, 0.12 - 0.0095 * i, bone=bones[0] if (i + 0.5) / 12 < mid else bones[1], mat='cover', k=0.04, **S))
    for n, u0, u1, l0, l1, w, a0, a1, mat, dz in rows:
        for i in range(n):
            f = i / (n - 1); u = u0 + (u1 - u0) * f; a = a0 + (a1 - a0) * f + R.uniform(-0.03, 0.03); L = (l0 + (l1 - l0) * f) * R.uniform(0.95, 1.05)
            d = np.array([np.sin(a), -np.cos(a), -0.12 - 0.1 * f])     # a=0 朝下、π/2 朝外
            feather(at(u) + (0, 0, dz), d, L, w, face, bones[0] if u < mid else bones[1], mat, droop=-0.12 * L)


UP = [(0.2, 3.72, -0.2), (0.85, 4.35, -0.42), (1.75, 4.75, -0.52), (2.6, 5.4, -0.48), (3.2, 6.15, -0.36)]
DN = [(0.14, 3.1, -0.18), (1.0, 3.25, -0.42), (2.0, 3.42, -0.55), (3.0, 3.3, -0.5), (3.75, 2.95, -0.34)]
wing(UP, ('wingA', 'wingA2'), [(12, 0.04, 0.98, 0.42, 0.62, 0.12, 0.2, 1.75, 'cover', 0.075), (11, 0.08, 0.8, 0.95, 1.35, 0.145, 0.15, 1.35, 'second', 0.02), (10, 0.5, 1.0, 1.55, 1.95, 0.135, 0.9, 2.5, 'prime', -0.035)], (0.1, 0.1, 1))
wing(DN, ('wingB', 'wingB2'), [(12, 0.04, 0.98, 0.4, 0.6, 0.12, 0.05, 0.95, 'cover', 0.075), (11, 0.08, 0.8, 0.85, 1.25, 0.145, 0.02, 0.62, 'second', 0.02), (10, 0.5, 1.0, 1.4, 2.0, 0.135, 0.42, 1.5, 'prime', -0.035)], (0.1, 0.1, 1))
# 腰羽、尾羽、膝羽、前臂羽、羽冠、長髮
for i in range(9):
    a = i / 8 * 2.9 + 0.12; d = np.array([np.sin(a) * 0.42, -1, np.cos(a) * 0.36]); feather((np.sin(a) * 0.27, 2.68, np.cos(a) * 0.2), d, 0.62 + 0.22 * (a > 1.5), 0.1, (np.sin(a), 0.4, np.cos(a)), 'hips', 'second' if i % 2 else 'cover')
for i in range(4): feather((0.05 + i * 0.045, 2.62, -0.2), (0.06 + i * 0.13, -0.8, -0.62), 1.95 - i * 0.18, 0.13, (0, 0.6, -0.8), 'tail', 'prime')
for i in range(5): a = i / 4 * 5.2 + 0.5; feather((0.27 + np.sin(a) * 0.08, 1.72, 0.16 + np.cos(a) * 0.08), (np.sin(a) * 0.3, -1, np.cos(a) * 0.3), 0.42, 0.065, (np.sin(a), 0.3, np.cos(a)), 'legL', 'cover')
for i in range(4): feather((0.8 + i * 0.05, 3.2 - i * 0.12, 0.02 + i * 0.045), (0.55, -0.35, -0.75), 0.6 - i * 0.07, 0.07, (0.5, 0.8, 0), 'armL', 'second')
for i in range(5):
    x = i * 0.038; s.add(tube([(x, 4.6, 0.12), (x * 2.0, 4.86, -0.08), (x * 3.4, 5.02 - i * 0.05, -0.42), (x * 4.6, 5.02 - i * 0.12, -0.86 + i * 0.06)], [0.05, 0.075, 0.06, 0.008], 9, ((1, 0.2, 0), 0.5), bone='head', mat='hair', k=0.015, side=i > 0))
for i in range(5):
    x = i * 0.05; s.add(tube([(x, 4.5, -0.1), (x * 1.9, 4.15, -0.3 - 0.05 * (i % 2)), (x * 3.0, 3.45, -0.5 - 0.09 * (i % 2)), (x * 3.4, 2.8, -0.62 - 0.05 * (i % 2)), (x * 4.4, 2.25 + 0.22 * (i % 2) + 0.05 * i, -0.5)], [0.06, 0.07, 0.065, 0.045, 0.006], 13, bone='hair', mat='hair', k=0.012, side=i > 0))
s.add(tube([(0.15, 4.5, 0.12), (0.22, 4.25, 0.14), (0.24, 3.95, 0.12), (0.2, 3.6, 0.22)], [0.04, 0.045, 0.035, 0.005], 9, bone='hair', mat='hair', k=0.02, **S))

PR = ('armU', 'armL', 'legU', 'legL', 'wingA', 'wingB')
BONES = [('root', None, (0, 0, 0)), ('hips', 'root', (0, 2.65, 0)), ('spine', 'hips', (0, 2.95, 0)), ('chest', 'spine', (0, 3.3, 0)), ('neck', 'chest', (0, 3.95, 0)), ('head', 'neck', (0, 4.25, 0.03)), ('hair', 'head', (0, 4.45, -0.12)), ('tail', 'hips', (0, 2.62, -0.2))]
BONES += pair('armU', 'chest', (0.44, 3.82, -0.02)) + pair('armL', 'armU', (0.78, 3.25, 0.02), PR) + pair('hand', 'armL', (1.0, 2.68, 0.22), PR)
BONES += pair('legU', 'hips', (0.17, 2.55, 0)) + pair('legL', 'legU', (0.27, 1.62, 0.16), PR) + pair('foot', 'legL', (0.32, 0.72, -0.14), PR)
BONES += pair('wingA', 'chest', UP[0]) + pair('wingA2', 'wingA', UP[2], PR) + pair('wingB', 'chest', DN[0]) + pair('wingB2', 'wingB', DN[2], PR)


def surface(h):
    k = Skin(s, h, [b[0] for b in BONES], it=4, gain=1.0, limit=0.02); V, T, g = k.V, k.T, k.g
    fth = g('cover') + g('second') + g('prime'); hair = g('hair')
    barb = np.sin((np.abs(V[:, 0]) * 0.6 + V[:, 1] + V[:, 2] * 0.5) * 80 + 3 * noise(V * 5)); fine = fbm(V * 20, 3); strand = noise(V * (40, 6, 40)); _, e, r = cells(V, 0.05, 3)
    k.push(fth * 0.0035 * barb + hair * 0.008 * strand + g('dark') * 0.006 * smooth(0, 0.25, e) + g('gold') * 0.003 * fine + g('armor') * 0.012 * smooth(0, 0.3, e))
    var = 0.5 * noise(V * 2.2)
    cover = ramp(T * 0.8 + 0.25 * var + 0.1, 0x0f4a4c, 0x2f9a8e, 0x9fe6c8); second = ramp(T * 1.1 + 0.12 * var - 0.05, 0x0a3a44, 0x1f7f86, 0x58d2bc, 0xd8fff0); prime = ramp(T * 1.05 + 0.1 * var - 0.05, 0x07303c, 0x176a78, 0x3fbdb8, 0xf2fff6)
    col = np.zeros((len(V), 3)) + ramp(0.5 + 0.7 * fine + 0.35 * noise(V * (3, 9, 3)), 0x5c4a34, 0x9a7f58, 0xc4a87c) * (g('skin') + g('eye'))[:, None]
    col += cover * g('cover')[:, None] + second * g('second')[:, None] + prime * g('prime')[:, None] + ramp(T + 0.15 * strand, 0x1c7a72, 0x7fdcc0, 0xf0fff4) * hair[:, None]
    col += rgb(0xd8a548) * g('gold')[:, None] + ramp(0.3 + 0.7 * r + fine * 0.3, 0x17595a, 0x2f9a8e, 0x8fdcc4) * g('armor')[:, None] + ramp(r, 0x3a2c24, 0x6a5040) * g('dark')[:, None] + ramp(T, 0x2a211c, 0xcdb48c) * g('claw')[:, None]
    col = k.wear(col, 0.6, 0.7); emi = rgb(0xaefcff) * g('eye')[:, None] + rgb(0x6ffff0) * (g('prime') * smooth(0.72, 1.0, T) * 0.05)[:, None]
    rough = np.clip(0.62 * fth + 0.45 * hair + 0.5 * g('skin') + 0.28 * g('gold') + 0.4 * g('armor') + 0.55 * g('dark') + 0.35 * g('claw') + 0.06 * fine, 0.2, 1); metal = 0.95 * g('gold') + 0.15 * g('armor')
    return k.V, k.F, col, rough, metal, np.clip(emi, 0, 1), k.bones
