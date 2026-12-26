"""伊弗利特：低伏前撲的赤紅火龍。頸背隆起一大塊甲塊組成的駝峰，頭壓低往前伸；環紋大角、肩後長骨刺、手肘長刀、節甲長尾。"""
import numpy as np
from sculpt import *

H = 0.03; VIEW = ((0, 3.0, -1.0), 17)
S = dict(side=True); R = np.random.RandomState(3); Y, Z = np.array([0, 1.0, 0]), np.array([0, 0, 1.0])
s = Sculpt()
# ---------------------------------------------------------------- 頸背到臀的中軸：(y, z, 半徑)
AX = np.array([(3.28, 2.3, 0.33), (3.62, 1.9, 0.46), (4.0, 1.35, 0.66), (4.22, 0.65, 0.84), (4.12, -0.1, 0.76), (3.72, -0.85, 0.54), (3.4, -1.45, 0.48), (3.25, -2.05, 0.56)])
ax = catmull(AX, 70); tg = np.gradient(ax[:, :2], axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True); up = np.column_stack([-tg[:, 1], tg[:, 0]]); up *= np.sign(up[:, :1])
bone_at = lambda z: 'neck' if z > 1.75 else 'chest' if z > -0.35 else 'spine' if z > -1.3 else 'hips'
for i in range(0, 70, 5):
    a, b = ax[i], ax[i + 5]; s.add(limb((0, a[0], a[1]), (0, b[0], b[1]), a[2], b[2], bone=bone_at((a[1] + b[1]) / 2), k=0.15))
s.add(
    blob((0, 3.45, 0.55), (0.82, 0.78, 1.05), (0.2, 0, 0), bone='chest', k=0.3), blob((0, 3.0, 0.95), (0.42, 0.5, 0.75), (0.25, 0, 0), bone='chest', k=0.25),   # 肋骨籠、龍骨突
    limb((0, 3.2, -0.1), (0, 3.05, -1.4), 0.6, 0.4, bone='spine', k=0.25), blob((0, 3.0, -1.95), (0.6, 0.6, 0.68), bone='hips', k=0.25),
    blob((0.75, 3.85, 0.35), (0.62, 0.5, 0.75), (0, 0, -0.5), bone='chest', k=0.2, **S),
    # 手臂：細長有筋；肘往外張、前臂長
    limb((1.32, 3.85, 0.4), (1.98, 2.62, -0.2), 0.36, 0.24, bone='armU', k=0.15, **S), blob((1.62, 3.3, 0.28), (0.24, 0.5, 0.26), (0.35, 0, 0.45), bone='armU', k=0.08, **S), blob((1.72, 3.2, -0.1), (0.2, 0.48, 0.24), (0.35, 0, 0.45), bone='armU', k=0.08, **S),
    limb((1.98, 2.6, -0.2), (1.9, 0.72, 1.42), 0.27, 0.155, bone='armL', k=0.1, **S), blob((2.1, 2.05, 0.38), (0.2, 0.62, 0.23), (-0.7, 0, 0.05), bone='armL', k=0.07, **S), blob((1.84, 1.95, 0.22), (0.2, 0.62, 0.24), (-0.72, 0, 0), bone='armL', k=0.07, **S), limb((2.0, 1.6, 0.85), (1.94, 0.8, 1.42), 0.12, 0.08, bone='armL', k=0.06, **S),
    blob((1.9, 0.5, 1.62), (0.27, 0.17, 0.3), (0.3, 0, 0), bone='hand', k=0.1, **S),
    # 後腿：大腿粗、膝朝前、踝朝後
    blob((0.72, 2.75, -1.75), (0.44, 0.74, 0.56), (-0.55, 0, 0.32), bone='legU', mat='red', k=0.2, **S), limb((0.75, 2.75, -1.7), (1.18, 1.85, -1.05), 0.44, 0.25, bone='legU', mat='red', k=0.12, **S), blob((1.12, 2.1, -0.98), (0.24, 0.4, 0.22), (-0.5, 0, 0.3), bone='legU', mat='red', k=0.06, **S),
    limb((1.18, 1.82, -1.05), (1.22, 1.05, -2.3), 0.24, 0.13, bone='legL', k=0.08, **S), blob((1.2, 1.6, -1.6), (0.2, 0.24, 0.5), (-0.55, 0, 0), bone='legL', k=0.07, **S),
    limb((1.22, 1.05, -2.3), (1.27, 0.32, -1.78), 0.14, 0.13, bone='foot', k=0.06, **S), blob((1.27, 0.25, -1.62), (0.26, 0.17, 0.3), bone='foot', k=0.08, **S),
)
# 骨刺：肩後兩根往斜後方伸，手肘、膝、踝各一把
def spike(pts, w, th, upv, bone, mat='spur', n=12, p=1.35, k=0.05): s.add(blade(pts, w, th, upv, n, p, bone=bone, mat=mat, k=k, **S))
spike([(0.75, 4.35, -0.15), (1.2, 4.75, -0.75), (1.62, 5.05, -1.2), (2.05, 5.6, -1.65), (2.7, 6.2, -2.1)], [0.3, 0.27, 0.24, 0.2, 0.006], [0.28, 0.24, 0.17, 0.11, 0.006], (0.4, 1, 0.5), 'chest')
spike([(0.75, 3.85, -0.55), (1.15, 3.95, -1.15), (1.5, 4.0, -1.6), (2.05, 4.35, -2.15)], [0.22, 0.2, 0.18, 0.006], [0.2, 0.17, 0.11, 0.006], (0.3, 1, 0.3), 'chest')
spike([(1.95, 2.5, -0.05), (2.28, 2.75, -0.55), (2.62, 2.95, -1.05), (3.1, 3.55, -1.6)], [0.24, 0.26, 0.22, 0.006], [0.18, 0.15, 0.1, 0.006], (1, -0.3, 0.3), 'armL')
spike([(2.02, 1.55, 0.55), (2.2, 1.7, 0.3), (2.4, 2.05, 0.1)], [0.13, 0.11, 0.006], [0.1, 0.07, 0.006], (1, 0, 0), 'armL', n=7)
spike([(1.18, 1.85, -0.98), (1.24, 1.95, -0.65), (1.34, 2.3, -0.4)], [0.17, 0.13, 0.006], [0.14, 0.09, 0.006], (1, 0, 0), 'legL', n=7)
spike([(1.22, 1.08, -2.3), (1.25, 1.2, -2.62), (1.3, 1.6, -2.95)], [0.13, 0.1, 0.006], [0.1, 0.06, 0.006], (1, 0, 0), 'foot', n=7)
# 手指、腳趾：指節拱起，再接往下鉤的長爪
def digit(base, d, L, h, r, bone):
    b, d = v3(base), v3(d) / np.linalg.norm(d); a, c, e = b + d * L * 0.42 + Y * h, b + d * L * 0.8 + Y * h * 0.35, b + d * L * 1.0 + Y * -0.02
    s.add(limb(b, a, r * 1.05, r, bone=bone, k=0.05, **S), limb(a, c, r * 1.08, r * 0.8, bone=bone, k=0.03, **S), blob(a, (r * 1.2,) * 3, bone=bone, k=0.03, **S)); side = np.cross(Y, d)
    s.add(blade([c + Y * 0.02, c + d * L * 0.17 + Y * 0.02, e + d * L * 0.16 + Y * (0.06 - e[1]) * 0.5, (e + d * L * 0.3) * (1, 0, 1) + Y * 0.02], [r * 0.95, r * 0.9, r * 0.6, 0.006], [r * 0.85, r * 0.75, r * 0.45, 0.006], side, 9, 1.6, bone=bone, mat='claw', k=0.012, **S))
for dx, L in ((-0.42, 0.95), (0.0, 1.1), (0.42, 0.98)): digit((1.9 + dx * 0.45, 0.5, 1.72), (dx, 0, 1), L, 0.2, 0.105, 'hand')
digit((1.72, 0.5, 1.5), (-1, 0, 0.25), 0.62, 0.12, 0.09, 'hand')
for dx, L in ((-0.5, 0.78), (0.02, 0.92), (0.5, 0.8)): digit((1.27 + dx * 0.4, 0.27, -1.52), (dx, 0, 1), L, 0.15, 0.1, 'foot')
digit((1.25, 0.27, -1.85), (0.05, 0, -1), 0.5, 0.06, 0.08, 'foot')
# ---------------------------------------------------------------- 尾巴
TP = [(0, 3.12, -2.35), (0, 2.88, -3.25), (0, 2.62, -4.2), (0, 2.72, -5.1), (0, 3.3, -5.9), (0, 4.15, -6.35)]; TR = [0.5, 0.42, 0.33, 0.25, 0.16, 0.012]; tb = lambda i: f'tail{min(3, i // 5) + 1}'
p_, tc, tr = chain(TP, TR, 20, tb, k=0.06); s.add(*p_); tt = np.gradient(tc, axis=0); tt /= np.linalg.norm(tt, axis=1, keepdims=True)


def plate(c, n, fwd, size, bone, tilt=0.28, mat='red', side=True, taper=0.22, r=0.06):
    """蓋在表面的一塊厚甲：朝 n 凸出，往 fwd 的反方向翹起，前後相疊。"""
    n = v3(n) / np.linalg.norm(n); f = v3(fwd) - n * (v3(fwd) @ n); f /= np.linalg.norm(f); y = f * np.cos(tilt) - n * np.sin(tilt); z = n * np.cos(tilt) + f * np.sin(tilt)
    s.add(box(c, size, axes(-y, z), r=r, taper=taper, bone=bone, mat=mat, k=0.02, side=side))


# 駝峰：一排排交錯的厚甲塊，從後頸一路蓋到腰；越往兩側越小
row = 0; u = 1.0
while u < 55:
    i = int(u); y0, z0, rad = ax[i]; n2, t2 = up[i], tg[i]; w = 0.14 + 0.18 * np.clip(rad - 0.3, 0, 0.5) / 0.5; m = max(2, int(round(1.3 * rad / w)))
    for j in range(m + 1):
        a = (j + (0.5 if row % 2 else 0)) * 1.62 / (m + 0.5)
        if a > 1.75: continue
        q = R.uniform(0.86, 1.08); nn = np.array([np.sin(a), n2[0] * np.cos(a), n2[1] * np.cos(a)]); c = np.array([0, y0, z0]) + nn * (rad + 0.01 + 0.06 * R.rand())
        plate(c, nn, (0, t2[0], t2[1]), (w * 0.86 * q, w * R.uniform(0.86, 1.0), w * R.uniform(0.5, 0.8) * (1.25 - 0.35 * a)), bone_at(z0), R.uniform(0.3, 0.5), side=a > 0.01, r=w * 0.24, taper=R.uniform(0.15, 0.4))
    u += w * 1.3 / (np.linalg.norm(ax[min(i + 1, 70), :2] - ax[i, :2])); row += 1
# 肩頭紅色圓甲、臀甲、尾巴節甲
s.add(blob((1.4, 3.95, 0.42), (0.5, 0.48, 0.58), (0, 0, -0.35), bone='armU', mat='red', k=0.04, **S))
s.add(blob((1.5, 3.72, 0.4), (0.5, 0.36, 0.56), (0, 0, -0.55), bone='armU', mat='red', k=0.02, **S), blob((1.62, 3.5, 0.34), (0.42, 0.28, 0.46), (0, 0, -0.7), bone='armU', mat='red', k=0.02, **S))   # 往下疊兩層
for i, (x, y, z, w) in enumerate(((0.25, 3.62, -1.75, 0.27), (0.55, 3.42, -1.95, 0.27), (0.24, 3.55, -2.2, 0.25), (0.52, 3.2, -2.35, 0.24))): plate((x, y, z), (x * 1.1, 1, -0.15 * i), (0, 0.1, 1), (w, w * 0.95, 0.13), 'hips', 0.22)
for i in range(0, 17):
    r = tr[i]; w = r * 0.62
    for a in (0.0, 0.85, 1.6): nn = np.array([np.sin(a), 0, 0]) + np.cos(a) * np.cross(tt[i], (1, 0, 0)) * np.sign(np.cross(tt[i], (1, 0, 0))[1]); plate(tc[i] + nn * r * 0.98, nn, -tt[i], (w * (1 if a < 1.5 else 0.8), max(0.1, 0.24 - i * 0.006), 0.05 + r * 0.2), tb(i), 0.24, side=a > 0, r=0.035)

# ---------------------------------------------------------------- 頭：另外一件，格子細一倍。先照「頭朝 +z」做，再低頭
P0 = np.array([0, 3.1, 2.82]); PITCH = 0.3; HR = euler(PITCH, 0, 0); K = 1.3
g = Sculpt(); at = lambda *q: P0 + HR @ (np.array(q, float) * K); dr = lambda *q: HR @ np.array(q, float); HS = dict(bone='head', **S)
hb = lambda c, r, rot=(0, 0, 0), **kw: blob(at(*c), np.array(r) * K, HR @ euler(*rot), **kw); hl = lambda a, b, r1, r2, **kw: limb(at(*a), at(*b), r1 * K, r2 * K, **kw); ht = lambda pts, r, n=8, **kw: tube([at(*q) for q in pts], np.array(r) * K, n, **kw)
hs = lambda pts, w, th, u, n=8, p=1.35, **kw: blade([at(*q) for q in pts], np.array(w) * K, np.array(th) * K, dr(*u), n, p, **kw)
g.add(
    hl((0, 0.05, -0.55), (0, 0.02, 0.0), 0.33, 0.3, bone='neck', k=0.12), hb((0, 0.04, -0.02), (0.34, 0.27, 0.4), bone='head', k=0.12), hb((0.2, -0.04, 0.12), (0.2, 0.2, 0.3), bone='head', k=0.08, **S),
    hl((0, 0.02, 0.3), (0, -0.05, 0.86), 0.2, 0.125, bone='head', k=0.1), hl((0.1, -0.05, 0.3), (0.07, -0.1, 0.85), 0.13, 0.085, bone='head', k=0.05, **S),
    ht([(0, 0.0, 0.78), (0, 0.0, 1.0), (0, -0.09, 1.15), (0, -0.29, 1.19)], [0.13, 0.115, 0.075, 0.004], 9, bone='head', k=0.04),   # 上喙往下鉤
    hs([(0, 0.27, -0.05), (0, 0.24, 0.3), (0, 0.15, 0.62), (0, 0.13, 0.9), (0, 0.02, 1.08)], [0.1, 0.085, 0.06, 0.05, 0.01], [0.08, 0.06, 0.06, 0.05, 0.01], (0, 1, 0), 10, bone='head', mat='red', k=0.03),
    # 眉骨：內低外高、往後挑成尖角 → 兇，不會是八字眉
    hs([(0.07, 0.075, 0.66), (0.17, 0.155, 0.48), (0.31, 0.265, 0.24), (0.44, 0.38, -0.08), (0.56, 0.52, -0.4)], [0.035, 0.075, 0.1, 0.075, 0.004], [0.04, 0.062, 0.075, 0.05, 0.004], (0.3, 1, 0.2), 11, bone='head', mat='red', k=0.02, **S),
    hb((0.205, 0.075, 0.41), (0.075, 0.055, 0.15), (0.35, 0.42, 0.0), op='sub', k=0.03, **S), hb((0.187, 0.078, 0.415), (0.05, 0.04, 0.125), (0.38, 0.42, 0.0), bone='head', mat='eye', k=0.002, **S),
    hs([(0.12, -0.02, 0.6), (0.25, -0.02, 0.38), (0.36, 0.05, 0.1), (0.5, 0.12, -0.22)], [0.03, 0.05, 0.06, 0.004], [0.03, 0.045, 0.045, 0.004], (0.6, 1, 0), 9, bone='head', mat='red', k=0.02, **S),   # 顴骨稜
    hs([(0.3, -0.1, 0.12), (0.45, -0.13, -0.12), (0.62, -0.1, -0.45)], [0.09, 0.08, 0.004], [0.06, 0.05, 0.004], (0.3, 1, 0), 7, bone='head', mat='red', k=0.02, **S),
    hb((0.055, 0.035, 0.98), (0.02, 0.018, 0.05), (0.3, 0.5, 0), op='sub', k=0.015, **S),
    # 下顎：張開一條縫，下巴兩根尖刺
    hl((0.2, -0.2, 0.05), (0.13, -0.29, 0.5), 0.13, 0.085, bone='jaw', k=0.08, **S), hl((0.09, -0.3, 0.45), (0.045, -0.32, 0.9), 0.095, 0.06, bone='jaw', k=0.05, **S), hb((0, -0.27, 0.45), (0.12, 0.05, 0.45), (0.06, 0, 0), bone='jaw', mat='gum', k=0.04),
    hs([(0.045, -0.31, 0.88), (0.05, -0.45, 0.98), (0.07, -0.68, 1.03)], [0.055, 0.045, 0.004], [0.05, 0.035, 0.004], (1, 0, 0), 6, bone='jaw', mat='red', k=0.02, **S), hs([(0.15, -0.3, 0.42), (0.2, -0.42, 0.36), (0.25, -0.6, 0.2)], [0.06, 0.045, 0.004], [0.04, 0.03, 0.004], (1, 0, 0), 6, bone='jaw', mat='red', k=0.02, **S),
    hb((0, -0.12, 0.45), (0.13, 0.05, 0.42), (0.1, 0, 0), bone='head', mat='gum', k=0.03),
)
for i in range(6):   # 上下兩排尖牙
    f = i / 5; z = 0.4 + 0.58 * f; x = 0.185 - 0.115 * f; L = (0.12, 0.09, 0.13, 0.1, 0.15, 0.17)[i]; g.add(hs([(x, -0.11 - 0.03 * f, z), (x * 1.04, -0.15 - L * 0.6, z + 0.012), (x * 0.98, -0.14 - L, z + 0.03)], [0.026, 0.02, 0.003], [0.024, 0.017, 0.003], (0, 0, 1), 4, 2.0, bone='head', mat='tooth', k=0.006, **S))
    z -= 0.05; g.add(hs([(x * 0.86, -0.25 - 0.01 * f, z), (x * 0.92, -0.22 + L * 0.35, z), (x * 0.96, -0.24 + L * 0.95, z + 0.01)], [0.024, 0.018, 0.003], [0.022, 0.016, 0.003], (0, 0, 1), 4, 2.0, bone='jaw', mat='tooth', k=0.006, **S))
# 大角：太陽穴往上往後繞一圈，再往前往下、尖端朝前；下面一對小的從顎角往前
HORN = [(0.24, 0.2, -0.12), (0.5, 0.52, -0.42), (0.86, 0.6, -0.42), (1.08, 0.3, -0.05), (1.08, -0.2, 0.42), (0.96, -0.52, 0.95), (0.84, -0.46, 1.42)]
g.add(ht(HORN, [0.175, 0.2, 0.19, 0.168, 0.135, 0.085, 0.005], 26, bone='head', mat='horn', k=0.03, **S), ht([(0.26, -0.12, -0.06), (0.46, -0.32, 0.02), (0.56, -0.48, 0.38), (0.48, -0.5, 0.82), (0.38, -0.36, 1.08)], [0.09, 0.1, 0.085, 0.055, 0.004], 16, bone='head', mat='horn2', k=0.025, **S))
for i in range(5): a = i * 0.36; plate(at(np.sin(a) * 0.31, 0.0 + np.cos(a) * 0.29, -0.3), dr(np.sin(a), np.cos(a), 0), dr(0, 0, 1), (0.1, 0.13, 0.055), 'head', 0.3, side=i > 0) if False else g.add(box(at(np.sin(a) * 0.3, 0.02 + np.cos(a) * 0.27, -0.3), np.array((0.1, 0.13, 0.05)) * K, HR @ euler(-0.3, 0, 0) @ euler(0, 0, -a) @ euler(-np.pi / 2, 0, 0), r=0.03, taper=0.2, bone='neck' if i else 'head', mat='red', k=0.02, side=i > 0))

PR = ('armU', 'armL', 'legU', 'legL')
BONES = [('root', None, (0, 0, 0)), ('hips', 'root', (0, 3.1, -1.7)), ('spine', 'hips', (0, 3.3, -1.0)), ('chest', 'spine', (0, 3.6, -0.2)), ('neck', 'chest', (0, 3.65, 1.7)), ('head', 'neck', tuple(at(0, 0, -0.35))), ('jaw', 'head', tuple(at(0, -0.17, 0.02)))]
BONES += pair('armU', 'chest', (1.32, 3.88, 0.4)) + pair('armL', 'armU', (1.98, 2.6, -0.2), PR) + pair('hand', 'armL', (1.9, 0.68, 1.45), PR)
BONES += pair('legU', 'hips', (0.65, 2.9, -1.8)) + pair('legL', 'legU', (1.18, 1.84, -1.05), PR) + pair('foot', 'legL', (1.22, 1.05, -2.3), PR)
BONES += [(f'tail{i + 1}', f'tail{i}' if i else 'hips', tuple(tc[i * 5])) for i in range(4)]
NAMES = [b[0] for b in BONES]


GET = lambda f: (lambda k: f.get(k, 0 * f['T']))


def push(head):
    q = 2.2 if head else 1.0
    def go(k):
        V, T, m = k.V, k.T, k.g; horn = m('horn') + m('horn2'); w = warp(V, 0.05 / q, 2.5 * q); ring = np.sin(T * 2 * np.pi * np.where(m('horn2') > 0.5, 13, 21)); rib = 0 if head else np.sin(V[:, 2] * 17 + 2.0 * V[:, 1]) * smooth(3.55, 3.2, V[:, 1]) * smooth(1.35, 0.95, np.abs(V[:, 2] - 0.1)) * smooth(0.95, 0.7, np.abs(V[:, 0]))
        k.push((m('skin') * (0.03 * noise(w * (8, 2.0, 4.5) * q) + 0.012 * noise(V * 5 * q) + 0.03 * rib) + m('red') * (0.02 * noise(w * 4 * q)) + m('spur') * 0.02 * noise(V * 5) * smooth(1, 0.7, T) + horn * 0.05 * np.maximum(ring, -0.2) * smooth(1.0, 0.72, T) * 0.55) / q)
    return go


def look(head):
    q = 2.0 if head else 1.0
    def go(V, N, f):
        m = GET(f); T, cv = f['T'], f['cv']; skin, red, spur, horn, claw, tooth = (m(k) for k in ('skin', 'red', 'spur', 'horn', 'claw', 'tooth')); horn = horn + m('horn2'); w = warp(V, 0.05 / q, 2.5 * q); w2 = warp(V, 0.02 / q, 9 * q)
        mid, fine = fbm(V * 2.6 * q, 3), fbm(V * 24 * q, 3); grit = noise(V * 75 * q); sinew = noise(w * (9, 2.2, 5) * q); fiber = noise(w2 * (46, 9, 22) * q)
        # 皮：細皺紋把表面切成小塊，上面有小鱗
        c1, c2 = crease(w * (4.5, 3, 4) * q, 0.07), crease(w2 * (11, 8, 10) * q, 0.12); d3, e3, r3 = cells(w2 * (1, 0.8, 1), 0.075 / q, 5); scale = smooth(0.0, 0.22, e3)
        # 甲：放射狀刻紋、細裂縫、坑洞
        k1, k2 = crease(w * 3.2 * q + 40, 0.035), crease(w2 * 8 * q + 60, 0.05); streak = noise(w2 * (30, 30, 7) * q + 3); pit = smooth(0.34, 0.5, noise(V * 17 * q))
        ring = np.sin(T * 2 * np.pi * np.where(m('horn2') > 0.5, 13, 21)); groove = smooth(-0.35, -0.95, ring); lam = noise(np.column_stack([T * 260, V[:, 0] * 3, V[:, 2] * 3])); grain_ = noise(w2 * (38, 6, 38) * q)
        h = skin * (0.007 * scale + 0.005 * fiber - 0.016 * c1 - 0.007 * c2 + 0.002 * grit) + red * (0.006 * streak + 0.004 * fine - 0.016 * k1 - 0.007 * k2 - 0.008 * pit + 0.0015 * grit) + spur * (0.007 * grain_ + 0.004 * lam) + horn * (0.004 * lam + 0.003 * grain_ - 0.01 * groove) + claw * 0.002 * grain_
        limb_ = 0 * T if head else smooth(1.05, 1.5, np.abs(V[:, 0])); belly = 0 * T if head else smooth(3.5, 3.0, V[:, 1]) * (1 - limb_); vein = smooth(0.075, 0.0, np.abs(noise(w * (3.2, 1.3, 2.4) * q + 3))); core = smooth(0.022, 0.0, np.abs(noise(w * (3.2, 1.3, 2.4) * q + 3))); sd, se, sr = cells(w, 0.17 / q, 12); spot = smooth(0.34, 0.24, sd) * smooth(0.05, 0.35, noise(V * 1.3 + 31))
        up_ = np.clip(cv, -1, 1); c_skin = ramp(0.42 + 0.34 * mid + 0.22 * sinew + 0.16 * fiber + 0.14 * (r3 - 0.5), 0x140c0c, 0x43261d, 0x7a4833, 0xa86a48); c_skin = mix(c_skin, ramp(0.44 + 0.3 * mid + 0.24 * sinew + 0.2 * fiber + 0.14 * (r3 - 0.5), 0x181211, 0x463732, 0x7d6454, 0xb0917a), (limb_ * 0.75)[:, None])
        c_skin = c_skin * (1 - 0.6 * c1 - 0.3 * c2 - 0.35 * (1 - scale))[:, None]; c_skin = mix(c_skin, rgb(0xd0602a), (vein * 0.4)[:, None]); c_skin = mix(c_skin, mix(rgb(0xb84e20), rgb(0xf0a050), smooth(0.3, 0.05, sd)[:, None]), (spot * limb_ * 0.8)[:, None]); c_skin = mix(c_skin, rgb(0x9a5a3c), (belly * 0.35)[:, None])
        c_red = ramp(0.42 + 0.24 * mid + 0.36 * up_ + 0.16 * streak + 0.1 * fine - 0.2 * smooth(0.05, 0.6, sinew), 0x1e0505, 0x6e1410, 0xb42d1c, 0xe8683a, 0xffa468); c_red = c_red * (1 - 0.7 * k1 - 0.4 * k2 - 0.45 * pit)[:, None]
        if not head: c_red = mix(c_red, ramp(smooth(3.2, 4.1, V[:, 1]) + 0.1 * streak, 0xb8481e, 0xffc060), (smooth(-5.55, -6.1, V[:, 2]) * (np.abs(V[:, 0]) < 0.6))[:, None])
        c_spur = ramp(T + 0.1 * mid + 0.09 * grain_ + 0.03 * lam, 0x1d1617, 0x33241f, 0x6a331c, 0xc8742a, 0xffe0a0); c_horn = ramp(T + 0.06 * lam + 0.05 * grain_, 0x34160f, 0x5a2616, 0x99481f, 0xe09a42, 0xfff0c0) * (1 - 0.8 * groove - 0.12 * (grain_ > 0.25))[:, None]
        col = c_skin * skin[:, None] + c_red * red[:, None] + c_spur * spur[:, None] + c_horn * horn[:, None] + ramp(T * 1.05 + 0.08 * grain_, 0x5a2c18, 0xc98a3c, 0xf6dc92, 0xfff3cc) * claw[:, None] + ramp(T + 0.1 * grain_, 0xc79a60, 0xf0deb0, 0xfff8e4) * tooth[:, None] + ramp(0.5 + fine, 0x2c0706, 0x7a1a14) * m('gum')[:, None] + rgb(0xffb020) * m('eye')[:, None]
        col = np.clip(col * (1 + 0.5 * np.clip(cv, 0, 1) - 0.8 * np.clip(-cv, 0, 1))[:, None], 0, 1)
        ember = np.clip(-cv - 0.3, 0, 1) * red * smooth(0.0, 0.5, noise(V * 0.9 * q + 11) + 0.15) + 0.5 * k1 * red * smooth(0.1, 0.5, noise(V * 0.8 * q + 21))   # 甲縫裡透出餘燼
        emi = rgb(0xff5a14) * (ember * 0.2 + core * skin * 0.14 + spot * limb_ * skin * 0.05)[:, None] + mix(rgb(0xff7a08), rgb(0xffe88a), smooth(0.35, 0.95, m('eye'))[:, None]) * (m('eye') * 0.8)[:, None] + rgb(0xff3a10) * (m('gum') * 0.04)[:, None]
        rough = 0.6 * skin + 0.36 * red + 0.46 * spur + 0.4 * horn + 0.28 * (claw + tooth) + 0.3 * m('eye') + 0.35 * m('gum') + 0.1 * fine + 0.2 * c1 * skin + 0.3 * (k1 + pit) * red - 0.08 * np.clip(cv, 0, 1); return col, np.clip(rough, 0.18, 1), 0 * T, emi, h
    return go


def surface(h):
    return [part(s, h, NAMES, push(False), look(False), 20000, 0.07, sharp=('skin',), gain=1.2, limit=0.03), part(g, h * 0.42, NAMES, push(True), look(True), 10000, 0.03, lambda c: np.full(len(c), 1.45), sharp=None, soft=0.012, bone_soft=0.04)]
