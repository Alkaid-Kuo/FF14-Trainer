"""泰坦：寬肩大肚的岩石巨人。頭小、陷在兩肩之間，皺眉齜牙；白髮往後束成高高揚起的長馬尾；前臂像岩石護臂，裂縫透出熔光。"""
import numpy as np
from sculpt import *

H = 0.032; VIEW = ((0, 4.0, 0), 20)
S = dict(side=True); R = np.random.RandomState(4)
s = Sculpt()
s.add(
    blob((0, 2.45, 0.0), (1.3, 0.75, 1.05), bone='hips', k=0.4), blob((0, 3.25, 0.32), (1.62, 1.25, 1.4), bone='spine', k=0.45), blob((0, 4.75, 0.12), (1.85, 1.15, 1.3), bone='chest', k=0.45), blob((0, 5.6, -0.35), (1.3, 0.85, 0.98), bone='chest', k=0.4), limb((0, 5.85, -0.1), (1.7, 5.4, 0.0), 0.62, 0.72, bone='chest', k=0.3, **S),
    blob((0.8, 4.9, 1.05), (0.82, 0.56, 0.5), (0.2, 0.3, 0.12), bone='chest', k=0.1, **S), blob((0.72, 5.72, -0.72), (0.82, 0.62, 0.48), (-0.5, 0, -0.2), bone='chest', k=0.26, **S), blob((1.12, 4.75, -0.8), (0.72, 1.05, 0.46), (0.1, 0.45, 0.25), bone='chest', k=0.26, **S), blob((0.42, 4.2, -0.98), (0.36, 1.2, 0.3), (0.12, 0, 0.05), bone='spine', k=0.4, **S), blob((0.62, 2.55, -0.85), (0.62, 0.55, 0.45), (0.3, 0, 0), bone='hips', k=0.24, **S),
    limb((0, 5.6, 0.45), (0, 5.8, 1.05), 0.75, 0.55, bone='neck', k=0.3), 
    # 肩、上臂
    blob((2.08, 5.1, 0.05), (0.92, 0.86, 0.96), (0, 0, -0.75), bone='armU', k=0.14, **S), blob((2.2, 4.85, 0.66), (0.5, 0.72, 0.4), (0.1, 0.4, 0.5), bone='armU', k=0.07, **S), blob((2.3, 4.85, -0.55), (0.5, 0.75, 0.42), (-0.1, -0.4, 0.5), bone='armU', k=0.07, **S), limb((2.25, 4.9, 0.1), (3.0, 3.75, 0.18), 0.66, 0.5, bone='armU', k=0.15, **S),
    blob((2.68, 4.3, 0.42), (0.42, 0.62, 0.36), (0, 0, 0.55), bone='armU', k=0.06, **S), blob((2.82, 4.2, -0.2), (0.38, 0.66, 0.36), (0, 0, 0.55), bone='armU', k=0.06, **S),
    # 前臂：又粗又重
    limb((3.05, 3.72, 0.18), (3.42, 2.25, 0.78), 0.6, 0.6, bone='armL', k=0.1, **S), blob((3.45, 1.75, 0.98), (0.56, 0.46, 0.5), (-0.35, 0, 0), bone='hand', k=0.12, **S),
    # 短粗腿
    limb((0.95, 2.35, 0.0), (1.3, 1.35, 0.3), 0.88, 0.66, bone='legU', k=0.22, **S), blob((1.12, 1.95, 0.58), (0.56, 0.68, 0.4), (-0.25, 0, 0.3), bone='legU', k=0.1, **S), limb((1.3, 1.3, 0.3), (1.36, 0.5, 0.08), 0.62, 0.56, bone='legL', k=0.12, **S), blob((1.34, 1.32, 0.78), (0.4, 0.34, 0.24), bone='legL', k=0.06, **S),
    blob((1.38, 0.3, 0.3), (0.62, 0.34, 0.75), bone='foot', k=0.14, **S),
)
for r_, (y, z) in enumerate(((4.12, 1.5), (3.62, 1.72), (3.08, 1.74))): s.add(blob((0.4, y, z), (0.44, 0.31, 0.2), (0.25 - 0.2 * r_, 0.22, 0.05), bone='spine' if r_ else 'chest', k=0.12, **S))   # 腹肌
for i, y in enumerate((3.98, 3.56, 3.12)):   # 腰側一圈圈的肉褶
    f = 1 + 0.03 * np.sin(i * 2.0); s.add(tube([(0.86, y + 0.02, 1.42), (1.38 * f, y - 0.06, 0.98), (1.66 * f, y - 0.03, 0.2), (1.45 * f, y + 0.05, -0.55), (0.8, y + 0.12, -0.98)], [0.05, 0.1, 0.11, 0.1, 0.04], 12, bone='spine', k=0.3, **S))
def rock(c, n, size, bone, tw=0.0, k=0.05): s.add(box(c, size, axes((np.cos(tw) * 0.2, -1, np.sin(tw) * 0.3), n), r=0.07, taper=R.uniform(0.1, 0.4), bone=bone, mat='rock', k=k, **S))
for i in range(5):   # 前臂外側一塊塊岩甲
    u = i / 4; c = np.array([3.05, 3.75, 0.18]) * (1 - u) + np.array([3.45, 2.15, 0.8]) * u; w = 0.5 + 0.12 * np.sin(u * np.pi)
    for a in (-0.7, 0.25, 1.2, 2.3): q = a + 0.3 * (i % 2) + R.uniform(-0.12, 0.12); n = np.array([np.cos(q), 0.15, np.sin(q)]); rock(c + n * (0.42 + 0.06 * R.rand()), n, (w * R.uniform(0.52, 0.72), 0.3 * R.uniform(0.85, 1.15), 0.2 * R.uniform(0.9, 1.5)), 'armL', R.uniform(-1, 1))
def nail(p, d, r, L, bone): s.add(blade([v3(p), v3(p) + v3(d) * L * 0.6, v3(p) + v3(d) * L], [r, r * 0.85, r * 0.3], [r * 0.55, r * 0.45, 0.02], np.cross(d, (1, 0, 0)), 5, 2.2, bone=bone, mat='nail', k=0.012, **S))
for x, z, L in ((-0.36, 0.28, 0.9), (0.02, 0.36, 1.0), (0.4, 0.22, 0.88)):   # 粗大的手指微彎
    a, b, c = (3.45 + x, 1.58, 1.05 + z), (3.5 + x * 1.18, 1.58 - L * 0.5, 1.2 + z * 1.15), (3.45 + x * 1.1, 1.58 - L, 1.1 + z); s.add(limb(a, b, 0.25, 0.22, bone='hand', k=0.05, **S), limb(b, c, 0.225, 0.17, bone='hand', k=0.03, **S)); nail(v3(c) + (0, 0.02, 0.1), (0, -0.96, -0.1), 0.13, 0.3, 'hand')
s.add(limb((3.05, 1.88, 1.2), (2.84, 1.48, 1.5), 0.23, 0.2, bone='hand', k=0.06, **S), limb((2.84, 1.48, 1.5), (2.87, 1.1, 1.6), 0.2, 0.15, bone='hand', k=0.03, **S)); nail((2.88, 1.1, 1.68), (0.05, -0.95, -0.05), 0.11, 0.25, 'hand')
for x, z in ((-0.42, 0.1), (0.0, 0.25), (0.42, 0.08)): s.add(limb((1.38 + x, 0.3, 0.75 + z), (1.38 + x * 1.35, 0.17, 1.15 + z), 0.23, 0.17, bone='foot', k=0.06, **S)); nail((1.38 + x * 1.35, 0.2, 1.22 + z), (x * 0.3, -0.35, 0.9), 0.13, 0.26, 'foot')
# 胸口的金色星形紋章
for i in range(8): a = i * np.pi / 4 + 0.39; L = 0.5 if i % 2 else 0.36; d = np.array([np.sin(a), np.cos(a), 0]); e = d * L * (1.15, 0.95, 1); s.add(blade([(d[0] * 0.03, 4.5 + d[1] * 0.03, 1.52), (e[0] * 0.55, 4.5 + e[1] * 0.55, 1.56), (e[0], 4.5 + e[1], 1.56 - 0.05 * e[1])], [0.07, 0.085, 0.004], [0.05, 0.05, 0.02], (0, 0.1, 1), 5, 1.1, bone='chest', mat='gold', k=0.015, sym=True))
s.add(blob((0, 4.5, 1.56), (0.11, 0.11, 0.09), bone='chest', mat='gold', k=0.01))
# 腰間一圈獸牙、紅黃珠串
WB = catmull([(0, 2.52, 1.62), (0.5, 2.55, 1.54), (0.98, 2.65, 1.2), (1.36, 2.78, 0.65), (1.5, 2.85, 0.0), (1.3, 2.88, -0.7), (0, 2.9, -1.1)], 40); s.add(tube(WB[::4], [0.055] * 2, 14, bone='hips', mat='cord', k=0.01, **S))
for i in range(6): p = WB[1 + i * 2 + (i > 0)]; x = p[0]; L = 0.5 - 0.03 * i; o = np.array([x * 0.08, -0.02, 0.09]); s.add(blade([p + o, p + o + (x * 0.05, -L * 0.55, 0.06), p + o + (x * 0.02, -L, -0.03)], [0.085, 0.075, 0.004], [0.065, 0.055, 0.004], (0, 0, 1), 6, 1.9, bone='hips', mat='tooth', k=0.01, **S))
for i in range(5):
    p = WB[i * 2] + (0.0, -0.36, 0.1); s.add(limb(p + (0, 0.36, 0), p + (0, -0.55, 0), 0.028, 0.028, bone='hips', mat='cord', k=0.01, side=i > 0), blob(p + (0, -0.12, 0.02), (0.075, 0.1, 0.075), bone='hips', mat='bead', k=0.005, side=i > 0), blob(p + (0, -0.33, 0.02), (0.075, 0.075, 0.05), bone='hips', mat='gold', k=0.005, side=i > 0), blade([p + (0, -0.42, 0), p + (0, -0.72, 0)], [0.06, 0.004], [0.02, 0.01], (0, 0, 1), 3, 2, bone='hips', mat='cord', k=0.005, side=i > 0))
for x, y, z, r_ in ((1.85, 2.75, 0.55, 0.15), (2.0, 2.45, 0.2, 0.11), (1.8, 2.3, -0.2, 0.13), (1.98, 2.95, -0.1, 0.09)): s.add(box((x, y, z), (r_, r_ * 1.4, r_ * 0.9), (x * 3, y * 5, z * 4), r=0.03, taper=0.4, bone='hips', mat='rock', k=0.01, **S))   # 浮在腰側的碎石

# ---------------------------------------------------------------- 頭與頭髮（另外一件，格子細一倍）
P0 = np.array([0, 5.78, 1.42]); K = 1.12; HR = euler(0.12, 0, 0); g = Sculpt(); at = lambda *q: P0 + HR @ (np.array(q, float) * K); dr = lambda *q: HR @ np.array(q, float); HS = dict(bone='head', **S)
hb = lambda c, r, rot=(0, 0, 0), **kw: blob(at(*c), np.array(r) * K, HR @ euler(*rot), **kw); hl = lambda a, b, r1, r2, **kw: limb(at(*a), at(*b), r1 * K, r2 * K, **kw)
hs = lambda pts, w, th, u, n=8, p=1.6, **kw: blade([at(*q) for q in pts], np.array(w) * K, np.array(th) * K, dr(*u), n, p, **kw)
g.add(
    hb((0, 0.1, -0.08), (0.42, 0.46, 0.46), bone='head', k=0.1), hb((0, -0.2, 0.12), (0.36, 0.28, 0.36), bone='head', k=0.12), hl((0, -0.15, -0.6), (0, -0.05, -0.1), 0.5, 0.42, bone='neck', k=0.12),
    # 眉骨壓低成倒八字、額頭兩道皺稜
    hs([(0.025, 0.105, 0.44), (0.13, 0.14, 0.44), (0.27, 0.235, 0.34), (0.4, 0.29, 0.12)], [0.06, 0.09, 0.085, 0.03], [0.075, 0.09, 0.07, 0.03], (0, 0.5, 1), 9, bone='head', k=0.035, **S), hs([(0.03, 0.24, 0.41), (0.15, 0.29, 0.38), (0.28, 0.36, 0.24)], [0.035, 0.045, 0.02], [0.04, 0.05, 0.02], (0, 0.3, 1), 6, bone='head', k=0.05, **S),
    hb((0.175, 0.035, 0.405), (0.12, 0.05, 0.1), (0, 0.35, 0.34), op='sub', k=0.03, **S), hb((0.17, 0.04, 0.355), (0.088, 0.034, 0.05), (0, 0.35, 0.36), bone='head', mat='eye', k=0.003, **S),
    # 寬扁鼻、顴骨、法令稜
    hl((0, 0.08, 0.42), (0, -0.08, 0.53), 0.06, 0.085, bone='head', k=0.05), hb((0.09, -0.105, 0.475), (0.072, 0.055, 0.075), bone='head', k=0.03, **S), hb((0.055, -0.14, 0.53), (0.026, 0.02, 0.04), op='sub', k=0.012, **S), hb((0.29, -0.05, 0.28), (0.14, 0.09, 0.15), (0, 0.5, 0.35), bone='head', k=0.05, **S),
    hs([(0.11, -0.1, 0.48), (0.22, -0.18, 0.43), (0.29, -0.33, 0.33)], [0.035, 0.05, 0.02], [0.04, 0.045, 0.02], (0.4, 0, 1), 6, bone='head', k=0.035, **S),
    # 咧開的嘴、上唇、下顎與下巴
    hb((0, -0.29, 0.44), (0.225, 0.095, 0.16), op='sub', k=0.025), hb((0, -0.29, 0.3), (0.22, 0.12, 0.12), bone='head', mat='gum', k=0.01), hs([(0, -0.19, 0.515), (0.13, -0.195, 0.47), (0.235, -0.25, 0.37)], [0.035, 0.035, 0.02], [0.045, 0.045, 0.03], (0, 0, 1), 7, bone='head', k=0.03, **S),
    hl((0, -0.47, 0.34), (0.2, -0.43, 0.2), 0.135, 0.13, bone='jaw', k=0.06, **S), hs([(0, -0.395, 0.475), (0.13, -0.385, 0.44), (0.24, -0.32, 0.33)], [0.04, 0.04, 0.02], [0.05, 0.05, 0.03], (0, 0, 1), 7, bone='jaw', k=0.03, **S), hb((0.33, -0.3, 0.08), (0.12, 0.2, 0.18), (0, 0, -0.2), bone='jaw', k=0.06, **S), hb((0, -0.54, 0.41), (0.1, 0.075, 0.08), bone='jaw', k=0.05),
    # 尖耳＋金環
    hs([(0.38, 0.0, 0.02), (0.55, 0.08, -0.1), (0.76, 0.26, -0.24)], [0.11, 0.1, 0.004], [0.05, 0.03, 0.004], (0.2, 0, 1), 7, bone='head', k=0.03, **S), hb((0.5, -0.1, -0.03), (0.055, 0.07, 0.02), bone='head', mat='gold', k=0.004, **S),
)
for i, x in enumerate((0.03, 0.085, 0.14, 0.192)):   # 上排平牙、下排牙，下面兩顆獠牙特別長
    z = 0.475 - x * x * 2.0; g.add(hb((x, -0.243, z), (0.024, 0.036, 0.02), bone='head', mat='tooth', k=0.004, **S)); L = 0.125 if i == 2 else 0.04; g.add(hs([(x, -0.36, z - 0.012), (x, -0.345 + L * 0.6, z + 0.004), (x * 1.02, -0.34 + L, z + 0.006)], [0.03, 0.026, 0.008], [0.024, 0.02, 0.006], (0, 0, 1), 4, 2.2, bone='jaw', mat='tooth', k=0.004, **S))
LOCKS = []


def hair(pts, w, bone, n=12, thin=0.42, up_=(0, 0, 1), side=False, sym=True):
    g.add(blade(pts, w, np.array(w) * thin, up_, n, 1.7, bone=bone, mat='hair', k=0.012, side=side, sym=sym)); LOCKS.append((np.array(pts), up_))
    if side: LOCKS.append((np.array(pts) * (-1, 1, 1), np.array(up_) * (-1, 1, 1)))



for i in range(7):   # 從髮際線往後梳到束髮處
    a = i / 6 * 1.5; x = np.sin(a) * 0.4; hair([at(x, 0.32 + np.cos(a) * 0.14 - (0.14 if i > 3 else 0), 0.36 - 0.38 * a / 1.5), at(x * 1.08, 0.5 + np.cos(a) * 0.09 - 0.05 * a, 0.14 - 0.2 * a), at(x * 0.72, 0.62 - 0.02 * a, -0.1 - 0.1 * a), at(x * 0.2, 0.67, -0.24)], [0.03, 0.1, 0.1, 0.05], 'head', 9, 0.5, (np.sin(a), np.cos(a), 0.3), side=i > 0)
TIE = at(0, 0.66, -0.24); g.add(cyl(TIE + (0, -0.07, 0.03), TIE + (0, 0.13, -0.05), 0.17, 0.15, r=0.03, bone='mane', mat='gold', k=0.01))
# 馬尾：先高高揚起，再往後甩成長長的 S
TAIL = catmull([TIE + (0, 0.05, 0), TIE + (0, 0.62, -0.1), TIE + (0, 1.2, -0.5), TIE + (0, 1.35, -1.25), TIE + (0, 0.95, -2.05), TIE + (0, 0.6, -2.85), TIE + (0, 0.85, -3.6)], 48); q = np.linspace(0, 1, 49); WD = np.interp(q, [0, 0.08, 0.25, 0.45, 0.7, 0.9, 1], [0.12, 0.2, 0.36, 0.38, 0.26, 0.12, 0.02]); TT = np.gradient(TAIL, axis=0); TT /= np.linalg.norm(TT, axis=1, keepdims=True); TN = np.cross(TT, (1, 0, 0))
mb = lambda u: 'mane' if u < 0.22 else 'mane2' if u < 0.55 else 'mane3'
for i in range(30):
    a = i * 2.399; rr = np.sqrt((i + 0.5) / 30); e = 1.0 if i < 8 else R.uniform(0.62, 0.98); js = np.linspace(0, 48 * e, 13).astype(int); wob = R.uniform(0, 6.3); f = lambda j: TAIL[j] + (np.cos(a + 0.5 * q[j]) * rr * WD[j] * (1 + 0.25 * np.sin(wob + 7 * q[j]))) * np.array([1.0, 0, 0]) + np.sin(a + 0.5 * q[j]) * rr * WD[j] * 0.8 * TN[j]
    P = np.array([f(j) for j in js]); P[-1] += (R.uniform(-0.1, 0.1), R.uniform(-0.05, 0.12), 0); w = np.interp(np.linspace(0, 1, 13), [0, 0.2, 0.6, 1], [0.05, 0.105, 0.1, 0.004]) * R.uniform(0.85, 1.2)
    for k0, k1 in ((0, 3), (3, 7), (7, 12)): hair(P[max(k0 - 0, 0):k1 + 1], w[k0:k1 + 1], mb(q[js[(k0 + k1) // 2]]), (k1 - k0) * 2, 0.55, np.cos(a) * np.array([1.0, 0, 0]) + np.sin(a) * TN[js[k0]], sym=False)
PR = ('armU', 'armL', 'legU', 'legL')
BONES = [('root', None, (0, 0, 0)), ('hips', 'root', (0, 2.5, 0)), ('spine', 'hips', (0, 3.0, 0)), ('chest', 'spine', (0, 4.1, 0)), ('neck', 'chest', (0, 5.5, 0.6)), ('head', 'neck', (0, 5.7, 1.1)), ('jaw', 'head', tuple(at(0, -0.22, 0.05))), ('mane', 'head', tuple(TIE)), ('mane2', 'mane', tuple(TAIL[14])), ('mane3', 'mane2', tuple(TAIL[29]))]
BONES += pair('armU', 'chest', (1.9, 5.15, 0.1)) + pair('armL', 'armU', (3.03, 3.75, 0.18), PR) + pair('hand', 'armL', (3.43, 2.05, 0.9), PR)
BONES += pair('legU', 'hips', (0.9, 2.35, 0)) + pair('legL', 'legU', (1.3, 1.32, 0.3), PR) + pair('foot', 'legL', (1.36, 0.45, 0.1), PR)
NAMES = [b[0] for b in BONES]


def extra():
    """髮絲：雕刻的髮束外面再披一層鏤空的髮絲卡片（馬尾、往後梳的頭頂、鬢髮、鬍鬚），邊緣才會細。"""
    from plume import Plume
    p = Plume(BONES, {f'tress{i}': (i * 170, 0, 170, 1024) for i in range(3)}, (512, 1024), (0x6a6470, 0xaaa4b0, 0xd6d2d4, 0xe6e2e0, 0xb8b2ba)); r = np.random.RandomState(12); kind = lambda: f'tress{r.randint(3)}'; X = np.array([1.0, 0, 0]); lerp = lambda a, b, t: a + (b - a) * t
    def wt(u): a = smooth(0.12, 0.32, u); b = smooth(0.45, 0.66, u); return {'mane': 1 - a, 'mane2': a * (1 - b), 'mane3': a * b}
    # 馬尾：一段段往後疊的長髮片，外圈蓋住內圈；尾端散開
    for u0, L, n, sc in ((0.0, 0.42, 13, 1.02), (0.1, 0.46, 15, 1.1), (0.24, 0.5, 16, 1.12), (0.4, 0.48, 15, 1.14), (0.54, 0.46, 14, 1.18), (0.66, 0.42, 12, 1.3)):
        for i in range(n):
            a = (i + r.uniform(0.1, 0.9)) / n * 2 * np.pi; us = u0 + r.uniform(-0.03, 0.03) + np.linspace(0, L * r.uniform(0.85, 1.12), 6); us = np.clip(us, 0, 1.0 + 0 * us); fl = np.linspace(0, 1, 6) ** 2 * r.uniform(-0.05, 0.16); pts = []
            for k, u in enumerate(us): j = int(u * 48); rad = max(WD[j], 0.05) * sc + fl[k]; pts.append(TAIL[j] + (np.cos(a) * X + np.sin(a) * TN[j] * 0.85) * rad)
            pts = np.array(pts); over = np.maximum(u0 + np.linspace(0, L, 6) - 1, 0); pts = pts + over[:, None] * TT[-1] * 2.5 + np.linspace(0, 1, 6)[:, None] ** 2 * r.uniform(-0.09, 0.09, 3); j = int(np.clip(u0 + L / 2, 0, 1) * 48); p.add(kind(), pts, 0.15 * lerp(1.0, 0.8, u0), np.cos(a) * X + np.sin(a) * TN[j], wt(u0 + L * 0.5), side=False, rows=9, cup=0.35)
    h = {'head': 1.0}
    for i in range(9):   # 頭頂：從髮際線往後梳到束髮的金環
        a = i / 8 * 1.62; x = np.sin(a) * 0.43; p.add(kind(), [at(x, 0.34 + np.cos(a) * 0.15 - (0.12 if i > 4 else 0), 0.39 - 0.4 * a / 1.5), at(x * 1.12, 0.54 + np.cos(a) * 0.09 - 0.05 * a, 0.14 - 0.2 * a), at(x * 0.76, 0.67 - 0.02 * a, -0.1 - 0.1 * a), at(x * 0.24, 0.7, -0.26)], 0.13, dr(np.sin(a), np.cos(a), 0.3), h, side=i > 0, rows=7, cup=0.4)
    # 臉旁的長鬢、飛起的短髮、額前幾絲
    for pts, w, n in (([(0.3, 0.42, 0.34), (0.44, 0.36, 0.46), (0.52, 0.02, 0.54), (0.5, -0.45, 0.56), (0.58, -0.98, 0.5)], 0.1, 4), ([(0.36, 0.4, 0.2), (0.6, 0.38, 0.3), (0.74, 0.04, 0.38), (0.8, -0.38, 0.38), (0.96, -0.78, 0.32)], 0.1, 4), ([(0.38, 0.42, 0.06), (0.66, 0.5, 0.06), (0.98, 0.4, 0.06), (1.28, 0.34, 0.0)], 0.09, 3), ([(0.4, 0.3, -0.1), (0.66, 0.26, -0.16), (0.92, 0.02, -0.2), (1.1, -0.3, -0.26)], 0.1, 3), ([(0.12, 0.47, 0.38), (0.23, 0.48, 0.52), (0.33, 0.3, 0.6), (0.37, 0.06, 0.6)], 0.045, 2)):
        for i in range(n): o = r.uniform(-0.055, 0.055, 3); q = np.array(pts); f = np.linspace(0, 1, len(q))[:, None]; q = q + o * (0.35 + 1.5 * f) + f ** 2 * r.uniform(-0.1, 0.1, 3); p.add(kind(), [at(*c) for c in q], w * K * r.uniform(0.75, 1.1), dr(0.75 if i % 2 else 0.35, 0.25, 1), h, rows=9, cup=0.45)
    for x, L, w in ((0.0, 0.62, 0.085), (0.075, 0.5, 0.075), (0.15, 0.36, 0.06)): p.add(kind(), [at(x, -0.55, 0.44), at(x * 1.15, -0.55 - L * 0.4, 0.55), at(x * 1.2, -0.55 - L, 0.5)], w * K, dr(x, 0, 1), {'jaw': 1.0}, side=x > 0, rows=7, cup=0.45)   # 鬍鬚
    return [p.prim('titan_hair')]


def push(head):
    q = 2.2 if head else 1.0
    def go(k):
        V, skin, stone = k.V, k.g('skin'), k.g('rock')
        if not head: ids = cells(V * (1, 1.2, 1) + 0.1 * noise(V * 2)[:, None], 0.3, 14, ids=True)[3]; k.V = facet(V, k.N, ids, 0.45 * stone); k.N = normals(k.V, k.F); V = k.V
        w = warp(V, 0.12 / q, 1.6 * q); _, e2, _ = cells(w * (1, 1.6, 1), 0.3 / q, 12); k.push((skin * (0.03 * noise(w * (1.6, 6.5, 1.6) * q) + 0.024 * fbm(V * 3.0 * q, 4) + 0.012 * smooth(0, 0.25, e2)) + stone * 0.03 * fbm(V * 3.0 * q, 4)) / q)
    return go


def look(head):
    q = 2.2 if head else 1.0
    def go(V, N, f):
        m = lambda k: f.get(k, 0 * f['T']); T, cv = f['T'], np.clip(f['cv'], -1, 1); skin, stone, hr = m('skin'), m('rock'), m('hair'); body = skin + stone; zero = 0 * T
        w, w2 = warp(V, 0.1 / q, 1.7 * q), warp(V, 0.025 / q, 8 * q); big, mid, fine, pore = fbm(V * 0.8 * q, 3), fbm(V * 3.0 * q, 4), fbm(V * 13 * q, 3), noise(V * 58 * q)
        _, e1, r1 = cells(w * (1, 1.35, 1), 0.34 / q, 12, 0.8); _, e2, r2 = cells(w2 * (1, 1.4, 1), 0.1 / q, 5, 0.8); wr = crease(w * (1.1, 4.6, 1.1) * q, 0.09); wr2 = crease(w2 * (3, 11, 3) * q, 0.12); g1, g2 = smooth(0.05, 0.0, e1), smooth(0.1, 0.0, e2); lay = noise(w * (3, 16, 3) * q)   # 大裂片、小裂紋、皺摺、岩層
        strand = zero
        if head and (hr > 0.02).any(): i = np.flatnonzero(hr > 0.02); ac, lf, al, aq, ii = grain(V[i], LOCKS); strand = zero.copy(); strand[i] = 0.5 * noise(np.column_stack([ac * 60, al * 1.4 + ii * 3.7, lf * 40])) + 0.42 * noise(np.column_stack([ac * 150 + 5, al * 2.2 + ii * 1.3, lf * 90])) + 0.3 * noise(np.column_stack([ac * 320 + 9, al * 3 + ii * 2.1, lf * 160]))
        arm = smooth(2.4, 2.8, np.abs(V[:, 0])) * smooth(4.7, 3.9, V[:, 1]) if not head else zero; thigh = smooth(2.6, 2.1, V[:, 1]) * smooth(0.8, 1.6, V[:, 1]) if not head else zero
        # 熔光只在岩縫裡：一條細亮線，兩側烤紅
        _, e3, _ = cells(w * (1, 0.8, 1), 0.72, 11); on = smooth(0.0, 0.3, noise(V * 1.4 + 3) + 0.3 * arm - 0.08) * np.clip(arm + 0.4 * thigh, 0, 1) * body; net = smooth(0.032, 0.008, e3 + 0.012 * fine) * on; halo = smooth(0.12, 0.0, e3) * on
        t = 0.38 + 0.36 * mid + 0.2 * (r1 - 0.5) + 0.16 * (r2 - 0.5) + 0.16 * fine + 0.1 * pore + 0.07 * lay + 0.36 * np.clip(cv, -0.8, 1); dark = (1 - 0.5 * g1 - 0.32 * g2 - 0.35 * wr - 0.2 * wr2)[:, None]
        col = ramp(t, 0x17110e, 0x3b2e26, 0x6e5746, 0xae9272) * skin[:, None] * dark + ramp(t + 0.05, 0x1a1512, 0x4a3d33, 0x84705e, 0xc0a98c) * stone[:, None] * dark; col = mix(col, rgb(0x3d3444), (smooth(2.4, 0.4, V[:, 1]) * 0.4 * body)[:, None] if not head else 0); col = mix(col, ramp(halo, 0x3a1408, 0xa8440f, 0xff9a30), (halo * 0.7)[:, None])
        moss = smooth(0.15, 0.4, noise(V * 1.1 + 21) + 0.3 * fine) * smooth(0.25, 0.75, N[:, 1]) * body * (not head); col = mix(col, rgb(0x6d6248) * (1 + 0.5 * fine)[:, None], (moss * 0.45)[:, None])
        col += ramp(0.6 + 0.62 * strand + 0.3 * cv, 0x4e4854, 0xa49eac, 0xe2dfe0, 0xffffff) * hr[:, None] + ramp(0.5 + 0.5 * mid + 0.3 * fine + 0.4 * cv, 0x5a3a10, 0xc08a30, 0xffdf86) * m('gold')[:, None] + ramp(1 - T + 0.1 * mid + 0.1 * lay, 0xf4e8c4, 0xd9c08a, 0x7a5a30) * m('tooth')[:, None] + ramp(0.5 + 0.7 * noise(V * (40, 90, 40)), 0x1c130b, 0x5a4128) * m('cord')[:, None] + rgb(0xb02818) * m('bead')[:, None] + ramp(T + 0.12 * lay, 0x3c302a, 0x9a8468, 0xe0d0ac) * m('nail')[:, None] + rgb(0x3a0f0a) * m('gum')[:, None] + rgb(0xffb020) * m('eye')[:, None]
        col = np.clip(col * (1 + 0.5 * np.clip(cv, 0, 1) - 0.7 * np.clip(-cv, 0, 1))[:, None], 0, 1)
        emi = mix(rgb(0xff5a08), rgb(0xffd050), net[:, None]) * (net * 0.9 + halo * 0.05)[:, None] + mix(rgb(0xff8a10), rgb(0xffe070), smooth(0.3, 0.95, m('eye'))[:, None]) * (m('eye') * 0.85)[:, None] + rgb(0xffb030) * (m('gold') * 0.05 * (not head))[:, None] + rgb(0xcfc8d0) * (hr * 0.02)[:, None]
        h = body * (0.012 * fine + 0.0035 * pore + 0.006 * lay - 0.028 * g1 - 0.012 * g2 - 0.02 * wr - 0.007 * wr2 + 0.006 * r1) / q - 0.02 * net + hr * 0.0065 * strand + m('cord') * 0.006 * noise(V * (40, 90, 40)) + m('tooth') * 0.002 * lay + m('nail') * 0.003 * lay + m('gold') * 0.003 * fine
        rough = 0.74 * body + 0.48 * hr + 0.3 * m('gold') + 0.4 * m('tooth') + 0.45 * m('nail') + 0.25 * m('bead') + 0.8 * m('cord') + 0.4 * m('eye') + 0.5 * m('gum') + (0.14 * fine + 0.08 * pore - 0.2 * np.clip(cv, 0, 1) + 0.1 * g1) * body - 0.1 * strand * hr; return col, np.clip(rough, 0.25, 1), 0.9 * m('gold'), np.clip(emi, 0, 1), h
    return go


def surface(h):
    return [part(s, h, NAMES, push(False), look(False), 17000, 0.08, sharp=('skin',), gain=1.2, limit=0.045, soft=0.015), part(g, h * 0.5, NAMES, push(True), look(True), 14000, 0.03, lambda c: np.where(c[:, 2] > 0.95, 1.7, 0.95), sharp=None, soft=0.012, bone_soft=0.08)]
