"""伊弗利特：低伏前撲的赤紅火龍。頭小、張著嘴水平往前伸；兩根大角從後腦往上拱、越過頭頂往前，尖端再往外上挑，外側一條深色稜脊、內側一格格的角質節片；頸背隆起蟹鉗般的厚甲塊；
肩頭蚌殼狀圓甲、前臂往後長成骨刺、大手長爪；皮膚是沿著四肢走的木紋狀纖維，縫裡透橘；節甲長尾高高揚起，尾端一把橘黃長刃。"""
import numpy as np
from sculpt import *

H = 0.031; VIEW = ((0, 3.2, -1.0), 18)
S = dict(side=True); R = np.random.RandomState(3); Y, Z = np.array([0, 1.0, 0]), np.array([0, 0, 1.0])
s = Sculpt()
# ---------------------------------------------------------------- 頸背到臀的中軸：(y, z, 半徑)
AX = np.array([(4.0, 2.45, 0.32), (4.14, 2.02, 0.43), (4.36, 1.5, 0.62), (4.54, 0.85, 0.86), (4.45, 0.1, 0.84), (4.0, -0.6, 0.6), (3.55, -1.2, 0.44), (3.3, -1.8, 0.56)])
ax = catmull(AX, 70); tg = np.gradient(ax[:, :2], axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True); up = np.column_stack([-tg[:, 1], tg[:, 0]]); up *= np.sign(up[:, :1])
bone_at = lambda z: 'neck' if z > 1.8 else 'chest' if z > -0.3 else 'spine' if z > -1.2 else 'hips'
for i in range(0, 70, 5): a, b = ax[i], ax[i + 5]; s.add(limb((0, a[0], a[1]), (0, b[0], b[1]), a[2], b[2], bone=bone_at((a[1] + b[1]) / 2), k=0.18))
SHO, ELB, WRI = v3((1.42, 4.2, 0.35)), v3((2.12, 2.72, -0.62)), v3((1.95, 0.98, 1.3)); HIP, KNE, ANK, FOO = v3((0.72, 3.05, -1.75)), v3((1.3, 2.3, -0.95)), v3((1.32, 1.12, -2.35)), v3((1.36, 0.34, -1.85))
mus = lambda pts, r, bone, k=0.12, n=8, **q: s.add(tube(pts, r, n, bone=bone, k=k, **{**S, **q}))     # 一束肌肉：兩端細、中間粗，順著骨頭走
s.add(
    blob((0, 3.75, 0.75), (0.86, 0.92, 1.15), (0.15, 0, 0), bone='chest', k=0.3), blob((0, 3.1, 1.0), (0.4, 0.42, 0.85), (0.3, 0, 0), bone='chest', k=0.3),      # 肋骨籠、龍骨突
    limb((0, 3.5, 0.0), (0, 3.15, -1.35), 0.62, 0.36, bone='spine', k=0.3), blob((0, 3.05, -1.85), (0.58, 0.56, 0.68), bone='hips', k=0.25), blob((0.72, 4.15, 0.35), (0.7, 0.52, 0.8), (0, 0, -0.35), bone='chest', k=0.25, **S),
    limb(SHO, ELB, 0.33, 0.25, bone='armU', k=0.2, **S), limb(ELB, WRI, 0.33, 0.155, bone='armL', k=0.15, **S),
    limb(HIP, KNE, 0.58, 0.32, bone='legU', mat='red', k=0.22, **S), limb(KNE, ANK, 0.3, 0.16, bone='legL', k=0.12, **S), limb(ANK, FOO, 0.18, 0.16, bone='foot', k=0.08, **S),
)
# 上臂三束、前臂四束肌肉：從肩、肘出發收成腱
mus([SHO + (0.1, -0.1, 0.25), (1.75, 3.55, 0.28), (1.98, 2.95, -0.1), ELB + (-0.05, -0.12, 0.35)], [0.138, 0.232, 0.189, 0.077], 'armU'); mus([SHO + (0.2, -0.1, -0.2), (1.92, 3.5, -0.42), (2.14, 2.95, -0.75)], [0.138, 0.224, 0.112], 'armU'); mus([SHO + (-0.15, -0.2, 0.0), (1.48, 3.45, -0.02), (1.88, 2.8, -0.42)], [0.138, 0.206, 0.095], 'armU')
mus([ELB + (0.12, 0.12, 0.1), (2.28, 2.35, 0.1), (2.16, 1.7, 0.72), WRI + (0.08, 0.1, -0.08)], [0.172, 0.258, 0.172, 0.069], 'armL'); mus([ELB + (-0.1, 0.12, 0.25), (1.98, 2.45, 0.28), (1.96, 1.75, 0.85), WRI + (0, 0.14, 0.02)], [0.138, 0.232, 0.146, 0.069], 'armL'); mus([ELB + (-0.12, -0.1, 0.0), (1.9, 2.1, -0.05), (1.88, 1.5, 0.62), WRI + (-0.08, 0.02, -0.1)], [0.146, 0.215, 0.138, 0.060], 'armL'); mus([ELB + (0.05, -0.15, -0.05), (2.12, 1.95, -0.08), (2.05, 1.35, 0.68), WRI + (0.05, -0.05, -0.12)], [0.155, 0.206, 0.120, 0.060], 'armL')
s.add(blob(WRI + (0.02, 0.05, 0.0), (0.27, 0.22, 0.25), bone='armL', k=0.05, **S), blob(WRI + (0.15, 0.12, -0.02), (0.15, 0.14, 0.15), bone='armL', k=0.03, **S), blob(WRI + (-0.14, 0.1, 0.02), (0.13, 0.12, 0.14), bone='armL', k=0.03, **S))     # 腕骨突
# 大腿的旋渦狀肌肉、膝、收緊的小腿、腳踝像袖口一樣外翻
mus([HIP + (0.1, 0.5, -0.1), (1.12, 3.0, -1.35), (1.36, 2.55, -0.92)], [0.2, 0.34, 0.16], 'legU', mat='red', k=0.08); mus([HIP + (0.25, 0.1, -0.45), (1.12, 2.5, -1.75), (1.3, 2.15, -1.2)], [0.2, 0.34, 0.14], 'legU', mat='red', k=0.08); mus([HIP + (0.35, 0.35, -0.35), (1.3, 2.8, -1.6), (1.44, 2.35, -1.1)], [0.14, 0.24, 0.1], 'legU', mat='red', k=0.06)
mus([KNE + (0.05, 0.0, -0.1), (1.42, 1.95, -1.45), (1.38, 1.45, -2.05), ANK + (0.02, 0.05, 0)], [0.2, 0.24, 0.14, 0.13], 'legL', k=0.08); mus([KNE + (-0.05, 0.05, 0.05), (1.22, 1.85, -1.3), (1.26, 1.4, -1.9), ANK + (-0.02, 0.06, 0.02)], [0.18, 0.2, 0.12, 0.1], 'legL', k=0.07)
s.add(cyl(ANK + (0, 0.3, 0.3), ANK + (0, 0.02, 0.0), 0.17, 0.27, r=0.05, bone='legL', k=0.05, **S), blob(FOO + (0, 0.0, 0.12), (0.28, 0.18, 0.34), bone='foot', k=0.08, **S))


def spike(pts, w, th, upv, bone, mat='spur', n=12, p=1.7, k=0.05): s.add(blade(pts, w, th, upv, n, p, bone=bone, mat=mat, k=k, **S))


# 肩後兩對骨刺：粗黑的根、中段束起、末端張開成刃；肘後的長刺由前臂直接長出來
spike([(0.72, 4.75, -0.05), (1.02, 5.0, -0.75), (1.3, 5.08, -1.3), (1.62, 5.35, -1.85), (2.05, 5.85, -2.5), (2.45, 6.15, -3.2)], [0.3, 0.36, 0.22, 0.3, 0.2, 0.006], [0.3, 0.32, 0.2, 0.15, 0.09, 0.006], (0.5, 1, 0.3), 'chest', n=16)
spike([(0.78, 4.2, -0.35), (1.12, 4.25, -0.95), (1.42, 4.25, -1.4), (1.8, 4.5, -1.85), (2.15, 4.75, -2.4)], [0.22, 0.25, 0.16, 0.18, 0.006], [0.2, 0.22, 0.14, 0.1, 0.006], (0.4, 1, 0.3), 'chest')
spike([(2.02, 1.95, 0.35), (2.2, 2.45, -0.35), (2.36, 2.85, -0.95), (2.6, 3.15, -1.55), (2.95, 3.5, -2.25)], [0.16, 0.34, 0.33, 0.22, 0.006], [0.14, 0.3, 0.24, 0.13, 0.006], (0.9, 0.5, 0.3), 'armL', n=14, k=0.12)
spike([KNE + (0.02, 0.05, 0.08), KNE + (0.05, 0.02, 0.45), KNE + (0.1, 0.18, 0.85)], [0.2, 0.15, 0.005], [0.17, 0.11, 0.005], (1, 0, 0), 'legL', 'claw', 7, 1.8)
spike([ANK + (0, 0.05, -0.05), ANK + (0.03, 0.02, -0.35), ANK + (0.06, 0.2, -0.7)], [0.14, 0.1, 0.005], [0.12, 0.08, 0.005], (1, 0, 0), 'foot', 'claw', 7, 1.8)


# 手指、腳趾：指節一節節拱起，再接往下鉤的長爪
def digit(base, d, L, h, r, bone, claw=0.55):
    b, d = v3(base), v3(d) / np.linalg.norm(d); a, c, e = b + d * L * 0.4 + Y * h, b + d * L * 0.78 + Y * h * 0.55, b + d * L; e[1] = c[1] - 0.04; side = np.cross(Y, d)
    s.add(limb(b, a, r * 1.1, r * 0.82, bone=bone, k=0.05, **S), limb(a, c, r * 0.95, r * 0.72, bone=bone, k=0.02, **S), blob(a + Y * r * 0.15, (r * 1.28, r * 1.2, r * 1.28), bone=bone, k=0.03, **S), blob(c + Y * r * 0.1, (r * 1.08,) * 3, bone=bone, k=0.02, **S))
    t = c + d * claw; t[1] = 0.03; m = (c + t) / 2 + Y * claw * 0.24 + d * claw * 0.08; s.add(blade([c - d * r * 0.3, c + (m - c) * 0.5 + Y * claw * 0.05, m, t], [r * 0.95, r * 0.88, r * 0.62, 0.006], [r * 0.9, r * 0.8, r * 0.5, 0.006], side, 10, 1.9, bone=bone, mat='claw', k=0.015, **S))


s.add(blob(WRI + (-0.03, -0.42, 0.42), (0.34, 0.2, 0.42), (0.45, 0, 0), bone='hand', k=0.12, **S), limb(WRI, WRI + (-0.02, -0.35, 0.32), 0.22, 0.24, bone='hand', k=0.08, **S))
for dx, L in ((-0.36, 1.0), (0.02, 1.16), (0.4, 1.0)): digit((1.92 + dx * 0.6, 0.52, 1.95), (dx * 0.9, 0, 1), L, 0.24, 0.13, 'hand', 0.62)
digit((1.7, 0.55, 1.6), (-1, 0, 0.35), 0.6, 0.12, 0.11, 'hand', 0.5); spike([WRI + (0.2, -0.38, 0.1), WRI + (0.3, -0.62, 0.02), WRI + (0.34, -0.92, 0.1)], [0.1, 0.09, 0.004], [0.09, 0.07, 0.004], (1, 0, 0), 'hand', 'claw', 6, 1.9, 0.02)
for dx, L in ((-0.5, 0.78), (0.02, 0.92), (0.5, 0.8)): digit((1.36 + dx * 0.4, 0.3, -1.6), (dx, 0, 1), L, 0.17, 0.115, 'foot', 0.5)
digit((1.36, 0.3, -2.0), (0.05, 0, -1), 0.45, 0.08, 0.1, 'foot', 0.45)
# ---------------------------------------------------------------- 尾巴：貼著臀往後，再高高揚起，尾端一把長刃
TP = [(0, 3.12, -2.1), (0, 2.95, -2.95), (0, 3.0, -3.8), (0, 3.4, -4.65), (0, 4.15, -5.4), (0, 5.0, -5.95)]; TR = [0.52, 0.42, 0.35, 0.29, 0.23, 0.15]; tb = lambda i: f'tail{min(3, i // 5) + 1}'
p_, tc, tr = chain(TP, TR, 20, tb, k=0.06); s.add(*p_); tt = np.gradient(tc, axis=0); tt /= np.linalg.norm(tt, axis=1, keepdims=True)
s.add(blade([tc[19], tc[20] + (0, 0.35, -0.2), tc[20] + (0, 0.75, -0.65), tc[20] + (0, 0.95, -1.35), tc[20] + (0, 0.85, -2.1)], [0.17, 0.2, 0.2, 0.15, 0.006], [0.14, 0.12, 0.08, 0.05, 0.006], (1, 0, 0), 14, 1.7, bone='tail4', mat='tail', k=0.04))


def shell(c, n, fwd, w, L, th, bone, side=True, k=0.018, mat='red'):
    """蟹鉗般的厚甲塊：圓鼓的背、往 fwd 反方向收成翹起的尖唇，蓋住下一塊的根部。"""
    n = v3(n) / np.linalg.norm(n); f = v3(fwd) - n * (v3(fwd) @ n); f /= np.linalg.norm(f); c = v3(c)
    s.add(blade([c + f * L * 0.62 - n * th * 0.45, c + f * L * 0.3 + n * th * 0.3, c - f * L * 0.1 + n * th * 0.62, c - f * L * 0.48 + n * th * 0.72, c - f * L * 0.95 + n * th * 0.85], [w * 0.5, w * 0.95, w, w * 0.72, w * 0.08], [th * 0.5, th * 0.9, th, th * 0.6, th * 0.1], n, 8, 2.3, bone=bone, mat=mat, k=k, side=side))


# 駝峰：正中一排最大，兩側各兩排交錯、越往下越小；每塊大小、角度都不同
for col, (a, sc, off, n) in enumerate(((0.0, 1.12, 0.0, 6), (0.66, 1.2, 0.5, 6), (1.24, 1.0, 0.0, 5), (1.72, 0.74, 0.5, 4))):
    for j in range(n):
        q = (j + off) / 5.4; u = 1.5 + 58 * min(q, 1.0); i = int(u); y0, z0, rad = ax[i]; n2, t2 = up[i], tg[i]; nn = np.array([np.sin(a), n2[0] * np.cos(a), n2[1] * np.cos(a)]); big = np.interp(rad, [0.34, 0.5, 0.86], [0.21, 0.36, 0.56]) * sc * R.uniform(0.88, 1.12)
        if a > 1.5 and not -0.2 < z0 < 1.9: continue
        shell(np.array([0, y0, z0]) + nn * (rad - 0.02), nn + R.uniform(-0.12, 0.12, 3) * (a > 0), np.array([R.uniform(-0.2, 0.2) * (a > 0), t2[0], t2[1]]) * np.sign(t2[1] if abs(t2[1]) > 1e-6 else 1), big * (0.86 if a == 0 else 0.9), big * 1.35, big * R.uniform(0.66, 0.9), bone_at(z0), side=a > 0)
# 肩甲：一片大蚌殼罩住肩頭，下緣外翻；臀甲
CAP = v3((1.5, 4.12, 0.3)); CR = euler(0.1, 0, -0.55); s.add(blob(CAP, (0.66, 0.46, 0.8), CR, bone='armU', mat='cap', k=0.03, **S), blob(CAP + CR @ v3((0.1, -0.2, 0)), (0.7, 0.17, 0.86), CR, bone='armU', mat='cap', k=0.14, **S), blade([CAP + CR @ v3(c) for c in ((-0.35, 0.36, 0.1), (0.1, 0.47, 0.05), (0.5, 0.26, 0.0), (0.74, -0.12, -0.02), (0.8, -0.42, -0.02))], [0.1, 0.17, 0.2, 0.17, 0.02], [0.06, 0.08, 0.09, 0.08, 0.02], CR @ v3((0.7, 1, 0)), 8, 1.5, bone='armU', mat='cap', k=0.12, **S))
for x, y, z, w in ((0.0, 3.72, -1.6, 0.27), (0.42, 3.55, -1.75, 0.27), (0.0, 3.68, -2.05, 0.26), (0.62, 3.2, -2.15, 0.25), (0.35, 3.45, -2.3, 0.24)): shell((x, y, z), (x * 1.3, 1, -0.2), (0, 0.1, 1), w, w * 1.4, w * 0.6, 'hips', side=x > 0)
for i in range(20):   # 尾巴兩排珠狀節甲
    r = tr[i]; nz = np.cross(tt[i], (1, 0, 0)); nz *= np.sign(nz[1] if abs(nz[1]) > 0.2 else -nz[2])
    for a in (0.42, 1.2): nn = np.array([np.sin(a), 0, 0]) + np.cos(a) * nz; w = r * (0.5 if a < 1 else 0.42); shell(tc[i] + nn * r * 0.9, nn, -tt[i], w, max(0.13, w * 1.25), w * 0.75, tb(i), k=0.015)
# 腹側的肋狀皺板：從胸口的龍骨往兩側斜上
for i in range(1, 9): z = 1.75 - i * 0.3; yb = 3.05 - 0.42 * np.sin(np.clip((1.9 - z) / 2.6, 0, 1) * np.pi) + 0.16 * (z < 0) * -z; w = 0.62 if i < 6 else 0.42; s.add(blade([(0, yb + 0.06, z + 0.12), (w * 0.45, yb + 0.16, z + 0.02), (w * 0.95, yb + 0.5, z - 0.14), (w * 1.18, yb + 0.9, z - 0.22)], [0.12, 0.13, 0.11, 0.03], [0.07, 0.075, 0.06, 0.02], (0.4, -1, 0.1), 8, 2.0, bone='chest' if z > -0.3 else 'spine', mat='belly', k=0.04, **S))

# ---------------------------------------------------------------- 頭：另外一件，格子細一倍。先照「頭朝 +z」做，再低頭
P0 = np.array([0, 3.98, 3.02]); PITCH = 0.1; HR = euler(PITCH, 0, 0); K = 1.22
g = Sculpt(); at = lambda *q: P0 + HR @ (np.array(q, float) * K); dr = lambda *q: HR @ np.array(q, float); HS = dict(bone='head', **S)
hb = lambda c, r, rot=(0, 0, 0), **kw: blob(at(*c), np.array(r) * K, HR @ euler(*rot), **kw); hl = lambda a, b, r1, r2, **kw: limb(at(*a), at(*b), r1 * K, r2 * K, **kw); ht = lambda pts, r, n=8, **kw: tube([at(*q) for q in pts], np.array(r) * K, n, **kw)
hs = lambda pts, w, th, u, n=8, p=1.35, **kw: blade([at(*q) for q in pts], np.array(w) * K, np.array(th) * K, dr(*u), n, p, **kw)
g.add(
    hl((0, 0.05, -0.6), (0, 0.02, 0.0), 0.33, 0.29, bone='neck', k=0.12), hb((0, 0.04, -0.02), (0.32, 0.25, 0.4), bone='head', k=0.12), hb((0.19, -0.04, 0.12), (0.18, 0.18, 0.3), bone='head', k=0.08, **S),
    hl((0, 0.02, 0.3), (0, -0.04, 0.8), 0.19, 0.12, bone='head', mat='red', k=0.1), hl((0.1, -0.05, 0.3), (0.075, -0.1, 0.8), 0.12, 0.085, bone='head', mat='red', k=0.05, **S),
    ht([(0, 0.0, 0.74), (0, 0.02, 0.92), (0, -0.05, 1.06), (0, -0.2, 1.1)], [0.125, 0.115, 0.08, 0.004], 9, bone='head', mat='red', k=0.05),   # 上喙往下鉤
    hs([(0, 0.27, -0.12), (0, 0.24, 0.26), (0, 0.16, 0.58), (0, 0.13, 0.84), (0, 0.03, 1.0)], [0.1, 0.085, 0.06, 0.05, 0.01], [0.08, 0.06, 0.06, 0.05, 0.01], (0, 1, 0), 10, bone='head', mat='red', k=0.03),
    # 眉骨：內低外高、往後挑成尖角
    hs([(0.07, 0.075, 0.64), (0.17, 0.15, 0.47), (0.3, 0.245, 0.24), (0.42, 0.33, -0.06), (0.54, 0.4, -0.36)], [0.035, 0.075, 0.1, 0.075, 0.004], [0.04, 0.062, 0.075, 0.05, 0.004], (0.3, 1, 0.2), 11, bone='head', mat='red', k=0.02, **S),
    hb((0.205, 0.07, 0.41), (0.075, 0.05, 0.14), (0.35, 0.42, 0.0), op='sub', k=0.03, **S), hb((0.187, 0.07, 0.415), (0.05, 0.03, 0.105), (0.38, 0.42, 0.0), bone='head', mat='eye', k=0.002, **S),
    hs([(0.12, -0.02, 0.6), (0.25, -0.02, 0.38), (0.36, 0.04, 0.1), (0.5, 0.06, -0.22)], [0.03, 0.05, 0.06, 0.004], [0.03, 0.045, 0.045, 0.004], (0.6, 1, 0), 9, bone='head', mat='red', k=0.02, **S),   # 顴骨稜
    hb((0.055, 0.035, 0.92), (0.02, 0.018, 0.05), (0.3, 0.5, 0), op='sub', k=0.015, **S),
    # 下顎：張開，下巴一根大尖刺往前下方，顎緣一排倒刺
    hl((0.2, -0.2, 0.02), (0.13, -0.33, 0.45), 0.13, 0.095, bone='jaw', mat='red', k=0.08, **S), hl((0.09, -0.35, 0.4), (0.045, -0.42, 0.78), 0.1, 0.075, bone='jaw', mat='red', k=0.05, **S), hb((0, -0.32, 0.4), (0.12, 0.05, 0.42), (0.16, 0, 0), bone='jaw', mat='gum', k=0.04),
    hs([(0, -0.4, 0.66), (0, -0.58, 0.84), (0, -0.84, 0.98), (0, -1.05, 1.02)], [0.09, 0.11, 0.075, 0.004], [0.08, 0.075, 0.04, 0.004], (0, 0.3, 1), 8, bone='jaw', mat='red', k=0.03),
    hb((0, -0.12, 0.42), (0.13, 0.05, 0.4), (0.1, 0, 0), bone='head', mat='gum', k=0.03),
)
for z, L in ((0.52, 0.24), (0.32, 0.3), (0.1, 0.34), (-0.12, 0.3)): x = 0.13 + 0.16 * (0.6 - z); g.add(hs([(x, -0.36 + 0.12 * (0.5 - z), z), (x + 0.07, -0.44 + 0.12 * (0.5 - z), z - 0.02), (x + 0.12, -0.42 + 0.12 * (0.5 - z) - L * 0.55, z - L * 0.3)], [0.06, 0.05, 0.004], [0.045, 0.035, 0.004], (1, 0.3, 0), 6, bone='jaw', mat='red', k=0.02, **S))
for x, y, z, L in ((0.33, -0.02, 0.1, 0.34), (0.3, 0.12, -0.2, 0.3), (0.34, -0.16, -0.14, 0.34)): g.add(hs([(x, y, z), (x + 0.1, y - 0.02, z - 0.12), (x + 0.17, y + 0.02, z - L)], [0.075, 0.065, 0.004], [0.05, 0.04, 0.004], (0.6, 0.8, 0), 6, bone='head', mat='red', k=0.02, **S))     # 頰側往後的甲刺
for i in range(6):   # 上下兩排尖牙
    f = i / 5; z = 0.36 + 0.55 * f; x = 0.185 - 0.115 * f; L = (0.12, 0.09, 0.14, 0.1, 0.17, 0.15)[i]; g.add(hs([(x, -0.11 - 0.02 * f, z), (x * 1.04, -0.14 - L * 0.6, z + 0.012), (x * 0.98, -0.13 - L, z + 0.03)], [0.026, 0.02, 0.003], [0.024, 0.017, 0.003], (0, 0, 1), 4, 2.0, bone='head', mat='tooth', k=0.006, **S))
    z -= 0.09; yj = -0.29 - 0.09 * f; g.add(hs([(x * 0.86, yj - 0.02, z), (x * 0.94, yj + L * 0.4, z + 0.02), (x * 0.98, yj + L * 1.05, z + 0.04)], [0.026, 0.02, 0.003], [0.024, 0.017, 0.003], (0, 0, 1), 4, 2.0, bone='jaw', mat='tooth', k=0.006, **S))
# 大角：後腦長出，根部最粗，往上往外拱過頭頂、往前伸，尖端再往外上挑成細長的象牙尖
HORN = [(0.2, 0.12, -0.12), (0.42, 0.5, -0.27), (0.64, 0.86, -0.16), (0.82, 1.05, 0.2), (0.95, 1.0, 0.65), (1.04, 0.84, 1.1), (1.13, 0.72, 1.52), (1.28, 0.78, 1.96), (1.5, 1.06, 2.38)]; HW = [0.2, 0.225, 0.23, 0.222, 0.2, 0.165, 0.115, 0.065, 0.004]
g.add(ht(HORN, HW, 36, bone='head', mat='horn', k=0.03, **S)); HC = catmull([at(*q) for q in HORN], 240); HT = np.gradient(HC, axis=0); HT /= np.linalg.norm(HT, axis=1, keepdims=True)
HO = dr(0.12, 0.8, -0.6) * np.ones((241, 1)); HO -= (HO * HT).sum(1, keepdims=True) * HT; HO /= np.linalg.norm(HO, axis=1, keepdims=True); HB = np.cross(HT, HO); HWR = np.interp(np.linspace(0, 1, 241), np.linspace(0, 1, 9), HW) * K      # 外側（稜脊）的方向、橫向、半徑
for i in range(26): u = 12 + i * 6.4; j = int(u); r = HWR[j]; c = HC[j] + HO[j] * r * 0.93; g.add(blade([c - HT[j] * r * 0.42, c + HO[j] * r * 0.1, c + HT[j] * r * 0.4 + HO[j] * r * 0.16], [r * 0.34, r * 0.42, r * 0.3], [r * 0.16, r * 0.24, r * 0.1], HO[j], 4, 2.0, bone='head', mat='keel', k=0.012, **S))      # 稜脊：一節疊一節


def horn_uv(V):
    """角的表面座標：沿長度 0～1、離稜脊的角度（1＝稜脊、-1＝內側）、橫向。"""
    from scipy.spatial import cKDTree
    P = V * (np.sign(V[:, :1]) * (1, 0, 0) + (0, 1, 1)); j = cKDTree(HC).query(P)[1]; d = P - HC[j]; d = d - (d * HT[j]).sum(1, keepdims=True) * HT[j]; d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6); t = j / 240 + ((P - HC[j]) * HT[j]).sum(1) / np.linalg.norm(np.diff(HC, axis=0), axis=1).sum(); return t, (d * HO[j]).sum(1), (d * HB[j]).sum(1)


def plates(V):
    """內側的角質節片：回傳 (沿長度, 節縫 0～1, 節片區 0～1, 縱向分界)。"""
    t, c, b = horn_uv(V); q = t * (17 + 11 * t) + 0.16 * np.sin(b * 3) + 0.16 * noise(V * 3.5); e = np.abs(q % 1.0 - 0.5) * 2; ln = smooth(0.12, 0.03, np.abs(c - 0.42 + 0.06 * noise(V * 4))); zone = smooth(0.5, 0.36, c) * smooth(0.78, 0.66, t); return t, smooth(0.8, 0.97, e) * smooth(-1.0, 0.1, c + 0.3 * noise(V * 5)), zone, ln * smooth(0.8, 0.68, t)


_s = s; s = g     # shell() 往 g 加
for i in range(5): a = i * 0.42; shell(at(np.sin(a) * 0.29, 0.03 + np.cos(a) * 0.25, -0.3), dr(np.sin(a), np.cos(a), 0), dr(0, 0.1, 1), 0.15 * K, 0.24 * K, 0.085 * K, 'neck' if i else 'head', side=i > 0)
s = _s

JO = at(0, -0.17, 0.02); JR = euler(0.24, 0, 0)      # 嘴張開：下顎整組繞關節往下轉
for p in g.prims:
    if p.bone != 'jaw': continue
    c = np.array([[x, y, z] for x in (p.lo[0], p.hi[0]) for y in (p.lo[1], p.hi[1]) for z in (p.lo[2], p.hi[2])]); c = (c - JO) @ JR.T + JO; p.lo, p.hi = c.min(0), c.max(0)
    p.f = (lambda f: lambda X, Y_, Z_: f(X, *(lambda y, z: (JR[1, 1] * y + JR[2, 1] * z + JO[1], JR[1, 2] * y + JR[2, 2] * z + JO[2]))(Y_ - JO[1], Z_ - JO[2])))(p.f)
PIECES = [(s, 1), (g, 0.5)]
PR = ('armU', 'armL', 'legU', 'legL')
BONES = [('root', None, (0, 0, 0)), ('hips', 'root', (0, 3.1, -1.7)), ('spine', 'hips', (0, 3.4, -1.0)), ('chest', 'spine', (0, 3.8, -0.2)), ('neck', 'chest', (0, 3.9, 1.75)), ('head', 'neck', tuple(at(0, 0, -0.35))), ('jaw', 'head', tuple(at(0, -0.17, 0.02)))]
BONES += pair('armU', 'chest', SHO) + pair('armL', 'armU', ELB, PR) + pair('hand', 'armL', WRI, PR)
BONES += pair('legU', 'hips', HIP) + pair('legL', 'legU', KNE, PR) + pair('foot', 'legL', ANK, PR)
BONES += [(f'tail{i + 1}', f'tail{i}' if i else 'hips', tuple(tc[i * 5])) for i in range(4)]
BONES = [(a, b, tuple(float(x) for x in c)) for a, b, c in BONES]; NAMES = [b[0] for b in BONES]
GET = lambda f: (lambda k: f.get(k, 0 * f['T']))
# 纖維的走向：四肢、軀幹、骨刺、頭各一條中線
FLOW = [([SHO, (SHO + ELB) / 2, ELB], (0, 0, 1)), ([ELB, (ELB + WRI) / 2, WRI], (0, 1, 1)), ([WRI, WRI + (0, -0.45, 0.6), WRI + (0, -0.5, 1.9)], (0, 1, 0)), ([HIP, (HIP + KNE) / 2, KNE], (0, 1, 1)), ([KNE, (KNE + ANK) / 2, ANK], (0, 1, 0)), ([ANK, FOO, FOO + (0, -0.05, 1.3)], (0, 1, 1))]
FLOW += [([(0, a, b) for a, b, _ in AX[::-1]], (0, 1, 0)), ([tuple(c) for c in tc[::4]], (0, 1, 0)), ([at(0, 0, -0.6), at(0, 0, 0.2), at(0, -0.05, 1.1)], (0, 1, 0))]


def push(head):
    q = 2.0 if head else 1.0
    def go(k):
        V, T, m = k.V, k.T, k.g; w = warp(V, 0.05 / q, 2.5 * q); red, skin = m('red'), m('skin') + 0.8 * m('belly'); big, fine, gr = fibers(V, FLOW, q)
        ids = cells(w * (1, 1.1, 1), 0.2 / q, 9, ids=True)[3]; k.V = facet(V, k.N, ids, red * (0.3 if not head else 0.25)); k.N = normals(k.V, k.F)       # 甲塊表面削出不規則的稜面
        k.push((skin * (0.034 * big + 0.016 * fine - 0.036 * gr) + red * (0.012 * noise(w * 4 * q) + 0.005 * noise(V * 11 * q)) + m('cap') * (0.012 * big) + m('spur') * (0.012 * noise(V * (5, 5, 3)) + 0.006 * np.sin(T * 60) * smooth(0.35, 0.6, T) * smooth(1.0, 0.85, T)) + (m('horn') * (lambda P: 0.03 * P[2] * (0.45 - P[1]) - 0.018 * P[3])(plates(V)) if head else 0) + m('keel') * 0.01 * noise(V * 14)) / q)
    return go


def look(head):
    q = 2.0 if head else 1.0
    def go(V, N, f):
        m = GET(f); T, cv = f['T'], np.clip(f['cv'], -1, 1); skin, red, cap, belly, spur, tail, horn, keel, claw, tooth = (m(k) for k in ('skin', 'red', 'cap', 'belly', 'spur', 'tail', 'horn', 'keel', 'claw', 'tooth')); hu, seam, zone, ln = plates(V) if head else (0 * T,) * 4; w = warp(V, 0.05 / q, 2.5 * q); w2 = warp(V, 0.02 / q, 9 * q)
        mid, fin, grit = fbm(V * 2.6 * q, 3), fbm(V * 24 * q, 3), noise(V * 75 * q); big, fib, gr = fibers(V, FLOW, q); hair = noise(np.column_stack([fib * 9, big * 14, (V[:, 0] + V[:, 1] + V[:, 2]) * 3 * q]))
        # 甲：木紋般的同心刻紋、細裂縫
        k1, k2 = crease(w * 3.0 * q + 40, 0.04), crease(w2 * 7 * q + 60, 0.07); swirl = np.sin(noise(w * (1.2, 2.6, 0.9) * q + 5) * 15 + 3.5 * noise(w2 * 2.4 * q)) * (0.35 + 0.65 * smooth(-0.3, 0.3, noise(V * 2.3 + 8))); sl = smooth(-0.55, -0.95, swirl)
        lam = noise(np.column_stack([T * 260, V[:, 0] * 3, V[:, 2] * 3])); grain_ = noise(w2 * (38, 6, 38) * q)
        body = skin + belly; limb_ = 0 * T if head else smooth(1.1, 1.5, np.abs(V[:, 0])); low = 0 * T if head else smooth(3.2, 1.6, V[:, 1]) * limb_
        h = body * (0.011 * fib + 0.005 * hair - 0.016 * gr + 0.0018 * grit) + (red + cap) * (0.004 * fin - 0.012 * k1 - 0.007 * k2 - 0.006 * sl + 0.0015 * grit) + (spur + tail) * (0.007 * grain_ + 0.004 * lam) + horn * (0.0035 * grain_ + 0.002 * lam - 0.012 * seam * zone - 0.008 * ln) + keel * 0.006 * grain_ + claw * 0.002 * grain_
        # 皮：深褐近黑的稜、橘紅的溝，溝裡最深處透亮；手臂偏灰紫
        t = 0.36 + 0.3 * big + 0.36 * fib + 0.14 * hair + 0.18 * mid + 0.3 * cv; c_skin = mix(ramp(t, 0x120908, 0x34180f, 0x6e3820, 0xb87848), ramp(t, 0x0e0a0c, 0x2a1d1e, 0x54403a, 0x947668), (np.clip(0.55 * limb_ + 0.3 * low, 0, 1))[:, None])
        glow_ = gr * smooth(0.0, 0.45, noise(V * 0.9 * q + 17) + 0.1 - 0.12 * limb_); c_skin = mix(c_skin * (1 - 0.72 * gr)[:, None], ramp(0.5 + 0.5 * fib, 0x7a2408, 0xe0701c), (glow_ * (0.7 - 0.38 * limb_))[:, None]); c_skin = mix(c_skin, ramp(0.42 + 0.35 * fib + 0.4 * cv + 0.2 * mid, 0x2a0f08, 0x7a3a18, 0xc88444, 0xf0c078), (belly * 0.8)[:, None])
        # 前臂、上臂一排排淡橘的斑點
        P = np.abs(V[:, :1]) * (1, 0, 0) + V * (0, 1, 1); spot = 0 * T
        for A, B, o, n_ in (((2.42, 2.35, -0.05), (2.12, 1.25, 1.02), 0.0, 9), ((2.02, 2.72, 0.3), (1.98, 1.3, 1.2), 0.0, 10), ((1.72, 3.75, 0.72), (1.98, 2.95, 0.18), 0.0, 6)):
            if head: break
            A, B = v3(A), v3(B); L = np.linalg.norm(B - A); d = (B - A) / L; al = np.clip((P - A) @ d, 0, L); cn = np.round(al / L * n_) / n_ * L; c = np.linalg.norm(P - (A + d * cn[:, None]), axis=1) + 0.03 * noise(V * 9); spot = np.maximum(spot, smooth(0.085, 0.045, np.where(c < 0.3, np.sqrt(np.maximum(c * c - np.clip(np.linalg.norm(P - (A + d * al[:, None]), axis=1), 0, 0.2) ** 2 * 0.6, 0)), 9)))
        spot = spot * skin; c_skin = mix(c_skin, ramp(0.55 + 0.3 * fin + 0.3 * grit, 0xa85420, 0xe8a858, 0xffdca0), (spot * 0.75)[:, None])
        # 甲：暗紅到黑，稜邊磨出橘紅；甲塊根部偏黑
        c_red = ramp(0.36 + 0.26 * mid + 0.44 * cv + 0.1 * fin - 0.1 * T + 0.08 * swirl, 0x120304, 0x480c0c, 0x8e1e16, 0xc84a2c, 0xf09a66) * (1 - 0.72 * k1 - 0.42 * k2 - 0.25 * sl)[:, None]
        c_cap = ramp(0.44 + 0.16 * swirl + 0.26 * mid + 0.34 * cv, 0x1c0505, 0x6a130e, 0xa82a18, 0xe07a34, 0xf6c070) * (1 - 0.5 * k2 - 0.45 * sl)[:, None]
        c_spur = ramp(T + 0.08 * mid + 0.1 * grain_ + 0.03 * lam, 0x0f0d10, 0x1a1416, 0x2e1a14, 0x6e3818, 0xb8742c, 0xf6e2a8) * (1 - 0.35 * (grain_ < -0.25))[:, None]; body_ = ramp(0.1 + 0.95 * hu + 0.12 * grain_ + 0.05 * lam, 0x160907, 0x2c100a, 0x4a1c0e, 0x8a4418, 0xd89a44, 0xf8e8b0, 0xfffbe8)
        inner = ramp(0.02 + 0.98 * hu + 0.18 * fin + 0.16 * grain_ + 0.1 * (1 - seam), 0x1c0a07, 0x4a190c, 0x8e3e14, 0xc8742c, 0xeeb860, 0xfff0c0) * (1 - 0.7 * seam)[:, None]; c_horn = mix(body_, inner, (zone * 0.95)[:, None]) * (1 - 0.6 * ln)[:, None]; c_keel = ramp(0.3 + 0.25 * mid + 0.5 * cv + 0.3 * smooth(0.55, 0.85, hu), 0x0c0605, 0x24100c, 0x4c2618, 0x8a5a38)
        col = c_skin * body[:, None] + c_red * red[:, None] + c_cap * cap[:, None] + c_spur * spur[:, None] + ramp(0.3 + 0.7 * T + 0.14 * grain_, 0x6a2410, 0xb8561c, 0xe8963a, 0xffd078) * tail[:, None] + c_horn * horn[:, None] + c_keel * keel[:, None] + ramp(T * 1.05 + 0.1 * grain_, 0x4a2014, 0xb06a2c, 0xecc878, 0xfdf4d0) * claw[:, None] + ramp(T + 0.1 * grain_, 0xb88a50, 0xf0deb0, 0xfff8e4) * tooth[:, None] + ramp(0.5 + fin, 0x2c0706, 0x7a1a14) * m('gum')[:, None] + rgb(0xffb020) * m('eye')[:, None]
        col = np.clip(col * (1 + 0.55 * np.clip(cv, 0, 1) - 0.8 * np.clip(-cv, 0, 1))[:, None], 0, 1)
        ember = np.clip(-cv - 0.25, 0, 1) * red * smooth(0.0, 0.5, noise(V * 0.9 * q + 11) + 0.1)   # 甲縫裡透出餘燼
        emi = rgb(0xff5a14) * (ember * 0.16 + glow_ * body * 0.1 + spot * 0.05)[:, None] + mix(rgb(0xff7a08), rgb(0xffe88a), smooth(0.35, 0.95, m('eye'))[:, None]) * (m('eye') * 0.8)[:, None] + rgb(0xff3a10) * (m('gum') * 0.04)[:, None]
        rough = 0.5 * body + 0.4 * red + 0.36 * cap + 0.42 * (spur + tail) + 0.4 * (horn + keel) + 0.28 * (claw + tooth) + 0.3 * m('eye') + 0.35 * m('gum') + 0.1 * fin + 0.25 * gr * body + 0.25 * k1 * red - 0.1 * np.clip(cv, 0, 1); return col, np.clip(rough, 0.2, 1), 0 * T, emi, h
    return go


def surface(h):
    return [part(s, h, NAMES, push(False), look(False), 22000, 0.07, sharp=('skin',), gain=0.9, limit=0.035, soft=0.02), part(g, h * 0.42, NAMES, push(True), look(True), 11000, 0.03, lambda c: np.full(len(c), 1.45), sharp=None, soft=0.012, bone_soft=0.04)]
