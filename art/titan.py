"""泰坦：近黑褐色岩石巨人，肩寬、前傾、長臂巨拳；頭頂淺粉白鬃毛，肩背爬著蒼白的根鬚。"""
import numpy as np
from sculpt import *

H, CAGE, VIEW = 0.03, 0.08, ((0, 3.9, 0), 19)
S = dict(side=True); R = np.random.RandomState(4)
s = Sculpt()
s.add(
    blob((0, 3.05, -0.1), (1.15, 0.8, 0.95), bone='hips', k=0.4),
    blob((0, 3.85, 0.15), (1.35, 1.05, 1.15), bone='spine', k=0.45),
    blob((0, 5.0, 0.1), (1.75, 1.2, 1.25), bone='chest', k=0.45),
    blob((0, 5.75, -0.25), (1.35, 0.75, 1.0), bone='chest', k=0.35),
    blob((0.72, 5.0, 1.0), (0.78, 0.6, 0.5), (0.15, 0.3, 0.15), bone='chest', k=0.12, **S),
    blob((0, 3.75, 1.0), (0.85, 0.85, 0.5), bone='spine', k=0.2),
    blob((1.05, 4.2, -0.15), (0.55, 0.95, 0.75), (0, 0, -0.25), bone='chest', k=0.15, **S),
    blob((0.75, 5.6, -0.85), (0.75, 0.7, 0.5), (-0.3, 0, -0.2), bone='chest', k=0.12, **S),
    limb((0, 5.7, 0.55), (0, 6.05, 1.05), 0.7, 0.52, bone='neck', k=0.3),
    # 肩、上臂、前臂、拳
    blob((1.98, 5.55, 0.15), (1.02, 0.9, 0.98), (0, 0, -0.35), bone='armU', k=0.18, **S),
    limb((2.15, 5.3, 0.15), (2.75, 4.0, 0.2), 0.72, 0.58, bone='armU', k=0.15, **S),
    blob((2.6, 4.6, 0.45), (0.45, 0.65, 0.4), (0, 0, 0.35), bone='armU', k=0.1, **S),
    blob((2.75, 4.5, -0.2), (0.42, 0.7, 0.42), (0, 0, 0.35), bone='armU', k=0.1, **S),
    limb((2.78, 3.95, 0.2), (2.85, 2.45, 0.85), 0.62, 0.74, bone='armL', k=0.12, **S),
    blob((3.1, 3.3, 0.5), (0.45, 0.8, 0.55), (-0.4, 0, 0), bone='armL', k=0.1, **S),
    blob((2.55, 3.25, 0.6), (0.4, 0.75, 0.5), (-0.4, 0, 0), bone='armL', k=0.1, **S),
    blob((2.85, 1.95, 1.05), (0.72, 0.6, 0.68), (-0.3, 0, 0), bone='hand', k=0.12, **S),
    # 腿、腳
    limb((0.75, 3.0, 0.0), (1.2, 1.65, 0.4), 0.82, 0.6, bone='legU', k=0.25, **S),
    blob((1.0, 2.35, 0.6), (0.52, 0.72, 0.42), (-0.3, 0, 0.3), bone='legU', k=0.1, **S),
    limb((1.2, 1.6, 0.35), (1.25, 0.5, 0.05), 0.56, 0.6, bone='legL', k=0.12, **S),
    blob((1.22, 1.62, 0.75), (0.4, 0.38, 0.28), bone='legL', k=0.07, mat='plate', **S),
    blob((1.27, 0.28, 0.35), (0.62, 0.33, 0.85), bone='foot', k=0.15, **S),
    # 頭：眉骨厚、下顎寬
    blob((0, 6.35, 1.35), (0.52, 0.52, 0.55), bone='head', k=0.18),
    blob((0, 6.05, 1.62), (0.42, 0.3, 0.42), bone='head', k=0.12),
    blob((0, 5.88, 1.62), (0.4, 0.2, 0.42), (0.15, 0, 0), bone='jaw', k=0.05),
    blob((0.24, 6.6, 1.72), (0.3, 0.13, 0.22), (0.3, 0.3, -0.3), bone='head', k=0.05, mat='plate', **S),
    blob((0, 6.32, 1.92), (0.12, 0.2, 0.12), (-0.25, 0, 0), bone='head', k=0.05),
    blob((0.22, 6.42, 1.9), (0.15, 0.08, 0.13), op='sub', k=0.05, **S),
    blob((0.21, 6.42, 1.8), (0.08, 0.045, 0.06), (0, 0.3, -0.25), bone='head', mat='eye', k=0.004, **S),
    tube([(0, 5.98, 2.08), (0.2, 5.98, 1.98), (0.36, 6.02, 1.7)], [0.035, 0.045, 0.02], 8, op='sub', k=0.03, **S),
)
for i, (x, z) in enumerate([(-0.36, 0.12), (-0.12, 0.2), (0.13, 0.2), (0.37, 0.1)]):   # 拳指與腳趾
    s.add(limb((2.85 + x, 1.95, 1.45 + z), (2.85 + x * 0.95, 1.5, 1.35 + z), 0.19, 0.17, bone='hand', k=0.05, **S), blob((2.85 + x, 2.08, 1.42 + z), (0.17, 0.16, 0.2), bone='hand', mat='plate', k=0.03, **S))
    s.add(blob((1.27 + x * 1.15, 0.18, 1.02 + z), (0.17, 0.18, 0.3), bone='foot', mat='plate', k=0.04, **S))
s.add(limb((2.32, 2.05, 1.35), (2.45, 1.62, 1.6), 0.2, 0.16, bone='hand', k=0.06, **S))


def slab(c, size, n, bone, side=True):
    """貼在表面、朝 n 方向長出來的岩板。"""
    n = v3(n); n = n / np.linalg.norm(n); rx = np.arcsin(np.clip(n[2], -1, 1)); rz = -np.arctan2(n[0], n[1])
    e = euler(0, 0, 0); # 讓方塊的 +y 對準 n：先繞 x 再繞 z
    s.add(box(v3(c) + n * size[1] * 0.35, size, (rx * np.sign(n[1] if abs(n[1]) > 1e-3 else 1), R.uniform(-0.5, 0.5), rz), r=0.02, taper=R.uniform(0.35, 0.7), bone=bone, mat='plate', k=0.06, side=side))


for i in range(9):   # 肩上層層岩板
    a = R.uniform(-0.9, 1.0); b = R.uniform(-0.9, 0.8); n = (np.sin(a) * 0.9 + 0.35, 0.9, np.sin(b)); q = v3(n) / np.linalg.norm(n)
    slab(v3((1.95, 5.5, 0.1)) + q * (0.78, 0.7, 0.75), (R.uniform(0.2, 0.36), R.uniform(0.2, 0.42), R.uniform(0.2, 0.34)), n, 'armU')
for i in range(7):   # 前臂外側
    u = i / 6; slab((3.2 - 0.05 * u, 3.85 - 1.5 * u, 0.15 + 0.65 * u), (R.uniform(0.16, 0.28), R.uniform(0.16, 0.34), R.uniform(0.2, 0.3)), (1, R.uniform(0.1, 0.7), R.uniform(-0.5, 0.3)), 'armL')
for i in range(12):   # 背
    x, y = R.uniform(0.1, 1.15), R.uniform(4.3, 6.1); slab((x, y, -0.85 - 0.25 * np.cos(x)), (R.uniform(0.2, 0.36), R.uniform(0.16, 0.36), R.uniform(0.16, 0.3)), (x * 0.4, 0.75, -0.9), 'chest')
for i in range(5): slab((R.uniform(1.35, 1.6), R.uniform(0.7, 2.5), R.uniform(-0.3, 0.3)), (0.22, 0.24, 0.22), (1, 0.4, 0), 'legL' if i < 3 else 'legU')
# 鬃毛：頭頂往上往後的一大束
for i in range(26):
    a = (i % 13 - 6) / 6; row = i // 13; h = 1.75 - abs(a) * 0.55 - row * 0.45; x = a * 0.34; z0 = 1.3 - row * 0.3; sway = R.uniform(-0.06, 0.06)
    s.add(tube([(x * 0.8, 6.62 - abs(a) * 0.12, z0), (x * 1.35 + sway, 6.95 + h * 0.3, z0 - 0.3), (x * 1.9 + sway, 6.95 + h * 0.62, z0 - 0.75), (x * 2.3 + sway * 2, 6.9 + h * 0.72, z0 - 1.35 - row * 0.2)], [0.11, 0.13, 0.09, 0.015], 9, bone='mane', mat='mane', k=0.03))
for i, a in enumerate(np.linspace(0.3, 1.35, 5)):   # 鬍鬚
    x = np.sin(a) * 0.38; s.add(tube([(x, 5.82, 1.95 - a * 0.25), (x * 1.15, 5.5, 2.05 - a * 0.2), (x * 1.05, 5.1 + a * 0.15, 1.95 - a * 0.15)], [0.075, 0.07, 0.012], 7, bone='jaw', mat='mane', k=0.03, **S))
# 爬在肩背上的根鬚
def vein(pts, r, bone): s.add(tube(pts, [r, r * 0.8, r * 0.5, 0.012], 14, bone=bone, mat='mane', k=0.04, **S))
vein([(0.3, 6.2, 0.75), (0.8, 6.28, 0.45), (1.35, 6.2, 0.35), (1.85, 6.38, 0.5), (2.3, 6.2, 0.75)], 0.12, 'chest')
vein([(0.3, 6.25, 0.4), (0.75, 6.38, -0.1), (1.2, 6.3, -0.5), (1.45, 5.95, -0.95), (1.55, 5.4, -1.05)], 0.11, 'chest')
vein([(0.15, 6.3, 0.2), (0.3, 6.45, -0.4), (0.45, 6.2, -0.95), (0.5, 5.6, -1.25), (0.65, 4.9, -1.2)], 0.1, 'chest')
vein([(0.9, 6.3, 0.4), (1.1, 6.05, 0.95), (1.25, 5.6, 1.2), (1.2, 5.1, 1.4)], 0.08, 'chest')

PR = ('armU', 'armL', 'legU', 'legL')
BONES = [('root', None, (0, 0, 0)), ('hips', 'root', (0, 3.05, 0)), ('spine', 'hips', (0, 3.5, 0)), ('chest', 'spine', (0, 4.4, 0)), ('neck', 'chest', (0, 5.8, 0.6)), ('head', 'neck', (0, 6.1, 1.15)), ('jaw', 'head', (0, 5.98, 1.3)), ('mane', 'head', (0, 6.7, 1.1))]
BONES += pair('armU', 'chest', (1.8, 5.5, 0.1)) + pair('armL', 'armU', (2.77, 3.98, 0.2), PR) + pair('hand', 'armL', (2.85, 2.35, 0.9), PR)
BONES += pair('legU', 'hips', (0.75, 2.95, 0)) + pair('legL', 'legU', (1.2, 1.62, 0.38), PR) + pair('foot', 'legL', (1.25, 0.45, 0.1), PR)


def surface(h):
    k = Skin(s, h, [b[0] for b in BONES], sharp=('skin',), limit=0.09); T, g = k.T, k.g
    rock, plate, mane = g('skin'), g('plate'), g('mane'); stone = rock + plate
    ids = cells(k.V * (1, 1.4, 1) + 0.1 * noise(k.V * 2)[:, None], 0.42, 14, ids=True)[3]; k.V = facet(k.V, k.N, ids, 0.6 * rock + 0.8 * plate); k.N = normals(k.V, k.F); V, N = k.V, k.N
    warp = V + 0.16 * np.column_stack([noise(V * 1.1), noise(V * 1.1 + 7), noise(V * 1.1 + 13)])
    _, e1, r1 = cells(warp * (1, 1.5, 1), 0.95, 11); _, e2, r2 = cells(warp * (1, 1.8, 1), 0.34, 12); _, e3, r3 = cells(V, 0.12, 13)
    big, mid, fine = fbm(V * 0.8, 3), fbm(V * 3.2, 4), fbm(V * 11, 3)
    strata = np.abs(np.sin(V[:, 1] * 11 + 3.2 * big + 1.2 * mid)); vert = noise(V * (7, 1.2, 7))
    gap1, gap2 = np.clip(1 - e1 / 0.09, 0, 1), np.clip(1 - e2 / 0.12, 0, 1)
    k.push((rock + 0.45 * plate) * (0.05 * mid + 0.02 * fine + 0.03 * (r2 - 0.5) + 0.014 * smooth(0, 0.2, e3) + 0.02 * strata - 0.1 * gap1 ** 1.5 - 0.04 * gap2) + mane * 0.025 * noise(V * (16, 5, 16)) + mane * 0.012 * vert)
    glowz = smooth(0.1, 0.5, fbm(V * 0.6 + 21, 2) + 0.12) * rock
    heat = np.clip(1 - e1 / 0.026, 0, 1) * glowz
    col = ramp(0.5 + 0.45 * mid + 0.25 * (r2 - 0.5), 0x2c211b, 0x57443a, 0x86705e); col = mix(col, ramp(0.5 + 0.6 * fine, 0x453a34, 0x8f7c6a), (plate * 0.7)[:, None])
    top = smooth(0.35, 0.95, N[:, 1] + 0.3 * mid) * stone; col = mix(col, rgb(0x9a8468), (top * 0.45)[:, None])      # 朝上的面積了沙塵
    col = mix(col, ramp(T * 0.9 + 0.15 * vert, 0xa07a72, 0xe2c4b6, 0xf6e8da), mane[:, None]); col = k.wear(col, 0.75, 0.75)
    col = mix(col, rgb(0x3a1604), (gap1 * glowz * 0.8)[:, None])
    emi = rgb(0xff8a1e) * heat[:, None] + rgb(0xffc040) * g('eye')[:, None]
    rough = np.clip(0.9 - 0.12 * np.clip(k.cv, 0, 1) + 0.1 * fine - 0.12 * mane, 0.45, 1)
    return k.V, k.F, col, rough, 0 * rough, np.clip(emi, 0, 1), k.bones
