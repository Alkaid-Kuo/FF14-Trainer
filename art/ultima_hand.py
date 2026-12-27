"""究極神兵的手：袖口、手腕、掌心的發光球、三根爪。自成一件，減面時才不會被大片裝甲分走三角形。"""
import numpy as np
from sculpt import *
from shell import sheet, lathe
from ultima_rig import *
from ultima_arms import U, frame


def build(K, S, G):
    """十字形的手：袖口裡伸出一節蛇腹手腕，接一個手掌，掌心一顆發光球；中爪順著手臂，另外兩根往左右各張 90 度，鉤尖都往掌心這面彎。
    爪子的側面形狀（離掌心多遠、往掌心面抬多高）是拿五張不同角度的參考圖一起解出來的，三根共用。"""
    a = U(WRI - ELB); c = PALM; n = U((-0.12, 0.28, 0.95)); mid = U(a - n * (a @ n)); side = np.cross(mid, n); at = frame(WRI, WRI + a, n); up = frame(c, c + n, mid); ringq = np.arange(8) / 8 * 2 * np.pi + np.pi / 8
    # 袖口：兩層往外翻的罩簷
    for r0, r1, z0, z1, d in ((0.2, 0.33, -0.2, 0.06, 0.35), (0.17, 0.26, -0.12, 0.13, 0.1)): K.add(sheet([[at(z0, k, r0) for k in ringq], [at((z0 + z1) / 2, k, (r0 + r1) / 2 + 0.035) for k in ringq], [at(z1 + 0.05 * np.cos(k), k, r1 + 0.02 * np.cos(k)) for k in ringq]], 0.03, 0.013, close=True, out=None, cc=tuple(range(8))), 'armL', dark=d)
    # 手腕、手掌、掌心的八角框與發光球
    K.add(lathe([WRI - a * 0.15, WRI + a * 0.1, (WRI + a * 0.25 + c) / 2, c - mid * 0.06 - n * 0.03], (0.16, 0.15, 0.13, 0.14), 12, n, 0.014, sharp=False, disp=lambda t, q: 0.012 * np.abs(np.sin(t * 13)) + 0.045 * (np.abs(np.sin(q * 3)) ** 0.6 - 0.45)), {'armL': 0.4, 'hand': 0.6}, dark=0.4)
    K.add(lathe([c - n * 0.17, c - n * 0.1, c, c + n * 0.06], (0.05, 0.16, 0.19, 0.17, 0.15), 8, mid, 0.014), 'hand', dark=0.25)
    p = sheet([[up(z, k, r) for k in ringq] for z, r in ((0.02, 0.175), (0.09, 0.17), (0.1, 0.135), (0.05, 0.12))], 0.02, 0.011, cr=(1, 2), cc=tuple(range(8)), close=True, out=None); K.add(p, 'hand')
    K.add(lathe([c + n * 0.03, c + n * 0.1, c + n * 0.155], (0.118, 0.112, 0.08, 0.0), 14, mid, 0.01, sharp=False), 'hand', 'core')
    # 三根爪：兩節直向鼓起的甲、節間蛇腹、末端帶倒刺的大彎鉤（內側顏色深）
    rib = lambda k, h: lambda t, q: h * (np.abs(np.sin(q * k)) ** 0.6 - 0.45) * np.sin(np.pi * np.clip(t, 0, 1)) ** 0.5
    for u, w in ((side, mid), (mid, -side), (-side, -mid)):      # u：這根爪往哪邊伸；w：爪子的寬度方向
        g3 = lambda r, z: v3(c) + (u * r + n * z) * 1.12
        o, j, b = g3(0.1, -0.02), g3(0.37, 0.0), g3(0.57, -0.13); C = [b, g3(0.7, -0.1), g3(0.78, 0.06), g3(0.74, 0.24), g3(0.6, 0.36)]; e, g = j - o, b - j
        K.add(lathe([o, (o + j) / 2, j + e * 0.1], (0.066, 0.102, 0.118, 0.1, 0.062), 10, n, 0.01, sharp=False, disp=rib(3, 0.045)), 'hand', dark=0.3); K.add(lathe([j - e * 0.08, (j + b) / 2, b + g * 0.08], (0.056, 0.088, 0.1, 0.086, 0.06), 10, n, 0.01, sharp=False, disp=rib(3, 0.038)), 'hand', dark=0.3)
        for x, d, r in ((j, U(e) + U(g), 0.09), (b, U(g), 0.086)):      # 關節環：前後各一小段紅光
            d = U(d) * 0.04; q = lathe([x - d, x - d * 0.4, x + d * 0.4, x + d], (0.06, r, r, 0.06), 12, n, 0.01, sharp=False); q['x'] = {'emb': smooth(0.8, 0.92, np.abs(np.sin(q['c']))) * smooth(0.3, 0.2, np.abs(q['T'] - 0.5))}; K.add(q, 'hand', dark=0.4)
        q = lathe(C, (0.08, 0.104, 0.086, 0.066, 0.04, 0.0), 4, w, 0.012, flat=0.72); q['T'] = 0.5 + 0.5 * q['T'] - 0.2 * smooth(0.0, 0.6, np.cos(q['c'])); K.add(q, 'hand', 'claw')
        for x, d, l in ((g3(0.6, -0.17), u * 0.35 - n * 0.9, 0.13), (g3(0.62, -0.05), n * 0.8 - u * 0.5, 0.1)): t = lathe([x, x + d * l * 0.5, x + d * l], (0.06, 0.04, 0.0), 4, w, 0.012, flat=0.7); t['T'] = 0.35 + 0.3 * t['T']; K.add(t, 'hand', 'claw')
