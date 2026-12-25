"""究極神兵：黑鋼裝甲的半人馬兵器。四足、寬肩尖甲、龍翼與腹側是暗紅色，紅眼與胸口核心發光。"""
import numpy as np
from sculpt import *

H, CAGE, VIEW = 0.026, 0.06, ((0, 4.0, -0.3), 20)
S = dict(side=True)
s = Sculpt()
plate = lambda c, r, rot=(0, 0, 0), bone='chest', k=0.03, mat='steel', **kw: s.add(blob(c, r, rot, bone=bone, k=k, mat=mat, **kw))
# ---- 獸身
s.add(blob((0, 3.0, 0.45), (0.85, 0.85, 0.85), bone='hips', mat='steel', k=0.3), blob((0, 2.95, -0.7), (0.7, 0.72, 1.1), bone='hips', mat='steel', k=0.35), blob((0, 2.95, -1.8), (0.78, 0.76, 0.75), bone='rear', mat='steel', k=0.3),
      blob((0, 2.55, -0.4), (0.5, 0.5, 1.4), bone='hips', mat='flesh', k=0.08))
for i in range(6): plate((0, 3.62 - 0.02 * i, -0.15 - i * 0.36), (0.4 - i * 0.015, 0.16, 0.26), (-0.35, 0, 0), 'hips' if i < 4 else 'rear')      # 背甲一節一節
for i in range(5): plate((0.62, 3.15 - 0.02 * i, 0.0 - i * 0.34), (0.2, 0.5, 0.2), (0.25, 0, -0.25), 'hips' if i < 4 else 'rear', **S)
# 前腿、後腿
for nm, z, sg in (('F', 0.55, 1), ('B', -1.95, -1)):
    U, L, FT = 'leg' + nm + 'U', 'leg' + nm + 'L', 'foot' + nm; zk = z + (0.45 if sg > 0 else 0.15); za = z + (0.1 if sg > 0 else -0.45)
    s.add(blob((0.98, 2.95, z), (0.52, 0.68, 0.62), (0, 0, 0.3), bone=U, mat='steel', k=0.1, **S), limb((1.05, 2.8, z), (1.35, 1.75, zk), 0.42, 0.28, bone=U, mat='steel', k=0.08, **S),
          blob((1.32, 2.4, z + 0.28), (0.3, 0.55, 0.22), (-0.25, 0.3, 0.25), bone=U, mat='steel', k=0.025, **S), blob((1.42, 2.75, z), (0.2, 0.42, 0.4), (0, 0, 0.25), bone=U, mat='steel', k=0.02, **S),
          blob((1.36, 1.75, zk + 0.12), (0.22, 0.26, 0.2), bone=L, mat='steel', k=0.02, **S), tube([(1.4, 1.85, zk + 0.2), (1.48, 2.1, zk + 0.42), (1.52, 2.42, zk + 0.5)], [0.11, 0.08, 0.008], 7, bone=L, mat='edge', k=0.03, **S),
          limb((1.36, 1.7, zk), (1.42, 0.62, za), 0.24, 0.16, bone=L, mat='steel', k=0.06, **S), blob((1.48, 1.25, (zk + za) / 2 + 0.14), (0.2, 0.46, 0.16), (0.3 * sg, 0.2, 0), bone=L, mat='steel', k=0.02, **S), blob((1.42, 1.15, (zk + za) / 2 - 0.14), (0.15, 0.4, 0.16), (0.3 * sg, 0, 0), bone=L, mat='joint', k=0.04, **S),
          blob((1.42, 0.42, za + 0.12), (0.3, 0.26, 0.36), bone=FT, mat='steel', k=0.06, **S))
    for a in (-0.5, 0, 0.5): s.add(tube([(1.42 + np.sin(a) * 0.12, 0.38, za + 0.25), (1.42 + np.sin(a) * 0.42, 0.36, za + 0.2 + np.cos(a) * 0.42), (1.42 + np.sin(a) * 0.58, 0.02, za + 0.2 + np.cos(a) * 0.62)], [0.16, 0.13, 0.015], 8, bone=FT, mat='edge', k=0.03, **S))
    s.add(tube([(1.42, 0.4, za - 0.1), (1.42, 0.35, za - 0.35), (1.42, 0.03, za - 0.48)], [0.12, 0.09, 0.012], 7, bone=FT, mat='edge', k=0.03, **S))
# ---- 前方紅色垂甲
for i in range(4): s.add(blob((0, 3.1 - i * 0.36, 1.22 + 0.05 * i), (0.4 - i * 0.075, 0.3, 0.12), (0.14, 0, 0), bone='apron', mat='red', k=0.02), tube([(0.2 - i * 0.03, 3.2 - i * 0.36, 1.26), (0.5 - i * 0.07, 3.0 - i * 0.36, 1.24), (0.62 - i * 0.09, 2.62 - i * 0.36, 1.3)], [0.1, 0.08, 0.01], 7, bone='apron', mat='red', k=0.03, **S))
# ---- 上半身
s.add(blob((0, 3.95, 0.72), (0.55, 0.6, 0.45), bone='spine', mat='flesh', k=0.2), blob((0, 5.2, 0.62), (0.98, 0.72, 0.62), bone='chest', mat='steel', k=0.25), blob((0, 5.0, 0.3), (0.85, 0.75, 0.6), bone='chest', mat='steel', k=0.25))
for i in range(5): s.add(blob((0.2, 4.55 - i * 0.24, 1.08 - 0.03 * i), (0.19, 0.12, 0.12), (0, 0.2, 0), bone='spine', mat='joint', k=0.02, **S), tube([(0.36, 4.62 - i * 0.24, 1.05), (0.62 - i * 0.02, 4.55 - i * 0.24, 0.75), (0.5, 4.45 - i * 0.24, 0.3)], [0.09, 0.1, 0.05], 8, bone='spine', mat='steel', k=0.02, **S))
plate((0.42, 5.3, 1.08), (0.44, 0.36, 0.24), (0.1, 0.35, 0.25), **S); plate((0.55, 5.02, 1.05), (0.36, 0.26, 0.2), (0.3, 0.4, 0.1), **S); plate((0.35, 4.82, 1.12), (0.28, 0.16, 0.16), (0.3, 0.3, 0.1), **S)
s.add(blob((0, 5.12, 1.3), (0.17, 0.2, 0.12), bone='chest', mat='core', k=0.005), tube([(0, 5.42, 1.22), (0.24, 5.3, 1.26), (0.28, 5.05, 1.28), (0, 4.8, 1.3)], [0.05, 0.06, 0.05], 10, bone='chest', mat='edge', k=0.015, **S))
plate((0.5, 5.75, 0.45), (0.5, 0.26, 0.5), (0, 0, -0.35), **S); s.add(limb((0, 5.6, 0.5), (0, 6.35, 0.75), 0.36, 0.24, bone='neck', mat='joint', k=0.1))
for i in range(3): plate((0, 5.85 + i * 0.17, 0.92 + i * 0.03), (0.26, 0.09, 0.14), (0.3, 0, 0), 'neck', 0.015)
# 肩甲：三層尖板往上往外翹
for i, (y, l) in enumerate(((5.95, 1.15), (5.7, 1.3), (5.42, 1.15))):
    s.add(tube([(0.85, y - 0.15, 0.35), (1.35, y + 0.18, 0.3), (1.35 + l * 0.55, y + 0.22 - i * 0.1, 0.2), (1.35 + l * 0.95, y + 0.55 - i * 0.28, 0.05)], [0.36, 0.42, 0.28, 0.012], 14, ((-0.35, 1, 0.1), 0.42), bone='armU', mat='steel', k=0.015, **S),
          tube([(1.3, y + 0.28, 0.32), (1.35 + l * 0.5, y + 0.34 - i * 0.1, 0.2), (1.35 + l * 0.98, y + 0.6 - i * 0.28, 0.05)], [0.05, 0.05, 0.01], 10, bone='armU', mat='edge', k=0.02, **S))
s.add(blob((1.28, 5.45, 0.35), (0.42, 0.42, 0.42), bone='armU', mat='joint', k=0.06, **S), limb((1.35, 5.3, 0.35), (1.85, 4.25, 0.45), 0.27, 0.2, bone='armU', mat='steel', k=0.05, **S), blob((1.72, 4.75, 0.45), (0.2, 0.42, 0.26), (0, 0, 0.4), bone='armU', mat='steel', k=0.02, **S),
      blob((1.87, 4.2, 0.45), (0.2, 0.2, 0.2), bone='armL', mat='joint', k=0.03, **S), limb((1.88, 4.15, 0.45), (2.05, 3.25, 1.05), 0.2, 0.17, bone='armL', mat='steel', k=0.05, **S),
      blob((2.05, 3.75, 0.78), (0.24, 0.55, 0.24), (-0.55, 0, 0.1), bone='armL', mat='steel', k=0.02, **S), tube([(2.1, 4.0, 0.5), (2.3, 4.25, 0.15), (2.42, 4.65, -0.1)], [0.14, 0.1, 0.01], 9, ((1, 0, 0), 0.5), bone='armL', mat='edge', k=0.03, **S),
      blob((2.07, 3.08, 1.18), (0.2, 0.24, 0.17), (-0.5, 0, 0), bone='hand', mat='steel', k=0.05, **S))
for i, a in enumerate((-0.42, -0.14, 0.14, 0.42)): s.add(tube([(2.07 + a * 0.32, 2.95, 1.26), (2.1 + a * 0.75, 2.7, 1.42), (2.1 + a * 0.8, 2.42, 1.46), (2.08 + a * 0.7, 2.16, 1.36)], [0.075, 0.07, 0.05, 0.008], 9, bone='hand', mat='edge', k=0.02, **S))
# ---- 頭：尖面甲、下顎、後掃角冠
s.add(blob((0, 6.62, 0.9), (0.32, 0.36, 0.4), bone='head', mat='steel', k=0.1), blob((0, 6.45, 1.15), (0.2, 0.2, 0.3), (0.3, 0, 0), bone='head', mat='steel', k=0.05), tube([(0, 6.95, 1.0), (0, 6.75, 1.28), (0, 6.42, 1.48)], [0.07, 0.07, 0.02], 8, bone='head', mat='edge', k=0.03),
      blob((0.2, 6.68, 1.16), (0.17, 0.07, 0.17), (0.25, 0.35, -0.4), bone='head', mat='steel', k=0.015, **S), blob((0.155, 6.6, 1.24), (0.085, 0.032, 0.05), (0, 0.45, -0.35), bone='head', mat='eye', k=0.004, **S),
      blob((0.24, 6.42, 1.0), (0.1, 0.18, 0.2), (0.3, 0, 0.1), bone='head', mat='steel', k=0.015, **S), blob((0, 6.24, 1.08), (0.17, 0.09, 0.26), (0.15, 0, 0), bone='head', mat='joint', k=0.02),
      tube([(0.2, 6.9, 0.85), (0.5, 7.2, 0.5), (0.62, 7.62, 0.05), (0.52, 8.1, -0.25)], [0.13, 0.12, 0.075, 0.008], 13, bone='head', mat='edge', k=0.03, **S), tube([(0.28, 6.7, 0.75), (0.62, 6.78, 0.35), (0.85, 7.0, -0.15)], [0.11, 0.085, 0.008], 10, bone='head', mat='edge', k=0.03, **S), tube([(0.28, 6.45, 0.85), (0.55, 6.3, 0.6), (0.72, 6.2, 0.2)], [0.08, 0.06, 0.006], 8, bone='head', mat='edge', k=0.03, **S),
      tube([(0, 7.0, 0.85), (0, 7.4, 0.5), (0, 7.72, 0.05)], [0.09, 0.07, 0.008], 9, ((1, 0, 0), 0.5), bone='head', mat='edge', k=0.03))
# ---- 龍翼：骨架＋紅色翼膜
WR, WE, W1, W2, W3, W4 = [np.array(p) for p in ((0.45, 5.5, -0.15), (1.5, 6.9, -0.95), (4.6, 7.6, -1.5), (4.2, 5.9, -1.75), (3.3, 4.7, -1.7), (2.1, 4.05, -1.4))]
s.add(limb(WR, WE, 0.2, 0.13, bone='wing', mat='steel', k=0.05, **S), tube([WE, WE + (-0.05, 0.4, 0), WE + (-0.25, 0.85, 0.05)], [0.12, 0.08, 0.008], 7, bone='wing2', mat='edge', k=0.04, **S))
for tip, r in ((W1, 0.12), (W2, 0.085), (W3, 0.08), (W4, 0.075)):
    md = (WE + tip) / 2 + (0, 0.28, -0.05); s.add(tube([WE, md, tip], [r, r * 0.75, 0.012], 14, bone='wing2', mat='steel', k=0.03, **S))


def membrane(X, Y, Z):
    """翼膜：外形由骨架之間內凹的弧線圍成的薄片。"""
    edge = [WE, W1] + [p for a, b in ((W1, W2), (W2, W3), (W3, W4)) for p in [a + (b - a) * t + (WE - (a + b) / 2) * 0.24 * np.sin(np.pi * t) for t in (0.17, 0.33, 0.5, 0.67, 0.83, 1.0)]] + [WR + (0.1, -0.9, -0.3), WR]
    P2 = np.array([(p[0], p[1]) for p in edge]); X, Y, Z = np.broadcast_arrays(X, Y, Z); d2 = np.full(X.shape, 1e9, np.float32); inside = np.zeros(X.shape, bool)
    for i in range(len(P2)):
        a, b = P2[i], P2[(i + 1) % len(P2)]; e = b - a; w0, w1 = X - a[0], Y - a[1]; t = np.clip((w0 * e[0] + w1 * e[1]) / (e @ e), 0, 1); d2 = np.minimum(d2, (w0 - e[0] * t) ** 2 + (w1 - e[1] * t) ** 2)
        c = (a[1] > Y) != (b[1] > Y); inside ^= c & (X < e[0] * (Y - a[1]) / (e[1] if abs(e[1]) > 1e-9 else 1e-9) + a[0])
    d = np.sqrt(d2) * np.where(inside, -1, 1); u = np.clip((X - 0.4) / 4.2, 0, 1); zc = -0.15 - 1.75 * u ** 0.75 - 0.18 * np.sin(np.clip((7.4 - Y) / 3.2, 0, 1) * np.pi)
    return np.maximum(d, np.abs(Z - zc) * 0.75 - 0.032), u


s.add(custom(membrane, (0.3, 3.9, -2.2), (4.7, 7.8, 0.0), bone='wing2', mat='web', k=0.03, **S))
# ---- 尾
TL = [(0, 3.0, -2.35), (0, 3.1, -3.1), (0, 2.75, -3.95), (0, 2.1, -4.75), (0, 1.7, -5.6), (0, 1.9, -6.4)]
p, c, r = chain(TL, [0.42, 0.34, 0.2, 0.05], 16, lambda i: f'tail{min(3, i // 4) + 1}', mat='steel', k=0.04); s.add(*p)
for i in range(15): s.add(blob(c[i] + (0, r[i] * 0.55, 0), (r[i] * 0.85, r[i] * 0.7, 0.26), (0.35, 0, 0), bone=f'tail{min(3, i // 4) + 1}', mat='steel', k=0.015), blob(c[i] - (0, r[i] * 0.6, 0), (r[i] * 0.7, r[i] * 0.55, 0.2), bone=f'tail{min(3, i // 4) + 1}', mat='red', k=0.02))
for i in range(1, 13, 2): h = 0.5 - i * 0.025; s.add(tube([c[i] + (0, r[i], 0), c[i] + (0, r[i] + h * 0.6, -0.15), c[i] + (0, r[i] + h * 0.8, -h * 0.9)], [0.1, 0.06, 0.006], 7, ((1, 0, 0), 0.5), bone=f'tail{min(3, i // 4) + 1}', mat='edge', k=0.03))

PR = ('armU', 'armL', 'legFU', 'legFL', 'legBU', 'legBL', 'wing')
BONES = [('root', None, (0, 0, 0)), ('hips', 'root', (0, 3.0, 0.4)), ('rear', 'hips', (0, 3.0, -1.4)), ('apron', 'hips', (0, 3.2, 1.15)), ('spine', 'hips', (0, 3.6, 0.65)), ('chest', 'spine', (0, 4.6, 0.6)), ('neck', 'chest', (0, 5.75, 0.55)), ('head', 'neck', (0, 6.35, 0.78))]
BONES += pair('armU', 'chest', (1.2, 5.45, 0.35)) + pair('armL', 'armU', (1.87, 4.2, 0.45), PR) + pair('hand', 'armL', (2.05, 3.22, 1.08), PR)
BONES += pair('legFU', 'hips', (0.95, 2.95, 0.55)) + pair('legFL', 'legFU', (1.36, 1.75, 1.0), PR) + pair('footF', 'legFL', (1.42, 0.62, 0.65), PR)
BONES += pair('legBU', 'rear', (0.95, 2.95, -1.95)) + pair('legBL', 'legBU', (1.36, 1.75, -1.8), PR) + pair('footB', 'legBL', (1.42, 0.62, -2.4), PR)
BONES += pair('wing', 'chest', WR) + pair('wing2', 'wing', WE, PR) + [(f'tail{i + 1}', f'tail{i}' if i else 'rear', tuple(c[i * 4])) for i in range(4)]


def surface(h):
    k = Skin(s, h, [b[0] for b in BONES], it=4, sharp=('steel', 'red'), gain=1.2, limit=0.035); T, g = k.T, k.g
    steel, edge, joint, flesh, red, web = [g(x) for x in ('steel', 'edge', 'joint', 'flesh', 'red', 'web')]
    V0 = k.V; q = V0 + 0.06 * np.column_stack([noise(V0 * 1.5), noise(V0 * 1.5 + 5), noise(V0 * 1.5 + 9)]); ids = cells(q * (1.3, 0.75, 1.0), 0.3, 31, 0.8, ids=True)[3]
    k.V = facet(V0, k.N, ids, 0.85 * steel + 0.5 * red); k.N = normals(k.V, k.F); V, N = k.V, k.N
    warp = V + 0.05 * np.column_stack([noise(V * 1.5), noise(V * 1.5 + 5), noise(V * 1.5 + 9)]); _, e1, r1 = cells(warp * (1.5, 0.8, 1.1), 0.55, 21, 0.75); fine = fbm(V * 13, 3); mid = fbm(V * 2.6, 3)
    seam = np.clip(1 - e1 / 0.035, 0, 1); groove = np.abs(np.sin(V[:, 1] * 34 + 4 * noise(V * 1.2))); vein = np.clip(1 - np.abs(noise(V * (1.3, 1.3, 1.3) + 3)) / 0.06, 0, 1)
    k.push(steel * (0.004 * mid - 0.02 * seam) + joint * 0.014 * groove + flesh * (0.016 * groove + 0.012 * mid) + red * 0.012 * groove + web * (0.008 * vein + 0.006 * mid) + edge * 0.004 * noise(V * 9))
    col = ramp(0.5 + 0.55 * mid + 0.35 * (r1 - 0.5), 0x3c414d, 0x6c7486, 0xa2abbd) * steel[:, None] + ramp(T * 0.9 + 0.1, 0x565c6a, 0xa8b0c0, 0xeef2f8) * edge[:, None] + ramp(groove, 0x1c1e25, 0x4a4e5a) * joint[:, None]
    col += ramp(groove * 0.8 + 0.2 * mid, 0x3a0c10, 0x8a1c22) * flesh[:, None] + ramp(0.4 + 0.5 * mid + 0.3 * groove, 0x5a0c12, 0xb0202a) * red[:, None] + ramp(0.35 + 0.5 * mid + 0.35 * T - 0.5 * vein, 0x2a060c, 0x7c1420, 0xb8303a) * web[:, None]
    col = k.wear(col + 0.02 * g('eye')[:, None], 1.1, 0.7); rust = smooth(0.25, 0.7, fbm(V * 1.7 + 4, 4)) * steel; col = mix(col, rgb(0x4a3a30), (rust * 0.35)[:, None])
    emi = rgb(0xff2a18) * (g('eye') + g('core') * 0.9)[:, None]
    metal = np.clip(0.92 * steel + 0.95 * edge + 0.6 * joint + 0.35 * red - 0.5 * rust, 0, 1); rough = np.clip(0.42 * steel + 0.26 * edge + 0.5 * joint + 0.5 * flesh + 0.42 * red + 0.85 * web + 0.3 * g('core') + 0.12 * fine + 0.25 * rust + 0.2 * seam * steel - 0.12 * np.clip(k.cv, 0, 1), 0.16, 1)
    return k.V, k.F, col, rough, metal, np.clip(emi, 0, 1), k.bones
