"""迦樓羅：冷豔高傲的風之女王。修長的身體是有肌肉結構的底模（human），貼著曲面長出白羽甲、深綠鱗甲與刀羽；
白色羽髮、兩根高高豎起的長羽冠；青銅底、淡綠尖的兩對大翼，前緣各有一根鐮刀狀主羽；膝下與前臂漸變成深綠利爪。
翅膀與髮羽是一根根的卡片（plume.py），臉借 VRoid 的樣本角色（head.py）。"""
import numpy as np
from sculpt import *
from human import Human

H = 0.0135; VIEW = ((0, 2.9, 0), 11)
S = dict(side=True); s = Sculpt(); V = v3


def human():
    b = lambda x, y, z, **k: dict(size=(x, y, z), **k)
    shape = {'macrodetails/caucasian-female-young': 1, 'macrodetails/universal-female-young-averagemuscle-minweight': 0.35, 'macrodetails/universal-female-young-maxmuscle-minweight': 0.65, 'macrodetails/height/female-young-averagemuscle-minweight-maxheight': 1, 'macrodetails/proportions/female-young-averagemuscle-minweight-idealproportions': 1, 'stomach/stomach-tone-incr': 1}
    pose = {
        'spine04': b(0.9, 1, 0.95), 'spine03': b(0.88, 1.0, 0.95), 'neck01': b(0.8, 0.72, 0.8), 'neck02': b(0.8, 0.7, 0.8), 'neck03': b(0.8, 0.7, 0.8), 'breast.R': b(0.85, 0.25, 0.85), 'head': dict(grow=0.55),
        'upperarm01.R': b(0.95, 1.05, 0.95, rot=(-0.05, 0, -0.16)), 'upperarm02.R': b(0.9, 1.05, 0.9), 'lowerarm01.R': b(0.98, 1.05, 0.98, rot=(0.2, 0, -0.12)), 'lowerarm02.R': b(0.95, 1.05, 0.95), 'wrist.R': dict(grow=1.3, rot=(0.15, 0, -0.1)),
        'upperleg01.R': b(0.97, 1, 0.97, rot=(-0.1, 0, 0.1)), 'upperleg02.R': b(0.95, 1, 0.95), 'lowerleg01.R': b(0.98, 1.08, 0.98, rot=(0.28, 0, -0.06)), 'lowerleg02.R': b(0.8, 1.08, 0.8), 'foot.R': b(0.8, 1.0, 0.8, rot=(1.05, 0, 0)),
    }
    for i in (1, 2, 3, 4, 5):
        for j in (1, 2, 3): pose[f'finger{i}-{j}.R'] = b(0.95, 1.2, 0.95, rot=(0.12 if i > 1 else 0.05, 0, -0.28 if i > 1 else 0))
        pose[f'toe{i}-1.R'] = dict(rot=(0.3, 0, 0))
    sides = lambda *l: [f'{n}.{q}' for n in l for q in 'RL']
    names = {'hips': ['root'] + sides('pelvis'), 'spine': ['spine05', 'spine04', 'spine03'], 'chest': ['spine02', 'spine01'] + sides('breast', 'clavicle'), 'neck': ['neck01'], 'head': ['head']}
    for q in 'RL': names.update({'armU.' + q: [f'shoulder01.{q}'], 'armL.' + q: [f'lowerarm01.{q}'], 'hand.' + q: [f'wrist.{q}'], 'legU.' + q: [f'upperleg01.{q}'], 'legL.' + q: [f'lowerleg01.{q}'], 'foot.' + q: [f'foot.{q}']})
    h = Human(shape, pose, names, 0.178, floor=False); return h.warp(lambda P: P + (0, 1.73, 0))


BODY = human(); J = {k: a for k, (a, _) in BODY.J.items()}; TIP = {k: b for k, (_, b) in BODY.J.items()}
hip, knee, ank, sho, elb, wri = (J[n + '.R'] for n in ('upperleg01', 'lowerleg01', 'foot', 'upperarm01', 'lowerarm01', 'wrist')); lerp = lambda a, b, t: a + (b - a) * t
s.add(BODY.prim(h=0.016, band=0.3, k=0.02))
PLATE = blob((0, 3.48, 0.075), (0.262, 0.225, 0.13), (0.12, 0, 0), bone='chest', mat='white', k=0.12); s.add(PLATE, blob((0, 3.62, 0.03), (0.25, 0.16, 0.12), bone='chest', mat='white', k=0.1)); CORE = Sculpt().add(*s.prims)   # 一整片連續的護胸，羽甲長在上面
bl = lambda pts, w, th, up, bone, mat='dark', n=8, p=1.3, k=0.012, **q: s.add(blade(pts, w, th, up, n, p, bone=bone, mat=mat, k=k, **{**S, **q}))


def leaf(P, w, bone, mat='white', th=0.018, lift=(0.0, 0.014, 0.022), flare=(0, 0, 0), k=0.006, **q):
    """貼著身體曲面的羽甲片：根部埋進身體、尖端微微翹起。"""
    c, n = BODY.on(catmull(P, 4), np.interp(np.linspace(0, 1, 5), np.linspace(0, 1, len(lift)), lift)); c = c + np.linspace(0, 1, 5)[:, None] ** 2 * V(flare); bl(c, [w * 0.7, w, w * 0.92, w * 0.6, 0.003], [th * 0.6, th, th, th * 0.7, 0.003], n.mean(0), bone, mat, 8, 1.35, k, **q)


tp = lambda a, y, r=0.3: V((np.sin(a) * r, y, 0.02 + np.cos(a) * r))
def ring(a, b, t, ang, r=0.2): d = (b - a) / np.linalg.norm(b - a); x = np.cross(d, (0, 0, 1.0)); x /= np.linalg.norm(x); z = np.cross(x, d); x = -x if x[0] < 0 else x; return lerp(a, b, t) + (x * np.sin(ang) + z * np.cos(ang)) * r     # 肢段外圍的點：ang 0＝正面、+90 度＝外側
# 胸口正中的深綠尖甲（兩側的羽甲是貼身的羽片卡片，見 feathers）


def surf(a, y, lift=0.0):
    """從身體中軸往外射，取護胸／軀幹的表面點與法線。"""
    r = np.linspace(0.02, 0.345, 131); d = V((np.sin(a), 0, np.cos(a))); P = V((0, y, 0.02)) + d * r[:, None]; q = CORE.dist(P.astype(np.float32)); k = int(np.max(np.flatnonzero(q < 0))); p = P[k]; e = 0.012; n = np.array([float(CORE.dist((p + u).astype(np.float32)[None])[0] - CORE.dist((p - u).astype(np.float32)[None])[0]) for u in np.eye(3) * e]); n /= np.linalg.norm(n); return p + n * lift, n


bl([surf(0, y, l)[0] for y, l in ((3.62, 0.0), (3.46, 0.02), (3.3, 0.03), (3.12, 0.02))], [0.03, 0.055, 0.05, 0.004], [0.015, 0.03, 0.03, 0.004], (0, 0, 1), 'chest', side=False)
# 肋甲：從背側往前下方收的白色尖片，壓在深綠束腰上；正中一條脊甲收到胯下
for i in range(6): y = 3.24 - i * 0.115; leaf([tp(2.1, y + 0.05), tp(1.35, y + 0.02), tp(0.75, y - 0.06), tp(0.34, y - 0.15)], 0.046 - 0.002 * i, 'spine', lift=(0.0, 0.016, 0.02, 0.014), th=0.017)
for i in range(6): y = 3.08 - i * 0.135; bl([BODY.on((0, y, 0.4), 0.004)[0], BODY.on((0, y - 0.1, 0.4), 0.02)[0], BODY.on((0, y - 0.2, 0.4), 0.022)[0]], [0.05, 0.062 - 0.004 * i, 0.003], [0.014, 0.022, 0.003], (0, 0.2, 1), 'spine' if i < 3 else 'hips', side=False)
for i in range(4): y = 3.3 - i * 0.2; leaf([tp(3.0, y), tp(2.75, y - 0.1), tp(2.6, y - 0.22)], 0.06, 'spine', 'dark')     # 背上的甲
# 膝上往上收的甲、膝下深綠鱗甲一圈圈往下疊
for i in range(6): a = lerp(-1.5, 2.2, i / 5); leaf([ring(knee, hip, 0.0, a), ring(knee, hip, 0.13, a), ring(knee, hip, 0.3 + 0.05 * (i % 2), a)], 0.055, 'legU', 'dark', lift=(0.0, 0.02, 0.03))
for r_ in range(6):
    t = 0.0 + r_ * 0.145; w = lerp(0.062, 0.036, r_ / 5)
    for i in range(5): a = lerp(-1.9, 1.9, (i + 0.5 * (r_ % 2)) / 4.5); leaf([ring(knee, ank, t, a), ring(knee, ank, t + 0.1, a), ring(knee, ank, t + 0.23, a)], w, 'legL', 'dark', lift=(0.0, 0.018, 0.026), th=0.016)
# 小腿外側往後勾的刀羽：由上往下先大後小
for i in range(5): t = 0.06 + i * 0.15; q = lerp(knee, ank, t) + (0.05, 0, -0.03); L = (0.85, 1.05, 1.0, 0.8, 0.6)[i]; bl([q, q + V((0.12, 0.0, -0.07)) * L, q + V((0.22, 0.11, -0.14)) * L, q + V((0.24, 0.3, -0.17)) * L], [0.07, 0.06, 0.042, 0.003], [0.028, 0.024, 0.016, 0.003], (0, 0.2, 1), 'legL')
# 前臂：細鱗甲、手肘往後的刀羽
for r_ in range(4):
    for i in range(4): a = lerp(-1.4, 2.0, (i + 0.5 * (r_ % 2)) / 3.5); t = 0.04 + r_ * 0.2; leaf([ring(elb, wri, t, a, 0.12), ring(elb, wri, t + 0.13, a, 0.12), ring(elb, wri, t + 0.3, a, 0.12)], 0.04 - 0.004 * r_, 'armL', 'dark' if r_ else 'white', lift=(0.0, 0.012, 0.02), th=0.012)
for i in range(3): q = lerp(elb, wri, 0.02 + 0.2 * i) + (0.03, 0, -0.03); L = 1 - 0.16 * i; bl([q, q + V((0.1, 0.05, -0.12)) * L, q + V((0.17, 0.3, -0.26)) * L], [0.05, 0.05, 0.003], [0.026, 0.02, 0.003], (1, 0, 0.6), 'armL')
# 指爪與足尖：由深綠轉橘紅
for i in range(1, 6): a, b = J[f'finger{i}-3.R'], TIP[f'finger{i}-3.R']; d = (b - a) / np.linalg.norm(b - a); bl([a, b, b + d * 0.09 + (-0.015, -0.01, -0.02), b + d * 0.17 + (-0.04, -0.03, -0.06)], [0.026, 0.028, 0.02, 0.002], [0.026, 0.026, 0.016, 0.002], (0, 0, 1), 'hand', 'claw', 8, 1.7, 0.01)
fb, ft = ank, TIP['toe2-3.R']
for dx, z in ((-0.045, 0.02), (0.045, 0.02)): o = lerp(fb, ft, 0.45); d = (ft - fb) / np.linalg.norm(ft - fb); bl([o + (dx * 0.6, 0, 0.02), o + d * 0.17 + (dx, 0, 0.03), o + d * 0.32 + (dx * 1.15, 0, 0.03), o + d * 0.46 + (dx * 0.9, 0, 0.0)], [0.055, 0.06, 0.045, 0.003], [0.06, 0.055, 0.04, 0.003], (1, 0, 0), 'foot', 'claw', 8, 1.7)
o = lerp(fb, ft, 0.05); bl([o + (0, 0.04, -0.03), o + (0.0, -0.08, -0.11), o + (0, -0.24, -0.13)], [0.035, 0.034, 0.003], [0.034, 0.028, 0.003], (1, 0, 0), 'foot', 'claw', 6, 1.6)

# ---------------------------------------------------------------- 翅膀的骨架：根 → 翼角（高點）→ 翼尖
UP = V([(0.18, 3.7, -0.18), (0.72, 3.56, -0.42), (1.35, 3.78, -0.56), (1.92, 4.38, -0.6), (2.3, 4.95, -0.55)]); UH = V([(2.3, 4.95, -0.55), (2.62, 5.08, -0.55), (2.95, 5.08, -0.52)])
DN = V([(0.16, 3.05, -0.16), (0.66, 2.82, -0.4), (1.22, 2.86, -0.55), (1.78, 3.2, -0.6), (2.12, 3.62, -0.55)]); DH = V([(2.12, 3.62, -0.55), (2.42, 3.7, -0.55), (2.72, 3.64, -0.52)])
for A, Q, b in ((UP, UH, 'wingA'), (DN, DH, 'wingB')):
    c = catmull(A, 10); [s.add(limb(c[i], c[i + 1], 0.1 - 0.004 * i, 0.096 - 0.004 * i, bone=b if i < 5 else b + '2', mat='wing', k=0.03, **S)) for i in range(10)]; s.add(tube(Q, [0.075, 0.055, 0.02], 6, bone=b + '2', mat='wing', k=0.03, **S)); w = A[-1]
    bl([w + (-0.02, -0.04, 0.02), w + (0.02, 0.12, 0.05), w + (0.16, 0.2, 0.1), w + (0.27, 0.12, 0.14)], [0.07, 0.065, 0.04, 0.003], [0.05, 0.045, 0.03, 0.003], (0, 0.3, 1), b + '2', 'claw', 8, 1.6)

PR = ('armU', 'armL', 'legU', 'legL', 'wingA', 'wingB'); HEAD = J['head'] + (0, 0.02, 0.0); K = 1.72; at3 = lambda p: tuple(float(x) for x in p)
BONES = [('root', None, (0, 0, 0)), ('hips', 'root', (0, 2.65, 0)), ('spine', 'hips', (0, 2.95, 0)), ('chest', 'spine', (0, 3.3, 0)), ('neck', 'chest', (0, 3.95, 0)), ('head', 'neck', tuple(HEAD)), ('hair', 'head', (0, 4.5, -0.15)), ('tail', 'hips', (0, 2.62, -0.2))]
BONES += pair('armU', 'chest', at3(sho)) + pair('armL', 'armU', at3(elb), PR) + pair('hand', 'armL', at3(wri), PR)
BONES += pair('legU', 'hips', at3(hip)) + pair('legL', 'legU', at3(knee), PR) + pair('foot', 'legL', at3(ank), PR)
BONES += pair('wingA', 'chest', UP[0]) + pair('wingA2', 'wingA', UP[2], PR) + pair('wingB', 'chest', DN[0]) + pair('wingB2', 'wingB', DN[2], PR)
NAMES = [b[0] for b in BONES]


def tone(k):
    """底模皮膚的分區：束腰、前臂、膝下是深綠鱗甲（邊界是羽尖狀的鋸齒），其餘是白羽。"""
    P = k.V; x, y = np.abs(P[:, 0]), P[:, 1]; jag = 0.09 * np.abs(((np.arctan2(P[:, 0], P[:, 2]) * 4.5) % 1.0) - 0.5) * 2 + 0.03 * noise(P * 9); arm = smooth(0.42, 0.5, x) * smooth(1.9, 2.0, y)
    fore = arm * smooth(-0.25, 0.2, (P * (np.sign(P[:, :1]) * (1, 0, 0) + (0, 1, 1)) - elb) @ (wri - elb) / float((wri - elb) @ (wri - elb)) + jag); leg = smooth(1.98, 1.86, y + jag); core = (1 - arm) * smooth(2.3, 2.38, y) * smooth(3.3, 3.22, y + jag * 0.5) * np.maximum(smooth(0.3, 0.2, x + jag * 0.5 - 0.05 * smooth(2.7, 3.0, y)), smooth(2.7, 2.78, y)) * smooth(0.4, 0.34, x); return {'dk': np.clip(np.maximum.reduce([fore, leg, core]), 0, 1).astype(np.float32)}


mix3 = lambda a, b, t: a * (1 - t) + b * t


def push(k): V_ = k.V; d = k.g('dark') + k.g('skin') * tone(k)['dk']; k.push(d * 0.004 * noise(V_ * 9) + k.g('white') * 0.003 * noise(V_ * 7))


def look(V, N, f):
    m = lambda k: f.get(k, 0 * f['T']); T, cv = f['T'], f['cv']; sk, dk = m('skin'), m('dk'); down, white, dark, claw, wing = sk * (1 - dk), m('white') + sk * (1 - dk), m('dark') + sk * dk, m('claw'), m('wing'); w = warp(V, 0.02, 6)
    mid, fine = fbm(V * 5, 3), fbm(V * 42, 3)
    # 白羽：一片片往下疊的小羽；深綠甲：細鱗＋順著長的刻紋
    def shingle(P, a, b):   # 錯開的瓦片：a 橫、b 直的間距；回傳 (片內由根到尖 0～1, 離邊距離, 每片亂數)
        th = np.arctan2(P[:, 0] - np.sign(P[:, 0]) * smooth(2.65, 2.4, P[:, 1]) * 0.24, P[:, 2]) * 0.24; y = -P[:, 1] / b; best = np.full(len(P), -1.0); ed, rn = np.zeros(len(P)), np.zeros(len(P))
        for o in (1, 0):   # 上面一排蓋住下面一排的根部
            r = np.floor(y) - o; c = (th / a + 0.5 * (r % 2)); i = np.floor(c); x = np.abs(c - i - 0.5) * 2; t = (y - r) / 2; e = 1 - np.hypot(x * 0.92, np.maximum(t - 0.45, 0) / 0.55); ok = (e > 0) & (best < 0); best = np.where(ok, t, best); ed = np.where(ok, e, ed); q = np.sin(r * 12.9898 + i * 78.233) * 43758.5453; rn = np.where(ok, q - np.floor(q), rn)
        return np.maximum(best, 0), ed, rn
    t1, e1, r1 = shingle(w, 0.085, 0.075); barb = noise(np.column_stack([V[:, 0] * 60 + V[:, 1] * 50, V[:, 1] * 22, V[:, 2] * 60])); _, e2, r2 = cells(w * (1, 0.62, 1), 0.036, 5); sc = smooth(0.0, 0.3, e2); groove = crease(w * (9, 2.2, 9), 0.09); line = noise(warp(V, 0.012, 15) * (60, 7, 60)); lam = noise(np.column_stack([T * 90, V[:, 0] * 6, V[:, 2] * 6]))
    t2, e2b, r2b = shingle(warp(V, 0.012, 9), 0.034, 0.045); t1, e1, r1 = mix3(t1, t2, down), mix3(e1, e2b, down), mix3(r1, r2b, down); vein = m('white') * noise(np.column_stack([V[:, 0] * 48, V[:, 1] * 9, V[:, 2] * 48]))
    h = (white - 0.72 * down) * (0.005 * smooth(0, 0.25, e1) + 0.004 * t1 + 0.0012 * barb) + 0.0022 * vein + dark * (0.0042 * sc + 0.002 * line - 0.007 * groove) + claw * 0.0012 * line + wing * (0.004 * sc + 0.002 * line)
    low = smooth(2.75, 2.1, V[:, 1]) * m('white'); c_white = ramp(0.62 + 0.28 * t1 + 0.12 * barb + 0.14 * (r1 - 0.5) + 0.1 * mid, 0x3c4c3e, 0x7f927e, 0xb2c0a9, 0xd6dfc8); c_white = mix(c_white, ramp(0.35 + 0.5 * t1 + 0.14 * barb + 0.12 * (r1 - 0.5), 0x2a3a1c, 0x6a7c3a, 0xc4d49a), (low * 0.85)[:, None]) * (mix3(0.55, 0.86, down) + mix3(0.45, 0.14, down) * smooth(0.0, 0.16, e1))[:, None] * (1 + 0.12 * vein)[:, None]
    gild = smooth(0.35, 0.9, cv); c_dark = ramp(0.34 + 0.2 * mid + 0.24 * (r2 - 0.5) + 0.16 * line + 0.34 * np.clip(cv, -1, 1), 0x040807, 0x0b1a15, 0x1c3a2d, 0x3f5c3c, 0x8a8a4e) * (1 - 0.6 * groove - 0.45 * (1 - sc))[:, None]; c_dark = mix(c_dark, rgb(0x9a8444), (gild * 0.3)[:, None])
    col = c_white * white[:, None] + c_dark * dark[:, None] + ramp(T * 1.05 + 0.08 * line + 0.05 * lam, 0x14201a, 0x3a1a10, 0xa83412, 0xf0742a, 0xffc070) * claw[:, None] + ramp(0.45 + 0.3 * mid + 0.3 * (r2 - 0.5), 0x241a0a, 0x6a5422, 0xa88f48) * (wing * (0.5 + 0.5 * sc))[:, None]
    under = white * smooth(3.2, 3.32, V[:, 1]) * smooth(0.36, 0.28, np.abs(V[:, 0])); col = mix(col, ramp(0.5 + 0.3 * mid + 0.2 * barb, 0x4a5a52, 0x7d9088), (under * 0.85)[:, None]); col = np.clip(col * (1 + 0.35 * np.clip(cv, 0, 1) - 0.6 * np.clip(-cv, 0, 1))[:, None], 0, 1); emi = rgb(0xff5a18) * (claw * smooth(0.55, 1.0, T) * 0.1)[:, None]
    return col, np.clip(0.62 * white + 0.44 * dark + 0.28 * claw + 0.5 * wing + 0.12 * fine + 0.2 * groove * dark, 0.15, 1), 0.45 * dark * gild, emi, h


def feathers():
    from plume import Plume
    p = Plume(BONES); R = np.random.RandomState(9); Z = V((0, 0.12, 1)); D = lambda a, z=-0.1: V((np.sin(a), -np.cos(a), z)); lerp = lambda a, b, t: a + (b - a) * t
    for A, Q, b, k in ((UP, UH, 'wingA', 1.0), (DN, DH, 'wingB', 0.86)):
        c, q = catmull(A, 60), catmull(Q, 20); on = lambda u: c[int(np.clip(u, 0, 1) * 60)]; two = lambda u: {b: 1 - smooth(0.36, 0.62, u), b + '2': smooth(0.36, 0.62, u)}; da = 0.0 if b == 'wingA' else -0.2
        def put(kind, o, a, L, w, W, bend=0.0, z=0.0, back=False, rows=8, tw=0.0): d = D(a); e = D(a + np.pi / 2, 0); p.add(kind, [o + (0, 0, z), o + d * L * 0.36 + e * bend * L * 0.45 + (0, 0, z), o + d * L * 0.7 + e * bend * L * 0.3 + (0, 0, z * 0.8), o + d * L + (0, 0, z * 0.5 - 0.05 * L)], w, Z * (-1 if back else 1), W, rows=rows, flip=back)
        for i in range(17): u = lerp(0.04, 0.97, i / 16); put('second' if i % 2 else 'second2', on(u), lerp(0.22, 1.08, u) + da + R.uniform(-0.03, 0.03), lerp(0.62, 1.75, u ** 1.2) * k * R.uniform(0.95, 1.05), lerp(0.085, 0.165, u), two(u), 0.05, -0.012 * (i % 3))   # 次級飛羽
        for i in range(8): f = i / 7; o = q[int(f * 17)]; put('prime', o, lerp(1.12, 1.6, f) + da * 0.6 + R.uniform(-0.02, 0.02), lerp(1.75, 2.35, f) * k, 0.165, {b + '2': 1.0}, 0.07, 0.01 * i)   # 初級飛羽
        put('scythe', q[18], 1.74 + da * 0.7, 3.0 * k, 0.27, {b + '2': 1.0}, 0.13, 0.08, rows=12)   # 鐮刀狀前緣主羽
        for back in (False, True):
            z = -1 if back else 1
            for i in range(15): u = lerp(0.05, 1.0, i / 14); put('cover' if i % 2 else 'cover2', on(u), lerp(0.25, 1.15, u) + da + R.uniform(-0.05, 0.05), lerp(0.4, 1.12, u) * k, lerp(0.07, 0.14, u), two(u), 0.05, z * (0.05 + 0.006 * (i % 2)), back, 6)
            for i in range(4): f = i / 3; put('cover', q[int(f * 14)], lerp(1.2, 1.6, f) + da * 0.6, 1.05 * k, 0.13, {b + '2': 1.0}, 0.06, z * (0.055 + 0.006 * (i % 2)), back, 6)
            for r_, (n, l0, l1, zz) in enumerate(((16, 0.22, 0.5, 0.085), (17, 0.15, 0.28, 0.105))):
                for i in range(n): u = lerp(0.03, 1.0, (i + 0.5 * r_) / n); put('lesser', on(u) + (0, 0.03 + 0.05 * r_, 0), lerp(0.4, 1.3, u) + da + R.uniform(-0.1, 0.1), lerp(l0, l1, u) * k, lerp(0.05, 0.085, u), two(u), 0, z * zz, back, 4)
    # 羽冠：兩根細長的羽從額頂往外彎、再往內收，像豎琴；頭側一片大的綠葉狀羽，往外伸再垂下，根部一叢白羽
    at = lambda *o: HEAD + V(o); h = {'head': 1.0}
    p.add('crest', [at(0.05, 0.31, 0.04), at(0.17, 0.56, -0.08), at(0.4, 0.98, -0.12), at(0.47, 1.48, -0.04), at(0.36, 1.98, 0.08)], 0.085, (-0.5, 0.2, 1), h, rows=14, cup=0.6); p.add('crest', [at(0.05, 0.31, 0.03), at(0.18, 0.52, -0.12), at(0.36, 0.82, -0.17), at(0.44, 1.15, -0.14)], 0.075, (-0.4, 0.2, 1), h, rows=10, cup=0.6)
    for y, z, a, L, w in ((0.24, -0.02, 0.2, 0.98, 0.15), (0.22, -0.01, 0.12, 0.9, 0.14), (0.19, 0.0, 0.02, 0.76, 0.12)): d = V((np.cos(a), np.sin(a), -0.35)); o = at(0.12, y, z); p.add('down2', [o, o + d * L * 0.4 + (0, 0.05, 0), o + d * L * 0.75 + (0, -0.04, 0.02), o + d * L + (-0.02, -0.26, 0.08)], w, (-0.1, 0.6, 1), h, rows=10, cup=0.4)
    for i in range(6): a = lerp(0.75, -0.75, i / 5); L = (0.26, 0.34, 0.4, 0.4, 0.34, 0.28)[i]; o = at(0.12, 0.23 - 0.02 * i, 0.03 - 0.01 * i); d = V((np.cos(a), np.sin(a), -0.25)); p.add('down', [o, o + d * L * 0.5 + (0, 0.02, 0.02), o + d * L], 0.062, (0, 0.4, 1), h, rows=6, cup=0.4)
    # 白色羽髮：從額頭的髮線往後梳，一層層披到背上
    for r_, (n, y0, L, w, up) in enumerate(((6, 0.275, 0.5, 0.08, 0.1), (6, 0.33, 0.85, 0.09, 0.1), (6, 0.33, 1.25, 0.1, 0.07), (6, 0.27, 1.6, 0.11, 0.04), (5, 0.17, 1.45, 0.11, 0.0))):
        for i in range(n):
            a = lerp(0.08, 1.35, i / (n - 1)); q = L * R.uniform(0.85, 1.12); sw = R.uniform(-0.04, 0.04); z0 = (0.142, 0.085, 0.0, -0.08, -0.14)[r_]; o = at(np.sin(a) * 0.15, y0 - 0.16 * (1 - np.cos(a)), z0 * np.cos(a) - 0.03 * r_ * (1 - np.cos(a)) + 0.01); s_ = np.sin(a); W = {'head': 0.8, 'hair': 0.2} if r_ < 1 else {'head': 0.3, 'hair': 0.7}
            p.add('down' if r_ == 0 else 'tress', [o, o + V((s_ * 0.1, up, -0.16)), o + V((s_ * 0.2 + sw, up * 0.4 - 0.12 * q, -0.3 - 0.06 * q)), o + V((s_ * 0.26 + sw * 2, -0.5 * q, -0.34 - 0.16 * q)), o + V((s_ * 0.34 + sw * 3, -0.92 * q, -0.3 - 0.34 * q))], w, (s_ * 0.9, 1, 0.25 - 0.3 * r_), W, rows=9, cup=0.5)
    for x, y, L, o_ in ((0.012, 0.285, 0.3, 0.5), (0.05, 0.29, 0.36, 0.8), (0.09, 0.27, 0.42, 1.0), (0.12, 0.235, 0.48, 1.1)): o = at(x, y, 0.135 - 0.35 * x); p.add('tress', [o + (0, 0.02, -0.05), o + (0.02 * o_, 0.015, 0.03), o + (0.07 * o_, -0.08, 0.035), o + (0.115 * o_ + 0.02, -L * 0.62, -0.01), o + (0.12 * o_ + 0.04, -L, 0.02)], 0.042, (0.5 + x * 3, 0.3, 1), {'head': 1.0}, rows=9, cup=0.5)   # 額前往兩側分開的髮絲
    for x, L in ((0.0, 0.13), (0.032, 0.11), (0.064, 0.085)): o = at(x, 0.3, 0.115 - 0.2 * x); p.add('down', [o, o + (x * 0.2, -0.02, 0.045), o + (x * 0.7, -0.03 - L * 0.55, 0.05), o + (x * 0.9, -0.03 - L, 0.045)], 0.034, (x * 2, 0.4, 1), h, side=x > 0, rows=6)   # 髮際線的小羽，中央成美人尖
    for i, (x, L) in enumerate(((0.145, 0.62), (0.165, 0.85))): o = at(x, 0.2 - 0.05 * i, 0.03 - 0.05 * i); p.add('tress', [o, o + (0.05, -0.06, 0.03), o + (0.09, -L * 0.5, 0.05), o + (0.06, -L, 0.12)], 0.055, (0.8, 0.1, 0.6), {'head': 0.5, 'hair': 0.5}, rows=8, cup=0.5)   # 臉側的長鬢
    # 貼身的羽甲：胸口一層層往外下方壓、頸部、肩口、髖側往下垂並外張、手肘的羽邊
    def hug(kind, P, w, W, lift, flare=(0, 0, 0), rows=5, cup=0.5): c, n = BODY.on(catmull(P, 4), np.interp(np.linspace(0, 1, 5), np.linspace(0, 1, len(lift)), lift)); p.add(kind, c + np.linspace(0, 1, 5)[:, None] ** 2 * V(flare), w, n.mean(0), W, rows=rows, cup=cup)
    for r_, (y, n, L, w) in enumerate(((3.38, 9, 0.17, 0.037), (3.44, 10, 0.17, 0.037), (3.5, 10, 0.165, 0.037), (3.56, 10, 0.16, 0.036), (3.62, 10, 0.155, 0.035), (3.68, 10, 0.15, 0.034), (3.73, 9, 0.14, 0.033))):
        for i in range(n):
            a = lerp(0.03, 1.62, (i + 0.5 * (r_ % 2)) / n); q = [surf(a + 0.16 * t, y - L * t, l_) for t, l_ in ((0.0, 0.004), (0.25, 0.014 + 0.003 * r_), (0.5, 0.02 + 0.003 * r_), (0.75, 0.022 + 0.003 * r_), (1.0, 0.02 + 0.003 * r_))]; p.add('down', [c for c, _ in q], w * R.uniform(0.95, 1.1), np.mean([m for _, m in q], 0), {'chest': 1.0}, rows=5, cup=0.35)
    d = (elb - sho) / np.linalg.norm(elb - sho)
    for r_, (t0, n, L, w) in enumerate(((0.3, 5, 0.3, 0.05), (0.16, 6, 0.32, 0.052), (0.02, 6, 0.32, 0.052), (-0.12, 5, 0.28, 0.046))):     # 肩口往外披的羽，尖端微微翹起
        for i in range(n): a = lerp(-1.1, 1.5, (i + 0.5 * (r_ % 2)) / (n - 0.5)) + np.pi / 2; q = lambda t: sho + d * t * 0.55 + V((np.sin(a) * 0.14, 0.12 * np.sin(a), np.cos(a) * 0.14)); hug('down', [q(t0), q(t0 + L * 0.8), q(t0 + L * 1.6)], w, {'armU': 0.75, 'chest': 0.25}, (0.008, 0.028 + 0.004 * r_, 0.05 + 0.006 * r_), (0.05, 0.03, 0), 5)
    for r_, (y, n, L) in enumerate(((3.79, 8, 0.13), (3.85, 8, 0.12), (3.91, 8, 0.11), (3.97, 8, 0.11), (4.03, 7, 0.11))):
        for i in range(n): a = lerp(0.0, 2.9, (i + 0.5 * (r_ % 2)) / n); rr = (0.115, 0.098, 0.09, 0.09, 0.093)[r_]; o = V((np.sin(a) * rr, y, J['neck02'][2] + 0.02 + 0.006 * r_ + np.cos(a) * rr * 0.98)); fl = V((np.sin(a), 0, np.cos(a))); p.add('down', [o, o + V((0, -L * 0.5, 0)) + fl * 0.012, o + V((0, -L, 0)) + fl * (0.045 if r_ == 0 else 0.016)], 0.034, fl + (0, 0.2, 0), {'neck': 0.7, 'chest': 0.3}, rows=4)
    for r_, (y, n, L, w, k0) in enumerate(((2.6, 5, 0.5, 0.062, 'down'), (2.69, 5, 0.42, 0.06, 'down'), (2.77, 5, 0.33, 0.055, 'down'), (2.83, 5, 0.22, 0.048, 'down'))):
        for i in range(n): a = lerp(0.85, 2.45, (i + 0.5 * (r_ % 2)) / n); q = 1 - 0.3 * abs(a - 1.6); hug(k0, [tp(a, y, 0.36), tp(a, y - L * q * 0.5, 0.42) + (0.04, 0, 0), tp(a, y - L * q, 0.46) + (0.08, 0, 0)], w * R.uniform(0.92, 1.1), {'hips': 0.65, 'legU': 0.35}, (0.012, 0.03, 0.05), (np.sin(a) * (0.13 - 0.02 * r_), 0, np.cos(a) * 0.06), 6)
    for r_ in range(3):
        for i in range(5): a = lerp(-1.2, 2.2, (i + 0.5 * (r_ % 2)) / 4.5); t = 0.62 + 0.12 * r_; hug('down', [ring(sho, elb, t, a, 0.12), ring(sho, elb, t + 0.14, a, 0.12), ring(sho, elb, t + 0.3, a, 0.13)], 0.045, {'armU': 1.0} if r_ < 2 else {'armU': 0.5, 'armL': 0.5}, (0.006, 0.02, 0.03), rows=4)
    return p.prim('garuda_feather')


def extra():
    import head
    L = dict(skin=0x9fae9f, hair=(0x75867b, 0xb4c2b6), gem=0xf06a20); body = Sculpt(); body.dist = lambda V: np.full(len(V), 1.0)
    p = head.build('GA', L, BONES, body); p['pos'] = ((p['pos'] - head.JOINT) * K + HEAD).astype(np.float32); return [p, feathers()]


def surface(h): return [part(s, h, NAMES, push, look, 17000, 0.03, sharp=None, soft=0.01, bone_soft=0.05, more=tone)]
