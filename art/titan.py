"""泰坦：寬肩大肚、像山一樣的岩石巨人。照原圖的比例用一束束肌肉堆出來：頭從厚脖子往前伸、肩膀比頭高，
大塊而圓潤的胸腹，前臂是一整副裂著熔光的岩石護臂，手三指、腳三趾，指尖都是粗爪；白髮束成高高揚起的長馬尾。"""
import numpy as np
from sculpt import *

H = 0.032; VIEW = ((0, 3.9, 0), 20)
S = dict(side=True); R = np.random.RandomState(4)
s = Sculpt(); F3 = np.float32
# 手臂照「垂在身側」的樣子寫座標，再整條往外張 REST 弧度建模（不然會跟身側黏在一起），遊戲裡待機時轉回來
SHO = v3((2.2, 5.42, 0.0)); REST = 0.4; RA = euler(0, 0, REST); A = lambda *p: SHO + RA @ (v3(p) - SHO); AR = lambda *r: RA @ euler(*r)
ELB, WRI = A(3.12, 4.1, -0.1), A(3.62, 2.4, 0.42); HIP, KNE, ANK = v3((1.12, 2.62, 0.0)), v3((1.72, 1.42, 0.28)), v3((1.86, 0.62, -0.02))
mus = lambda pts, r, bone, k=0.1, n=9, **q: s.add(tube(pts, r, n, bone=bone, k=k, **{**S, **q}))     # 一束肌肉
# ---------------------------------------------------------------- 大形
s.add(
    blob((0, 3.85, 0.18), (2.12, 1.62, 1.78), bone='spine', k=0.3), blob((0, 5.15, 0.0), (1.95, 1.2, 1.42), bone='chest', k=0.45), blob((0, 5.95, -0.6), (1.5, 1.0, 1.15), bone='chest', k=0.5), blob((0, 2.75, 0.02), (1.72, 0.85, 1.36), bone='hips', k=0.3),
    limb((0, 5.75, 0.1), (0, 6.12, 1.05), 0.98, 0.66, bone='neck', k=0.3), limb((0.4, 6.35, 0.0), (1.95, 5.65, -0.15), 0.62, 0.68, bone='chest', k=0.35, **S),
)
def surf(a, y, lift=0.0):
    """身體表面上的點：從中軸往角度 a（0＝正前方、+x 為正）射出去。"""
    r = np.linspace(0.3, 3.2, 291); d = base.dist(np.column_stack([np.sin(a) * r, 0 * r + y, np.cos(a) * r]).astype(F3)); q = r[np.argmax(d > 0)] + lift; return np.array([np.sin(a) * q, y, np.cos(a) * q])
base = Sculpt(); base.prims = list(s.prims); on = lambda *l: [surf(*q) for q in l]
# ---------------------------------------------------------------- 胸、肋、腹：一塊塊圓潤的肌肉，交界是自然的淺溝
mus(on((0.1, 5.12, -0.2), (0.45, 5.08, -0.15), (0.85, 5.2, -0.14), (1.2, 5.42, -0.12)), [0.26, 0.44, 0.5, 0.36], 'chest', 0.14)      # 胸肌
for y, a0, dy, w, lift in ((4.66, 0.18, 0.36, 0.22, -0.13), (4.4, 0.52, 0.5, 0.27, -0.155), (4.02, 0.68, 0.56, 0.31, -0.185), (3.58, 0.8, 0.56, 0.32, -0.2)): mus(on((a0, y + 0.03, lift), (a0 + 0.32, y - dy * 0.12, lift + 0.01), (a0 + 0.7, y - dy * 0.5, lift), (a0 + 1.05, y - dy, lift - 0.05)), [w * 0.6, w, w * 1.05, w * 0.5], 'chest' if y > 4.2 else 'spine', 0.13)      # 從胸骨往後斜下的肋肌，只露一點起伏
for y, h_, w, z, a in ((4.42, 0.25, 0.42, 0.2, 0.25), (3.9, 0.3, 0.5, 0.21, 0.27), (3.16, 0.5, 0.52, 0.21, 0.275)): s.add(box(surf(a, y, -0.125), (w, h_, z), (0.13 if y < 3.5 else -0.03, a, (-0.04, -0.03, 0.05)[(y < 4.2) + (y < 3.5)]), r=0.2, bone='chest' if y > 4.3 else 'spine', k=0.1, **S))      # 腹肌：兩排三塊，越下面越長
mus(on((0.74, 2.98, -0.17), (1.05, 3.1, -0.19), (1.5, 3.3, -0.2)), [0.2, 0.34, 0.22], 'spine', 0.13); mus(on((1.35, 2.78, -0.18), (1.7, 2.95, -0.18), (2.1, 3.15, -0.2)), [0.2, 0.3, 0.2], 'hips', 0.14)     # 側腹
s.add(blob((0, 2.62, 1.12), (0.95, 0.42, 0.42), bone='hips', k=0.2))
# 背：斜方肌、背闊肌、脊柱兩側
mus(on((2.0, 5.55, -0.15), (2.4, 4.8, -0.12), (2.75, 3.9, -0.12), (2.95, 3.1, -0.15)), [0.3, 0.5, 0.36, 0.2], 'chest', 0.12); mus(on((2.95, 6.1, -0.12), (2.93, 5.0, -0.1), (2.93, 4.0, -0.1), (2.9, 2.9, -0.12)), [0.3, 0.32, 0.28, 0.24], 'spine', 0.12); mus([(0.35, 6.55, 0.5), (0.95, 6.62, 0.0), (1.7, 6.35, -0.3)], [0.3, 0.42, 0.34], 'chest', 0.14); mus(on((2.1, 6.0, -0.1), (2.5, 5.75, -0.05), (2.85, 5.5, -0.1)), [0.32, 0.42, 0.24], 'chest', 0.12)
s.add(blob((0.72, 2.7, -0.95), (0.78, 0.68, 0.62), bone='hips', k=0.14, **S))
# 脖子前側：兩條往鎖骨收的筋
mus([(0.42, 6.0, 1.25), (0.38, 5.75, 1.3), (0.2, 5.5, 1.32)], [0.2, 0.2, 0.12], 'neck', 0.1)
# ---------------------------------------------------------------- 手臂
s.add(limb(SHO, ELB, 0.74, 0.56, bone='armU', k=0.22, **S), blob(A(2.32, 5.4, 0.0), (0.84, 0.86, 0.9), AR(0, 0, -0.3), bone='armU', k=0.25, **S))
mus([A(1.7, 5.75, 0.55), A(2.45, 5.38, 0.74), A(2.75, 4.65, 0.42)], [0.3, 0.42, 0.18], 'armU', 0.1); mus([A(1.9, 6.05, 0.0), A(2.88, 5.55, 0.02), A(3.1, 4.7, 0.08)], [0.32, 0.46, 0.18], 'armU', 0.1); mus([A(1.75, 5.85, -0.6), A(2.5, 5.42, -0.74), A(2.95, 4.65, -0.4)], [0.3, 0.42, 0.18], 'armU', 0.1)     # 三角肌三束
mus([A(2.5, 4.9, 0.42), A(2.82, 4.5, 0.46), A(3.08, 4.05, 0.28)], [0.28, 0.4, 0.2], 'armU', 0.12); mus([A(2.55, 5.0, -0.35), A(2.88, 4.55, -0.46), A(3.05, 4.05, -0.4)], [0.28, 0.42, 0.2], 'armU', 0.12)                              # 二頭、三頭
# 岩石護臂：手肘以下突然變粗，幾塊長條大岩包成一圈，外側的岩緣高過手肘
GA, GB = A(3.24, 4.05, -0.05), A(3.66, 2.6, 0.36); s.add(limb(GA, GB, 0.7, 0.62, bone='armL', mat='rock', k=0.12, **S))
AX_ = GB - GA; AX_ /= np.linalg.norm(AX_); U_ = np.cross(AX_, (0, 0, 1.0)); U_ /= np.linalg.norm(U_); W_ = np.cross(AX_, U_)
for t, a, r, L, o in ((0.02, 0.1, 0.52, 0.72, 0.02), (0.14, 1.35, 0.5, 0.72, 0.0), (0.08, 2.75, 0.46, 0.66, -0.04), (0.16, 4.0, 0.5, 0.7, 0.0), (0.08, 5.2, 0.5, 0.74, 0.03), (0.72, 0.7, 0.42, 0.5, 0.0), (0.8, 2.1, 0.42, 0.48, -0.02), (0.72, 3.45, 0.4, 0.5, 0.0), (0.8, 4.8, 0.42, 0.5, 0.0)):
    c = mix(GA, GB, t); n = np.cos(a) * U_ + np.sin(a) * W_; s.add(blob(c + n * (0.5 - 0.06 * t + o), (r, L, 0.36), axes(AX_ + n * 0.1, n), bone='armL', mat='rock', k=0.035, **S))
def nail(p, d, r, L, bone, up=(0, 1.0, 0)): d = v3(d) / np.linalg.norm(d); p = v3(p); u = v3(up); s.add(blade([p - d * r * 0.8, p + d * L * 0.45 + u * L * 0.1, p + d * L], [r, r * 0.8, 0.012], [r * 0.85, r * 0.6, 0.012], u, 8, 2.0, bone=bone, mat='nail', k=0.02, **S))
def finger(pts, r, bone, claw, cd, up): P = [v3(p) for p in pts]; s.add(*[limb(P[i], P[i + 1], r[i], r[i + 1], bone=bone, k=0.07, **S) for i in range(len(P) - 1)], *[blob(P[i], (r[i] * 1.16,) * 3, bone=bone, k=0.06, **S) for i in range(1, len(P) - 1)]); nail(P[-1], cd, r[-1] * 0.82, claw, bone, up)
D_ = lambda *d: RA @ v3(d)
s.add(blob(A(3.66, 2.12, 0.5), (0.6, 0.5, 0.46), AR(-0.2, 0.2, 0), bone='hand', k=0.14, **S), blob(A(3.42, 1.98, 0.72), (0.3, 0.26, 0.3), RA, bone='hand', k=0.08, **S), blob(A(3.92, 1.95, 0.6), (0.3, 0.26, 0.3), RA, bone='hand', k=0.08, **S))
finger([A(3.42, 1.95, 0.72), A(3.38, 1.38, 0.95), A(3.36, 0.95, 0.88)], [0.31, 0.27, 0.23], 'hand', 0.46, D_(-0.02, -1, -0.12), D_(0, 0.1, 1)); finger([A(3.95, 1.92, 0.58), A(4.05, 1.38, 0.78), A(4.04, 0.95, 0.7)], [0.31, 0.27, 0.23], 'hand', 0.46, D_(0, -1, -0.12), D_(0, 0.1, 1))
finger([A(3.22, 2.3, 0.75), A(2.95, 1.9, 1.05), A(2.88, 1.48, 1.08)], [0.3, 0.26, 0.22], 'hand', 0.44, D_(0.05, -1, -0.05), D_(-0.3, 0.1, 1))
# ---------------------------------------------------------------- 腿：粗柱，膝上一圈肌肉、腳踝收起、三根大趾
s.add(limb(HIP, KNE, 0.88, 0.62, bone='legU', k=0.25, **S), limb(KNE, ANK, 0.6, 0.5, bone='legL', k=0.16, **S))
mus([(0.9, 2.75, 0.75), (1.38, 2.05, 0.98), (1.62, 1.5, 0.82)], [0.3, 0.42, 0.22], 'legU', 0.1); mus([(1.5, 2.85, 0.45), (2.0, 2.1, 0.62), (2.0, 1.5, 0.6)], [0.32, 0.42, 0.2], 'legU', 0.1); mus([(1.6, 2.7, -0.4), (2.05, 2.0, -0.3), (2.0, 1.4, -0.1)], [0.32, 0.4, 0.2], 'legU', 0.1); mus([(0.75, 2.2, 0.2), (1.15, 1.75, 0.45), (1.35, 1.4, 0.45)], [0.28, 0.34, 0.18], 'legU', 0.1)
s.add(blob(KNE + (0.02, 0.0, 0.5), (0.36, 0.3, 0.2), bone='legL', k=0.09, **S)); mus([KNE + (0.3, -0.1, -0.2), (2.18, 1.0, -0.2), (2.08, 0.62, -0.1)], [0.26, 0.34, 0.2], 'legL', 0.09); mus([KNE + (-0.25, -0.1, 0.0), (1.48, 1.0, 0.02), (1.6, 0.6, 0.0)], [0.24, 0.3, 0.18], 'legL', 0.09)
s.add(blob((1.9, 0.34, 0.22), (0.54, 0.34, 0.66), (0.16, 0.12, 0), bone='foot', k=0.14, **S), blob((1.86, 0.28, -0.42), (0.38, 0.28, 0.34), bone='foot', k=0.12, **S))
for a, x, L in ((-0.5, 1.58, 0.62), (0.08, 1.95, 0.76), (0.66, 2.3, 0.62)):
    d = np.array([np.sin(a), 0, np.cos(a)]); b = np.array([x, 0.36, 0.5]); finger([b, b + d * L * 0.5 + (0, 0.03, 0), b + d * L + (0, -0.12, 0)], [0.28, 0.23, 0.155], 'foot', 0.62, d + (0, -0.26, 0), (0, 1.0, 0))
base.prims = list(s.prims); front = lambda y, x=0.0: surf(np.arctan2(x, 1.5), y)[2]
# ---------------------------------------------------------------- 胸口嵌著的暗金紋章
EY = 4.98; pt = lambda x, y: np.array([x, EY + y, zf(x, EY + y)])
def zf(x, y): z = np.linspace(0.6, 2.6, 201); d = base.dist(np.column_stack([z * 0 + x, z * 0 + y, z]).astype(F3)); return float(z[np.argmax(d > 0)])
def leaf(a, b, c, w, t): s.add(blade([pt(*a), pt(*b), pt(*c)], [w * 0.7, w, 0.01], [t, t, 0.012], (0, 0, 1), 6, 1.1, bone='chest', mat='gold', k=0.012, **S))
for y, w in ((0.2, 0.085), (0.02, 0.115), (-0.18, 0.09)): s.add(blob(pt(0, y) + (0, 0, 0.03), (w, w * 1.05, 0.07), (0, 0, np.pi / 4), bone='chest', mat='gold', k=0.004))
for a, b, c, w in (((0.02, 0.04), (0.16, 0.2), (0.3, 0.46), 0.1), ((0.1, 0.12), (0.28, 0.24), (0.52, 0.26), 0.075), ((0.02, -0.04), (0.15, -0.2), (0.26, -0.46), 0.1), ((0.1, -0.1), (0.27, -0.2), (0.48, -0.22), 0.075), ((0.0, 0.05), (0.03, 0.22), (0.05, 0.4), 0.06), ((0.0, -0.05), (0.03, -0.26), (0.03, -0.52), 0.06), ((0.05, 0.0), (0.16, 0.02), (0.3, 0.0), 0.06)): leaf(a, b, c, w, 0.085)
# 腰間一圈獸牙、紅黃珠串
WB = catmull(on((0.0, 2.5, 0.06), (0.4, 2.55, 0.05), (0.8, 2.72, 0.05), (1.2, 2.9, 0.05), (1.57, 2.98, 0.05), (2.3, 3.0, 0.05), (3.14, 3.02, 0.05)), 40); s.add(tube(WB[::4], [0.055] * 2, 14, bone='hips', mat='cord', k=0.01, **S))
for i in range(5):
    p = WB[1 + i * 2 + (i > 0)]; x = p[0]; o = np.array([x * 0.08, -0.02, 0.1]); L = 0.8 - 0.06 * i
    if i == 0: s.add(blade([p + o + (0.08, 0, 0), p + o + (0.08, -0.22, 0.05), p + o + (0.08, -0.5, 0.0)], [0.05, 0.12, 0.02], [0.05, 0.08, 0.02], (0, 0, 1), 6, 1.1, bone='hips', mat='nail', k=0.005, **S))
    else: s.add(tube([p + o, p + o + (0.07, -L * 0.35, 0.08), p + o + (0.06, -L * 0.7, 0.1), p + o + (-0.04, -L, 0.06)], [0.078, 0.076, 0.05, 0.012], 8, bone='hips', mat='tooth', k=0.005, **S))
for i in range(5):
    p = WB[i * 2] + (0.0, -0.36, 0.1); s.add(limb(p + (0, 0.36, 0), p + (0, -0.55, 0), 0.028, 0.028, bone='hips', mat='cord', k=0.01, side=i > 0), blob(p + (0, -0.12, 0.02), (0.075, 0.1, 0.075), bone='hips', mat='bead', k=0.005, side=i > 0), blob(p + (0, -0.33, 0.02), (0.075, 0.075, 0.05), bone='hips', mat='gold', k=0.005, side=i > 0), blade([p + (0, -0.42, 0), p + (0, -0.72, 0)], [0.06, 0.004], [0.02, 0.01], (0, 0, 1), 3, 2, bone='hips', mat='cord', k=0.005, side=i > 0))
for x, y, z, r_ in ((1.85, 2.75, 0.55, 0.15), (2.0, 2.45, 0.2, 0.11), (1.8, 2.3, -0.2, 0.13), (1.98, 2.95, -0.1, 0.09)): s.add(box((x, y, z), (r_, r_ * 1.4, r_ * 0.9), (x * 3, y * 5, z * 4), r=0.03, taper=0.4, bone='hips', mat='rock', k=0.01, **S))   # 浮在腰側的碎石

# ---------------------------------------------------------------- 頭與頭髮（另外一件，格子細一倍）
P0 = np.array([0, 6.22, 1.95]); K = 1.24; HR = euler(0.12, 0, 0); g = Sculpt(); at = lambda *q: P0 + HR @ (np.array(q, float) * K); dr = lambda *q: HR @ np.array(q, float); HS = dict(bone='head', **S)
hb = lambda c, r, rot=(0, 0, 0), **kw: blob(at(*c), np.array(r) * K, HR @ euler(*rot), **kw); hl = lambda a, b, r1, r2, **kw: limb(at(*a), at(*b), r1 * K, r2 * K, **kw)
hs = lambda pts, w, th, u, n=8, p=1.6, **kw: blade([at(*q) for q in pts], np.array(w) * K, np.array(th) * K, dr(*u), n, p, **kw)
g.add(
    hb((0, 0.1, -0.08), (0.42, 0.46, 0.46), bone='head', k=0.1), hb((0, -0.2, 0.12), (0.36, 0.28, 0.36), bone='head', k=0.12), hl((0, -0.15, -0.6), (0, -0.05, -0.1), 0.5, 0.42, bone='neck', k=0.12),
    # 眉骨壓低成倒八字、額頭兩道皺稜
    hs([(0.02, 0.085, 0.46), (0.13, 0.125, 0.465), (0.27, 0.22, 0.35), (0.4, 0.28, 0.12)], [0.065, 0.085, 0.085, 0.03], [0.085, 0.105, 0.08, 0.03], (0, 0.5, 1), 9, bone='head', k=0.035, **S), hs([(0.03, 0.24, 0.41), (0.15, 0.29, 0.38), (0.28, 0.36, 0.24)], [0.035, 0.045, 0.02], [0.04, 0.05, 0.02], (0, 0.3, 1), 6, bone='head', k=0.05, **S),
    hb((0.175, 0.03, 0.405), (0.115, 0.036, 0.1), (0, 0.35, 0.38), op='sub', k=0.03, **S), hb((0.17, 0.04, 0.355), (0.082, 0.021, 0.05), (0, 0.35, 0.4), bone='head', mat='eye', k=0.003, **S),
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


def hair(pts, w, bone, n=12, thin=0.42, up_=(0, 0, 1), side=False, sym=True, k=0.012):
    g.add(blade(pts, w, np.array(w) * thin, up_, n, 1.7, bone=bone, mat='hair', k=k, side=side, sym=sym)); LOCKS.append((np.array(pts), up_))
    if side: LOCKS.append((np.array(pts) * (-1, 1, 1), np.array(up_) * (-1, 1, 1)))



for i in range(12):   # 從髮際線貼著頭皮往後梳到束髮處（正中有個美人尖）
    a = i / 11 * 1.75; c0 = np.array([0, 0.1, -0.08]); r0 = np.array([0.42, 0.46, 0.46]); b0 = np.array([np.sin(a) * 0.98, 0.62 - 0.42 * (a / 1.75) ** 1.5 + 0.06 * (i % 2) - 0.1 * (i == 0), np.cos(a) * 0.78 + 0.02]); b1 = np.array([np.sin(a) * 0.12, 1.0, -0.32]); P = []
    for t in np.linspace(0, 1, 6): v = b0 + (b1 - b0) * t; v[1] += 0.25 * np.sin(np.pi * t); v /= np.linalg.norm(v); P.append(at(*(c0 + r0 * v * (1.0 + 0.05 * np.sin(np.pi * min(t * 1.4, 1)) + 0.05 * t))))
    hair(P, [0.012, 0.062, 0.075, 0.07, 0.05, 0.03], 'head', 12, 0.55, (np.sin(a), 1.0, 0.4 * np.cos(a)), side=i > 0, k=0.03)
TIE = at(0, 0.66, -0.24); g.add(cyl(TIE + (0, -0.07, 0.03), TIE + (0, 0.13, -0.05), 0.17, 0.15, r=0.03, bone='mane', mat='gold', k=0.01))
# 馬尾：先高高揚起，再往後甩成長長的 S
TAIL = catmull([TIE + (0, 0.05, 0), TIE + (0, 0.5, -0.2), TIE + (0, 0.95, -0.65), TIE + (0, 1.05, -1.4), TIE + (0, 0.7, -2.2), TIE + (0, 0.4, -2.95), TIE + (0, 0.7, -3.65)], 48); q = np.linspace(0, 1, 49); WD = np.interp(q, [0, 0.08, 0.25, 0.45, 0.7, 0.9, 1], [0.13, 0.27, 0.46, 0.46, 0.3, 0.13, 0.02]); TT = np.gradient(TAIL, axis=0); TT /= np.linalg.norm(TT, axis=1, keepdims=True); TN = np.cross(TT, (1, 0, 0))
mb = lambda u: 'mane' if u < 0.22 else 'mane2' if u < 0.55 else 'mane3'
for i in range(30):
    a = i * 2.399; rr = np.sqrt((i + 0.5) / 30); e = 1.0 if i < 8 else R.uniform(0.62, 0.98); js = np.linspace(0, 48 * e, 13).astype(int); wob = R.uniform(0, 6.3); f = lambda j: TAIL[j] + (np.cos(a + 0.5 * q[j]) * rr * WD[j] * (1 + 0.25 * np.sin(wob + 7 * q[j]))) * np.array([1.0, 0, 0]) + np.sin(a + 0.5 * q[j]) * rr * WD[j] * 0.8 * TN[j]
    P = np.array([f(j) for j in js]); P[-1] += (R.uniform(-0.1, 0.1), R.uniform(-0.05, 0.12), 0); w = np.interp(np.linspace(0, 1, 13), [0, 0.2, 0.6, 1], [0.05, 0.105, 0.1, 0.004]) * R.uniform(0.85, 1.2)
    for k0, k1 in ((0, 3), (3, 7), (7, 12)): hair(P[max(k0 - 0, 0):k1 + 1], w[k0:k1 + 1], mb(q[js[(k0 + k1) // 2]]), (k1 - k0) * 2, 0.55, np.cos(a) * np.array([1.0, 0, 0]) + np.sin(a) * TN[js[k0]], sym=False)
PR = ('armU', 'armL', 'legU', 'legL'); at3 = lambda p: tuple(float(x) for x in p)
BONES = [('root', None, (0, 0, 0)), ('hips', 'root', (0, 2.7, 0)), ('spine', 'hips', (0, 3.2, 0)), ('chest', 'spine', (0, 4.4, 0)), ('neck', 'chest', (0, 5.8, 0.4)), ('head', 'neck', (0, 6.1, 1.35)), ('jaw', 'head', tuple(at(0, -0.22, 0.05))), ('mane', 'head', tuple(TIE)), ('mane2', 'mane', tuple(TAIL[14])), ('mane3', 'mane2', tuple(TAIL[27]))]
BONES += pair('armU', 'chest', at3(SHO)) + pair('armL', 'armU', at3(ELB), PR) + pair('hand', 'armL', at3(WRI), PR)
BONES += pair('legU', 'hips', at3(HIP)) + pair('legL', 'legU', at3(KNE), PR) + pair('foot', 'legL', at3(ANK), PR)
NAMES = [b[0] for b in BONES]; PIECES = [(s, 1), (g, 0.45)]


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
        a = i / 8 * 1.62; x = np.sin(a) * 0.43; p.add(kind(), [at(x * 0.86, 0.42 + np.cos(a) * 0.115 - (0.1 if i > 4 else 0), 0.27 - 0.32 * a / 1.5), at(x * 1.0, 0.54 + np.cos(a) * 0.08 - 0.05 * a, 0.1 - 0.17 * a), at(x * 0.76, 0.67 - 0.02 * a, -0.1 - 0.1 * a), at(x * 0.24, 0.7, -0.26)], 0.13, dr(np.sin(a), np.cos(a), 0.3), h, side=i > 0, rows=7, cup=0.4)
    # 臉旁的長鬢、飛起的短髮、額前幾絲
    for pts, w, n in (([(0.27, 0.45, 0.24), (0.42, 0.42, 0.42), (0.44, 0.1, 0.55), (0.38, -0.32, 0.6), (0.46, -0.75, 0.62), (0.4, -1.15, 0.6)], 0.075, 2), ([(0.34, 0.42, 0.1), (0.62, 0.5, 0.24), (0.86, 0.26, 0.34), (1.05, 0.08, 0.3), (1.32, 0.12, 0.26)], 0.07, 2), ([(0.34, 0.4, -0.02), (0.66, 0.56, 0.02), (0.98, 0.5, 0.04), (1.22, 0.62, 0.02)], 0.06, 2)):
        for i in range(n): o = r.uniform(-0.055, 0.055, 3); q = np.array(pts); f = np.linspace(0, 1, len(q))[:, None]; q = q + o * (0.35 + 1.5 * f) + f ** 2 * r.uniform(-0.1, 0.1, 3); p.add(kind(), [at(*c) for c in q], w * K * r.uniform(0.75, 1.1), dr(0.75 if i % 2 else 0.35, 0.25, 1), h, rows=11, cup=0.45)
    return [p.prim('titan_hair')]


def where(V):
    """手臂（含手）、前臂、腿的位置遮罩：岩層要順著各自的走向。"""
    x, y = np.abs(V[:, 0]), V[:, 1]; arm = smooth(-0.12, 0.2, x - 2.05 - 0.58 * np.clip(5.1 - y, -1.2, 4)); d = WRI - ELB; fore = arm * smooth(-0.1, 0.35, (np.column_stack([x, y, V[:, 2]]) - ELB) @ (d / np.linalg.norm(d))); leg = smooth(2.6, 2.2, y) * (1 - arm); return arm, fore, leg


def torso(V):
    """軀幹正面：(安靜程度, 肌肉分界溝, 胸口皺褶)。腹肌與肋肌是光滑的大塊，只在交界刻出細而深的溝；胸口的皺褶從紋章往外放射。"""
    arm, _, leg = where(V); P = warp(warp(V, 0.13, 1.15), 0.035, 4.2); x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; a = np.arctan2(x, z + 0.18); trunk = (1 - arm) * smooth(2.35, 2.7, V[:, 1])
    side = np.interp(y, [2.7, 3.3, 3.9, 4.5], [0.44, 0.52, 0.53, 0.44]); R_ = 1.95; inn = smooth(side + 0.05, side - 0.03, a)
    deep = smooth(-0.45, 0.25, noise(V * 1.7 + 41)); d = lambda u: (0.25 + 0.5 * deep) * smooth(0.06, 0.0, np.abs(u)) + 0.4 * smooth(0.34, 0.0, np.abs(u)) ** 1.5; up = smooth(2.62, 2.85, y) * smooth(4.78, 4.6, y)
    g = np.maximum(d(a * R_), (0.35 + 0.4 * deep) * d((a - side) * R_)) * up; bow = 0.09 * (np.clip(a / side, 0, 1.2) * 2 - 1) ** 2
    for y0, sl in ((4.66, -0.1), (4.155, -0.05), (3.63, 0.04)): g = np.maximum(g, d(y - y0 - sl * a + bow) * inn)
    for y0, sl in ((4.56, 0.3), (4.2, 0.46), (3.7, 0.4), (3.2, 0.52)): g = np.maximum(g, 0.75 * d(y - y0 + sl * (a - 0.5)) * smooth(side - 0.02, side + 0.06, a) * smooth(1.9, 1.35, a))
    ex, ey = np.abs(V[:, 0]), V[:, 1] - 4.98; rr = np.hypot(ex, ey); u = np.arctan2(ey, ex) * 3.4 + 0.5 * noise(V * 1.1 + 13); pl = smooth(0.24, 0.0, np.abs(u - np.round(u))) * smooth(0.28, 0.5, rr) * smooth(1.9, 0.9, rr) * smooth(0.2, 0.9, z) * smooth(4.6, 4.8, y)
    return trunk * smooth(-0.6, 0.3, z), g * trunk * smooth(-0.2, 0.4, z), pl * trunk


def rockskin(V, q=1.0):
    """岩石皮膚的共用圖樣：順著走向拉長、大小不一的岩板（兩層）＋橫向岩褶。回傳 (大板縫, 大板亂數, 小板縫, 小板亂數, 岩褶)，縫 1＝正在縫上。"""
    arm, _, leg = where(V) if q == 1.0 else (0 * V[:, 0],) * 3; f = np.maximum(arm, leg)[:, None]; w = warp(warp(V, 0.16 / q, 1.1 * q), 0.05 / q, 3.6 * q)
    s1 = w * ((1 - f) * (0.72, 1.7, 0.72) + f * (1.25, 0.8, 1.25)); s2 = w * ((1 - f) * (0.8, 2.1, 0.8) + f * (1.5, 0.85, 1.5))
    _, e1, r1 = cells(s1, 0.62 / q, 12); _, e2, r2 = cells(s2, 0.23 / q, 5); gate = smooth(-0.35, 0.2, noise(V * 1.3 * q + 31)); g1 = smooth(0.1, 0.0, e1) * (0.35 + 0.65 * gate); g2 = smooth(0.16, 0.0, e2) * smooth(-0.3, 0.3, noise(V * 2.1 * q + 7))
    fold = np.maximum(crease(w * ((1 - f) * (0.8, 3.0, 0.8) + f * (2.2, 0.8, 2.2)) * q, 0.12), 0.7 * crease(w * ((1 - f) * (1.8, 6.5, 1.8) + f * (4.6, 1.5, 4.6)) * q + 9, 0.14)); c = 1 - 0.62 * torso(V)[0] if q == 1.0 else 1.0; return g1 * c, r1, g2 * c, r2, fold * c * (0.6 if q == 1.0 else 1.0)


def push(head):
    if head:
        def go(k):
            V, skin = k.V, k.g('skin'); g1, _, g2, _, fold = rockskin(V, 2.4); k.push(skin * (0.006 * noise(V * 5) + 0.008 * fbm(V * 8, 3) - 0.014 * g1 * 0.5 - 0.012 * fold))
        return go
    def go(k):
        skin, stone = k.g('skin'), k.g('rock'); body = skin + stone; _, fore, _ = where(k.V)
        ids = cells(warp(k.V, 0.12, 1.3), 0.42, 12, ids=True)[3]; k.V = facet(k.V, k.N, ids, stone * 0.6 + skin * 0.12); ids = cells(warp(k.V * (1, 1.25, 1), 0.06, 2.6), 0.19, 21, ids=True)[3]; k.N = normals(k.V, k.F); k.V = facet(k.V, k.N, ids, skin * 0.42 * (1 - 0.45 * torso(k.V)[0]) + stone * 0.3); k.N = normals(k.V, k.F)       # 護臂的岩塊壓出切面
        g1, r1, g2, r2, fold = rockskin(k.V); _, groove, pleat = torso(k.V); k.push(stone * (0.05 * (r1 - 0.5) - 0.05 * g1 - 0.012 * g2 + 0.012 * fbm(k.V * 3.2, 4)) + skin * (0.02 * fbm(k.V * 1.8, 3) - 0.016 * fold - 0.01 * g2 - 0.045 * groove - 0.026 * pleat))
    return go


def look(head):
    q = 2.4 if head else 1.0
    def go(V, N, f):
        m = lambda k: f.get(k, 0 * f['T']); T, cv = f['T'], np.clip(f['cv'], -1, 1); skin, stone, hr = m('skin'), m('rock'), m('hair'); body = skin + stone; zero = 0 * T
        big, mid, fine, pore = fbm(V * 0.8 * q, 3), fbm(V * 3.0 * q, 4), fbm(V * 13 * q, 3), noise(V * 58 * q); w = warp(V, 0.1 / q, 1.7 * q); lay = noise(w * (3, 16, 3) * q)
        g1, r1, g2, r2, fold = rockskin(V, q); w2 = warp(V, 0.025 / q, 8 * q); _, e3, r3 = cells(w2 * (1, 1.5, 1), 0.085 / q, 5, 0.85); g3 = smooth(0.14, 0.0, e3); arm, fore, leg = where(V) if not head else (zero,) * 3; calm, groove, pleat = torso(V) if not head else (zero,) * 3; g3 = g3 * (1 - 0.6 * calm); groove = np.clip(0.85 * groove + 0.5 * pleat, 0, 1) * skin; lay = lay * (1 - calm) + calm * noise(w * (15, 2.6, 15))
        strand = zero
        if head and (hr > 0.02).any(): i = np.flatnonzero(hr > 0.02); ac, lf, al, aq, ii = grain(V[i], LOCKS); strand = zero.copy(); strand[i] = 0.5 * noise(np.column_stack([ac * 60, al * 1.4 + ii * 3.7, lf * 40])) + 0.42 * noise(np.column_stack([ac * 150 + 5, al * 2.2 + ii * 1.3, lf * 90])) + 0.3 * noise(np.column_stack([ac * 320 + 9, al * 3 + ii * 2.1, lf * 160]))
        # 熔光只在岩縫最深處：細細一條，兩側烤紅；集中在前臂，側腹與大腿零星幾道
        x = np.abs(V[:, 0]); flank = smooth(0.75, 1.3, x) * smooth(4.0, 3.5, V[:, 1]) * smooth(2.6, 3.0, V[:, 1]) * (1 - arm); _, e4, _ = cells(warp(V, 0.16, 1.6) * (1.15, 0.8, 1.15), 0.7, 11); on = smooth(0.1, 0.42, noise(V * 1.1 + 3) + 0.36 * fore + 0.34 * flank - 0.12) * np.clip(fore + 0.75 * flank + 0.5 * leg * smooth(0.7, 1.2, V[:, 1]), 0, 1) * body
        net = smooth(0.022, 0.005, e4 + 0.014 * fine) * on; halo = smooth(0.1, 0.0, e4) * on
        t = 0.4 + 0.17 * mid + (1 - 0.6 * calm) * (0.13 * (r1 - 0.5) + 0.12 * (r2 - 0.5) + 0.1 * (r3 - 0.5)) + 0.15 * fine + 0.12 * pore + (0.06 + 0.07 * calm) * lay + 0.42 * np.clip(cv, -0.9, 1)
        dark = ((1 - 0.7 * g1) * (1 - 0.42 * g2) * (1 - 0.3 * g3) * (1 - 0.36 * fold) * (1 - 0.7 * groove))[:, None]
        col = ramp(t, 0x110b07, 0x35261a, 0x6e5238, 0xb8976c) * body[:, None] * dark; col = mix(col, col * (0.86, 0.8, 1.12), (smooth(2.6, 0.6, V[:, 1]) * 0.7 * body)[:, None] if not head else 0); col = mix(col, ramp(halo, 0x1e0c06, 0x7a2c0c, 0xff8a20), (halo * 0.75)[:, None])
        dust = smooth(0.1, 0.4, noise(V * 1.1 + 21) + 0.3 * fine) * smooth(0.35, 0.85, N[:, 1]) * body * (not head); col = mix(col, rgb(0x6f6450) * (1 + 0.5 * fine)[:, None] * dark, (dust * 0.4)[:, None])
        col += ramp(0.6 + 0.62 * strand + 0.3 * cv, 0x35313a, 0x7a7580, 0xb6b2b6, 0xe6e2e0) * (hr * (1 - 0.5 * smooth(TIE[1] + 0.12, TIE[1] - 0.08, V[:, 1])))[:, None] + ramp(0.42 + 0.5 * mid + 0.4 * fine + 0.5 * cv, 0x3a2408, 0x8a6020, 0xd8a840, 0xffe090) * m('gold')[:, None] + ramp(1 - T + 0.1 * mid + 0.1 * lay, 0xf4e8c4, 0xd9c08a, 0x7a5a30) * m('tooth')[:, None] + ramp(0.5 + 0.7 * noise(V * (40, 90, 40)), 0x1c130b, 0x5a4128) * m('cord')[:, None] + rgb(0xa82418) * m('bead')[:, None] + ramp(T + 0.16 * lay + 0.1 * fine, 0x1a1512, 0x4a3f36, 0x9c8a72) * m('nail')[:, None] + rgb(0x3a0f0a) * m('gum')[:, None] + rgb(0xffb020) * m('eye')[:, None]
        col = np.clip(col * (1 + 0.6 * np.clip(cv, 0, 1) - 0.6 * np.clip(-cv, 0, 1))[:, None], 0, 1)
        emi = mix(rgb(0xff8208), rgb(0xffd848), net[:, None]) * (net * 0.85 + halo * 0.04)[:, None] + mix(rgb(0xff8a10), rgb(0xffe070), smooth(0.3, 0.95, m('eye'))[:, None]) * (m('eye') * 0.6)[:, None] + rgb(0xcfc8d0) * (hr * 0.008)[:, None]
        h = body * (0.012 * fine + 0.004 * pore + (0.006 + 0.006 * calm) * lay - 0.026 * g1 - 0.013 * g2 - 0.009 * g3 - 0.01 * fold + 0.005 * r2 - 0.02 * groove) / q - 0.02 * net + hr * 0.0065 * strand + m('cord') * 0.006 * noise(V * (40, 90, 40)) + m('tooth') * 0.002 * lay + m('nail') * 0.004 * lay + m('gold') * 0.006 * fine
        rough = 0.6 * body + 0.48 * hr + 0.42 * m('gold') + 0.4 * m('tooth') + 0.42 * m('nail') + 0.25 * m('bead') + 0.8 * m('cord') + 0.4 * m('eye') + 0.5 * m('gum') + (0.16 * fine + 0.1 * pore - 0.16 * np.clip(cv, 0, 1) + 0.25 * np.maximum(g1, fold) + 0.2 * dust) * body - 0.1 * strand * hr; return col, np.clip(rough, 0.25, 1), 0.9 * m('gold'), np.clip(emi, 0, 1), h
    return go


def surface(h):
    return [part(s, h, NAMES, push(False), look(False), 19000, 0.1, sharp=('skin',), gain=0.4, limit=0.03, soft=0.015, it=12), part(g, h * 0.5, NAMES, push(True), look(True), 13000, 0.03, lambda c: np.where(c[:, 2] > 0.95, 1.7, 0.95), sharp=None, soft=0.012, bone_soft=0.08)]
