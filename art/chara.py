"""八個職位的角色：同一副身體，換髮型、服裝、武器。面向 +z，所以角色的右手在 -x（骨頭 .L）、左手在 +x（骨頭 .R）。
每個角色分成身體、頭髮（含帽子、面罩）、臉三件各自雕刻，臉用最細的格子。"""
import numpy as np
from sculpt import *
import face

H, VIEW = 0.0085, ((0, 1.05, 0), 5.2)
MALE = ('MT', 'OT', 'D1', 'H2', 'LA'); DROP = 0.064   # 頭部零件的座標都以原本較高的位置寫，雕好後整顆往下移這麼多
S = dict(side=True); A = dict(sym=False)
HAND = np.array([0.5, 1.0, 0.03]); PR = ('armU', 'armL', 'hand', 'legU', 'legL')
BONES = [('root', None, (0, 0, 0)), ('hips', 'root', (0, 1.0, 0)), ('spine', 'hips', (0, 1.1, 0)), ('chest', 'spine', (0, 1.26, 0)), ('neck', 'chest', (0, 1.545, -0.015)), ('head', 'neck', (0, 1.67 - DROP, -0.005)), ('hair', 'head', (0, 1.85 - DROP, -0.1)), ('cape1', 'chest', (0, 1.47, -0.13)), ('cape2', 'cape1', (0, 0.98, -0.2))]
BONES += pair('armU', 'chest', (0.185, 1.5, 0)) + pair('armL', 'armU', (0.36, 1.25, 0), PR) + pair('hand', 'armL', (0.47, 1.045, 0.025), PR) + pair('wp', 'hand', HAND, PR)
BONES += pair('legU', 'hips', (0.095, 0.97, 0)) + pair('legL', 'legU', (0.115, 0.52, 0.015), PR) + pair('foot', 'legL', (0.125, 0.1, -0.015), PR)


def human(s, top='cloth', arm='cloth', glove='leather', leg='dark', boot='leather', boot_top=0.44, bare_face=True):
    s.add(blob((0, 1.0, 0), (0.145, 0.11, 0.11), bone='hips', mat=leg, k=0.06), blob((0, 1.15, 0), (0.12, 0.13, 0.09), bone='spine', mat=top, k=0.08), blob((0, 1.36, 0.005), (0.16, 0.18, 0.115), bone='chest', mat=top, k=0.08), blob((0.07, 1.4, 0.07), (0.075, 0.075, 0.055), bone='chest', mat=top, k=0.04, **S),
          limb((0, 1.49, 0), (0.17, 1.5, 0), 0.07, 0.06, bone='chest', mat=top, k=0.05, **S),
          limb((0.185, 1.5, 0), (0.36, 1.25, 0), 0.06, 0.044, bone='armU', mat=arm, k=0.04, **S), limb((0.36, 1.25, 0), (0.46, 1.06, 0.022), 0.045, 0.034, bone='armL', mat=arm, k=0.02, **S), limb((0.385, 1.2, 0.005), (0.465, 1.05, 0.023), 0.05, 0.043, bone='armL', mat=glove, k=0.006, **S),
          blob((0.487, 1.02, 0.027), (0.03, 0.045, 0.038), (0, 0, 0.5), bone='hand', mat=glove, k=0.02, **S), limb((0.475, 1.02, 0.055), (0.49, 0.985, 0.075), 0.014, 0.011, bone='hand', mat=glove, k=0.01, **S))
    for i in range(4): z = 0.052 - i * 0.0185; s.add(tube([(0.503, 0.995, z), (0.522, 0.965, z), (0.51, 0.94, z)], [0.013, 0.012, 0.0095], 4, bone='hand', mat=glove, k=0.006, **S))
    s.add(limb((0.085, 0.95, 0), (0.115, 0.52, 0.015), 0.084, 0.062, bone='legU', mat=leg, k=0.04, **S), limb((0.115, 0.52, 0.015), (0.125, 0.12, -0.015), 0.06, 0.042, bone='legL', mat=leg, k=0.03, **S), blob((0.12, 0.38, -0.025), (0.052, 0.13, 0.055), bone='legL', mat=leg, k=0.03, **S),
          limb((0.117, boot_top, 0.005), (0.125, 0.12, -0.012), 0.072, 0.054, bone='legL', mat=boot, k=0.01, **S), cyl((0.117, boot_top + 0.02, 0.005), (0.117, boot_top - 0.012, 0.005), 0.079, 0.076, bone='legL', mat='trim', k=0.003, **S),
          blob((0.127, 0.06, 0.02), (0.05, 0.058, 0.085), bone='foot', mat=boot, k=0.03, **S), blob((0.13, 0.042, 0.09), (0.045, 0.04, 0.07), bone='foot', mat=boot, k=0.03, **S), box((0.128, 0.012, 0.045), (0.048, 0.013, 0.115), r=0.01, bone='foot', mat='dark', k=0.004, **S))


def hair(s, style, R):
    """頭髮：貼著頭皮的底，加上從頭頂往下披的一片片髮束（沿頭皮方向壓扁）。"""
    def scalp(phi, y, out=0.0):
        """頭皮外圍的點：phi 從正面算起的角度。"""
        q = np.sqrt(max(1 - (max(y - 1.846, 0) / 0.1) ** 2, 0)) * (1 - 0.1 * np.clip((1.82 - y) / 0.12, 0, 1)); return np.array([np.sin(phi) * (0.09 * q + out), y, -0.016 + np.cos(phi) * (0.111 * q + out)])
    def lock(p, r, n, bone='head', side=False, thin=0.42, k=0.006): p = [np.asarray(q, float) for q in p]; s.add(strip(p, r, n, thin, 9, bone=bone, mat='hair', k=k * 0.6, side=side, sym=side or max(abs(q[0]) for q in p) < 1e-6))
    crown = lambda phi: np.array([np.sin(phi) * 0.014, 1.944, -0.03 + np.cos(phi) * 0.014])
    s.add(blob((0, 1.846, -0.016), (0.0885, 0.0965, 0.1115), bone='head', mat='hair', k=0.01), blob((0, 1.8, -0.05), (0.08, 0.09, 0.073), bone='head', mat='hair', k=0.02), blob((0, 1.775, 0.118), (0.0775, 0.098, 0.092), op='sub', k=0.01))
    male, flip = style == 'short', R.choice([-1, 1])   # 瀏海：眉心一撮最長，眼睛上方短，往兩側越來越長、框住臉
    for f, tip, w, sw in ((-1.06, 1.768, 0.019, -0.004), (-0.8, 1.79, 0.021, -0.008), (-0.55, 1.823, 0.021, -0.011), (-0.3, 1.829, 0.019, -0.01), (-0.06, 1.803, 0.018, -0.004), (0.17, 1.822, 0.017, 0.009), (0.4, 1.831, 0.02, 0.012), (0.66, 1.815, 0.022, 0.01), (0.9, 1.784, 0.021, 0.005), (1.1, 1.764, 0.018, 0.003)):
        f, sw = f * flip, sw * flip; tip += R.uniform(-0.004, 0.004) + (0.012 if male and abs(f) > 0.7 else 0); d = np.array([np.sin(f), 0, np.cos(f)]); o = R.uniform(0.009, 0.016)
        lock([crown(f), scalp(f * 0.86, 1.928, 0.005), scalp(f * 0.95, 1.892, o + 0.002), scalp(f, 1.857, o + 0.001) + (sw * 0.35, 0, 0), scalp(f, tip, 0.004) + (sw, 0, 0)], [0.008, w * 0.95, w * 1.08, w * 0.8, 0.0016], d + (0, 0.45, 0))
    for f, tip in ((-0.68, 1.834), (-0.18, 1.838), (0.28, 1.842), (0.78, 1.828)):   # 疊在外面的細髮束
        f *= flip; d = np.array([np.sin(f), 0, np.cos(f)]); lock([crown(f), scalp(f * 0.9, 1.93, 0.012), scalp(f, 1.888, 0.021), scalp(f, tip, 0.014) + (0.01 * np.sign(f), 0, 0)], [0.007, 0.012, 0.012, 0.0014], d + (0, 0.45, 0))
    low = dict(short=1.775, pony=1.725, long=1.715, bob=1.69)[style]                                                                          # 鬢角
    for i in range(2): f = 1.3 + 0.24 * i; lock([crown(f), scalp(f, 1.918, 0.005), scalp(f, 1.865, 0.008), scalp(f, 1.815, 0.009), scalp(f, low - 0.012 * i, 0.002)], [0.008, 0.021, 0.022, 0.017, 0.002], (np.sin(f), 0.3, np.cos(f)), side=True)
    end = dict(short=1.715, pony=1.77, long=1.68, bob=1.655)[style]; n = 15
    for i in range(n):   # 後腦與兩側
        f = 1.72 + (i / (n - 1)) * (2 * np.pi - 3.44); b = -np.cos(f); e = end + (1 - max(b, 0)) * (0.045 if male else 0.01) + 0.012 * (i % 2); out = 0.012 if style == 'bob' else 0.006
        lock([crown(f), scalp(f, 1.92, 0.006), scalp(f, 1.86, 0.009), scalp(f, (1.86 + e) / 2, out), scalp(f, e, -0.012 if style in ('bob', 'pony') else 0.004)], [0.008, 0.023, 0.027, 0.023, 0.0025], (np.sin(f), 0.3, np.cos(f)))
    if style == 'short':   # 外層往外翹的短髮
        for i in range(20):
            f = R.uniform(0.9, 2 * np.pi - 0.9); y = R.uniform(1.85, 1.935); q = scalp(f, y, 0.0); d = np.array([np.sin(f), 0.0, np.cos(f)]); g = R.uniform(0.016, 0.03); lock([q, q + d * g * 0.8 + (0, -0.018, 0), q + d * g * 1.25 + (0, -0.052, 0)], [0.02, 0.018, 0.002], d + (0, 0.6, 0))
    if style == 'pony':
        for i in range(9):
            f = i / 9 * 2 * np.pi; c, q = np.cos(f), np.sin(f); lock([(0.012 * q, 1.9 + 0.012 * c, -0.115), (0.034 * q, 1.905 + 0.02 * c, -0.185), (0.044 * q, 1.75 + 0.02 * c, -0.232 + 0.026 * c), (0.04 * q, 1.52, -0.215 + 0.024 * c), (0.012 * q, 1.36 + 0.03 * (i % 2), -0.19)], [0.014, 0.021, 0.022, 0.016, 0.002], (q, 0.3, c), 'hair', thin=0.55)
        s.add(limb((0, 1.9, -0.112), (0, 1.905, -0.142), 0.027, 0.027, bone='hair', mat='trim', k=0.004))
    if style == 'long':
        for i in range(11):
            u = (i - 5) / 5; z = 0.045 * u * u; lock([(u * 0.078, 1.83, -0.095 + z), (u * 0.108, 1.7, -0.14 + z), (u * 0.13, 1.5, -0.2 + z), (u * 0.12, 1.29 + 0.05 * abs(u) + 0.025 * (i % 2), -0.205 + z)], [0.026, 0.03, 0.026, 0.003], (u * 0.9, 0.1, -1), 'hair')
        for i in range(2): lock([scalp(1.18 + 0.22 * i, 1.85, 0.004), (0.1, 1.74, 0.05 - 0.03 * i), (0.103, 1.655, 0.07 - 0.03 * i), (0.092, 1.565 + 0.025 * i, 0.09 - 0.03 * i)], [0.016, 0.019, 0.016, 0.002], (0.8, 0, 0.6), 'hair', True)


def skirt(s, y0, y1, r0, r1, mat, n=9, amp=0.055, open_front=0.0, seed=0.0, sz=0.82, bone='skirt'):
    """圓錐裙擺：y0 腰、y1 下擺；n 道褶子；open_front：前方開衩的半角。"""
    def f(X, Y, Z):
        u = np.clip((y0 - Y) / (y0 - y1), 0, 1); a = np.arctan2(X, Z / sz); r = np.sqrt(X * X + (Z / sz) ** 2); R0 = (r0 + 0.045 * smooth(0, 0.1, y0 - Y) + (r1 - r0 - 0.045) * (0.45 * u + 0.55 * u ** 1.5)) * (1 + amp * u * np.cos(n * a + seed) + 0.4 * amp * u * np.cos((2 * n + 1) * a + 1 + seed))
        d = np.maximum((r - R0) * 0.8, np.maximum(y1 - Y, Y - y0)); d = np.maximum(d, -np.maximum((r - R0 + 0.02), y1 + 0.03 - Y - 1))
        if open_front: d = np.maximum(d, (open_front * u + 0.02 - np.abs(a)) * np.maximum(r, 0.05))
        return d, u
    m = max(r0, r1) * 1.12; s.add(custom(f, (-m, y1 - 0.01, -m), (m, y0 + 0.01, m), bone=bone, mat=mat, k=0.008))


def cape(s, y1, w0, w1, mat, z0=-0.13, z1=-0.32):
    z0 -= 0.02
    def f(X, Y, Z):
        u = np.clip((1.52 - Y) / (1.52 - y1), 0, 1); w = w0 + (w1 - w0) * u; zc = z0 + (z1 - z0) * u ** 0.8 + 0.022 * u * np.cos(X / w * 11) + 0.16 * (np.abs(X) / w) ** 2 * (1 - 0.65 * u) * w / 0.25
        return np.maximum(np.maximum(np.abs(X) - w - 0.012 * np.cos(Y * 21) * u, np.abs(Z - zc) * 0.85 - 0.014), np.maximum(y1 + 0.02 * np.cos(X * 40) - Y, Y - 1.52)), u
    s.add(custom(f, (-w1 - 0.03, y1 - 0.03, z1 - 0.06), (w1 + 0.03, 1.53, 0.12), bone='cape', mat=mat, k=0.012))


def ribbon(s, pts, w, mat):
    """往下垂的布條：pts 由上到下。"""
    c = catmull(pts, 24)[::-1]; y0, y1 = c[0, 1], c[-1, 1]
    def f(X, Y, Z):
        u = np.clip((y1 - Y) / (y1 - y0), 0, 1); xc, zc = np.interp(Y, c[:, 1], c[:, 0]), np.interp(Y, c[:, 1], c[:, 2]); a = X - xc
        return np.maximum(np.maximum(np.abs(a) - w * (0.7 + 0.5 * u), np.abs(Z - zc - 0.012 * np.cos(a / w * 4 + 5 * u) * u) * 0.8 - 0.01), np.maximum(y0 + 0.03 * a / w - Y, Y - y1)), u
    s.add(custom(f, c.min(0) - (w * 1.4, 0.04, 0.05), c.max(0) + (w * 1.4, 0.01, 0.05), bone='cape', mat=mat, k=0.008, sym=False))


def pauldron(s, size=1.0, n=3, mat='plate', spike=0):
    for i in range(n): f = size * (1 - 0.1 * i); s.add(blob((0.205 + 0.03 * i, 1.545 - 0.045 * i, 0), (0.088 * f, 0.052 * f, 0.098 * f), (0, 0, -0.55 - 0.12 * i), bone='armU', mat=mat, k=0.004, **S), tube([(0.225 + 0.045 * i, 1.55 - 0.06 * i, 0.085 * f), (0.27 + 0.04 * i, 1.53 - 0.06 * i, 0), (0.225 + 0.045 * i, 1.55 - 0.06 * i, -0.085 * f)], [0.008] * 2, 8, bone='armU', mat='trim', k=0.004, **S))
    if spike: s.add(tube([(0.22, 1.59, 0), (0.28, 1.65, -0.01), (0.33, 1.74, -0.03)], [0.028, 0.02, 0.003], 7, bone='armU', mat='trim', k=0.01, **S))


def belt(s, y=1.06, r=0.135, mat='leather'):
    s.add(tube([(0, y - 0.01, r * 0.92), (r * 0.8, y, r * 0.55), (r * 1.02, y, 0), (r * 0.8, y, -r * 0.6), (0, y, -r * 0.88)], [0.021] * 2, 14, ((0, 0, 1), 0.7), bone='hips', mat=mat, k=0.005, **S), box((0, y - 0.01, r * 0.98), (0.03, 0.026, 0.014), r=0.006, bone='hips', mat='trim', k=0.003))


def sword(s, L, w, hand='L', guard=0.1, mat='blade', gem=True, curve=0.0, thick=0.011):
    """直立拿在手上的劍（實際角度由動作決定）。"""
    x, y, z = -HAND[0] if hand == 'L' else HAND[0], HAND[1], HAND[2]; b = 'wp.' + hand; o = dict(bone=b, sym=False); y0 = y + 0.075
    def f(X, Y, Z):
        u = np.clip((Y - y0) / L, 0, 1); c = curve * u * u; wd = w * np.where(u < 0.86, 1 - 0.12 * u, (1 - 0.12 * u) * np.sqrt(np.maximum(1 - (np.maximum(u - 0.86, 0) / 0.14) ** 1.6, 0))); a = np.abs(Z - z - c)
        th = thick * np.clip(1 - 0.85 * (a / np.maximum(wd, 1e-3)) ** 1.5, 0.12, 1) - 0.004 * (a < wd * 0.22); return np.maximum(np.maximum(a - wd, np.abs(X - x) - th) * 0.8, np.maximum(y0 - Y, Y - y0 - L)), u
    s.add(custom(f, (x - 0.03, y0 - 0.01, z - w - 0.02), (x + 0.03, y0 + L + 0.01, z + w + 0.02 + abs(curve)), mat=mat, k=0.003, **o), limb((x, y - 0.1, z), (x, y + 0.08, z), 0.014, 0.014, mat='leather', k=0.003, **o), blob((x, y - 0.115, z), (0.022, 0.022, 0.022), mat='trim', k=0.004, **o),
          tube([(x, y + 0.1, z - guard), (x, y + 0.075, z - guard * 0.4), (x, y + 0.075, z + guard * 0.4), (x, y + 0.1, z + guard)], [0.01, 0.017, 0.017, 0.01], 8, mat='trim', k=0.004, **o))
    if gem: s.add(blob((x, y + 0.085, z), (0.022, 0.02, 0.02), mat='gem', k=0.002, **o))


def staff(s, y0, y1, head):
    x, z = -HAND[0], HAND[2]; o = dict(bone='wp.L', sym=False); s.add(tube([(x, y0, z), (x, (y0 + y1) / 2, z), (x, y1, z)], [0.013, 0.016, 0.017], 10, mat='wood', k=0.004, **o))
    for y in (y0 + 0.05, HAND[1] - 0.1, HAND[1] + 0.1, y1 - 0.05): s.add(cyl((x, y - 0.018, z), (x, y + 0.018, z), 0.022, mat='trim', k=0.003, **o))
    if head == 'ring':
        a = np.linspace(-0.6, 3.75, 9); s.add(tube([(x, y1 + 0.12 + np.sin(t) * 0.11, z + np.cos(t) * 0.11) for t in a], [0.02, 0.024, 0.02, 0.006], 22, mat='trim', k=0.004, **o), blob((x, y1 + 0.125, z), (0.052, 0.052, 0.052), mat='gem', k=0.002, **o))
        for q in (-1, 1): s.add(tube([(x, y1 + 0.02, z + q * 0.03), (x, y1 + 0.05, z + q * 0.16), (x, y1 + 0.17, z + q * 0.24)], [0.014, 0.024, 0.003], 9, ((1, 0, 0), 0.5), mat='trim', k=0.005, **o))
    else:
        s.add(box((x, y1 + 0.13, z), (0.045, 0.1, 0.045), (0, 0.785, 0), r=0.004, taper=0.75, mat='gem', k=0.002, **o), box((x, y1 + 0.02, z), (0.045, 0.028, 0.045), (np.pi, 0.785, 0), r=0.004, taper=0.6, mat='gem', k=0.002, **o))
        for t in range(4): a = t * np.pi / 2; d = np.array([np.sin(a), 0, np.cos(a)]); q = np.array([x, y1, z]); s.add(tube([q, q + d * 0.085 + (0, 0.03, 0), q + d * 0.095 + (0, 0.13, 0), q + d * 0.05 + (0, 0.21, 0)], [0.014, 0.017, 0.013, 0.003], 9, mat='trim', k=0.004, **o))


# ---------------------------------------------------------------- 八個職位
def build(job):
    s = Sculpt(); R = np.random.RandomState(sum(map(ord, job)))
    if job == 'MT':      # 騎士：銀甲藍披風、長劍、鳶盾
        human(s, 'plate', 'plate', 'plate', 'dark', 'plate', 0.5); hair(s, 'short', R); pauldron(s, 1.12); cape(s, 0.42, 0.17, 0.3, 'cloth'); belt(s)
        s.add(blob((0, 1.37, 0.03), (0.172, 0.185, 0.125), bone='chest', mat='plate', k=0.01), tube([(0, 1.5, 0.125), (0, 1.35, 0.165), (0, 1.2, 0.12)], [0.012, 0.016, 0.008], 8, bone='chest', mat='trim', k=0.008), limb((0, 1.55, 0.0), (0, 1.6, 0.005), 0.085, 0.075, bone='chest', mat='plate', k=0.01))
        for i in range(3): s.add(blob((0.125 + 0.012 * i, 0.985 - 0.07 * i, 0.03), (0.06, 0.055, 0.09), (0, 0.5, 0.15), bone='legU', mat='plate', k=0.004, **S))
        skirt(s, 1.06, 0.6, 0.13, 0.165, 'cloth', 8, 0.05, 0.0); s.add(blob((0.118, 0.53, 0.06), (0.045, 0.05, 0.035), bone='legL', mat='trim', k=0.006, **S), tube([(0, 1.884, 0.12), (0.07, 1.89, 0.088), (0.106, 1.895, 0.0)], [0.009, 0.0075, 0.006], 12, bone='head', mat='trim', k=0.003, **S))
        sword(s, 0.78, 0.036); c = np.array([0.475, 1.12, 0.0])
        def f(X, Y, Z):
            v = (Y - c[1]) / 0.5; w = np.where(v > 0.1, 0.27 * np.sqrt(np.maximum(1 - (np.maximum(v - 0.1, 0) / 0.95) ** 3, 0)), 0.27 * np.sqrt(np.maximum(1 - (np.maximum(0.1 - v, 0) / 1.12) ** 1.7, 0))); a = np.abs(Z - 0.0); x0 = c[0] + 0.055 - 0.55 * a * a - 0.05 * v * v; rim = 0.012 * smooth(0.035, 0.02, np.abs(w - a - 0.02)) + 0.02 * smooth(0.035, 0.0, a)
            return np.maximum((a - w) * 0.8, np.maximum(np.abs(v) - 1, np.abs(X - x0) - 0.014 - rim) * 0.8), np.clip((w - a) / 0.05, 0, 1) * smooth(0.02, 0.05, a)
        s.add(custom(f, (0.35, 0.58, -0.3), (0.62, 1.65, 0.3), bone='armL.R', mat='shield', k=0.004, **A), blob((0.55, 1.17, 0), (0.03, 0.05, 0.04), bone='armL.R', mat='gem', k=0.003, **A))
    if job == 'OT':      # 戰士：深色重甲、毛領、巨斧
        human(s, 'dark', 'skin', 'plate', 'dark', 'plate', 0.48); hair(s, 'pony', R); pauldron(s, 1.3, 2, 'plate', 1); belt(s, 1.05, 0.145)
        s.add(blob((0, 1.37, 0.025), (0.17, 0.175, 0.125), bone='chest', mat='plate', k=0.01), tube([(-0.16, 1.5, 0.08), (0, 1.35, 0.17), (0.13, 1.18, 0.12)], [0.022] * 2, 10, bone='chest', mat='leather', k=0.004, **A))
        for i in range(22): a = i / 22 * 6.283; d = np.array([np.sin(a) * 0.15, 0.0, np.cos(a) * 0.115 - 0.01]); q = np.array([0, 1.54, 0]) + d; s.add(tube([q, q + d * 0.35 + (0, 0.015, 0), q + d * 0.55 + (0, -0.05, 0)], [0.036, 0.034, 0.006], 5, bone='chest', mat='fur', k=0.015, **A))
        skirt(s, 1.05, 0.62, 0.135, 0.175, 'cloth', 7, 0.07, 0.35); x, z = -HAND[0], HAND[2]; o = dict(bone='wp.L', sym=False); s.add(tube([(x, 0.62, z), (x, 1.2, z), (x, 1.95, z)], [0.015, 0.018, 0.018], 12, mat='wood', k=0.004, **o), box((x, 1.84, z), (0.034, 0.1, 0.045), r=0.012, mat='trim', k=0.006, **o), tube([(x, 1.92, z), (x, 2.06, z)], [0.026, 0.004], 4, mat='trim', k=0.006, **o))
        for q in (-1, 1):
            def f(X, Y, Z, q=q): u = (Z - z) * q; v = (Y - 1.84); w = 0.06 + 0.17 * smooth(0.02, 0.26, u); a = np.abs(v); return np.maximum(np.maximum(a - w, np.sqrt((u - 0.02) ** 2 + v * v * 0.9) - 0.27) * 0.8, np.maximum(0.02 - u, np.abs(X - x) - 0.022 * np.clip(1.05 - u / 0.28, 0.12, 1))), np.clip(u / 0.27, 0, 1)
            s.add(custom(f, (x - 0.04, 1.58, z - 0.3), (x + 0.04, 2.1, z + 0.3), mat='blade', k=0.004, **o))
        s.add(blob((x, 1.84, z), (0.045, 0.035, 0.035), mat='gem', k=0.003, **o))
    if job == 'H1':      # 白魔：白袍綠邊、兜帽、法杖
        human(s, 'white', 'white', 'skin', 'dark', 'leather', 0.3); hair(s, 'long', R); skirt(s, 1.12, 0.1, 0.125, 0.34, 'white', 10, 0.06, 0.0); skirt(s, 1.1, 0.62, 0.135, 0.225, 'cloth', 9, 0.05, 0.55, 1.0); belt(s, 1.1, 0.13, 'trim')
        s.add(cyl((0.35, 1.265, 0), (0.455, 1.06, 0.016), 0.055, 0.095, bone='armL', mat='white', k=0.012, **S), cyl((0.438, 1.095, 0.014), (0.458, 1.055, 0.017), 0.088, 0.1, bone='armL', mat='trim', k=0.003, **S), tube([(0, 1.585, -0.06), (0.09, 1.57, -0.03), (0.13, 1.525, 0.05), (0.06, 1.44, 0.125), (0, 1.41, 0.13)], [0.05, 0.045, 0.036, 0.03, 0.026], 12, bone='chest', mat='cloth', k=0.012, **S), blob((0, 1.51, -0.12), (0.11, 0.09, 0.06), bone='chest', mat='cloth', k=0.03), blob((0, 1.41, 0.135), (0.022, 0.026, 0.014), bone='chest', mat='gem', k=0.003))
        s.add(box((0.05, 0.86, 0.135), (0.033, 0.28, 0.008), (0.12, 0, 0.03), r=0.004, bone='skirt', mat='trim', k=0.004, **S)); staff(s, 0.25, 1.72, 'ring')
    if job == 'H2':      # 學者：青綠長外套、方帽、魔導書
        human(s, 'white', 'cloth', 'leather', 'dark', 'leather', 0.46); hair(s, 'bob', R); skirt(s, 1.1, 0.42, 0.13, 0.25, 'cloth', 8, 0.07, 0.6); belt(s, 1.08); cape(s, 1.05, 0.17, 0.2, 'cloth', -0.12, -0.17)
        s.add(tube([(0.05, 1.56, 0.07), (0.09, 1.4, 0.142), (0.085, 1.2, 0.122), (0.09, 1.1, 0.127)], [0.05, 0.056, 0.046, 0.04], 26, ((0, 0, 1), 0.36), bone='chest', mat='cloth', k=0.006, **S), blob((0.118, 1.33, -0.005), (0.072, 0.25, 0.118), bone='chest', mat='cloth', k=0.01, **S), blob((0.2, 1.51, 0), (0.075, 0.055, 0.075), (0, 0, -0.5), bone='armU', mat='cloth', k=0.006, **S), cyl((0.435, 1.1, 0.014), (0.452, 1.07, 0.016), 0.056, 0.058, bone='armL', mat='trim', k=0.003, **S))
        s.add(cyl((0, 1.87, -0.015), (0, 1.965, -0.025), 0.122, 0.105, bone='head', mat='dark', k=0.006), box((0, 1.985, -0.025), (0.155, 0.012, 0.155), (0.06, 0.785, 0.05), r=0.006, bone='head', mat='dark', k=0.004), tube([(0.0, 2.0, -0.025), (0.15, 1.99, 0.02), (0.165, 1.9, 0.03), (0.165, 1.8, 0.03)], [0.009, 0.009, 0.009, 0.018], 9, bone='head', mat='trim', k=0.004, **A))
        x, y, z = HAND[0] + 0.02, HAND[1] + 0.02, HAND[2] + 0.06; o = dict(bone='wp.R', sym=False)
        for q in (-1, 1): s.add(box((x + q * 0.085, y + 0.028, z + 0.03), (0.09, 0.01, 0.125), (0, 0, q * 0.3), r=0.004, mat='leather', k=0.002, **o), box((x + q * 0.08, y + 0.045, z + 0.03), (0.078, 0.014, 0.112), (0, 0, q * 0.26), r=0.006, mat='page', k=0.002, **o))
        s.add(blob((x, y + 0.13, z + 0.03), (0.026, 0.026, 0.026), mat='gem', k=0.001, **o))
    if job == 'D1':      # 近戰：紅黑輕甲、巨劍
        human(s, 'dark', 'dark', 'plate', 'dark', 'plate', 0.5); hair(s, 'short', R); pauldron(s, 0.95, 2); belt(s); skirt(s, 1.07, 0.55, 0.13, 0.21, 'cloth', 7, 0.08, 0.85)
        s.add(blob((0, 1.35, 0.03), (0.16, 0.17, 0.115), bone='chest', mat='cloth', k=0.01), blob((0, 1.43, 0.035), (0.168, 0.115, 0.122), bone='chest', mat='plate', k=0.004), tube([(0, 1.3, 0.15), (0.08, 1.33, 0.14), (0.15, 1.4, 0.07)], [0.012, 0.01, 0.008], 8, bone='chest', mat='trim', k=0.004, **S), tube([(0, 1.58, -0.08), (0.1, 1.57, -0.03), (0.1, 1.54, 0.07), (0, 1.51, 0.11)], [0.04, 0.036, 0.034, 0.036], 10, bone='chest', mat='cloth', k=0.012, **S))
        for i in (-1, 1): ribbon(s, [(i * 0.04, 1.56, -0.11), (i * 0.07, 1.35, -0.2), (i * 0.1, 1.05, -0.28), (i * 0.13, 0.72 + 0.06 * i, -0.33)], 0.055, 'cloth')
        sword(s, 1.3, 0.082, guard=0.15, thick=0.02)
    if job == 'D2':      # 忍者：橘黑裝束、面罩、雙刀、長圍巾
        human(s, 'cloth', 'dark', 'leather', 'dark', 'leather', 0.46); hair(s, 'pony', R); belt(s, 1.07, 0.135); skirt(s, 1.06, 0.72, 0.13, 0.19, 'cloth', 6, 0.08, 0.5)
        s.add(face.prim(False, 0.0045, lambda X, Y, Z: np.maximum(np.maximum(Y - 1.7685 - 0.16 * Z + 0.1 * np.abs(X), 1.69 - Y), -0.015 - Z), bone='head', mat='dark', k=0.003), tube([(0, 1.63, -0.08), (0.09, 1.62, -0.03), (0.095, 1.6, 0.06), (0, 1.58, 0.105)], [0.04, 0.038, 0.036, 0.04], 10, bone='neck', mat='scarf', k=0.012, **S), blob((0.2, 1.52, 0), (0.07, 0.045, 0.075), (0, 0, -0.5), bone='armU', mat='plate', k=0.004, **S), box((0, 1.888, 0.114), (0.046, 0.014, 0.008), (-0.15, 0, 0), r=0.004, bone='head', mat='trim', k=0.003), strip([(0, 1.889, 0.108), (0.062, 1.891, 0.084), (0.101, 1.896, 0.0), (0.07, 1.9, -0.105), (0, 1.902, -0.139)], [0.013] * 2, (0, 0, 1), 0.4, 14, bone='head', mat='dark', k=0.002, **S))
        for i in (-1, 1): ribbon(s, [(i * 0.03, 1.62, -0.09), (i * 0.06, 1.5, -0.18), (i * 0.09, 1.22, -0.3), (i * 0.11, 0.9 + 0.09 * i, -0.4)], 0.048, 'scarf'); s.add(tube([(i * 0.14, 1.52, 0.03), (0, 1.36, 0.14), (-i * 0.1, 1.2, 0.105)], [0.016] * 2, 8, bone='chest', mat='leather', k=0.003, **A))
        sword(s, 0.5, 0.027, 'L', 0.05, gem=False, curve=0.05); sword(s, 0.5, 0.027, 'R', 0.05, gem=False, curve=0.05)
    if job == 'D3':      # 詩人：桃紅外套、寬簷羽毛帽、長弓、箭筒
        human(s, 'white', 'cloth', 'leather', 'dark', 'leather', 0.54); hair(s, 'long', R); belt(s, 1.07); skirt(s, 1.08, 0.55, 0.13, 0.235, 'cloth', 7, 0.08, 0.7); cape(s, 0.95, 0.15, 0.22, 'cloth', -0.12, -0.24)
        s.add(tube([(0.05, 1.56, 0.07), (0.1, 1.4, 0.139), (0.09, 1.2, 0.12), (0.1, 1.08, 0.124)], [0.05, 0.056, 0.046, 0.04], 26, ((0, 0, 1), 0.36), bone='chest', mat='cloth', k=0.006, **S), blob((0.112, 1.33, -0.005), (0.068, 0.25, 0.115), bone='chest', mat='cloth', k=0.01, **S), blob((0, 1.53, 0.1), (0.045, 0.05, 0.03), bone='chest', mat='white', k=0.008), blob((0.2, 1.51, 0), (0.08, 0.06, 0.08), (0, 0, -0.5), bone='armU', mat='cloth', k=0.006, **S))
        def f(X, Y, Z): r = np.sqrt(X * X + (Z + 0.01) ** 2); a = np.arctan2(X, Z); yc = 1.905 + 0.055 * (r / 0.25) ** 2 * np.abs(np.sin(a)) - 0.03 * (r / 0.25) ** 2 * np.cos(a) - 0.02; return np.maximum((r - 0.25) * 0.8, np.abs(Y - yc) * 0.85 - 0.011), np.clip(r / 0.25, 0, 1)
        s.add(custom(f, (-0.26, 1.83, -0.28), (0.26, 1.98, 0.26), bone='head', mat='cloth', k=0.01), blob((0, 1.94, -0.02), (0.125, 0.085, 0.125), bone='head', mat='cloth', k=0.012), tube([(0, 1.918, 0.112), (0.1, 1.918, 0.05), (0.12, 1.918, -0.03), (0.08, 1.918, -0.12), (0, 1.918, -0.145)], [0.014] * 2, 12, bone='head', mat='trim', k=0.004, **S))
        for i in range(3): s.add(tube([(0.11, 1.93, -0.02 - i * 0.02), (0.2, 2.08 - i * 0.04, -0.1), (0.21, 2.12 - i * 0.06, -0.26), (0.16, 2.02 - i * 0.07, -0.4)], [0.018, 0.045, 0.045, 0.006], 10, ((1, 0.3, 0), 0.25), bone='head', mat='white', k=0.006, **A))
        x, y, z = HAND; o = dict(bone='wp.R', sym=False); s.add(tube([(x, y - 0.68, z - 0.16), (x, y - 0.55, z - 0.02), (x, y - 0.3, z + 0.03), (x, y - 0.1, z), (x, y + 0.1, z), (x, y + 0.3, z + 0.03), (x, y + 0.55, z - 0.02), (x, y + 0.68, z - 0.16)], [0.007, 0.018, 0.021, 0.017, 0.017, 0.021, 0.018, 0.007], 30, mat='wood', k=0.004, **o), limb((x, y - 0.66, z - 0.155), (x, y + 0.66, z - 0.155), 0.005, 0.005, mat='white', k=0.002, **o))
        for q in (-1, 1): s.add(tube([(x, y + q * 0.12, z + 0.01), (x, y + q * 0.32, z + 0.075), (x, y + q * 0.45, z + 0.085)], [0.016, 0.02, 0.003], 8, mat='trim', k=0.004, **o))
        s.add(cyl((0.06, 1.12, -0.19), (-0.1, 1.5, -0.2), 0.045, 0.052, bone='chest', mat='leather', k=0.004, **A), cyl((-0.09, 1.475, -0.2), (-0.106, 1.515, -0.2), 0.058, bone='chest', mat='trim', k=0.003, **A))
        for i in range(5): q = np.array([-0.1, 1.5, -0.2]) + R.uniform(-0.028, 0.028, 3); s.add(limb(q, q + (-0.05, 0.12, 0), 0.006, 0.006, bone='chest', mat='wood', k=0.002, **A), limb(q + (-0.035, 0.085, 0), q + (-0.055, 0.13, 0), 0.013, 0.013, bone='chest', mat='white', k=0.002, **A))
    if job == 'D4':      # 黑魔：紫色長袍、尖帽、水晶杖
        human(s, 'cloth', 'cloth', 'leather', 'dark', 'leather', 0.42); hair(s, 'long', R); skirt(s, 1.1, 0.16, 0.13, 0.31, 'cloth', 9, 0.07, 0.3); belt(s, 1.08, 0.135); cape(s, 0.5, 0.16, 0.3, 'dark')
        s.add(cyl((0.35, 1.265, 0), (0.455, 1.06, 0.016), 0.052, 0.088, bone='armL', mat='cloth', k=0.012, **S), cyl((0.438, 1.095, 0.014), (0.458, 1.055, 0.017), 0.082, 0.093, bone='armL', mat='trim', k=0.003, **S), tube([(0, 1.6, -0.09), (0.1, 1.61, -0.05), (0.135, 1.56, 0.04), (0.06, 1.47, 0.12), (0, 1.44, 0.13)], [0.045, 0.045, 0.036, 0.028, 0.024], 12, bone='chest', mat='dark', k=0.012, **S), blob((0, 1.44, 0.135), (0.024, 0.028, 0.014), bone='chest', mat='gem', k=0.003))
        def f(X, Y, Z): r = np.sqrt(X * X + (Z + 0.01) ** 2); a = np.arctan2(X, Z); yc = 1.9 - 0.045 * (r / 0.27) ** 2 + 0.022 * (r / 0.27) * np.sin(3 * a + 0.6); return np.maximum((r - 0.27) * 0.8, np.abs(Y - yc) * 0.85 - 0.011), np.clip(r / 0.27, 0, 1)
        top = tube([(0, 1.89, -0.01), (0, 2.02, -0.025), (0.01, 2.17, -0.07), (0.03, 2.28, -0.16), (0.05, 2.3, -0.27)], [0.128, 0.105, 0.066, 0.036, 0.008], 16)   # 帽身：底端切平，不要蓋到額頭
        s.add(custom(f, (-0.28, 1.8, -0.3), (0.28, 1.97, 0.28), bone='head', mat='cloth', k=0.012), custom(lambda X, Y, Z: (np.maximum(top.f(X, Y, Z)[0], 1.888 - Y), np.clip((Y - 1.89) / 0.4, 0, 1)), top.lo, top.hi, bone='head', mat='cloth', k=0.012, **A), tube([(0, 1.918, 0.117), (0.1, 1.918, 0.055), (0.125, 1.918, -0.03), (0.08, 1.918, -0.115), (0, 1.918, -0.145)], [0.016] * 2, 12, bone='head', mat='trim', k=0.004, **S), box((0, 1.92, 0.133), (0.013, 0.013, 0.008), (0, 0, 0.785), r=0.004, bone='head', mat='gem', k=0.002))
        staff(s, 0.3, 1.75, 'crystal')
    if job == 'LA':      # 拉哈布雷亞：黑袍金邊、白髮、紅色面紋、高領肩飾
        human(s, 'dark', 'dark', 'leather', 'dark', 'leather', 0.42); hair(s, 'long', R); skirt(s, 1.12, 0.06, 0.13, 0.36, 'dark', 11, 0.08, 0.0); skirt(s, 1.11, 0.02, 0.14, 0.43, 'dark', 9, 0.1, 0.5, 1.2); cape(s, 0.05, 0.17, 0.42, 'dark', -0.13, -0.42); belt(s, 1.1, 0.135, 'trim')
        s.add(cyl((0.33, 1.3, 0), (0.46, 1.05, 0.016), 0.05, 0.11, bone='armL', mat='dark', k=0.012, **S), cyl((0.448, 1.075, 0.015), (0.464, 1.042, 0.017), 0.106, 0.115, bone='armL', mat='trim', k=0.003, **S))
        for i in range(3): s.add(tube([(0.1, 1.56 - 0.03 * i, -0.02), (0.25 + 0.02 * i, 1.6 - 0.05 * i, -0.02), (0.38 + 0.03 * i, 1.72 - 0.1 * i, -0.05)], [0.075, 0.065, 0.004], 10, ((0.3, 1, 0), 0.5), bone='chest', mat='scarf' if i == 1 else 'dark', k=0.006, **S))
        s.add(tube([(0.0, 1.62, -0.12), (0.1, 1.66, -0.09), (0.13, 1.64, 0.0), (0.09, 1.55, 0.09), (0, 1.47, 0.13)], [0.05, 0.05, 0.042, 0.03, 0.024], 12, bone='chest', mat='scarf', k=0.01, **S), box((0, 0.75, 0.17), (0.06, 0.4, 0.008), (0.15, 0, 0), r=0.004, bone='skirt', mat='scarf', k=0.004), blob((0, 1.45, 0.14), (0.026, 0.032, 0.016), bone='chest', mat='gem', k=0.003))
    return s


# 顏色：主色、深色、頭髮（暗、亮）、膚色、盔甲（暗、亮）、寶石、金屬邊
LOOK = {
    'MT': dict(cloth=0x2f62c8, dark=0x2a2e3a, hair=(0x6b4a26, 0xe0b868), skin=0xe8bd98, plate=(0x8a93a3, 0xdde3ec), gem=0x58b4ff, trim=0xd8ae50),
    'OT': dict(cloth=0x23418f, dark=0x23252d, hair=(0x3a1a10, 0xa8482c), skin=0xc48e66, plate=(0x3c424e, 0x8790a0), gem=0x4a86ff, trim=0xa8894a),
    'H1': dict(cloth=0x2f9d5c, dark=0x3a3530, hair=(0x8a6a44, 0xf0d9a2), skin=0xf0cba8, plate=(0x8a93a3, 0xdde3ec), gem=0x7dffb0, trim=0xdcb45a),
    'H2': dict(cloth=0x7fae2e, dark=0x2c3326, hair=(0x5b5f68, 0xdfe3ea), skin=0xeac09c, plate=(0x8a93a3, 0xdde3ec), gem=0xd8ff6a, trim=0xd2a848),
    'D1': dict(cloth=0xb8322c, dark=0x25232a, hair=(0x14141a, 0x4a4a58), skin=0xdfae88, plate=(0x4a4f5c, 0xa2a9b8), gem=0xff5a40, trim=0xc89a48),
    'D2': dict(cloth=0xc8641e, dark=0x24262e, hair=(0x201a1c, 0x5a4648), skin=0xe0b18a, plate=(0x3a3f4b, 0x848c9b), gem=0xffa040, trim=0xb8bcc6, scarf=0xe07a22),
    'D3': dict(cloth=0xb83a72, dark=0x38283a, hair=(0x6a3018, 0xd88a48), skin=0xf0c8a6, plate=(0x8a93a3, 0xdde3ec), gem=0xff8ac0, trim=0xdcb45a),
    'LA': dict(cloth=0x2a2434, dark=0x241f2c, hair=(0x9a96a8, 0xf4f2f8), skin=0xdcc4b4, plate=(0x3a3f4b, 0x848c9b), gem=0xff3a2a, trim=0xc8a048, scarf=0xa81c20),
    'D4': dict(cloth=0x5a36a8, dark=0x221d30, hair=(0x3a2458, 0xa88ad8), skin=0xecc4a6, plate=(0x8a93a3, 0xdde3ec), gem=0xb884ff, trim=0xcfa548),
}


def shade(s, h, job, k_soft=0.0035):
    """一件雕刻體 → 高模＋材質顏色（盔甲、布料、頭髮…依各頂點的材質權重混合）。"""
    L = LOOK[job]; names = [b[0] for b in BONES] + ['skirt', 'cape']
    k = Skin(s, h, names, it=5, sharp=None, soft=k_soft, bone_soft=0.02); V, T, g = k.V, k.T, k.g
    tot = sum(m ** 4 for m in k.mats.values()); k.mats = {n: m ** 4 / tot for n, m in k.mats.items()}   # 材質交界俐落一點
    # 裙擺跟著腿走、披風分兩節
    B = k.bones; Z = np.zeros(len(V), F)
    if 'skirt' in B:
        w = B.pop('skirt'); d = smooth(1.05, 0.45, V[:, 1]) * 0.75; sd = smooth(-0.1, 0.1, V[:, 0]); B['hips'] = np.maximum(B.get('hips', Z), w * (1 - d)); low = smooth(0.6, 0.15, V[:, 1]) * 0.5
        for q, f in (('R', sd), ('L', 1 - sd)): B['legU.' + q] = np.maximum(B['legU.' + q], w * d * f * (1 - low)); B['legL.' + q] = np.maximum(B['legL.' + q], w * d * f * low)
    if 'cape' in B: w = B.pop('cape'); u = smooth(1.2, 0.8, V[:, 1]); B['chest'] = np.maximum(B['chest'], w * smooth(1.42, 1.5, V[:, 1])); B['cape1'] = w * (1 - u); B['cape2'] = w * u
    big, fine = fbm(V * 5, 3), fbm(V * 45, 3); fold = noise(V * (16, 3.5, 16)); tail = B.get('hair', Z)[:, None]; phi = np.arctan2(V[:, 0], V[:, 2] + 0.03); flow = mix(np.column_stack([np.sin(phi) * 15, V[:, 1] * 7, np.cos(phi) * 15]), V * (105, 4.5, 22), tail / np.maximum(tail + B.get('head', Z)[:, None], 1e-6)); strand = noise(flow) * 0.6 + noise(flow * (2.3, 1.4, 2.3) + 5) * 0.45;   # 髮絲順著從頭頂往下的方向走
    _, e, r = cells(V, 0.02, 3)
    cl = g('cloth') + g('white') + g('dark') + g('scarf')
    k.push(cl * (0.0035 * fold + 0.001 * fine) + g('hair') * 0.0018 * strand + g('fur') * 0.006 * noise(V * (60, 25, 60)) + g('leather') * 0.0012 * smooth(0, 0.3, e) + g('wood') * 0.0015 * noise(V * (60, 8, 60)) + g('plate') * 0.0008 * fine)
    c = lambda hx, lo=0.72, hi=1.25: rgb(hx) * (mix(lo, hi, np.clip(0.5 + 0.55 * big + 0.25 * fold, 0, 1)))[:, None]
    pl = mix(rgb(L['plate'][0]), rgb(L['plate'][1]), np.clip(0.45 + 0.5 * big + 0.2 * fine, 0, 1)[:, None])
    M = dict(skin=rgb(L['skin']) * (1 + 0.06 * fine)[:, None], hair=ramp(0.28 + 0.65 * strand + 0.42 * T, *L['hair']), cloth=c(L['cloth']), dark=c(L['dark']), white=c(0xe4e0d6, 0.8, 1.1), scarf=c(L.get('scarf', 0xffffff)), leather=c(0x5a3c28), page=c(0xf0e6cc), fur=ramp(T, 0x4a4038, 0xb8a890), wood=ramp(0.5 + 0.6 * noise(V * (60, 6, 60)), 0x3c2616, 0x8a5c34),
             plate=pl, blade=mix(rgb(0x9aa4b4), rgb(0xf0f4fa), np.clip(0.4 + 0.4 * big + 0.35 * T, 0, 1)[:, None]), trim=rgb(L['trim']) * (1 + 0.15 * fine)[:, None], shield=mix(rgb(L['trim']) * np.ones((len(V), 1)), c(L['cloth'], 0.85, 1.15), smooth(0.35, 0.6, T)[:, None]), gem=np.ones((len(V), 1)) * rgb(L['gem']) * 0.6)
    col = sum(M[m] * g(m)[:, None] for m in k.mats)
    # 裙擺、披風、帽簷的滾邊
    hem = cl * (smooth(0.945, 0.96, T) * (g('cloth') + g('white') + (job == 'LA') * g('dark') > 0.5)); hem = np.where((V[:, 1] < 1.0) | (V[:, 1] > 1.85), hem, 0); col = mix(col, rgb(L['trim']), (hem * 0.95)[:, None]); col = mix(k.wear(col, 0.55, 0.65), col, g('hair')[:, None])   # 磨損只給裝備，頭髮不用
    ro = dict(skin=0.55, hair=0.5, cloth=0.8, dark=0.75, white=0.8, scarf=0.8, leather=0.6, page=0.85, fur=0.9, wood=0.6, plate=0.33, blade=0.24, trim=0.3, shield=0.38, gem=0.15); mt = dict(plate=0.95, blade=1.0, trim=1.0, shield=0.6)
    rough = sum(ro[m] * g(m) for m in k.mats) + 0.08 * fine; metal = sum(mt.get(m, 0) * g(m) for m in k.mats); rough = mix(rough, 0.35, hem); metal = mix(metal, 0.9, hem)
    return dict(V=k.V, F=k.F, col=col, rough=np.clip(rough, 0.1, 1), metal=np.clip(metal, 0, 1), emi=rgb(L['gem']) * (g('gem'))[:, None], weights=B)


def surface(h, job):
    """回傳三件：身體、頭髮（含帽子、面罩）、臉。"""
    L, male, s = LOOK[job], job in MALE, build(job); head = lambda p: p.bone in ('head', 'hair') or p.op == 'sub'
    top, low = Sculpt().add(*[p for p in s.prims if head(p)]), Sculpt().add(*[p for p in s.prims if not head(p)])
    fc = Sculpt().add(face.prim(male, bone='head')); V, Fc = fc.mesh(h * 0.25); n = len(V); fine = fbm(V * 45, 3); lit = smooth(face.BALL + 0.001, face.BALL + 0.004, np.linalg.norm(np.column_stack([np.abs(V[:, 0]), V[:, 1:]]) - face.EYE, axis=1))   # 皮膚帶一點自發的暖色，陰影才不會死黑（眼球除外）
    w = smooth(1.655, 1.735, V[:, 1]); up = smooth(1.5, 1.58, V[:, 1])
    skin = dict(V=V, F=Fc, col=np.minimum(rgb(L['skin']) * (1.12, 1.06, 1.04), 0.95) * (1 + 0.03 * fine)[:, None], rough=np.full(n, 0.6), metal=np.zeros(n), emi=rgb(L['skin']) * (0.95, 0.5, 0.36) * 0.03 * lit[:, None], weights={'head': w, 'neck': (1 - w) * up, 'chest': (1 - w) * (1 - up)},
                tris=3600, cage=0.006, soften=1, hide=lambda P: (top.dist(P) < -0.004) | (low.dist(P - (0, DROP, 0)) < -0.012), front=lambda c: (c[:, 1] > 1.7) & (c[:, 2] > 0.0), gain=lambda c: 1 + 2.4 * smooth(1.69, 1.715, c[:, 1]) * smooth(-0.05, 0.02, c[:, 2]), paint=face.painter(L, male, job == 'LA'))
    hr = shade(top, h * 0.45, job, 0.002); hide = skin['hide']; skin['hide'] = lambda P: hide(P + (0, DROP, 0)); fr, ga, pa = skin['front'], skin['gain'], skin['paint']; up_ = np.array((0, DROP, 0), F)
    nr = face.shading(male); skin.update(ao=0.3, normal=lambda P, N: nr(P + up_, N), front=lambda c: fr(c + up_), gain=lambda c: ga(c + up_), paint=lambda P, *a: pa(P + up_, *a))
    for p in (hr, skin): p['V'] = p['V'] - up_
    return [dict(shade(low, h, job), tris=5600 if job != 'LA' else 7000, cage=0.013), dict(hr, tris=3000, cage=0.009, gain=lambda c: np.full(len(c), 1.4)), skin]
