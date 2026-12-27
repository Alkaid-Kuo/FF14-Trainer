"""泰坦身上的配件：胸口的暗金繩結紋章、腰間的獸牙與紅黃珠串、垂著的破布條、臀側繫著和浮著的灰石。"""
import numpy as np
from sculpt import v3, catmull, ramp, noise, fbm
import shell

R = np.random.RandomState(9)


def build(K, surf, nrm):
    lat, add = shell.lathe, K.add
    bead = lambda p, r, mat, L=1.0, side=False: add(lat([v3(p) + (0, r * L, 0), v3(p), v3(p) - (0, r * L, 0)], [0.0, 0.72 * r, r, 0.72 * r, 0.0], 7, (0, 0, 1), 0.04), 'hips', mat, side)
    # ---------------------------------------------------------------- 紋章：交錯的菱形結，四周幾道往外抓的尖稜
    c = lambda x, y, l=0.0: (lambda p, n: p + n * l)(*(lambda p: (p, nrm(p)))(surf(np.arctan2(x, 1.55), 5.0 + y)))
    for x, y, r in ((0, 0.16, 0.062), (0.075, 0.08, 0.066), (0, 0.0, 0.078), (0.078, -0.085, 0.066), (0, -0.165, 0.062), (0.15, 0.0, 0.05)):
        p = c(x, y); n = nrm(p); add(lat([p - n * 0.04, p + n * 0.035, p + n * 0.06], [r * 1.05, r, r * 0.45], 4, (0.0, 1, 0.0), 0.03), 'chest', 'gold', x > 0)
    for P, w in ((((0.08, 0.14), (0.24, 0.29), (0.44, 0.36)), 0.024), (((0.14, 0.02), (0.34, 0.05), (0.6, 0.0)), 0.022), (((0.08, -0.15), (0.24, -0.24), (0.44, -0.4)), 0.022), (((0.02, 0.18), (0.08, 0.3), (0.2, 0.44)), 0.02), (((0.02, -0.19), (0.05, -0.29), (0.06, -0.42)), 0.02)): add(lat([c(*q, l) for q, l in zip(catmull(np.column_stack([P, [0, 0, 0]]), 4)[:, :2], (0.0, 0.0, -0.005, -0.012, -0.03))], [w, w * 1.15, w, w * 0.7, 0.0], 4, (0, 0, 1), 0.03, flat=0.8), 'chest', 'gold')
    # ---------------------------------------------------------------- 腰帶：兩條繩，上面一條掛獸牙，下面一條垂成弧、串紅珠黃珠
    b = lambda x, y, l=0.06: (lambda p: p + v3((0, 0, l)) + v3((np.sign(x) * l * 0.5, 0, 0)))(surf(np.arctan2(x, 1.5), y)); top = lambda x: 2.27 + 0.2 * x * x; ring = [surf(a, 2.27 + 0.5 * min(a, 1.3) ** 1.6 * 0.5, 0.05) for a in np.linspace(0, np.pi, 11)]
    add(lat(ring, [0.032] * 2, 6, (0, 1, 0), 0.05, False), 'hips', 'cord'); fr = float(b(0, 2.27, 0.1)[2]); low = lambda x: v3((x, 1.98 + 0.34 * x * x, fr + 0.06 - 0.12 * x * x)); add(lat([low(x) for x in np.linspace(0, 1.05, 7)] + [b(1.15, 2.42, 0.03)], [0.024] * 2, 5, (0, 1, 0), 0.05, False), 'hips', 'cord')
    for x, L in ((0.4, 0.46), (0.58, 0.44), (0.77, 0.47)): p = b(x, top(x) - 0.02, 0.1); add(lat([p + (0, 0.05, -0.02), p + (0.05, -L * 0.35, 0.06), p + (0.04, -L * 0.7, 0.07), p + (-0.05, -L, 0.02)], [0.07, 0.085, 0.07, 0.045, 0.0], 7, (0, 0, 1), 0.035, flat=0.75), 'hips', 'tooth')
    bead(b(0.27, 2.24, 0.12), 0.05, 'amber', 1.2, True); bead(b(0.27, 2.13, 0.12), 0.035, 'bead', 1.1, True)
    p = v3((0.155, 2.2, fr + 0.03)); add(lat([p, p + (0, -0.13, 0.02), p + (0, -0.32, 0.02), p + (0, -0.42, 0)], [0.03, 0.1, 0.105, 0.0], 6, (0, 0, 1), 0.05, flat=0.7), 'hips', 'gem')
    for x, r in ((0.11, 0.09), (0.32, 0.088), (0.55, 0.082)): p = low(x) + (0, -0.05, 0.02); bead(p, r, 'bead', 1.25, True); bead(p + (0, -0.21, 0), r * 0.85, 'amber', 1.0, True); bead(p + (0, -0.33, 0), 0.032, 'bead', 1.0, True)
    # 破布條：長短不齊、尾端剪成燕尾，墊在珠串後面
    for i, x in enumerate(np.linspace(-0.82, 0.82, 11)):
        w, L = R.uniform(0.055, 0.085), 0.62 + 0.32 * (1 - abs(x)) + R.uniform(-0.12, 0.14); z = fr - 0.08 - 0.2 * x * x; y0 = top(abs(x)) + 0.02; sw = R.uniform(-0.04, 0.04); rows = [[(x + u * w + sw * t * t, y0 - L * t - (0.09 * abs(u) if t == 1 else 0), z + 0.05 * np.sin(2.4 * t + i) - 0.015 * (1 - abs(u))) for u in (-1, 0, 1)] for t in (0, 0.35, 0.7, 1)]; add(shell.sheet(rows, 0.014, 0.06, out=(0, 0, 1)), 'hips', 'cloth', False)
    # ---------------------------------------------------------------- 臀側的灰石：幾顆繫在繩上，幾顆浮在旁邊
    def stone(p, r, seed, side=True): q = np.random.RandomState(seed); d = v3((q.uniform(-0.4, 0.4), 1, q.uniform(-0.4, 0.4))); add(lat([v3(p) - d * r * 1.35, v3(p) - d * r * 0.5, v3(p) + d * r * 0.55, v3(p) + d * r * 1.3], [r * 0.25, r * 0.8, r, r * 0.6, r * 0.15], 5, (q.uniform(-1, 1), 0, 1), 0.035, flat=q.uniform(0.6, 0.9)), 'hips', 'stone', side)
    for i, (a, dy, r, l) in enumerate(((0.78, -0.02, 0.12, 0.08), (0.98, 0.0, 0.15, 0.1), (1.2, 0.02, 0.19, 0.12), (1.42, 0.06, 0.13, 0.1), (1.62, 0.0, 0.2, 0.14), (1.86, 0.02, 0.14, 0.12), (2.15, 0.0, 0.11, 0.08))): stone(surf(a, 2.27 + 0.25 * min(a, 1.3) ** 1.6 + dy, l), r, 20 + i)
    for i, (p, r) in enumerate((((2.3, 2.95, 0.35), 0.1), ((2.42, 2.72, 0.05), 0.13), ((2.38, 2.45, 0.42), 0.075), ((2.52, 2.98, -0.15), 0.06), ((2.28, 3.22, 0.05), 0.055), ((2.5, 2.42, -0.2), 0.05))): stone(p, r, 40 + i)


def look(V, N, f):
    m = lambda k: f.get(k, 0 * f['T']); cv, T = np.clip(f['cv'], -1, 1), np.clip(f['T'], 0, 1); mid, fine = fbm(V * 5, 3), fbm(V * 24, 3); lay = noise(V * (50, 9, 50))
    col = sum(c * m(k)[:, None] for k, c in dict(
        gold=ramp(0.42 + 0.32 * cv + 0.25 * mid + 0.15 * fine, 0x1a1206, 0x4c3814, 0x8a6c2e, 0xd2b468), tooth=ramp(0.3 + 0.75 * T + 0.12 * lay + 0.1 * mid, 0x4a3a26, 0xa8946a, 0xe0d4ac, 0xf6efd8), bead=ramp(0.45 + 0.4 * cv + 0.3 * mid, 0x3a0806, 0x8c1e12, 0xcc4a2c), amber=ramp(0.45 + 0.4 * cv + 0.3 * mid, 0x4a3008, 0xb08a2c, 0xf0d468),
        gem=ramp(0.45 + 0.45 * cv + 0.2 * mid, 0x15171e, 0x474b5a, 0x9aa0b2), stone=ramp(0.42 + 0.4 * cv + 0.3 * mid + 0.1 * fine, 0x0f1013, 0x2a2c33, 0x595d67, 0x9a9ea8), cord=ramp(0.45 + 0.5 * noise(V * (30, 60, 30)), 0x1c130b, 0x6a4f2c), cloth=ramp(0.45 + 0.35 * mid + 0.25 * lay, 0x0c0a0a, 0x262021, 0x4a4040)).items())
    met = 0.85 * m('gold') + 0.2 * m('gem'); rough = 0.4 * m('gold') + 0.35 * m('tooth') + 0.28 * (m('bead') + m('amber') + m('gem')) + 0.55 * m('stone') + 0.85 * (m('cord') + m('cloth')) + 0.08 * fine
    return np.clip(col * (1 + 0.4 * np.clip(cv, 0, 1) - 0.6 * np.clip(-cv, 0, 1))[:, None], 0, 1), np.clip(rough, 0.2, 1), met, V * 0, 0.003 * mid + 0.002 * fine + 0.002 * lay * (m('tooth') + m('cloth'))
