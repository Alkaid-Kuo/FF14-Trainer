"""迦樓羅：冷豔高傲的風之女王。照原圖的比例塑形：十一頭身，腿佔六成；膝下是鳥類細長的脛與跗骨，上半截披著層層尖羽、
外側一排往上勾的綠刃，足尖收成一束鷹爪；手是四根長爪。臉是跟身體同一套白羽甲的雕刻面孔。
翅膀往兩側水平展開（青銅底、淡綠尖），翼腕有鷹嘴形的骨節，前緣一根鐮刀主羽；豎琴形的長羽冠與兩側垂羽。羽毛是一根根的卡片（plume.py）。"""
import numpy as np
from sculpt import *

H = 0.0145; VIEW = ((0, 3.2, 0), 14)
S = dict(side=True); s = Sculpt(); V = v3; F3 = np.float32; lerp = lambda a, b, t: a + (b - a) * t
HIP, KNE, HOC, TOE = V((0.2, 3.16, 0.0)), V((0.42, 2.3, 0.12)), V((0.6, 0.98, -0.2)), V((0.66, 0.36, 0.0)); SHO, ELB, WRI = V((0.4, 4.27, -0.02)), V((0.8, 3.7, -0.08)), V((1.14, 3.12, 0.08)); HEAD = V((0, 4.76, 0.05))
bl = lambda pts, w, th, up, bone, mat='dark', n=8, p=1.3, k=0.012, **q: s.add(blade(pts, w, th, up, n, p, bone=bone, mat=mat, k=k, **{**S, **q})); mus = lambda pts, r, bone, k=0.04, n=8, **q: s.add(tube(pts, r, n, bone=bone, k=k, **{**S, **q}))
# ---------------------------------------------------------------- 身體：修長、細腰，肌肉只露一點線條
s.add(
    blob((0, 4.04, 0.0), (0.315, 0.33, 0.21), bone='chest', k=0.12), blob((0, 4.24, -0.03), (0.37, 0.14, 0.16), bone='chest', k=0.12), limb((0, 3.86, 0.0), (0, 3.52, 0.01), 0.21, 0.155, bone='spine', k=0.1, flat=((0, 0, 1), 0.85)), limb((0, 3.52, 0.01), (0, 3.3, 0), 0.155, 0.24, bone='spine', k=0.12, flat=((0, 0, 1), 0.82)), blob((0, 3.2, -0.01), (0.325, 0.23, 0.225), bone='hips', k=0.12), blob((0.14, 3.08, -0.11), (0.165, 0.18, 0.15), bone='hips', k=0.08, **S),
    blob((0, 4.05, 0.1), (0.265, 0.165, 0.155), (0.12, 0, 0), bone='chest', mat='white', k=0.12),        # 一整片連續的護胸，羽甲長在上面
    limb((0, 4.28, -0.04), (0, 4.62, 0.0), 0.105, 0.085, bone='neck', k=0.08), limb((0.06, 4.42, -0.05), (0.34, 4.31, -0.04), 0.075, 0.085, bone='chest', k=0.08, **S), blob(SHO + (0.01, 0, 0), (0.12, 0.125, 0.12), bone='armU', k=0.07, **S),
    limb(SHO, ELB, 0.093, 0.072, bone='armU', k=0.05, **S), tube([ELB, lerp(ELB, WRI, 0.3) + (0.02, 0, 0), WRI], [0.08, 0.1, 0.06], 8, bone='armL', k=0.04, **S),
    limb(HIP, KNE, 0.195, 0.13, bone='legU', k=0.08, **S), tube([KNE, (0.48, 1.95, 0.02), (0.55, 1.42, -0.13), HOC], [0.15, 0.165, 0.1, 0.078], 10, bone='legL', k=0.06, **S), limb(HOC, TOE, 0.07, 0.062, bone='foot', k=0.04, **S), blob(HOC + (0, 0, -0.02), (0.085, 0.12, 0.105), bone='foot', k=0.05, **S),
)
mus([(0.32, 3.1, 0.06), (0.42, 2.75, 0.1), (0.45, 2.4, 0.14)], [0.08, 0.12, 0.06], 'legU'); mus([(0.13, 3.02, 0.08), (0.27, 2.7, 0.14), (0.37, 2.38, 0.17)], [0.08, 0.11, 0.05], 'legU'); mus([SHO + (0.05, 0.02, 0.05), lerp(SHO, ELB, 0.5) + (0.02, 0, 0.05), ELB + (0, 0.05, 0.03)], [0.06, 0.06, 0.03], 'armU'); mus([(0.36, 4.12, -0.1), (0.3, 3.85, -0.1), (0.17, 3.55, -0.1)], [0.05, 0.075, 0.04], 'chest')
CORE = Sculpt().add(*s.prims)


def on(P, lift=0.0):
    """把點貼到身體表面，再抬高 lift；回傳 (點, 法線)。"""
    P = np.atleast_2d(np.asarray(P, float)).copy(); e = 0.01
    def grad(Q): g_ = np.stack([CORE.dist((Q + u).astype(F3)) - CORE.dist((Q - u).astype(F3)) for u in np.eye(3) * e], 1).astype(float); return g_ / np.maximum(np.linalg.norm(g_, axis=1, keepdims=True), 1e-6)
    for _ in range(6): P -= grad(P) * CORE.dist(P.astype(F3))[:, None]
    n = grad(P); return P + n * np.broadcast_to(np.asarray(lift, float), (len(P),))[:, None], n


def leaf(P, w, bone, mat='white', th=0.018, lift=(0.0, 0.014, 0.022), flare=(0, 0, 0), k=0.006, **q):
    """貼著身體曲面的羽甲片：根部埋進身體、尖端微微翹起。"""
    c, n = on(catmull(P, 4), np.interp(np.linspace(0, 1, 5), np.linspace(0, 1, len(lift)), lift)); c = c + np.linspace(0, 1, 5)[:, None] ** 2 * V(flare); bl(c, [w * 0.7, w, w * 0.92, w * 0.6, 0.003], [th * 0.6, th, th, th * 0.7, 0.003], n.mean(0), bone, mat, 8, 1.35, k, **q)


tp = lambda a, y, r=0.3: V((np.sin(a) * r, y, np.cos(a) * r))
def ring(a, b, t, ang, r=0.2): d = (b - a) / np.linalg.norm(b - a); x = np.cross(d, (0, 0, 1.0)); x /= np.linalg.norm(x); z = np.cross(x, d); x = -x if x[0] < 0 else x; return lerp(a, b, t) + (x * np.sin(ang) + z * np.cos(ang)) * r     # 肢段外圍的點：ang 0＝正面、+90 度＝外側
# 胸口正中的尖甲、腰側往前下方收的肋甲、正中一條脊甲收到胯下、背甲
bl([on((0, y, 0.4), l)[0][0] for y, l in ((4.2, 0.0), (4.05, 0.018), (3.88, 0.028), (3.68, 0.018))], [0.025, 0.05, 0.045, 0.004], [0.015, 0.028, 0.028, 0.004], (0, 0, 1), 'chest', 'olive', side=False)
for i in range(6): y = 3.76 - i * 0.095; leaf([tp(2.0, y + 0.07), tp(1.3, y + 0.03), tp(0.7, y - 0.05), tp(0.24, y - 0.15)], 0.046 - 0.002 * i, 'spine' if i < 4 else 'hips', 'white' if i % 2 == 0 else 'olive', lift=(0.0, 0.016, 0.022, 0.016), th=0.017)
for i in range(6): y = 3.66 - i * 0.105; bl([on((0, y, 0.4), 0.006)[0][0], on((0, y - 0.08, 0.4), 0.024)[0][0], on((0, y - 0.17, 0.4), 0.026)[0][0]], [0.045, 0.058 - 0.004 * i, 0.003], [0.014, 0.022, 0.003], (0, 0.2, 1), 'spine' if i < 3 else 'hips', 'olive', side=False)
for i in range(5): y = 4.1 - i * 0.19; leaf([tp(3.0, y), tp(2.72, y - 0.1), tp(2.5, y - 0.24)], 0.06, 'chest' if y > 3.85 else 'spine', 'olive')
for i in range(5): a = lerp(0.9, 2.6, i / 4); leaf([tp(a, 3.36), tp(a, 3.24), tp(a - 0.12, 3.06)], 0.07, 'hips', 'olive', lift=(0.0, 0.02, 0.035))
# 膝上：青銅色的甲片往下疊到膝
for r_ in range(3):
    for i in range(6): a = lerp(-1.7, 2.6, (i + 0.5 * (r_ % 2)) / 5.5); t = 0.45 + r_ * 0.15; leaf([ring(HIP, KNE, t, a), ring(HIP, KNE, t + 0.13, a), ring(HIP, KNE, t + 0.3, a)], 0.06, 'legU', 'olive', lift=(0.0, 0.016, 0.026), th=0.016)
# 膝下：一層層往下的尖羽，膝蓋最蓬、往下收成細脛；越往下越黑
SH = catmull([KNE + (0, 0.12, 0), KNE, (0.48, 1.95, 0.02), (0.55, 1.42, -0.13), HOC], 40)
def shin(t, ang, r): i = int(np.clip(t, 0, 1) * 39); d = SH[i + 1] - SH[i]; d /= np.linalg.norm(d); x = np.cross(d, (0, 0, 1.0)); x /= np.linalg.norm(x); x = x if x[0] > 0 else -x; z = np.cross(x, d); z = z if z[2] > 0 else -z; return SH[i] + d * min(t, 0) * 1.75 + (x * np.sin(ang) + z * np.cos(ang)) * r, x * np.sin(ang) + z * np.cos(ang)
def plate_(t, a, r0, L, w, fl, mat='plume', up=1, th=0.026):   # 貼著小腿的寬羽甲：中段拱起、尖端翹離腿面
    p0, nn = shin(t, a, r0 * 0.75); p1, _ = shin(t + 0.3 * L * up, a, r0 + 0.02); p2, _ = shin(t + 0.68 * L * up, a, r0 * 0.96 + 0.02 + fl * 0.3); p3, _ = shin(t + L * up, a, r0 * 0.86 + fl); bl([p0, p1, p2, p3], [w * 0.7, w, w * 0.72, 0.003], [th * 0.7, th, th * 0.7, 0.003], nn, 'legL', mat, 12, 1.25, 0.008)
R0 = lambda t: float(np.interp(t, (0, 0.12, 0.3, 0.5, 0.7, 1.0), (0.17, 0.2, 0.19, 0.135, 0.1, 0.085)))
for r_ in range(7):
    t = 0.06 + r_ * 0.105; n_ = (6, 6, 6, 6, 5, 5, 4)[r_]; big = lerp(1.0, 0.55, r_ / 6)
    for i in range(n_): a = -np.pi + (i + 0.5 * (r_ % 2)) / n_ * 2 * np.pi; back = np.cos(a) < -0.3; plate_(t, a, R0(t), 0.27 - 0.012 * r_ + 0.05 * back, 2.7 * R0(t) / n_ * 1.25, (0.05 + 0.07 * back + 0.035 * abs(np.sin(a))) * big)
for a, L, w, fl in ((0.15, 0.27, 0.15, 0.07), (1.15, 0.33, 0.13, 0.13), (-0.95, 0.24, 0.12, 0.08)): plate_(0.17, a, 0.195, L, w, fl, up=-1, th=0.034)       # 膝甲：正面一片寬的，內外側各一片往外翹
# 小腿外側一排往外、往上勾的綠刃：由上往下越來越小
for i, L in enumerate((0.5, 0.54, 0.5, 0.42, 0.32)): q, nn = shin(0.16 + i * 0.125, 1.7, R0(0.16 + i * 0.125)); bl([q - nn * 0.06, q + nn * 0.3 * L + (0, -0.08 * L, 0), q + nn * 0.62 * L + (0, 0.08 * L, -0.02), q + nn * 0.86 * L + (0, 0.42 * L, -0.03), q + nn * 0.9 * L + (0, 0.88 * L, -0.03)], [0.06, 0.09 * L + 0.03, 0.08 * L + 0.02, 0.05 * L + 0.006, 0.003], [0.04, 0.036, 0.028, 0.016, 0.003], (0, 0, 1), 'legL', 'green', 14, 1.25, 0.02)
# 跗關節的骨刺、跗骨上的節甲、收成一束的鷹爪
bl([HOC + (0, 0.02, -0.05), HOC + (0, 0.12, -0.15), HOC + (0, 0.34, -0.2)], [0.045, 0.04, 0.003], [0.045, 0.032, 0.003], (1, 0, 0), 'foot', 'dark'); bl([HOC + (0.03, 0.12, 0.06), HOC + (0.05, -0.02, 0.08), HOC + (0.05, -0.26, 0.09)], [0.05, 0.07, 0.003], [0.03, 0.03, 0.003], (0.3, 0, 1), 'foot', 'dark')
for i in range(5): t = 0.22 + i * 0.16; q = lerp(HOC, TOE, t); s.add(limb(q + (0, 0.02, 0.022), q + (0, -0.035, 0.034), 0.064, 0.056, bone='foot', mat='dark', k=0.008, **S))
for a, L, w in ((-0.62, 0.9, 1.0), (0.05, 1.06, 1.05), (0.72, 0.9, 1.0), (np.pi + 0.1, 0.72, 0.9)):      # 三前一後，趾節分明，往下勾的長爪
    d = V((np.sin(a), 0, np.cos(a))); o = TOE + (0, 0.03, 0) + d * 0.03; k1, k2 = o + (d * 0.15 + (0, -0.05, 0)) * L, o + (d * 0.25 + (0, -0.16, 0)) * L; s.add(limb(o, k1, 0.052 * w, 0.044 * w, bone='foot', mat='talon', k=0.02, **S), limb(k1, k2, 0.042 * w, 0.036 * w, bone='foot', mat='talon', k=0.008, **S), blob(k1, (0.05 * w,) * 3, bone='foot', mat='talon', k=0.008, **S))
    bl([k2 + (d * -0.02 + (0, 0.03, 0)), k2 + (d * 0.05 + (0, -0.03, 0)) * L, k2 + (d * 0.065 + (0, -0.13, 0)) * L, k2 + (d * 0.02 + (0, -0.25, 0)) * L], [0.034 * w, 0.04 * w, 0.028 * w, 0.002], [0.036 * w, 0.038 * w, 0.026 * w, 0.002], np.cross(d, (0, 1.0, 0)), 'foot', 'claw', 10, 1.7, 0.006)
# 前臂：往外收尖的青銅色臂羽、肘後三根刀羽；手：掌小、四根有節的長指，指尖橘紅鉤爪
for r_ in range(5):
    for i in range(5): a = lerp(-2.2, 2.2, (i + 0.5 * (r_ % 2)) / 4.5); t = 0.0 + r_ * 0.16; leaf([ring(ELB, WRI, t, a, 0.12), ring(ELB, WRI, t + 0.13, a, 0.12), ring(ELB, WRI, t + 0.3, a, 0.12)], 0.045 - 0.003 * r_, 'armL', 'olive' if r_ < 3 else 'dark', lift=(0.0, 0.014, 0.03), th=0.013)
for i in range(4): q = lerp(ELB, WRI, 0.02 + 0.17 * i) + (0.02, -0.02, -0.06); L = 1 - 0.14 * i; bl([q, q + V((0.04, -0.12, -0.12)) * L, q + V((0.12, -0.34, -0.16)) * L], [0.045, 0.05, 0.003], [0.024, 0.02, 0.003], (1, 0, 0.6), 'armL', 'green')
DH_ = (WRI - ELB) / np.linalg.norm(WRI - ELB); s.add(blob(WRI + DH_ * 0.09, (0.085, 0.11, 0.06), axes(DH_, (0, 0, 1)), bone='hand', mat='dark', k=0.03, **S)); SX = V((np.cos(0.55), np.sin(0.55), 0))
for a, L, b0 in ((-0.42, 0.33, 0.05), (0.0, 0.37, 0.0), (0.42, 0.33, 0.05), (-1.25, 0.26, 0.12)):
    d = DH_ * np.cos(a) + SX * np.sin(a) * 1.0; d /= np.linalg.norm(d); o = WRI + DH_ * (0.15 - b0) + SX * np.sin(a) * 0.07; m = o + d * L * 0.55 + (0, 0.02, 0.06); e = m + (d * 0.75 + (0, -0.35, 0.15)) * L * 0.5; s.add(limb(o, m, 0.036, 0.028, bone='hand', mat='dark', k=0.012, **S), limb(m, e, 0.029, 0.025, bone='hand', mat='dark', k=0.006, **S), blob(m, (0.037,) * 3, bone='hand', mat='dark', k=0.008, **S)); c = d * 0.25 + V((0, -0.95, -0.25)); bl([e - (e - m) * 0.1, e + (e - m) * 0.2 + c * 0.03, e + (e - m) * 0.28 + c * 0.12, e + c * 0.23], [0.02, 0.026, 0.018, 0.002], [0.02, 0.024, 0.016, 0.002], np.cross(d, c), 'hand', 'claw', 8, 1.7, 0.008)

# ---------------------------------------------------------------- 翅膀的骨架：根 → 往外微垂 → 陡升到翼腕（高點）→ 手骨水平往外
UP = V([(0.16, 4.12, -0.14), (0.66, 3.86, -0.38), (1.22, 3.86, -0.54), (1.74, 4.24, -0.6), (2.04, 4.86, -0.58)]); UH = V([(2.04, 4.86, -0.58), (2.3, 5.08, -0.57), (2.9, 5.16, -0.55), (3.6, 5.12, -0.52)])
DN = V([(0.14, 3.62, -0.14), (0.56, 3.3, -0.36), (1.02, 3.12, -0.52), (1.48, 3.2, -0.58), (1.78, 3.6, -0.56)]); DH = V([(1.78, 3.6, -0.56), (2.04, 3.8, -0.55), (2.5, 3.74, -0.53), (2.95, 3.52, -0.5)])
for A, Q, b, k in ((UP, UH, 'wingA', 1.0), (DN, DH, 'wingB', 0.86)):
    c = catmull(A, 10); [s.add(limb(c[i], c[i + 1], (0.1 - 0.003 * i) * k, (0.097 - 0.003 * i) * k, bone=b if i < 5 else b + '2', mat='wing', k=0.03, **S)) for i in range(10)]; s.add(tube(Q, [0.085 * k, 0.1 * k, 0.07 * k, 0.03 * k], 8, bone=b + '2', mat='wing', k=0.03, **S)); w, q = V(A[-1]), catmull(Q, 12); d = q[12] - q[4]; d /= np.linalg.norm(d); o = np.cross((0, 0, 1.0), d)
    # 鷹嘴：蓋住翼腕、往身體這側勾下來的骨節，後面拖著一片長甲
    bl([q[9] + o * 0.05 * k, q[5] + o * 0.09 * k, w + (V(Q[1]) - w) * 0.75 + o * 0.1 * k - d * 0.06 * k, w + (V(Q[1]) - w) * 0.4 - d * 0.2 * k + o * 0.02 * k, w - d * 0.25 * k - o * 0.17 * k], [0.03 * k, 0.085 * k, 0.11 * k, 0.075 * k, 0.004], [0.04 * k, 0.09 * k, 0.1 * k, 0.07 * k, 0.004], (0, 0, 1), b + '2', 'cap', 14, 1.6, 0.03)
    for i in range(4): t = q[6 + i] + o * (0.06 - 0.01 * i) * k; bl([t - d * 0.05, t + d * 0.16 * k + o * 0.05 * k, t + d * 0.42 * k + o * (0.13 - 0.02 * i) * k], [0.06 * k, 0.055 * k, 0.003], [0.05 * k, 0.04 * k, 0.003], (0, 0, 1), b + '2', 'cap', 6, 1.4, 0.02)

# ---------------------------------------------------------------- 頭：跟身體同一套白羽甲的面孔，另外一件、格子細一倍
g = Sculpt(); at = lambda *o: HEAD + V(o); HK = dict(bone='head'); hb = lambda c, r, rot=(0, 0, 0), k=0.03, **q: g.add(blob(at(*c), r, rot, **{**HK, 'k': k, **q})); hs = lambda pts, w, th, u, n=9, p=1.4, k=0.012, mat='skin', **q: g.add(blade([at(*c) for c in pts], w, th, u, n, p, **{**HK, 'mat': mat, 'k': k, **S, **q}))
hb((0, 0.06, -0.035), (0.15, 0.185, 0.185), k=0.05); hb((0, -0.06, 0.03), (0.122, 0.17, 0.135), k=0.05); hb((0, -0.175, 0.095), (0.05, 0.05, 0.05), k=0.05); g.add(limb(at(0, -0.12, -0.06), at(0, -0.34, -0.08), 0.085, 0.09, bone='neck', k=0.05))
hb((0.083, -0.04, 0.098), (0.045, 0.026, 0.05), (0, 0.5, 0.4), 0.045, **S)                                                                                      # 高顴骨
hs([(0.0, 0.13, 0.142), (0.0, 0.045, 0.165), (0, -0.03, 0.192), (0, -0.072, 0.198), (0, -0.088, 0.17)], [0.024, 0.013, 0.012, 0.013, 0.006], [0.02, 0.022, 0.026, 0.022, 0.008], (0, 0, 1), 11, 1.7, 0.016, side=False); hb((0.017, -0.074, 0.175), (0.01, 0.008, 0.016), (0, 0, 0.3), 0.012, **S)   # 又窄又直的鼻梁
hb((0.064, 0.022, 0.158), (0.052, 0.026, 0.036), (0, 0.42, 0.34), 0.014, op='sub', **S); hb((0.063, 0.02, 0.131), (0.04, 0.0185, 0.027), (0, 0.42, 0.36), 0.002, mat='eye', **S)     # 狹長上挑的眼
hs([(0.012, 0.03, 0.172), (0.045, 0.047, 0.164), (0.088, 0.077, 0.138), (0.135, 0.125, 0.082), (0.165, 0.18, 0.01)], [0.01, 0.015, 0.018, 0.018, 0.002], [0.014, 0.017, 0.016, 0.012, 0.002], (0.1, 0.5, 1), 11, 1.5, 0.008)       # 眉骨：往上挑成羽尖
hs([(0.028, -0.008, 0.157), (0.065, -0.013, 0.148), (0.112, 0.026, 0.112)], [0.004, 0.006, 0.002], [0.008, 0.009, 0.002], (0.2, -0.4, 1), 7, 1.6, 0.006)                                            # 下眼瞼
hs([(0, -0.124, 0.156), (0.02, -0.121, 0.151), (0.048, -0.129, 0.128)], [0.007, 0.008, 0.002], [0.01, 0.01, 0.002], (0, 0.4, 1), 7, 1.7, 0.004, 'lip'); hs([(0, -0.139, 0.152), (0.018, -0.139, 0.147), (0.044, -0.131, 0.128)], [0.009, 0.009, 0.002], [0.011, 0.01, 0.002], (0, -0.4, 1), 7, 1.7, 0.004, 'lip')      # 薄唇
hs([(0.04, -0.21, 0.09), (0.09, -0.15, 0.055), (0.125, -0.06, 0.0), (0.14, 0.03, -0.05)], [0.012, 0.022, 0.022, 0.004], [0.012, 0.016, 0.014, 0.004], (1, -0.3, 0.6), 9, 1.5, 0.02)               # 銳利的下顎線
# 額上的羽甲冠：正中一片尖甲從眉心往上翹，兩側各三片往後掃
hs([(0, 0.07, 0.158), (0, 0.14, 0.158), (0, 0.215, 0.105), (0, 0.29, 0.0), (0, 0.37, -0.12)], [0.008, 0.03, 0.042, 0.03, 0.002], [0.012, 0.018, 0.022, 0.018, 0.002], (0, 0.3, 1), 11, 1.3, 0.01, 'white', side=False)
for x, y, z, L, a in ((0.036, 0.125, 0.144, 0.36, 0.3), (0.074, 0.125, 0.122, 0.38, 0.6), (0.11, 0.11, 0.085, 0.38, 0.9), (0.137, 0.06, 0.035, 0.34, 1.25)): d = V((np.sin(a) * 0.42, np.cos(a) * 0.5 + 0.08, -0.85)); hs([(x, y, z), tuple(V((x, y, z)) + d * L * 0.4 + (0.02, 0.03, 0.02)), tuple(V((x, y, z)) + d * L * 0.75 + (0.03, 0.03, 0.0)), tuple(V((x, y, z)) + d * L * 1.1)], [0.014, 0.034, 0.028, 0.001], [0.012, 0.016, 0.012, 0.001], (np.sin(a), 0.7, 0.5), 11, 1.2, 0.008, 'white')
for x, y, z in ((0.128, -0.045, 0.06), (0.118, -0.105, 0.06), (0.095, -0.165, 0.065)): hs([(x, y, z), (x + 0.035, y - 0.01, z - 0.05), (x + 0.07, y - 0.05, z - 0.12)], [0.012, 0.026, 0.002], [0.01, 0.012, 0.002], (1, 0, 0.5), 6, 1.3, 0.008, 'white')        # 頰側的羽甲
PIECES = [(s, 1), (g, 0.42)]

PR = ('armU', 'armL', 'legU', 'legL', 'wingA', 'wingB'); at3 = lambda p: tuple(float(x) for x in p)
BONES = [('root', None, (0, 0, 0)), ('hips', 'root', (0, 3.2, 0)), ('spine', 'hips', (0, 3.5, 0)), ('chest', 'spine', (0, 3.8, 0)), ('neck', 'chest', (0, 4.38, -0.03)), ('head', 'neck', (0, 4.62, 0.0)), ('hair', 'head', (0, 4.86, -0.1)), ('tail', 'hips', (0, 3.2, -0.2))]
BONES += pair('armU', 'chest', at3(SHO)) + pair('armL', 'armU', at3(ELB), PR) + pair('hand', 'armL', at3(WRI), PR)
BONES += pair('legU', 'hips', at3(HIP)) + pair('legL', 'legU', at3(KNE), PR) + pair('foot', 'legL', at3(HOC), PR)
BONES += pair('wingA', 'chest', at3(UP[0])) + pair('wingA2', 'wingA', at3(UP[2]), PR) + pair('wingB', 'chest', at3(DN[0])) + pair('wingB2', 'wingB', at3(DN[2]), PR)
NAMES = [b[0] for b in BONES]


def tone(k):
    """皮膚的分區：腰腹與大腿下半是青銅色鱗甲、前臂往手漸黑、膝下是深綠，其餘是白羽；邊界是羽尖狀的鋸齒。"""
    P = k.V; x, y = np.abs(P[:, 0]), P[:, 1]; jag = 0.09 * np.abs(((np.arctan2(P[:, 0], P[:, 2]) * 4.5) % 1.0) - 0.5) * 2 + 0.03 * noise(P * 9); arm = smooth(0.42, 0.5, x) * smooth(2.4, 2.5, y); Q = P * (np.sign(P[:, :1]) * (1, 0, 0) + (0, 1, 1))
    t = (Q - ELB) @ (WRI - ELB) / float((WRI - ELB) @ (WRI - ELB)); fore = arm * smooth(-0.12, 0.05, t + jag * 0.5); dk = np.maximum(fore * smooth(0.35, 0.8, t), smooth(2.2, 1.7, y) * (1 - arm)); core = (1 - arm) * smooth(3.0, 3.06, y) * smooth(3.74, 3.66, y + jag * 0.5) * smooth(0.37, 0.33, x); thigh = (1 - arm) * smooth(2.82, 2.74, y + jag * 0.6); ol = np.clip(np.maximum.reduce([core, thigh, fore]) - dk, 0, 1); return {'dk': dk.astype(np.float32), 'ol': ol.astype(np.float32)}


mix3 = lambda a, b, t: a * (1 - t) + b * t


def push(k): V_ = k.V; d = k.g('dark') + k.g('olive') + k.g('plume') + k.g('cap'); k.push(d * 0.004 * noise(V_ * 9) + k.g('white') * 0.003 * noise(V_ * 7))


def look(head):
    q = 1.9 if head else 1.0
    def go(V, N, f):
        m = lambda k: f.get(k, 0 * f['T']); T, cv = f['T'], np.clip(f['cv'], -1, 1); sk, dk, ol = m('skin'), m('dk'), m('ol'); down, claw, wing = sk * (1 - dk - ol), m('claw'), m('wing') + m('cap'); white, dark, olive, plume = m('white') + down, m('dark') + sk * dk, m('olive') + sk * ol, m('plume') + m('green') + m('talon'); w = warp(V, 0.02 / q, 6 * q)
        mid, fine = fbm(V * 5 * q, 3), fbm(V * 42 * q, 3)
        def shingle(P, a, b):   # 錯開的瓦片：a 橫、b 直的間距；回傳 (片內由根到尖 0～1, 離邊距離, 每片亂數)
            c0 = np.sign(P[:, 0]) * smooth(3.05, 2.85, P[:, 1]) * 0.27; th = np.arctan2(P[:, 0] - c0, P[:, 2]) * 0.24; y = -P[:, 1] / b; best = np.full(len(P), -1.0); ed, rn = np.zeros(len(P)), np.zeros(len(P))
            for o in (1, 0):
                r = np.floor(y) - o; c = (th / a + 0.5 * (r % 2)); i = np.floor(c); x = np.abs(c - i - 0.5) * 2; t = (y - r) / 2; e = 1 - np.hypot(x * 0.92, np.maximum(t - 0.45, 0) / 0.55); ok = (e > 0) & (best < 0); best = np.where(ok, t, best); ed = np.where(ok, e, ed); z = np.sin(r * 12.9898 + i * 78.233) * 43758.5453; rn = np.where(ok, z - np.floor(z), rn)
            return np.maximum(best, 0), ed, rn
        t1, e1, r1 = shingle(warp(V, 0.012 / q, 9 * q), 0.034 / q ** 0.5, 0.045 / q ** 0.5); barb = noise(np.column_stack([V[:, 0] * 60 + V[:, 1] * 50, V[:, 1] * 22, V[:, 2] * 60]) * q); _, e2, r2 = cells(w * (1, 0.62, 1), 0.036 / q, 5); sc = smooth(0.0, 0.3, e2); groove = crease(w * (9, 2.2, 9), 0.09); line = noise(warp(V, 0.012, 15) * (60, 7, 60)); lam = noise(np.column_stack([T * 90, V[:, 0] * 6, V[:, 2] * 6])); vein = m('white') * noise(np.column_stack([V[:, 0] * 48, V[:, 1] * 9, V[:, 2] * 48]))
        fc = 0.35 if head else 1.0      # 臉上的羽紋很淡
        h = fc * down * (0.0016 * smooth(0, 0.25, e1) + 0.0014 * t1 + 0.0009 * barb) + 0.0022 * vein + (dark + olive) * (0.0036 * sc + 0.002 * line - 0.006 * groove) + plume * (0.003 * line + 0.0015 * lam) + claw * 0.0012 * line + wing * (0.004 * line + 0.005 * np.sin(noise(w * (3, 9, 3)) * 9) * smooth(-0.2, 0.3, mid))
        c_white = ramp(0.68 + fc * (0.22 * t1 + 0.12 * (r1 - 0.5)) + 0.08 * barb + 0.1 * mid + 0.3 * cv, 0x3c4c42, 0x869a8a, 0xbccabb, 0xe4ecdc) * (0.9 + 0.1 * smooth(0.0, 0.16, e1))[:, None] * (1 + 0.12 * vein)[:, None]
        gild = smooth(0.3, 0.85, cv); c_dark = ramp(0.34 + 0.2 * mid + 0.2 * (r2 - 0.5) + 0.16 * line + 0.34 * cv, 0x030606, 0x0a1614, 0x1a322a, 0x3a5442, 0x7f8a5e) * (1 - 0.6 * groove - 0.4 * (1 - sc))[:, None]
        c_olive = ramp(0.4 + 0.2 * mid + 0.18 * (r2 - 0.5) + 0.2 * line + 0.4 * cv, 0x120f05, 0x352d10, 0x6b5e25, 0xa09448, 0xd6cc86) * (1 - 0.5 * groove - 0.3 * (1 - sc))[:, None]
        # 腿羽：上面青銅綠、往下轉黑；每片根深尖亮，中間一條羽軸
        yy = smooth(2.45, 1.35, V[:, 1]); c_pl = mix(ramp(0.25 + 0.55 * T + 0.2 * line + 0.25 * cv, 0x141204, 0x42401a, 0x7f7c38, 0xbdb868), ramp(0.2 + 0.5 * T + 0.22 * line + 0.3 * cv, 0x030606, 0x0c1a18, 0x234036, 0x5d7a5c), yy[:, None])
        col = c_white * white[:, None] + c_dark * dark[:, None] + c_olive * olive[:, None] + c_pl * m('plume')[:, None] + ramp(T + 0.14 * line, 0x0e1c0c, 0x2c5a22, 0x6fa648, 0xc2e8a0) * m('green')[:, None] + ramp(0.1 + 0.8 * T + 0.12 * line + 0.2 * cv, 0x100c0a, 0x2c120c, 0x6a2414, 0xb4552c) * m('talon')[:, None] + ramp(T * 1.05 + 0.08 * line + 0.05 * lam, 0x0c1412, 0x2a120c, 0xa83412, 0xf0742a, 0xffc070) * claw[:, None] + ramp(0.42 + 0.22 * mid + 0.26 * line + 0.42 * cv, 0x1a1206, 0x4e3c16, 0x927a36, 0xd8c47a) * wing[:, None]
        emi = rgb(0xff5a18) * (claw * smooth(0.55, 1.0, T) * 0.1)[:, None]
        if head:      # 眼窩往鬢角掃出去的深色眼影；薄唇暗紅；眼睛是一整片琥珀光
            P = np.column_stack([np.abs(V[:, 0]), V[:, 1] - HEAD[1], V[:, 2] - HEAD[2]]); u = P - (0.064, 0.022, 0.14); sl = 0.36; e_ = np.hypot((u[:, 0] * np.cos(sl) + u[:, 1] * np.sin(sl)) / np.where(u[:, 0] > 0, 0.085, 0.048), (-u[:, 0] * np.sin(sl) + u[:, 1] * np.cos(sl)) / 0.022); shadow = smooth(1.25, 0.55, e_ + 0.12 * mid) * (P[:, 2] > 0.02) * sk
            col = mix(col, rgb(0x141c1c), (shadow * 0.88)[:, None]) + rgb(0x4a1c1c) * (m('lip') * (1 + 0.3 * line))[:, None] + rgb(0xffa030) * m('eye')[:, None]; emi += mix(rgb(0xff7a10), rgb(0xffe08a), smooth(0.4, 0.95, m('eye'))[:, None]) * (m('eye') * 0.7)[:, None]
        else: under = white * smooth(3.66, 3.78, V[:, 1]) * smooth(4.3, 4.24, V[:, 1]) * smooth(0.36, 0.28, np.abs(V[:, 0])); col = mix(col, ramp(0.5 + 0.3 * mid + 0.2 * barb, 0x4a5a52, 0x7d9088), (under * 0.85)[:, None])
        col = np.clip(col * (1 + 0.35 * np.clip(cv, 0, 1) - 0.6 * np.clip(-cv, 0, 1))[:, None], 0, 1)
        return col, np.clip(0.6 * white + 0.46 * (dark + olive) + 0.45 * plume + 0.28 * claw + 0.42 * wing + 0.3 * m('eye') + 0.4 * m('lip') + 0.12 * fine + 0.2 * groove * (dark + olive), 0.15, 1), 0.4 * (olive + 0.7 * dark) * gild + 0.35 * wing, emi, h
    return go


def feathers():
    from plume import Plume
    p = Plume(BONES); R = np.random.RandomState(9); Z = V((0, 0.12, 1)); D = lambda a, z=-0.1: V((np.sin(a), -np.cos(a), z))
    for A, Q, b, k, da in ((UP, UH, 'wingA', 1.0, 0.0), (DN, DH, 'wingB', 0.84, -0.3)):
        c, q = catmull(A, 60), catmull(Q, 20); on_ = lambda u: c[int(np.clip(u, 0, 1) * 60)]; two = lambda u: {b: 1 - smooth(0.36, 0.62, u), b + '2': smooth(0.36, 0.62, u)}; W2 = {b + '2': 1.0}; fan = lambda u: lerp(0.1, 0.62, smooth(0.2, 1.0, u)) + da * smooth(0.3, 1, u)
        def put(kind, o, a, L, w, W, bend=0.0, z=0.0, back=False, rows=8): d = D(a); e = D(a + np.pi / 2, 0); p.add(kind, [o + (0, 0, z), o + d * L * 0.36 + e * bend * L * 0.45 + (0, 0, z), o + d * L * 0.7 + e * bend * L * 0.3 + (0, 0, z * 0.8), o + d * L + (0, 0, z * 0.5 - 0.05 * L)], w, Z * (-1 if back else 1), W, rows=rows, flip=back)
        for i in range(22): u = lerp(0.03, 0.98, i / 21); put('second' if i % 2 else 'second2', on_(u), fan(u) + R.uniform(-0.02, 0.02), lerp(0.5, 1.3, u ** 1.4) * k * R.uniform(0.97, 1.04), lerp(0.075, 0.135, u), two(u), 0.05, -0.012 * (i % 3))   # 次級飛羽：從臂骨一根根垂下來
        for i in range(9): f = i / 8; put('prime', q[int(f * 17)], lerp(0.68, 1.36, f) + da + R.uniform(-0.015, 0.015), lerp(1.45, 2.4, f) * k, 0.155, W2, 0.08, 0.008 * i)   # 初級飛羽：從手骨扇形張開
        put('scythe', q[15] + (0, 0.02, 0), 1.5 + da * 0.9, 3.6 * k, 0.25, W2, 0.14, 0.09, rows=14)   # 前緣的鐮刀主羽，水平伸出去
        for back in (False, True):
            z = -1 if back else 1
            for i in range(20): u = lerp(0.03, 1.0, i / 19); put('cover' if i % 2 else 'cover2', on_(u), fan(u) + R.uniform(-0.03, 0.03), lerp(0.3, 0.82, u ** 1.2) * k, lerp(0.05, 0.095, u), two(u), 0.05, z * (0.05 + 0.006 * (i % 2)), back, 6)
            for i in range(9): f = i / 8; put('cover' if i % 2 else 'cover2', q[int(f * 16)], lerp(0.7, 1.36, f) + da, lerp(0.95, 1.45, f) * k, 0.105, W2, 0.06, z * (0.055 + 0.006 * (i % 2)), back, 6)
            for i in range(8): f = i / 7; put('cover', q[int(f * 15)], lerp(0.75, 1.36, f) + da, lerp(0.5, 0.62, f) * k, 0.075, W2, 0.05, z * (0.085 + 0.004 * (i % 2)), back, 5)
            for r_, (n, l0, l1, zz) in enumerate(((20, 0.16, 0.36, 0.085), (22, 0.12, 0.2, 0.105))):
                for i in range(n): u = lerp(0.02, 1.0, (i + 0.5 * r_) / n); put('lesser', on_(u) + (0, 0.02 + 0.045 * r_, 0), fan(u) + R.uniform(-0.05, 0.05), lerp(l0, l1, u) * k, lerp(0.036, 0.062, u), two(u), 0, z * zz, back, 4)
    # 羽冠：豎琴形，往外彎再往內收；兩側大片垂羽，白根綠尖，根部一叢白羽
    at_ = lambda *o: HEAD + V(o); h = {'head': 1.0}
    p.add('crest', [at_(0.06, 0.16, 0.02), at_(0.25, 0.4, -0.04), at_(0.53, 0.75, -0.08), at_(0.72, 1.18, -0.06), at_(0.7, 1.58, 0.0), at_(0.52, 2.0, 0.08)], 0.15, (-0.35, 0.15, 1), h, rows=16, cup=0.5); p.add('crest', [at_(0.07, 0.15, 0.0), at_(0.28, 0.36, -0.08), at_(0.58, 0.68, -0.12), at_(0.79, 1.06, -0.1), at_(0.84, 1.4, -0.06)], 0.12, (-0.3, 0.15, 1), h, rows=12, cup=0.5)
    for y, z, a, L, w in ((0.13, 0.0, 0.3, 1.12, 0.19), (0.1, 0.01, 0.12, 1.02, 0.18), (0.06, 0.02, -0.1, 0.86, 0.16), (0.02, 0.02, -0.34, 0.68, 0.13)): d = V((np.cos(a), np.sin(a), -0.3)); o = at_(0.1, y, z); p.add('down2', [o, o + d * L * 0.35 + (0, 0.05, 0), o + d * L * 0.72 + (0, -0.05, 0.02), o + d * L + (-0.04, -0.38, 0.08)], w, (-0.1, 0.5, 1), h, rows=11, cup=0.35)
    for r_ in range(2):
        for i in range(8): a = lerp(1.0, -1.0, (i + 0.5 * r_) / 7.5); L = (0.4, 0.3)[r_] * (0.8 + 0.4 * np.cos(a)); o = at_(0.1, 0.1 + 0.07 * np.sin(a), 0.03 + 0.02 * r_); d = V((np.cos(a), np.sin(a), -0.12 + 0.12 * r_)); p.add('down', [o, o + d * L * 0.5 + (0, 0.02, 0.02), o + d * L + (0, -0.03, 0)], 0.06, (0, 0.3, 1), h, rows=6, cup=0.4)
    # 白色羽髮：從羽冠後面往後披，一層層到腰；臉側與頸邊蓬成一圈鬃毛
    for r_, (n, y0, L, w, up) in enumerate(((6, 0.23, 0.55, 0.075, 0.09), (6, 0.24, 0.9, 0.085, 0.08), (6, 0.2, 1.3, 0.095, 0.05), (6, 0.12, 1.6, 0.1, 0.02), (5, 0.03, 1.4, 0.1, 0.0))):
        for i in range(n):
            a = lerp(0.08, 1.35, i / (n - 1)); e = L * R.uniform(0.85, 1.12); sw = R.uniform(-0.04, 0.04); z0 = (0.05, 0.0, -0.06, -0.12, -0.15)[r_]; o = at_(np.sin(a) * 0.14, y0 - 0.12 * (1 - np.cos(a)), z0 * np.cos(a) - 0.03 * r_ * (1 - np.cos(a)) - 0.02); s_ = np.sin(a); W = {'head': 0.8, 'hair': 0.2} if r_ < 1 else {'head': 0.3, 'hair': 0.7}
            p.add('down' if r_ == 0 else 'tress', [o, o + V((s_ * 0.1, up, -0.14)), o + V((s_ * 0.2 + sw, up * 0.4 - 0.12 * e, -0.27 - 0.06 * e)), o + V((s_ * 0.26 + sw * 2, -0.5 * e, -0.31 - 0.16 * e)), o + V((s_ * 0.34 + sw * 3, -0.92 * e, -0.28 - 0.34 * e))], w, (s_ * 0.9, 1, 0.25 - 0.3 * r_), W, rows=9, cup=0.5)
    for i in range(9): a = lerp(0.35, 1.5, (i % 5) / 4); L = 0.42 if i < 5 else 0.56; o = at_(0.12 + 0.01 * (i % 2), 0.06 - 0.05 * (i % 5) , -0.01 - 0.02 * (i % 5) - 0.03 * (i > 4)); p.add('down', [o, o + (0.06, -0.03, 0.02), o + (0.09 + 0.05 * np.sin(a), -L * 0.5, 0.04), o + (0.06 + 0.09 * np.sin(a), -L, 0.05)], 0.055, (0.8, 0.2, 0.7), {'head': 0.6, 'hair': 0.4}, rows=7, cup=0.5)
    # 貼身的羽甲：胸口一層層往外下方壓、頸部、肩口、上臂；大腿上緣一圈往上翹的白羽
    def hug(kind, P, w, W, lift, flare=(0, 0, 0), rows=5, cup=0.5): c, n = on(catmull(P, 4), np.interp(np.linspace(0, 1, 5), np.linspace(0, 1, len(lift)), lift)); p.add(kind, c + np.linspace(0, 1, 5)[:, None] ** 2 * V(flare), w, n.mean(0), W, rows=rows, cup=cup)
    def surf(a, y, lift): r = np.linspace(0.02, 0.36, 137); d = V((np.sin(a), 0, np.cos(a))); P_ = V((0, y, 0)) + d * r[:, None]; k = int(np.max(np.flatnonzero(CORE.dist(P_.astype(F3)) < 0))); e = 0.012; n = np.array([float(CORE.dist((P_[k] + u).astype(F3)[None])[0] - CORE.dist((P_[k] - u).astype(F3)[None])[0]) for u in np.eye(3) * e]); n /= np.linalg.norm(n); return P_[k] + n * lift, n
    for r_, (y, n, L, w) in enumerate(((3.89, 6, 0.16, 0.056), (3.965, 7, 0.17, 0.056), (4.04, 7, 0.17, 0.056), (4.115, 7, 0.165, 0.054), (4.19, 7, 0.155, 0.052), (4.265, 6, 0.145, 0.05))):
        for i in range(n):
            a = lerp(0.03, 1.62, (i + 0.5 * (r_ % 2)) / n); e = [surf(a + 0.16 * t, y - L * t, l_) for t, l_ in ((0.0, 0.002), (0.25, 0.012 + 0.002 * r_), (0.5, 0.024 + 0.002 * r_), (0.75, 0.042 + 0.002 * r_), (1.0, 0.068 + 0.002 * r_))]; p.add('down', [c for c, _ in e], w * R.uniform(0.92, 1.12), np.mean([m for _, m in e], 0), {'chest': 1.0}, rows=5, cup=0.55)
    d = (ELB - SHO) / np.linalg.norm(ELB - SHO)
    for r_, (t0, n, L, w) in enumerate(((0.3, 5, 0.3, 0.046), (0.16, 6, 0.32, 0.048), (0.02, 6, 0.32, 0.048), (-0.12, 5, 0.28, 0.042))):
        for i in range(n): a = lerp(-1.1, 1.5, (i + 0.5 * (r_ % 2)) / (n - 0.5)) + np.pi / 2; e = lambda t: SHO + d * t * 0.55 + V((np.sin(a) * 0.14, 0.12 * np.sin(a), np.cos(a) * 0.14)); hug('down', [e(t0), e(t0 + L * 0.8), e(t0 + L * 1.6)], w, {'armU': 0.75, 'chest': 0.25}, (0.008, 0.028 + 0.004 * r_, 0.05 + 0.006 * r_), (0.05, 0.03, 0), 5)
    for r_, (y, n, L) in enumerate(((4.34, 8, 0.12), (4.39, 8, 0.12), (4.44, 8, 0.11), (4.49, 8, 0.11), (4.54, 7, 0.11), (4.59, 7, 0.1))):
        for i in range(n): a = lerp(0.0, 2.9, (i + 0.5 * (r_ % 2)) / n); rr = (0.12, 0.1, 0.093, 0.09, 0.09, 0.09)[r_]; o = V((np.sin(a) * rr, y, -0.03 + 0.006 * r_ + np.cos(a) * rr * 0.98)); fl = V((np.sin(a), 0, np.cos(a))); p.add('down', [o, o + V((0, -L * 0.5, 0)) + fl * 0.012, o + V((0, -L, 0)) + fl * (0.05 if r_ == 0 else 0.016)], 0.034, fl + (0, 0.2, 0), {'neck': 0.7, 'chest': 0.3}, rows=4)
    for r_, (t0, n, L, w) in enumerate(((0.36, 11, 0.46, 0.066), (0.46, 11, 0.4, 0.062), (0.56, 10, 0.3, 0.055))):     # 大腿：由下往上、往外翹
        for i in range(n):
            a = lerp(-1.25, 3.0, (i + 0.5 * (r_ % 2)) / n); q = L * (0.75 + 0.45 * max(0, np.sin(a))); o = ring(HIP, KNE, t0, a, 0.16); fl = o - lerp(HIP, KNE, t0); fl /= np.linalg.norm(fl); p.add('down', [o, o + fl * 0.045 + (0, q * 0.4, 0), o + fl * (0.09 + 0.03 * (2 - r_)) + (0, q * 0.8, 0), o + fl * (0.17 + 0.04 * (2 - r_)) + (0, q, 0)], w, fl, {'legU': 0.9, 'hips': 0.1}, rows=6, cup=0.4)
    for r_ in range(3):
        for i in range(5): a = lerp(-1.2, 2.2, (i + 0.5 * (r_ % 2)) / 4.5); t = 0.6 + 0.12 * r_; hug('down', [ring(SHO, ELB, t, a, 0.12), ring(SHO, ELB, t + 0.14, a, 0.12), ring(SHO, ELB, t + 0.3, a, 0.13)], 0.04, {'armU': 1.0} if r_ < 2 else {'armU': 0.5, 'armL': 0.5}, (0.006, 0.02, 0.03), rows=4)
    for x, L, sw in ((0.05, 1.5, 0.12), (0.13, 1.75, 0.3), (0.2, 1.35, 0.42)): o = V((x, 3.32, -0.2)); p.add('second', [o, o + (sw * 0.3, -L * 0.3, -0.22), o + (sw * 0.8, -L * 0.7, -0.3), o + (sw * 1.1, -L, -0.36)], 0.09, (0.1, 0.2, -1), {'tail': 1.0}, rows=9)      # 腰後的長尾羽
    return p


def extra(): return [feathers().prim('garuda_feather')]


def surface(h): return [part(s, h, NAMES, push, look(False), 17000, 0.03, sharp=None, soft=0.008, bone_soft=0.05, more=tone), part(g, h * 0.36, NAMES, push, look(True), 7000, 0.016, lambda c: np.where(c[:, 2] > HEAD[2] + 0.05, 2.6, 1.3), sharp=None, soft=0.004, bone_soft=0.04)]
