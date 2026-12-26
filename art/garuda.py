"""迦樓羅：冷豔高傲的風之女王。照原圖的比例塑形：約十頭身，軀幹與大腿是正常人的比例，前臂、手掌與膝下特別長；膝下是鳥類細長的脛與跗骨，上半截披著層層尖羽、
外側一排往上勾的綠刃，足尖收成一束鷹爪；手是四根長爪。臉是介於寫實與日系之間的珍珠白面孔（visage.py），額頭一枚金紋，短絨羽直接從皮膚長出來往後披。
翅膀往兩側水平展開（青銅底、淡綠尖），翼腕有鷹嘴形的骨節，前緣一根鐮刀主羽；豎琴形的長羽冠與兩側垂羽。羽毛是一根根的卡片（plume.py）。"""
import functools
import numpy as np
from scipy.spatial import cKDTree
import visage
from sculpt import *

H = 0.0145; VIEW = ((0, 3.2, 0), 14)
S = dict(side=True); s = Sculpt(); V = v3; F3 = np.float32; lerp = lambda a, b, t: a + (b - a) * t
HIP, KNE, HOC, TOE = V((0.2, 3.25, 0.0)), V((0.42, 2.38, 0.12)), V((0.6, 0.98, -0.2)), V((0.66, 0.36, 0.0)); SHO, ELB, WRI = V((0.305, 4.27, -0.02)), V((0.63, 3.81, -0.08)), V((1.06, 3.06, 0.1)); HEAD = V((0, 4.76, 0.05))
HK, HP = 1.15, V((0, 5.012, -0.03)); grow = lambda p: HP + (np.asarray(p, float) - HP) * HK; shrink = lambda p: HP + (np.asarray(p, float) - HP) / HK      # 頭照原來的大小做，最後以頭頂為準放大到原圖的頭身比（下巴到胯下約三個頭）
bl = lambda pts, w, th, up, bone, mat='dark', n=8, p=1.3, k=0.012, **q: s.add(blade(pts, w, th, up, n, p, bone=bone, mat=mat, k=k, **{**S, **q})); mus = lambda pts, r, bone, k=0.04, n=8, **q: s.add(tube(pts, r, n, bone=bone, k=k, **{**S, **q}))
# ---------------------------------------------------------------- 身體：修長、細腰，肌肉只露一點線條
s.add(
    blob((0, 4.1, -0.01), (0.262, 0.27, 0.18), bone='chest', k=0.12), blob((0, 4.265, -0.03), (0.29, 0.115, 0.14), bone='chest', k=0.12), limb((0, 3.93, -0.01), (0, 3.71, 0.0), 0.2, 0.166, bone='spine', k=0.1, flat=((0, 0, 1), 0.82)), limb((0, 3.71, 0.0), (0, 3.44, 0), 0.166, 0.245, bone='spine', k=0.14, flat=((0, 0, 1), 0.8)), blob((0, 3.3, -0.01), (0.325, 0.22, 0.215), bone='hips', k=0.13), blob((0.14, 3.18, -0.11), (0.165, 0.18, 0.15), bone='hips', k=0.08, **S),
    blob((0, 4.12, 0.05), (0.2, 0.13, 0.11), bone='chest', k=0.08), blob((0.148, 4.095, 0.13), (0.15, 0.158, 0.148), (0.1, 0.25, 0), bone='chest', k=0.03, **S),        # 胸型：寬 1.22 個頭、高 0.7 個頭；護胸的羽片在 feathers() 裡從下緣與外側往上疊
    limb((0, 4.27, -0.045), (0, 4.6, -0.045), 0.092, 0.08, bone='neck', k=0.07), limb((0.06, 4.41, -0.05), (0.28, 4.32, -0.04), 0.072, 0.08, bone='chest', k=0.08, **S), blob(SHO + (0.01, 0, 0), (0.105, 0.11, 0.105), bone='armU', k=0.07, **S),
    limb(SHO, ELB, 0.084, 0.07, bone='armU', k=0.05, **S), tube([ELB, lerp(ELB, WRI, 0.3) + (0.02, 0, 0), WRI], [0.08, 0.1, 0.06], 8, bone='armL', k=0.04, **S),
    limb(HIP, KNE, 0.195, 0.13, bone='legU', k=0.08, **S), tube([KNE, (0.48, 2.0, 0.02), (0.55, 1.44, -0.13), HOC], [0.15, 0.165, 0.1, 0.078], 10, bone='legL', k=0.06, **S), limb(HOC, TOE, 0.07, 0.062, bone='foot', k=0.04, **S), blob(HOC + (0, 0, -0.02), (0.085, 0.12, 0.105), bone='foot', k=0.05, **S),
)
mus([(0.072, 4.56, -0.02), (0.048, 4.46, 0.025), (0.016, 4.335, 0.062)], [0.018, 0.021, 0.014], 'neck', 0.03); mus([(0.026, 4.33, 0.066), (0.14, 4.362, 0.032), (0.28, 4.37, 0.01)], [0.018, 0.02, 0.016], 'chest', 0.05)      # 頸側的筋、鎖骨
mus([(0.32, 3.18, 0.06), (0.42, 2.83, 0.1), (0.45, 2.48, 0.14)], [0.08, 0.12, 0.06], 'legU'); mus([(0.13, 3.11, 0.08), (0.27, 2.78, 0.14), (0.37, 2.46, 0.17)], [0.08, 0.11, 0.05], 'legU'); mus([SHO + (0.05, 0.02, 0.05), lerp(SHO, ELB, 0.5) + (0.02, 0, 0.05), ELB + (0, 0.05, 0.03)], [0.06, 0.06, 0.03], 'armU'); mus([(0.262, 4.17, -0.08), (0.205, 3.95, -0.06), (0.158, 3.73, -0.04)], [0.045, 0.05, 0.03], 'chest', 0.08)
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
def fr(x, y, lift=0.0):
    """從正面看 (x, y) 這一點落在身體表面的位置，再往外抬 lift。"""
    z = np.linspace(0.45, -0.1, 221); P = np.column_stack([z * 0 + x, z * 0 + y, z]); return on(P[int(np.argmax(CORE.dist(P.astype(F3)) < 0))], lift)[0][0]
bl([fr(0, y, l) for y, l in ((4.0, 0.0), (3.95, 0.008), (3.88, 0.01), (3.8, 0.004))], [0.016, 0.03, 0.024, 0.003], [0.012, 0.016, 0.014, 0.003], (0, 0, 1), 'chest', 'cap', side=False)
for i in range(5): y = 4.14 - i * 0.165; leaf([tp(3.0, y), tp(2.72, y - 0.1), tp(2.5, y - 0.22)], 0.06, 'chest' if y > 3.9 else 'spine', 'olive')
# 膝上：青銅色的甲片往下疊到膝
for r_ in range(3):
    for i in range(6): a = lerp(-1.7, 2.6, (i + 0.5 * (r_ % 2)) / 5.5); t = 0.45 + r_ * 0.15; leaf([ring(HIP, KNE, t, a), ring(HIP, KNE, t + 0.13, a), ring(HIP, KNE, t + 0.3, a)], 0.06, 'legU', 'olive', lift=(0.0, 0.016, 0.026), th=0.016)
# 膝下：一層層往下的尖羽，膝蓋最蓬、往下收成細脛；越往下越黑
SH = catmull([KNE + (0, 0.12, 0), KNE, (0.48, 2.0, 0.02), (0.55, 1.44, -0.13), HOC], 40)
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
DH_ = (WRI - ELB) / np.linalg.norm(WRI - ELB); HS = 1.22; s.add(blob(WRI + DH_ * 0.09 * HS, (0.085 * HS, 0.11 * HS, 0.06 * HS), axes(DH_, (0, 0, 1)), bone='hand', mat='dark', k=0.03, **S)); SX = V((np.cos(0.55), np.sin(0.55), 0))
for a, L, b0 in ((-0.42, 0.33 * HS, 0.05 * HS), (0.0, 0.37 * HS, 0.0), (0.42, 0.33 * HS, 0.05 * HS), (-1.25, 0.26 * HS, 0.12 * HS)):      # 手掌大：連爪子約 1.7 個頭
    d = DH_ * np.cos(a) + SX * np.sin(a) * 1.0; d /= np.linalg.norm(d); o = WRI + DH_ * (0.15 * HS - b0) + SX * np.sin(a) * 0.07 * HS; m = o + d * L * 0.55 + (0, 0.02, 0.06); e = m + (d * 0.75 + (0, -0.35, 0.15)) * L * 0.5; s.add(limb(o, m, 0.036 * HS, 0.028 * HS, bone='hand', mat='dark', k=0.012, **S), limb(m, e, 0.029 * HS, 0.025 * HS, bone='hand', mat='dark', k=0.006, **S), blob(m, (0.037 * HS,) * 3, bone='hand', mat='dark', k=0.008, **S)); c = d * 0.25 + V((0, -0.95, -0.25)); bl([e - (e - m) * 0.1, e + (e - m) * 0.2 + c * 0.03 * HS, e + (e - m) * 0.28 + c * 0.12 * HS, e + c * 0.23 * HS], [0.024, 0.031, 0.022, 0.002], [0.024, 0.029, 0.02, 0.002], np.cross(d, c), 'hand', 'claw', 8, 1.7, 0.008)

# ---------------------------------------------------------------- 翅膀的骨架：根 → 往外微垂 → 陡升到翼腕（高點）→ 手骨水平往外
UP = V([(0.12, 4.16, -0.13), (0.62, 3.91, -0.36), (1.22, 3.86, -0.54), (1.74, 4.24, -0.6), (2.04, 4.86, -0.58)]); UH = V([(2.04, 4.86, -0.58), (2.3, 5.08, -0.57), (2.9, 5.16, -0.55), (3.6, 5.12, -0.52)])
DN = V([(0.1, 3.83, -0.12), (0.52, 3.47, -0.34), (1.02, 3.12, -0.52), (1.48, 3.2, -0.58), (1.78, 3.6, -0.56)]); DH = V([(1.78, 3.6, -0.56), (2.04, 3.8, -0.55), (2.5, 3.74, -0.53), (2.95, 3.52, -0.5)])
for A, Q, b, k in ((UP, UH, 'wingA', 1.0), (DN, DH, 'wingB', 0.86)):
    c = catmull(A, 10); [s.add(limb(c[i], c[i + 1], (0.046 + 0.0036 * i) * k, (0.05 + 0.0036 * i) * k, bone=b if i < 5 else b + '2', mat='wing', k=0.02, **S)) for i in range(10)]; [s.add(limb(c[i] + (0, 0.036 + 0.0034 * i, 0), c[i + 1] + (0, 0.039 + 0.0034 * i, 0), 0.026, 0.026, bone=b if i < 5 else b + '2', mat='cap', k=0.006, **S)) for i in range(1, 10)]; s.add(tube(Q, [0.082 * k, 0.1 * k, 0.07 * k, 0.03 * k], 8, bone=b + '2', mat='wing', k=0.03, **S)); w, q = V(A[-1]), catmull(Q, 12); d = q[12] - q[4]; d /= np.linalg.norm(d); o = np.cross((0, 0, 1.0), d)
    # 鷹嘴：蓋住翼腕、往身體這側勾下來的骨節，後面拖著一片長甲
    bl([q[9] + o * 0.05 * k, q[5] + o * 0.09 * k, w + (V(Q[1]) - w) * 0.75 + o * 0.1 * k - d * 0.06 * k, w + (V(Q[1]) - w) * 0.4 - d * 0.2 * k + o * 0.02 * k, w - d * 0.25 * k - o * 0.17 * k], [0.03 * k, 0.085 * k, 0.11 * k, 0.075 * k, 0.004], [0.04 * k, 0.09 * k, 0.1 * k, 0.07 * k, 0.004], (0, 0, 1), b + '2', 'cap', 14, 1.6, 0.03)
    for i in range(4): t = q[6 + i] + o * (0.06 - 0.01 * i) * k; bl([t - d * 0.05, t + d * 0.16 * k + o * 0.05 * k, t + d * 0.42 * k + o * (0.13 - 0.02 * i) * k], [0.06 * k, 0.055 * k, 0.003], [0.05 * k, 0.04 * k, 0.003], (0, 0, 1), b + '2', 'cap', 6, 1.4, 0.02)

# 肩胛：翅膀不是插上去的，是背肌隆起、一層層深色羽甲順著往外包住翼根
for A, b, y0, k in ((UP, 'wingA', 4.2, 1.0), (DN, 'wingB', 3.87, 0.85)):
    c = catmull(A, 20); s.add(tube([(0.045, y0, -0.12), c[1] + (0, 0, -0.01), c[3], c[5]], [0.05 * k, 0.066 * k, 0.054 * k, 0.04 * k], 8, bone='chest', mat='dark', k=0.06, **S))
    for r_ in range(4):
        for j in range(3): o, e = c[r_ * 2], c[r_ * 2 + 4]; q = V((0, (0.045 - 0.05 * j) * k, -0.055 + 0.012 * abs(j - 1))); bl([o + q * (1.15 - 0.1 * r_), lerp(o, e, 0.5) + q * (1.3 - 0.1 * r_), e + q * (1.25 - 0.1 * r_)], [0.03 * k, 0.04 * k, 0.003], [0.012, 0.016, 0.003], (0, 0.2 - 0.4 * j, -1), 'chest' if r_ < 2 else b, 'dark', 6, 1.35, 0.006)
# 背：深色的脊椎一節節往下，兩側往外上方掃的白色肋甲；腰上一圈橄欖金的腰帶
for i in range(11): y = 4.37 - i * 0.084; o = on((0, y, -0.4), 0.0)[0][0]; bl([o + (0, 0.03, -0.004), o + (0, -0.03, -0.03), o + (0, -0.1, -0.022)], [0.026, 0.04, 0.003], [0.02, 0.026, 0.003], (0, 0.1, -1), 'neck' if y > 4.33 else 'chest' if y > 3.87 else 'spine', 'dark', 6, 1.4, 0.008, side=False)
for i in range(5): y = 4.02 - i * 0.078; leaf([tp(np.pi - 0.3, y), tp(np.pi - 0.62, y + 0.025), tp(np.pi - 1.05 - 0.05 * i, y + 0.1)], 0.04, 'chest' if y > 3.87 else 'spine', 'white', lift=(0.0, 0.012, 0.03), th=0.013)
# 腰後一條細邊；前面的 V 形收邊在 look() 裡畫
s.add(tube([on(tp(a, 3.46 - 0.06 * np.exp(-((np.pi - a) / 0.45) ** 2)), 0.006)[0][0] for a in np.linspace(2.75, np.pi, 6)], [0.012] * 2, 12, bone='hips', mat='cap', k=0.005, **S))
bl([on((0, y, -0.4), l)[0][0] for y, l in ((3.49, 0.01), (3.41, 0.03), (3.29, 0.034), (3.16, 0.02))], [0.03, 0.062, 0.05, 0.003], [0.014, 0.022, 0.02, 0.003], (0, 0, -1), 'hips', 'cap', 10, 1.4, 0.006, side=False)

# ---------------------------------------------------------------- 頭：臉是另外一件（visage.py），這裡只補後腦與脖子；羽髮在 feathers() 裡從髮際長出來
D = 0.137; FACE = V((0, 4.783, 0.105)); EYE = V((0, 6.595, 1.11))          # 兩眼的距離、兩眼中點在世界的位置；EYE＝上色用的座標裡兩眼中點（兩眼距離 0.643）
s.add(blob(grow((0, 4.862, -0.03)), V((0.139, 0.15, 0.158)) * HK, bone='head', mat='white', k=0.03), limb((0, 4.42, -0.047), grow((0, 4.76, -0.03)), 0.08, 0.088, bone='neck', k=0.05))

PIECES = [(s, 1)]

PR = ('armU', 'armL', 'legU', 'legL', 'wingA', 'wingB'); at3 = lambda p: tuple(float(x) for x in p)
BONES = [('root', None, (0, 0, 0)), ('hips', 'root', (0, 3.3, 0)), ('spine', 'hips', (0, 3.6, 0)), ('chest', 'spine', (0, 3.87, 0)), ('neck', 'chest', (0, 4.38, -0.03)), ('head', 'neck', at3(grow((0, 4.62, 0.0)))), ('hair', 'head', at3(grow((0, 4.86, -0.1)))), ('tail', 'hips', (0, 3.3, -0.2))]
BONES += pair('armU', 'chest', at3(SHO)) + pair('armL', 'armU', at3(ELB), PR) + pair('hand', 'armL', at3(WRI), PR)
BONES += pair('legU', 'hips', at3(HIP)) + pair('legL', 'legU', at3(KNE), PR) + pair('foot', 'legL', at3(HOC), PR)
BONES += pair('wingA', 'chest', at3(UP[0])) + pair('wingA2', 'wingA', at3(UP[2]), PR) + pair('wingB', 'chest', at3(DN[0])) + pair('wingB2', 'wingB', at3(DN[2]), PR)
NAMES = [b[0] for b in BONES]


PEARL = (0x50535c, 0x94979c, 0xc2c4c1, 0xe2e4de)      # 臉、脖子、鎖骨共用的膚色：偏灰的珍珠白
BC, BR = (0.148, 4.095), (0.152, 0.16)      # 從正面看胸的中心與半徑


def cup(x, y):
    """正面看：rho＝離胸中心多遠（1＝邊緣）；s＝往外下方多深、p＝沿著羽邊的位置；羽片蓋住 s 大於 edge(p) 的那一側，上半與內側是露出來的。"""
    u, v = (x - BC[0]) / BR[0], (y - BC[1]) / BR[1]; return np.hypot(u, v), 0.55 * u - 0.835 * v, 0.835 * u + 0.55 * v
edge = lambda p: -0.12 - 0.25 * p * p
OLIVE = ([3.06, 3.2, 3.32, 3.42, 3.5, 3.6, 3.7, 3.78, 3.83, 3.87, 3.905, 3.94], [0.1, 0.17, 0.22, 0.24, 0.22, 0.18, 0.17, 0.18, 0.2, 0.235, 0.3, 0.4])      # 腹甲的半寬（由下往上）：胯前一片 V、腰間的邊藏在羽甲底下、由羽尖修出鋸齒，胸下往兩側展開，接到腰側羽甲的上緣


def tone(k):
    """皮膚的分區：腰腹與大腿下半是青銅色鱗甲、前臂往手漸黑、膝下是深綠，其餘是白羽；邊界是羽尖狀的鋸齒。"""
    P = k.V; x, y = np.abs(P[:, 0]), P[:, 1]; jag = 0.09 * np.abs(((np.arctan2(P[:, 0], P[:, 2]) * 4.5) % 1.0) - 0.5) * 2 + 0.03 * noise(P * 9); arm = smooth(0.4, 0.46, x) * smooth(2.62, 2.72, y); rho, _, _ = cup(x, y); Q = P * (np.sign(P[:, :1]) * (1, 0, 0) + (0, 1, 1))
    t = (Q - ELB) @ (WRI - ELB) / float((WRI - ELB) @ (WRI - ELB)); fore = arm * smooth(-0.12, 0.05, t + jag * 0.5); dk = np.maximum(fore * smooth(0.35, 0.8, t), smooth(2.2, 1.7, y) * (1 - arm)); core = (1 - arm) * smooth(3.07, 3.12, y) * smooth(4.0, 3.985, y) * smooth(1.0, 1.03, rho) * smooth(-0.1, -0.05, P[:, 2]) * smooth(0.012, 0.0, x + jag * 0.06 * smooth(3.85, 3.75, y) - np.interp(y, *OLIVE)); thigh = (1 - arm) * smooth(2.9, 2.82, y + jag * 0.6); ol = np.clip(np.maximum.reduce([core, thigh, fore]) - dk, 0, 1); bare = ((1 - arm) * smooth(3.08, 3.18, y) + arm * (1 - smooth(0.0, 0.05, fore))) * (1 - ol); return {'belly': (core * (1 - dk)).astype(np.float32), 'dk': dk.astype(np.float32), 'ol': ol.astype(np.float32), 'bare': bare.astype(np.float32), 'keep': (bare * smooth(3.9, 3.98, y) * smooth(-0.12, -0.06, P[:, 2])).astype(np.float32)}


mix3 = lambda a, b, t: a * (1 - t) + b * t


def push(k): V_ = k.V; d = k.g('dark') + k.g('olive') + k.g('plume') + k.g('cap'); k.push(d * 0.004 * noise(V_ * 9) + k.g('white') * 0.003 * noise(V_ * 7))


def look(V, N, f):
    m = lambda k: f.get(k, 0 * f['T']); T, cv = f['T'], np.clip(f['cv'], -1, 1); sk, dk, ol = m('skin'), m('dk'), m('ol'); down, claw, wing = sk * (1 - dk - ol), m('claw'), m('wing') + m('cap'); belly = m('belly'); white, dark, olive, plume = m('white') + down, m('dark') + sk * dk, m('olive') + sk * ol, m('plume') + m('green') + m('talon'); w = warp(V, 0.02, 6)
    mid, fine = fbm(V * 5, 3), fbm(V * 42, 3)
    def shingle(P, a, b):   # 錯開的瓦片：a 橫、b 直的間距；回傳 (片內由根到尖 0～1, 離邊距離, 每片亂數)
        c0 = np.sign(P[:, 0]) * smooth(3.13, 2.93, P[:, 1]) * 0.27; th = np.arctan2(P[:, 0] - c0, P[:, 2]) * 0.24; y = -P[:, 1] / b; best = np.full(len(P), -1.0); ed, rn = np.zeros(len(P)), np.zeros(len(P))
        for o in (1, 0):
            r = np.floor(y) - o; c = (th / a + 0.5 * (r % 2)); i = np.floor(c); x = np.abs(c - i - 0.5) * 2; t = (y - r) / 2; e = 1 - np.hypot(x * 0.92, np.maximum(t - 0.45, 0) / 0.55); ok = (e > 0) & (best < 0); best = np.where(ok, t, best); ed = np.where(ok, e, ed); z = np.sin(r * 12.9898 + i * 78.233) * 43758.5453; rn = np.where(ok, z - np.floor(z), rn)
        return np.maximum(best, 0), ed, rn
    t1, e1, r1 = shingle(warp(V, 0.012, 9), 0.034, 0.045); barb = noise(np.column_stack([V[:, 0] * 60 + V[:, 1] * 50, V[:, 1] * 22, V[:, 2] * 60])); _, e2, r2 = cells(w * (1, 0.62, 1), 0.036, 5); sc = smooth(0.0, 0.3, e2); groove = crease(w * (9, 2.2, 9), 0.09); line = noise(warp(V, 0.012, 15) * (60, 7, 60)); lam = noise(np.column_stack([T * 90, V[:, 0] * 6, V[:, 2] * 6])); vein = m('white') * noise(np.column_stack([V[:, 0] * 48, V[:, 1] * 9, V[:, 2] * 48]))
    ax, vy = np.abs(V[:, 0]), V[:, 1]; fz = smooth(0.0, 0.03, V[:, 2]); rho, cs, cp = cup(ax, vy); trim = smooth(0.06, 0.12, cs - edge(cp)) * smooth(1.06, 1.0, rho) * fz      # 護胸羽片底下的襯底（羽片是卡片）
    def frond(b, t, w): b, t = V_(b), V_(t); d = t - b; L = np.hypot(*d); q = np.column_stack([ax, vy]) - b; k = q @ d / L ** 2; return smooth(0.0, 0.0045, w * np.sin(np.pi * np.clip(k, 0, 1) ** 0.75) - np.abs(q @ (-d[1], d[0]) / L)) * (k > 0) * (k < 1)
    V_ = lambda q: np.array(q, float); gem = np.maximum.reduce([frond((0, 4.16), (0, 4.325), 0.021), frond((0, 4.215), (0, 4.085), 0.015), frond((0.002, 4.17), (0.062, 4.285), 0.014), frond((0.002, 4.16), (0.05, 4.222), 0.011)]) * fz      # 胸口正中：橄欖金的葉形飾
    vtrim = smooth(0.011, 0.006, np.abs(ax - np.interp(vy, OLIVE[0], OLIVE[1]))) * smooth(3.45, 3.4, vy) * smooth(3.08, 3.11, vy) * fz      # 胯前 V 形的金色收邊
    band = smooth(3.79, 3.85, vy); ch = 0.5 + 0.5 * np.sin((vy + ax * 0.85) * 95); vi = np.abs(np.sin(vy * 26)) * 0.05; arc = lambda r, d=0.012: smooth(d, d * 0.3, np.abs(rho - r)); an = np.arctan2(vy - BC[1], ax - BC[0]); rib = smooth(0.8, 0.97, 0.5 + 0.5 * np.sin(an * 22 + rho * 9)) * smooth(1.05, 1.07, rho) * smooth(1.2, 1.17, rho)
    filig = mix3(np.maximum(smooth(0.86, 0.98, ch) * smooth(0.11, 0.05, ax), np.maximum(smooth(0.007, 0.002, np.abs(ax - vi)), smooth(0.006, 0.002, ax))), np.maximum.reduce([arc(1.05), arc(1.21), 0.7 * rib]), band)      # 腹甲的刻紋：腰間是中線、藤紋與人字紋；胸下順著胸的弧線刻兩道邊與細肋
    fc = 1 - 0.9 * m('bare')      # 脖子、鎖骨是光滑的皮膚，不畫羽紋
    h = fc * down * (0.0016 * smooth(0, 0.25, e1) + 0.0014 * t1 + 0.0009 * barb) + 0.0022 * vein + (dark + olive) * (1 - 0.8 * belly) * (0.0036 * sc + 0.002 * line - 0.006 * groove) + 0.0022 * filig * belly + 0.003 * trim + 0.007 * np.maximum(gem, vtrim) + plume * (0.003 * line + 0.0015 * lam) + claw * 0.0012 * line + wing * (0.004 * line + 0.005 * np.sin(noise(w * (3, 9, 3)) * 9) * smooth(-0.2, 0.3, mid))
    c_white = ramp(0.68 + fc * (0.22 * t1 + 0.12 * (r1 - 0.5)) + 0.08 * barb + 0.1 * mid + 0.3 * cv, 0x3c4c42, 0x869a8a, 0xbccabb, 0xe4ecdc) * (0.9 + 0.1 * smooth(0.0, 0.16, e1))[:, None] * (1 + 0.12 * vein)[:, None]
    c_white = mix(c_white, ramp(0.8 + 0.05 * mid + 0.02 * fine + 0.1 * cv, *PEARL) * mix(rgb(0xffffff), rgb(0xb3aeb0), smooth(4.44, 4.24, V[:, 1])[:, None]), (m('bare') * 0.95)[:, None]); gild = smooth(0.3, 0.85, cv); c_dark = ramp(0.34 + 0.2 * mid + 0.2 * (r2 - 0.5) + 0.16 * line + 0.34 * cv, 0x030606, 0x0a1614, 0x1a322a, 0x3a5442, 0x7f8a5e) * (1 - 0.6 * groove - 0.4 * (1 - sc))[:, None]
    c_olive = ramp(0.4 + 0.2 * mid + 0.18 * (r2 - 0.5) + 0.2 * line + 0.4 * cv, 0x120f05, 0x352d10, 0x6b5e25, 0xa09448, 0xd6cc86) * (1 - 0.5 * groove - 0.3 * (1 - sc))[:, None]
    c_belly = mix(ramp(0.42 + 0.18 * mid + 0.12 * line, 0x0f1108, 0x24260f, 0x423f1c, 0x6b6430), rgb(0x9a8c4c), (filig * 0.42)[:, None]); c_olive = mix(c_olive, c_belly, belly[:, None])
    # 腿羽：上面青銅綠、往下轉黑；每片根深尖亮，中間一條羽軸
    yy = smooth(2.45, 1.35, V[:, 1]); c_pl = mix(ramp(0.25 + 0.55 * T + 0.2 * line + 0.25 * cv, 0x141204, 0x42401a, 0x7f7c38, 0xbdb868), ramp(0.2 + 0.5 * T + 0.22 * line + 0.3 * cv, 0x030606, 0x0c1a18, 0x234036, 0x5d7a5c), yy[:, None])
    col = c_white * white[:, None] + c_dark * dark[:, None] + c_olive * olive[:, None] + c_pl * m('plume')[:, None] + ramp(T + 0.14 * line, 0x0e1c0c, 0x2c5a22, 0x6fa648, 0xc2e8a0) * m('green')[:, None] + ramp(0.1 + 0.8 * T + 0.12 * line + 0.2 * cv, 0x100c0a, 0x2c120c, 0x6a2414, 0xb4552c) * m('talon')[:, None] + ramp(T * 1.05 + 0.08 * line + 0.05 * lam, 0x0c1412, 0x2a120c, 0xa83412, 0xf0742a, 0xffc070) * claw[:, None] + ramp(0.42 + 0.22 * mid + 0.26 * line + 0.42 * cv, 0x141008, 0x3a3018, 0x716436, 0xb8ab72) * wing[:, None]
    emi = rgb(0xff5a18) * (claw * smooth(0.55, 1.0, T) * 0.1)[:, None]
    col = np.clip(col * (1 + (1 - 0.75 * m('bare')) * (0.35 * np.clip(cv, 0, 1) - 0.6 * np.clip(-cv, 0, 1)))[:, None], 0, 1)      # 光滑的皮膚不壓暗凹處，鎖骨才不會髒
    col = mix(col, ramp(0.7 + 0.2 * mid, 0x8d949a, 0xc2c8ca, 0xeef1f0), trim[:, None]); col = mix(col, ramp(0.45 + 0.3 * fine + 0.25 * mid, 0x1c1808, 0x4c4218, 0x8a7a34, 0xc8b768), np.maximum(gem, vtrim)[:, None])
    return col, np.clip(0.6 * white + 0.46 * (dark + olive) + 0.45 * plume + 0.28 * claw + 0.42 * wing + 0.3 * m('eye') + 0.4 * m('lip') + 0.12 * fine + 0.2 * groove * (dark + olive), 0.15, 1), 0.4 * (olive + 0.7 * dark) * gild + 0.35 * wing, emi, h


@functools.lru_cache(None)
def bust():
    """臉（世界座標）：頂點、面、眼球標記、上下眼瞼。"""
    o = visage.build(); (A, AF), (B, BF) = o['skin'], o['eye']
    return (np.vstack([A, B]) * D + FACE).astype(np.float32), np.vstack([AF, BF + len(A)]), np.r_[np.zeros(len(A)), np.ones(len(B))].astype(np.float32), o['up'], o['low']


# 頭皮的座標：以臉的正面為軸，th＝離軸的角度、ph＝繞軸的角度（0＝外側、90 度＝頭頂）；絨羽從 hairline(ph) 這條線開始往後長
SKULL = V((0, 4.862, -0.03))
hairline = lambda ph: np.interp(np.degrees(ph), [-60, -30, -10, 0, 11, 30, 57, 72, 90], [0.98, 0.85, 0.6, 0.43, 0.3, 0.27, 0.31, 0.4, 0.58])


def face():
    """臉這一件：底模 → 跟雕刻件同格式的高模。"""
    X, f, eye, up, low = bust(); up, low = up * 0.643 + EYE, low * 0.643 + EYE; U, L = cKDTree(up), cKDTree(low); e0 = up.mean(0) * 0.5 + low.mean(0) * 0.5; ew = (up[-1, 0] - up[0, 0]) / 2; eh = up[:, 1].max() - low[:, 1].min()

    def look(P3, N, f):
        P3 = shrink(P3); P = (P3 - FACE) / D * 0.643; P = np.column_stack([np.abs(P[:, 0]), P[:, 1:]]) + EYE; x, y, z = P.T; e = f['eye'] > 0.5; sk = 1.0 - e; cv = np.clip(f['cv'], -1, 1); mid, fine = fbm(P * 2.4, 3), fbm(P * 16, 3); du, dl = U.query(P)[0], L.query(P)[0]; front = smooth(0.5, 0.8, z)
        # 皮膚：偏灰的珍珠白；額頭中央到鼻梁一道冷白的亮帶；眼周一圈灰紫；鼻尖帶一點暖棕
        edge = smooth(0.55, 0.95, np.hypot(x / 0.78, (y - 6.35) / 1.2)); ang = np.arctan2(y - 6.3, x); barb = noise(np.column_stack([ang * 30 + 1.5 * mid, np.hypot(x, y - 6.3) * 5, z * 5])) * edge; col = ramp(0.8 + 0.05 * mid + 0.03 * fine + 0.18 * barb + 0.14 * cv, 0x6a6a6e, 0xaaa9a7, 0xd6d5d0, 0xf1f0ea)
        bw = np.interp(y, [6.2, 6.6, 6.85, 7.3], [0.05, 0.065, 0.16, 0.32]); blaze = smooth(bw * 2.2, 0, x) * smooth(6.17, 6.42, y) * front; col = mix(col, rgb(0xf4f9ff), (blaze * 0.85)[:, None])
        y0 = e0[1]; u, v = (x - e0[0]) / ew, (y - y0) / eh; ring_ = np.exp(-(np.maximum(np.hypot(u / 1.15, v / 0.95) - 0.75, 0) / 0.42) ** 2) * front * (1 - 0.8 * blaze); inner = np.exp(-((x - e0[0] + ew * 0.95) / 0.09) ** 2 - ((y - y0 - 0.02) / 0.15) ** 2) * front * (1 - blaze); col = mix(col, col * rgb(0x7d7688), (np.clip(ring_ * 0.5 + inner * 0.3, 0, 1))[:, None])
        brow = np.exp(-((v - 1.15 - 0.25 * np.clip(u, -1, 1.4)) / 0.55) ** 2) * smooth(-1.7, -0.7, u) * smooth(2.3, 1.2, u) * front; col = mix(col, rgb(0x94867b) * (1 + 0.25 * noise(np.column_stack([x * 16 - y * 10, x * 60 + y * 90, z * 0])))[:, None], (brow * 0.5 * (1 - blaze))[:, None])      # 眉骨上一抹灰棕的細絨，接進髮際
        tip = np.exp(-(x / 0.05) ** 2 - ((y - 6.298) / 0.055) ** 2) * front; col = mix(col, rgb(0xc6ae96), (tip * 0.55)[:, None]); hole = np.exp(-((x - 0.042) / 0.018) ** 2 - ((y - 6.238) / 0.012) ** 2) * front; col = mix(col, rgb(0x6b5a58), (hole * 0.6)[:, None])      # 鼻頭一點暖棕、鼻孔只是淡淡一抹
        fold = np.exp(-((du - 0.04) / 0.007) ** 2) * (y > y0) * np.interp(u, [-0.9, -0.4, 0.8, 1.1], [0, 1, 1, 0]) * front * sk; col = mix(col, rgb(0x8d8088), (fold * 0.38)[:, None])      # 雙眼皮
        # 髮際：細絨直接從皮膚長出來，根部灰棕、往後轉白；邊界是一撮撮長短不一的毛尖
        ds = P3 - SKULL; th, ph = np.arctan2(np.hypot(ds[:, 0], ds[:, 1]), ds[:, 2]), np.arctan2(ds[:, 1], np.abs(ds[:, 0])); hs = noise(np.column_stack([ph * 26, th * 3, th * 0])); hf = noise(np.column_stack([ph * 70, th * 7, th * 0])); fur = smooth(-0.07, 0.05, th - hairline(ph) + 0.09 * hs + 0.03 * hf) * smooth(-1.25, -0.95, ph); wave = 0.5 + 0.5 * np.sin((th - hairline(ph)) * 34 + 2.2 * hs)
        col = mix(col, ramp(0.46 + 0.3 * smooth(0.35, -0.15, ph) + 0.18 * wave + 0.3 * hf + 0.2 * hs, 0x5c5048, 0x9a8c81, 0xd2cec9, 0xf4f6f7), (fur * 0.95)[:, None])
        # 唇：照嘴形畫，只比膚色深一點；嘴縫一道柔和的深線，中間重、兩端淡，唇峰與下唇底有一點影子
        my = 6.022 + 0.3 * x * x; e_ = np.sqrt(np.clip(1 - (x / 0.2) ** 2, 0, 1)); hu, hl = 0.056 * e_ ** 2.2 * (1 - 0.26 * np.exp(-(x / 0.028) ** 2)), 0.072 * e_ ** 2.6; yl = y - my; lp = np.where(yl > 0, smooth(hu + 0.012, hu * 0.6, yl), smooth(hl + 0.02, hl * 0.5, -yl)) * smooth(0.205, 0.165, x) * front
        col = mix(col, ramp(np.where(yl > 0, 0.36, 0.66) + 0.05 * fine + 0.1 * cv, 0x5c4c4e, 0x957f7e, 0xc0aca7, 0xd8cbc6), (lp * 0.82)[:, None]); seam = np.exp(-(yl / (0.006 + 0.009 * e_ ** 2)) ** 2) * smooth(0.205, 0.11, x) * front; col = mix(col, rgb(0x2e2529), (seam * 0.88)[:, None]); col = col * (1 - 0.13 * np.exp(-((yl + 0.105) / 0.03) ** 2 - (x / 0.1) ** 2) * front)[:, None]
        # 上眼瞼一道細細的深線（眼尾稍重），下眼瞼是濕潤的亮邊
        lw = np.interp(u, [-1, -0.3, 0.5, 1.0, 1.3], [0.018, 0.036, 0.052, 0.05, 0.004]); flick = smooth(0.012, 0.004, np.abs(y - (y0 + 0.02 + 0.5 * (x - e0[0] - ew)))) * smooth(0.98, 1.05, u) * smooth(1.32, 1.1, u); ln = np.maximum(smooth(lw, lw * 0.45, du) * (y > y0 - 0.03) * smooth(1.3, 1.1, u), flick) * front; col = mix(col, rgb(0x1b1a21), (np.clip(ln, 0, 1) * sk * 0.94)[:, None]); wet = smooth(0.022, 0.008, dl) * front * sk * (1 - ln); col = mix(col, rgb(0xeef2f2), (np.clip(wet, 0, 1) * 0.6)[:, None])
        # 額頭的紋（照原圖量）：兩條線從頂端往下交叉，上面圍出一顆小菱形、下面一顆凹邊的大菱形，左右兩角往外拖出尖尾；外側再各一道斜線，底下一線收到眉心
        def seg(w_, *q): q = np.array(q, float); d = np.full(len(x), 9.0); wd = np.interp(np.arange(len(q)), np.arange(len(w_)) * (len(q) - 1) / (len(w_) - 1), w_); v_ = np.zeros(len(x)); [(lambda a, b, ka, kb: (lambda t: (lambda r: (np.copyto(v_, np.maximum(v_, smooth(1.0, 0.45, r / (ka + (kb - ka) * t))))))(np.hypot(x - a[0] - (b[0] - a[0]) * t, y - a[1] - (b[1] - a[1]) * t)))(np.clip(((x - a[0]) * (b[0] - a[0]) + (y - a[1]) * (b[1] - a[1])) / ((b - a) @ (b - a)), 0, 1)))(q[i], q[i + 1], wd[i], wd[i + 1]) for i in range(len(q) - 1)]; return v_
        c_ = lambda *q: catmull(q, 12); g = np.maximum.reduce([seg((0.012, 0.015), *c_((0.0, 7.3, 0), (0.05, 7.262, 0), (0.062, 7.205, 0), (0.0, 7.127, 0))[:, :2]), seg((0.015, 0.014, 0.013), *c_((0.0, 7.127, 0), (0.04, 7.072, 0), (0.1, 7.035, 0))[:, :2]), seg((0.013, 0.014, 0.016), *c_((0.1, 7.035, 0), (0.045, 7.0, 0), (0.0, 6.925, 0))[:, :2]), seg((0.014, 0.004), *c_((0.095, 7.035, 0), (0.15, 7.03, 0), (0.215, 7.018, 0))[:, :2]), seg((0.012, 0.014, 0.008), *c_((0.055, 7.25, 0), (0.12, 7.165, 0), (0.18, 7.09, 0), (0.245, 7.035, 0))[:, :2]), seg((0.017, 0.013, 0.005), (0.0, 6.93), (0.0, 6.85), (0.0, 6.775))]) * front * sk
        col = mix(col, ramp(0.6 + 0.3 * fine, 0x66542e, 0xa3854a, 0xdcc182), (g * 0.95)[:, None])
        # 眼睛：整顆是均勻的霧灰，沒有瞳孔也不分眼白；只有上緣被眼瞼壓暗、下緣稍微透光，像一顆磨過的灰石
        uu, vv = (x - e0[0]) / eh, (y - y0) / eh; ball = ramp(0.5 - 0.42 * vv + 0.03 * mid, 0x43484b, 0x5f6568, 0x7c8285, 0x999fa1) * (0.5 + 0.5 * smooth(0.0, 0.1, du))[:, None]; dot = 0.16 * np.exp(-((uu + 0.1) / 0.5) ** 2 - ((vv - 0.2) / 0.16) ** 2); ball = mix(ball, rgb(0xc9d3d8), dot[:, None])
        col = np.where(e[:, None], ball, col); emi = rgb(0xffd890) * (g * 0.035)[:, None] + col * (0.05 * sk * (1 - fur) + 0.06 * e)[:, None]; h = sk * (fur * (0.0016 * hf + 0.0022 * wave + 0.0014 * hs) + 0.0009 * barb + 0.0012 * g + 0.0003 * lp * noise(np.column_stack([x * 70, y * 8, z * 8]))); return np.clip(col, 0, 1), np.where(e, 0.2, 0.52 + 0.05 * fine + 0.15 * edge - 0.12 * lp - 0.15 * g), g * 0.5, emi, h

    n = normals(X, f); flds = {'eye': eye, 'cv': curvature(X, f, 12)}; t = smooth(HEAD[1] - 0.3, HEAD[1] - 0.18, X[:, 1]).astype(np.float32); w = {'head': t, 'neck': 1 - t}; zf = lambda k: lambda q_: np.where(q_[:, 2] > HEAD[2] + 0.02, *k)
    egg = lambda P: (0.62 - 0.3 * np.exp(-(P[:, 0] / 0.032) ** 2 - ((P[:, 1] - 4.727) / 0.045) ** 2))[:, None]      # 鼻子少磨一點，才挺
    calm = lambda P, N: (lambda q: q / np.linalg.norm(q, axis=1, keepdims=True))((1 - egg(P)) * N + egg(P) * (lambda r_: r_ / np.linalg.norm(r_, axis=1, keepdims=True))((P - (0, 4.83, -0.03)) / (0.125, 0.19, 0.15)))      # 六成照蛋形受光：明暗是柔和的一整片，五官旁邊不會有髒陰影
    X2 = grow(X).astype(np.float32); col, rough, metal, emi, _ = look(X2, n, flds); return dict(V=X2, F=f, col=col, rough=rough, metal=metal, emi=emi, weights=w, look=look, fields=flds, tris=9000, cage=0.012 * HK, normal=lambda P, N: calm(shrink(P), N), ao=0.35, gain=lambda q_: zf((3.4, 0.6))(shrink(q_)), front=lambda q_: shrink(q_)[:, 2] > HEAD[2] + 0.02)


def feathers():
    from plume import Plume, HEAD_SLOT
    p = Plume(BONES, HEAD_SLOT, (1024, 1536)); R = np.random.RandomState(9); Z = V((0, 0.12, 1)); D = lambda a, z=-0.1: V((np.sin(a), -np.cos(a), z))
    for A, Q, b, k, da in ((UP, UH, 'wingA', 1.0, 0.0), (DN, DH, 'wingB', 0.84, -0.3)):
        c, q = catmull(A, 60), catmull(Q, 20); on_ = lambda u: c[int(np.clip(u, 0, 1) * 60)]; two = lambda u: {b: 1 - smooth(0.36, 0.62, u), b + '2': smooth(0.36, 0.62, u)}; W2 = {b + '2': 1.0}; fan = lambda u: lerp(0.1, 0.62, smooth(0.2, 1.0, u)) + da * smooth(0.3, 1, u)
        def put(kind, o, a, L, w, W, bend=0.0, z=0.0, back=False, rows=8): d = D(a); e = D(a + np.pi / 2, 0); p.add(kind, [o + (0, 0, z), o + d * L * 0.36 + e * bend * L * 0.45 + (0, 0, z), o + d * L * 0.7 + e * bend * L * 0.3 + (0, 0, z * 0.8), o + d * L + (0, 0, z * 0.5 - 0.05 * L)], w, Z * (-1 if back else 1), W, rows=rows, flip=back)
        for i in range(25): u = lerp(0.0, 0.98, (i / 24) ** 1.12); put('second' if i % 2 else 'second2', on_(u), fan(u) + R.uniform(-0.02, 0.02), lerp(0.34, 1.3, u ** 1.2) * k * R.uniform(0.97, 1.04), lerp(0.06, 0.135, u), two(u), 0.05, -0.012 * (i % 3))   # 次級飛羽：從臂骨一根根垂下來
        for i in range(9): f = i / 8; put('prime', q[int(f * 17)], lerp(0.68, 1.36, f) + da + R.uniform(-0.015, 0.015), lerp(1.45, 2.4, f) * k, 0.155, W2, 0.08, 0.008 * i)   # 初級飛羽：從手骨扇形張開
        for r_ in range(3):      # 翼根正面：小羽順著臂骨一片疊一片，不露出骨架
            for i in range(13): u = (i + 0.5 * (r_ % 2)) / 13 * 0.62; o, e = on_(u), on_(u + 0.12); o = o + (0, (0.05 - 0.045 * r_) * k, (0.066 + 0.03 * u - 0.012 * abs(r_ - 1)) * k); e = e + (0, (0.03 - 0.075 * r_) * k, (0.085 + 0.03 * u) * k); p.add('lesser', [o, lerp(o, e, 0.5) + (0, 0, 0.006), e], 0.05 * k, (0, 0.45 - 0.4 * r_, 1), two(u), rows=4, cup=0.5)
        put('scythe', q[15] + (0, 0.02, 0), 1.5 + da * 0.9, 3.6 * k, 0.25, W2, 0.14, 0.09, rows=14)   # 前緣的鐮刀主羽，水平伸出去
        for back in (False, True):
            z = -1 if back else 1
            for i in range(23): u = lerp(0.0, 1.0, (i / 22) ** 1.1); put('cover' if i % 2 else 'cover2', on_(u), fan(u) + R.uniform(-0.03, 0.03), lerp(0.2, 0.82, u ** 1.1) * k, lerp(0.042, 0.095, u), two(u), 0.05, z * (0.046 + 0.034 * u + 0.006 * (i % 2)) * k, back, 6)
            for i in range(9): f = i / 8; put('cover' if i % 2 else 'cover2', q[int(f * 16)], lerp(0.7, 1.36, f) + da, lerp(0.95, 1.45, f) * k, 0.105, W2, 0.06, z * (0.055 + 0.006 * (i % 2)), back, 6)
            for i in range(8): f = i / 7; put('cover', q[int(f * 15)], lerp(0.75, 1.36, f) + da, lerp(0.5, 0.62, f) * k, 0.075, W2, 0.05, z * (0.085 + 0.004 * (i % 2)), back, 5)
            for r_, (n, l0, l1, zz) in enumerate(((26, 0.17, 0.36, 0.056), (28, 0.12, 0.2, 0.068))):
                for i in range(n): u = lerp(0.02, 1.0, (i + 0.5 * r_) / n); put('lesser', on_(u) + (0, (0.012 + 0.03 * r_) * (0.6 + 0.6 * u), 0), fan(u) + R.uniform(-0.05, 0.05), lerp(l0, l1, u) * k, lerp(0.036, 0.062, u), two(u), 0, z * (zz + 0.036 * u) * k, back, 4)
    ph_ = lambda kind, pts, w, *a, **k: p.add(kind, [grow(q) for q in pts], w * HK, *a, **k)      # 頭上的羽毛照原大小排，再跟著頭一起放大
    at_ = lambda *o: HEAD + V(o); h = {'head': 1.0}; X, _, eye, _, _ = bust(); q = np.random.RandomState(2).normal(size=(9000, 3)); q = q / np.linalg.norm(q, axis=1, keepdims=True) * (0.139, 0.15, 0.158) + (0, 4.862, -0.03); X = np.vstack([X[eye < 0.5], q]).astype(float);      # 臉＋後腦
    dr = X - SKULL; rr = np.linalg.norm(dr, axis=1); tree = cKDTree(dr / rr[:, None])
    def scalp(th, ph, lift): u = V((np.sin(th) * np.cos(ph), np.sin(th) * np.sin(ph), np.cos(th))); return SKULL + u * (float(rr[tree.query(u, k=6)[1]].max()) + lift), u
    # 頭皮的絨羽：從額頭紋路兩側的皮膚長出來，一層壓一層貼著頭往後、往外；越往後越長
    for r_ in range(15):
        L, w = min(0.1 + 0.014 * r_, 0.24), min(0.013 + 0.0022 * r_, 0.036); n = max(3, int(round(0.5 * np.sin(min(0.5 + 0.12 * r_, 1.5)) / (w * 1.3))))
        for i in range(n):
            ph = lerp(-0.95, 1.6, (i + 0.5 * (r_ % 2) + R.uniform(-0.3, 0.3)) / n); th = hairline(ph) + 0.012 + 0.11 * r_ + R.uniform(-0.045, 0.045); up_ = R.uniform(0.6, 1.5); sw = R.uniform(-0.12, 0.12) + 0.1 * np.cos(ph) * (1 if ph > 0.3 else -1)
            if th > 2.4 or (ph < -0.6 and th > 1.4): continue
            e = [scalp(th + t * L / 0.2, ph + t * sw, l_ * up_) for t, l_ in ((0, -0.003), (0.33, 0.003 + 0.0004 * r_), (0.66, 0.006 + 0.0008 * r_), (1, 0.01 + 0.0018 * r_))]; ph_(('fur', 'fur2')[(i + r_) % 2], [c for c, _ in e], w * R.uniform(0.8, 1.3), np.mean([u for _, u in e], 0), h, rows=5, cup=0.3)
    for i in range(9): f = (i % 5) / 4.5; o = at_(0.012 + 0.1 * f, 0.215 - 0.05 * (i // 5) - 0.05 * f, -0.13 - 0.035 * (1 - f)); L = 0.42 * R.uniform(0.85, 1.15); ph_('sail' if i % 2 else 'fluff', [o, o + V((0.03 + 0.03 * f, -0.08, -0.1)) * (L / 0.42), o + V((0.05 + 0.07 * f, -0.23, -0.13)) * (L / 0.42), o + V((0.07 + 0.12 * f, -0.4, -0.12)) * (L / 0.42)], 0.07, (0.3 * f, 0.5, -1), h, rows=7, cup=0.45)
    # 框住臉的大絨羽：從太陽穴往外鼓、繞到顴骨旁往內收；下顎旁再一叢
    for q, w, u in (([(0.1, 0.135, 0.096), (0.137, 0.11, 0.09), (0.155, 0.055, 0.082), (0.15, -0.005, 0.082), (0.13, -0.055, 0.09)], 0.06, (0.7, 0.1, 1)), ([(0.105, 0.155, 0.06), (0.168, 0.145, 0.045), (0.214, 0.07, 0.035), (0.215, -0.02, 0.036), (0.186, -0.09, 0.046)], 0.056, (0.6, 0.2, 1)), ([(0.095, 0.17, 0.035), (0.16, 0.19, 0.015), (0.226, 0.15, 0.0), (0.268, 0.07, -0.005)], 0.05, (0.3, 0.35, 1)), ([(0.09, 0.18, 0.01), (0.17, 0.225, -0.01), (0.25, 0.21, -0.03), (0.31, 0.15, -0.04)], 0.05, (0.15, 0.45, 1)),
                    ([(0.15, -0.03, 0.062), (0.146, -0.085, 0.074), (0.122, -0.135, 0.088), (0.088, -0.16, 0.1)], 0.032, (0.8, -0.1, 1)), ([(0.186, -0.04, 0.026), (0.192, -0.11, 0.034), (0.168, -0.175, 0.05), (0.128, -0.215, 0.066)], 0.034, (0.8, -0.1, 1)), ([(0.18, 0.045, 0.02), (0.29, 0.035, 0.012), (0.4, 0.0, 0.0), (0.5, -0.055, -0.02)], 0.022, (0.1, 0.5, 1)), ([(0.18, 0.02, 0.008), (0.29, -0.015, 0.0), (0.4, -0.075, -0.012), (0.48, -0.145, -0.03)], 0.022, (0.1, 0.5, 1))): ph_('fluff' if len(q) == 5 else 'fluff2', [at_(*o) for o in q], w, u, h, rows=9, cup=0.45)
    for i in range(10): j = i % 5; a = lerp(-0.72, -1.4, (j + 0.5 * (i // 5)) / 4.5); L = (0.4, 0.5)[i // 5] * R.uniform(0.9, 1.1); d = V((np.cos(a), np.sin(a), -0.12)); o = at_(0.165 - 0.012 * j, 0.06 - 0.022 * j, -0.035 - 0.03 * (i // 5)); ph_(('fluff2', 'fluff')[i % 2], [o, o + d * L * 0.35 + (0.022, 0.012, 0), o + d * L * 0.7 + (0.02, 0, 0), o + d * L], 0.05, (0.35, 0.15, 1), {'head': 0.7, 'hair': 0.3}, rows=7, cup=0.45)
    # 灰綠的長羽：從腦後兩側斜斜披到肩外，背中間空出來看得到脊椎與翼根
    for i in range(9): f = i / 8; e = lerp(1.15, 0.72, f) * R.uniform(0.92, 1.08); o = at_(lerp(0.15, 0.1, f), 0.09 - 0.05 * f, lerp(-0.05, -0.13, f)); ph_('tress', [o, o + V((0.1, -0.12, -0.03)) * e, o + V((0.24, -0.42, -0.07)) * e, o + V((lerp(0.4, 0.16, f), -0.74, -0.1)) * e, o + V((lerp(0.52, 0.2, f), -1.0, -0.1)) * e], 0.062, (0.5, 0.2, 1) if i % 2 else (0.7, 0.2, -0.6), {'head': 0.3, 'hair': 0.7}, rows=9, cup=0.35)
    for q, w in (([(0.09, 0.12, -0.12), (0.26, 0.1, -0.2), (0.48, -0.12, -0.26), (0.68, -0.5, -0.29), (0.8, -0.98, -0.28)], 0.17), ([(0.09, 0.08, -0.13), (0.22, 0.02, -0.2), (0.38, -0.2, -0.25), (0.52, -0.52, -0.27), (0.6, -0.82, -0.27)], 0.15), ([(0.08, 0.15, -0.1), (0.24, 0.18, -0.17), (0.44, 0.08, -0.22), (0.62, -0.14, -0.25)], 0.12)): ph_('sail', [at_(*o) for o in q], w, (-0.15, 0.25, 1), {'head': 0.35, 'hair': 0.65}, rows=13, cup=0.3, flip=True)
    # 羽冠：根部像一對小翅膀往外張，再往上收成豎琴形；一根根羽片從主軸往外側排
    c = catmull([at_(0.05, 0.165, 0.02), at_(0.22, 0.27, -0.04), at_(0.42, 0.33, -0.07), at_(0.58, 0.5, -0.08), at_(0.65, 0.8, -0.06), at_(0.62, 1.1, -0.02), at_(0.5, 1.42, 0.03)], 60); tg = np.gradient(c, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True); out = np.column_stack([tg[:, 1], -tg[:, 0], 0 * tg[:, 0]])
    for z in (0.012, -0.012):
        for i in range(20): f = i / 19; j = int(f * 59); a = lerp(1.0, 0.16, f ** 0.8); d = tg[j] * np.cos(a) + out[j] * np.sin(a); L = lerp(0.3, 0.2, f); o = c[j] + (0, 0, z * (1 + (i % 2))); ph_('quill', [o - d * 0.02, o + d * L * 0.5 + out[j] * 0.01, o + d * L + tg[j] * 0.03], lerp(0.076, 0.033, f), (0.6 * (-1) ** i, 0.15, np.sign(z)), h, rows=6, cup=0.3)
    for i in range(13): f = i / 12 * 0.75; j = int(f * 59); a = lerp(0.8, 0.12, f ** 0.8); d = tg[j] * np.cos(a) + out[j] * np.sin(a); L = lerp(0.19, 0.12, f); [ph_('quill', [c[j] - d * 0.02 + (0, 0, z), c[j] + d * L * 0.5 + (0, 0, z * 1.3), c[j] + d * L + (0, 0, z)], lerp(0.045, 0.022, f), (-0.1, 0.15, np.sign(z)), h, rows=5, cup=0.3) for z in (0.034, -0.034)]
    ph_('crest', [c[j] - out[j] * 0.006 for j in (0, 12, 24, 36, 48, 59)], 0.05, (-0.2, 0.2, 1), h, rows=14, cup=0.6)
    # 頸根到肩胛上緣一排尖尖的棕羽
    for i in range(7): f = i / 6; o = V((0.045 + 0.17 * f, 4.41 - 0.06 * f, -0.12 - 0.03 * np.sin(f * 3))); d = V((0.35 + 0.75 * f, 0.75 - 0.6 * f, -0.45)); d /= np.linalg.norm(d); L = 0.24 * R.uniform(0.9, 1.15); p.add('brown', [o - d * 0.03, o + d * L * 0.5 + (0, 0.012, 0), o + d * L + (0.012, -0.01, 0)], 0.036, (0.1, 0.5, 1), {'chest': 1.0}, rows=6, cup=0.4)
    # 貼身的羽甲：胸口一層層往外下方壓、頸部、肩口、上臂；大腿上緣一圈往上翹的白羽
    def hug(kind, P, w, W, lift, flare=(0, 0, 0), rows=5, cup=0.5): c, n = on(catmull(P, 4), np.interp(np.linspace(0, 1, 5), np.linspace(0, 1, len(lift)), lift)); p.add(kind, c + np.linspace(0, 1, 5)[:, None] ** 2 * V(flare), w, n.mean(0), W, rows=rows, cup=cup)
    def surf(a, y, lift): r = np.linspace(0.02, 0.36, 137); d = V((np.sin(a), 0, np.cos(a))); P_ = V((0, y, 0)) + d * r[:, None]; k = int(np.max(np.flatnonzero(CORE.dist(P_.astype(F3)) < 0))); e = 0.012; n = np.array([float(CORE.dist((P_[k] + u).astype(F3)[None])[0] - CORE.dist((P_[k] - u).astype(F3)[None])[0]) for u in np.eye(3) * e]); n /= np.linalg.norm(n); return P_[k] + n * lift, n
    # 腰側：一片片長羽甲從胸下外側起，先往中間、再往下掃，像兩片小翅膀夾著腰；上一片壓著下一片的根
    def sweep(a0, y0, a1, y1, w, W, up): e = [surf(lerp(a0, a1, t ** 0.85), lerp(y0, y1, t ** 1.1), l_ + up) for t, l_ in ((0.0, 0.0), (0.2, 0.007), (0.4, 0.013), (0.6, 0.019), (0.8, 0.028), (1.0, 0.042))]; p.add('plate', [c for c, _ in e], w, np.mean([m for _, m in e], 0), W, rows=7, cup=0.35)
    mid_ = lambda y: {'chest': 0.5, 'spine': 0.5} if y > 3.8 else {'spine': 1.0} if y > 3.56 else {'spine': 0.5, 'hips': 0.5}
    for i in range(7): f = (i + 0.4) / 6.4; sweep(2.1, lerp(3.95, 3.53, f), 1.05, lerp(3.78, 3.31, f), 0.05, mid_(lerp(3.88, 3.47, f)), 0.002)      # 靠背那一排
    for i in range(10): f = i / 9; sweep(lerp(1.22, 1.6, f), lerp(3.925, 3.46, f), np.interp(f, [0, 0.3, 0.6, 1], [0.52, 0.3, 0.3, 0.5]), lerp(3.765, 3.28, f), lerp(0.04, 0.054, f), mid_(lerp(3.86, 3.42, f)), 0.006)      # 前面：第一片的根貼著胸下外側，跟腹甲的上緣相接
    for r_, (y, n, a0) in enumerate(((3.2, 9, 0.5), (3.27, 9, 0.62), (3.34, 9, 0.76), (3.41, 8, 0.95))):      # 骨盆：同樣的羽甲片一圈圈往下疊，前面讓出 V 形的腹甲，兩側與後面都包住
        for i in range(n): a = lerp(a0, 2.7, (i + 0.5 * (r_ % 2)) / (n - 0.5)); L = 0.17; o, m = surf(a, y, 0.003); dr_ = V((-np.cos(a), 0, np.sin(a))) * (0.05 if a < 2.2 else 0); e = on(np.array([o + dr_ * t + (0, -L * t, 0) for t in (0, 0.35, 0.7, 1)]), np.array([0.003, 0.014, 0.024, 0.034]))[0]; p.add('plate', list(e), 0.056 * R.uniform(0.94, 1.08), m, {'hips': 0.8, 'legU': 0.2} if r_ < 2 else {'hips': 1.0}, rows=6, cup=0.45)
    # 護胸：小羽片從下緣與外側往內上方一層層疊，尖端排成扇貝形的邊；外上角再往鎖骨挑出幾根尖羽
    def dome(s_, q, lift):      # 胸面上的點：(s, p) 是正面看的位置，超過輪廓就順著曲面繞到側面
        u, v = 0.55 * s_ + 0.835 * q, -0.835 * s_ + 0.55 * q; r = float(np.hypot(u, v)); a = np.arcsin(r) if r < 0.98 else np.arcsin(0.98) + (r - 0.98) * 1.3; k = np.sin(a) / max(r, 1e-6)
        return on(V((BC[0], BC[1], 0.13)) + V((u * k * BR[0], v * k * BR[1], np.cos(a) * 0.148)), lift)
    for r_ in range(7):
        for i in range(9):
            q = lerp(-1.0, 1.0, (i + 0.5 * (r_ % 2)) / 8.5); s1 = edge(q) - 0.02 + 0.23 * r_ + R.uniform(-0.02, 0.02)
            if np.hypot(s1 + 0.1, q) > (1.0 if r_ < 5 else 1.42) or (r_ > 4 and not -0.1 < q < 0.95): continue      # 最後兩排只包外側，繞到腋下前緣
            e = [dome(s1 + 0.46 * (1 - t), q * (1 + 0.1 * (1 - t)), l_ + 0.0014 * r_) for t, l_ in ((0, 0.001), (0.35, 0.006), (0.7, 0.01), (1, 0.014))]; p.add('plate', [c[0] for c, _ in e], 0.029 * R.uniform(0.94, 1.06), np.mean([m[0] for _, m in e], 0) + (0, 0.6, 0.3), {'chest': 1.0}, rows=5, cup=0.35)
    for i, (q0, s0, q1, s1, w) in enumerate(((0.8, 0.62, 1.2, 0.02, 0.034), (0.62, 0.8, 1.12, 0.2, 0.034), (0.95, 0.5, 1.36, 0.08, 0.032), (0.78, 0.72, 1.3, 0.3, 0.032))):      # 外上角：順著外側往上，尖端在胸口上緣往內收
        e = [dome(lerp(s0, s1, t) + 0.12 * np.sin(np.pi * t), lerp(q0, q1, t), l_ + 0.002 * i) for t, l_ in ((0, 0.003), (0.3, 0.008), (0.6, 0.012), (0.85, 0.017), (1, 0.024))]; p.add('plate', [c[0] for c, _ in e], w, np.mean([m[0] for _, m in e], 0) + (0, 0.2, 0.2), {'chest': 1.0}, rows=7, cup=0.35)
    d = (ELB - SHO) / np.linalg.norm(ELB - SHO)
    for r_, (t0, n, L, w) in enumerate(((0.3, 5, 0.3, 0.046), (0.16, 6, 0.32, 0.048), (0.02, 6, 0.32, 0.048), (-0.12, 5, 0.28, 0.042))):
        for i in range(n): a = lerp(-1.1, 1.5, (i + 0.5 * (r_ % 2)) / (n - 0.5)) + np.pi / 2; e = lambda t: SHO + d * t * 0.5 + V((np.sin(a) * 0.125, 0.11 * np.sin(a), np.cos(a) * 0.125)); hug('down', [e(t0), e(t0 + L * 0.8), e(t0 + L * 1.6)], w, {'armU': 0.75, 'chest': 0.25}, (0.008, 0.028 + 0.004 * r_, 0.05 + 0.006 * r_), (0.05, 0.03, 0), 5)
    for r_, (t0, n, L, w) in enumerate(((0.36, 11, 0.46, 0.066), (0.46, 11, 0.4, 0.062), (0.56, 10, 0.3, 0.055))):     # 大腿：由下往上、往外翹
        for i in range(n):
            a = lerp(-1.25, 3.0, (i + 0.5 * (r_ % 2)) / n); q = L * (0.75 + 0.45 * max(0, np.sin(a))); o = ring(HIP, KNE, t0, a, 0.16); fl = o - lerp(HIP, KNE, t0); fl /= np.linalg.norm(fl); p.add('fluff2' if i % 2 else 'fluff', [o, o + fl * 0.045 + (0, q * 0.4, 0), o + fl * (0.09 + 0.03 * (2 - r_)) + (0, q * 0.8, 0), o + fl * (0.17 + 0.04 * (2 - r_)) + (0, q, 0)], w, fl, {'legU': 0.9, 'hips': 0.1}, rows=6, cup=0.4)
    for x, L, sw in ((0.05, 1.5, 0.12), (0.13, 1.75, 0.3), (0.2, 1.35, 0.42)): o = V((x, 3.41, -0.2)); p.add('second', [o, o + (sw * 0.3, -L * 0.3, -0.22), o + (sw * 0.8, -L * 0.7, -0.3), o + (sw * 1.1, -L, -0.36)], 0.09, (0.1, 0.2, -1), {'tail': 1.0}, rows=9)      # 腰後的長尾羽
    return p


def extra(): return [feathers().prim('garuda_feather')]


torso = lambda c: (np.abs(c[:, 0]) < 0.31) & (c[:, 1] > 3.08) & (c[:, 1] < 4.36) & (c[:, 2] > 0.0)      # 軀幹正面：自成一塊、像素密度加倍，護胸的金邊與腹甲的刻紋才夠細
def surface(h): b = part(s, h, NAMES, push, look, 20000, 0.03, sharp=None, soft=0.008, bone_soft=0.05, more=tone); return [{**b, 'keep': b['fields']['keep'], 'front': torso, 'gain': lambda c: np.where(torso(c), 2.1, 1.0)}, face()]
