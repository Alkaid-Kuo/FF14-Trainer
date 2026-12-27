"""泰坦的頭：下巴貼著胸口、沒有脖子。眉骨壓成倒八字、眼縫發光、寬扁鼻、上排牙外露、下巴一層層皺褶；
頭皮的白髮從髮際往後梳到頭頂的金環，環上是一大把高高揚起再往後甩的長髮；太陽穴與耳後各長出幾撮彎曲的長鬢，尾端捲起。"""
import numpy as np
from scipy.spatial import cKDTree
from sculpt import *

S = dict(side=True); P0 = np.array([0, 6.1, 1.0]); K = np.array([1.12, 0.97, 1.05]); KS = 1.04; HR = euler(0.03, 0, 0)
at = lambda *q: P0 + HR @ (np.array(q, float) * K); dr = lambda *q: HR @ np.array(q, float); local = lambda V: (V - P0) @ HR / K
TIE = at(0, 0.46, -0.27)
TAIL = catmull([TIE + p for p in ((0, 0.02, 0), (0, 0.22, -0.14), (0.02, 0.4, -0.48), (0.1, 0.46, -1.05), (0.26, 0.38, -1.75), (0.52, 0.34, -2.45), (0.9, 0.48, -3.1), (1.35, 0.68, -3.65), (1.85, 0.6, -4.15), (2.3, 0.3, -4.55))], 48)      # 馬尾的中心線：一出金環就往後倒，貼著背往後甩，尾段翹一下再垂下，稍微偏一邊
q = np.linspace(0, 1, 49); WD = np.interp(q, [0, 0.05, 0.12, 0.22, 0.36, 0.54, 0.72, 0.88, 1], [0.1, 0.14, 0.23, 0.33, 0.37, 0.31, 0.21, 0.11, 0.015]); TT = np.gradient(TAIL, axis=0); TT /= np.linalg.norm(TT, axis=1, keepdims=True); TN = np.cross(TT, (1, 0, 0)); TN /= np.linalg.norm(TN, axis=1, keepdims=True); TB = np.cross(TN, TT)
MB = (13, 26)      # mane2、mane3 接在中心線的第幾點
LOCKS = []      # 髮束的中心線（畫髮絲用）
round_ = lambda j, a: np.cos(a) * TB[j] + 0.82 * np.sin(a) * TN[j]      # 馬尾第 j 點、繞中心線角度 a 的方向


def tail_skin(V):
    """馬尾的骨頭權重：依最近的中心線位置。"""
    u = cKDTree(TAIL).query(V)[1] / 48; a, b = smooth(0.16, 0.38, u), smooth(0.44, 0.7, u); return {'mane': (1 - a).astype(F), 'mane2': (a * (1 - b)).astype(F), 'mane3': (a * b).astype(F)}


def lock(g, pts, w, up, thin=0.5, n=12, k=0.012, skin=None):
    """一束頭髮：扁橢圓斷面、兩頭收細。"""
    b = strip(pts, w, up, thin, n, bone=None if skin else 'head', mat='hair', k=k, side=False, sym=False); b.skin = skin; g.add(b); LOCKS.append((np.array(pts), up))


def build(g):
    hb = lambda c, r, rot=(0, 0, 0), **kw: blob(at(*c), np.array(r) * K, HR @ euler(*rot), **{'bone': 'head', **kw}); hl = lambda a, b, r1, r2, **kw: limb(at(*a), at(*b), r1 * KS, r2 * KS, **{'bone': 'head', **kw}); ht = lambda pts, r, n=8, **kw: tube([at(*c) for c in pts], np.array(r) * KS, n, **{'bone': 'head', **kw})
    g.add(
        hb((0, 0.04, -0.08), (0.42, 0.42, 0.46), k=0.1), hb((0, -0.16, 0.1), (0.38, 0.38, 0.38), k=0.12), hl((0, -0.2, -0.5), (0, -0.1, -0.1), 0.42, 0.4, bone='neck', k=0.12),
        # 眉骨倒八字往中間壓、眉心一道深溝，額頭往上散開的皺稜
        ht([(0.03, 0.09, 0.455), (0.13, 0.13, 0.455), (0.27, 0.22, 0.34), (0.38, 0.24, 0.14)], [0.045, 0.07, 0.06, 0.02], k=0.045, **S),
        hb((0.175, 0.045, 0.42), (0.115, 0.036, 0.1), (0, 0.35, 0.4), op='sub', k=0.03, **S), hb((0.17, 0.048, 0.368), (0.078, 0.021, 0.05), (0, 0.35, 0.42), mat='eye', k=0.003, **S), ht([(0.08, -0.02, 0.45), (0.19, -0.02, 0.43), (0.29, 0.05, 0.32)], [0.02, 0.03, 0.015], 5, k=0.03, **S),
        # 寬扁鼻、顴骨、法令稜
        ht([(0, 0.1, 0.43), (0, 0.0, 0.485), (0, -0.09, 0.53)], [0.045, 0.06, 0.085], k=0.05), hb((0.095, -0.115, 0.475), (0.08, 0.058, 0.075), k=0.03, **S), hb((0.055, -0.15, 0.535), (0.028, 0.02, 0.04), op='sub', k=0.012, **S), hb((0.29, -0.06, 0.27), (0.13, 0.1, 0.15), (0, 0.5, 0.35), k=0.05, **S),
        ht([(0.13, -0.08, 0.49), (0.24, -0.17, 0.42), (0.3, -0.34, 0.3)], [0.025, 0.045, 0.02], 7, k=0.03, **S), ht([(0.33, -0.12, 0.28), (0.37, -0.28, 0.2), (0.34, -0.44, 0.14)], [0.02, 0.04, 0.02], 6, k=0.035, **S),
        # 嘴：上唇往上掀、露出一整排牙，下唇厚、嘴角往下撇
        hb((0, -0.262, 0.46), (0.17, 0.068, 0.15), op='sub', k=0.02), hb((0.16, -0.29, 0.4), (0.09, 0.055, 0.14), (0, 0.4, -0.45), op='sub', k=0.02, **S), hb((0, -0.27, 0.32), (0.22, 0.1, 0.1), mat='gum', k=0.01), ht([(0, -0.18, 0.515), (0.13, -0.19, 0.48), (0.26, -0.29, 0.37)], [0.032, 0.036, 0.022], 7, k=0.025, **S),
        hl((0, -0.45, 0.32), (0.22, -0.4, 0.18), 0.15, 0.14, bone='jaw', k=0.06, **S), ht([(0, -0.345, 0.5), (0.13, -0.36, 0.465), (0.25, -0.375, 0.36)], [0.045, 0.042, 0.02], 7, bone='jaw', k=0.025, **S), hb((0.34, -0.32, 0.08), (0.15, 0.2, 0.22), (0, 0, -0.15), bone='jaw', k=0.07, **S),
        hb((0, -0.52, 0.4), (0.14, 0.085, 0.1), bone='jaw', k=0.04), ht([(0.02, -0.44, 0.47), (0.12, -0.45, 0.43), (0.22, -0.41, 0.33)], [0.022, 0.026, 0.012], 5, bone='jaw', k=0.025, **S), ht([(0.0, -0.62, 0.38), (0.13, -0.57, 0.34), (0.26, -0.48, 0.22)], [0.045, 0.045, 0.02], 6, bone='jaw', k=0.03, **S),
        # 尖耳
        blade([at(0.37, 0.0, 0.0), at(0.54, 0.09, -0.1), at(0.74, 0.26, -0.22)], np.array([0.13, 0.12, 0.004]), np.array([0.05, 0.028, 0.004]), dr(0.25, 0, 1), 8, 1.8, bone='head', k=0.03, **S), hb((0.53, 0.07, -0.04), (0.1, 0.04, 0.04), (0, 0, 0.7), op='sub', k=0.03, **S),
    )
    for i, x in enumerate((0.026, 0.078, 0.13, 0.18)):   # 上排方牙；下排只有兩顆往上翹的獠牙
        z = 0.485 - x * x * 2.2; g.add(box(at(x, -0.245 - 0.12 * x * x * 3, z), np.array([0.0225, 0.042, 0.02]) * K, HR @ euler(0, x * 1.6, 0), r=0.012, bone='head', mat='tooth', k=0.003, **S))
    g.add(blade([at(0.205, -0.34, 0.4), at(0.212, -0.27, 0.42), at(0.215, -0.2, 0.425)], [0.034, 0.028, 0.006], [0.028, 0.022, 0.006], dr(0, 0, 1), 5, 2.2, bone='jaw', mat='tooth', k=0.004, **S))
    a = np.linspace(0, 2 * np.pi, 13); g.add(tube([at(0.46 + 0.02 * np.cos(t), -0.13 + 0.06 * np.sin(t), 0.02 + 0.05 * np.cos(t)) for t in a], [0.014] * 2, 12, bone='head', mat='gold', k=0.002, **S))      # 耳環
    # 金環：兩道扭在一起的繩圈
    for j in (0, 1): g.add(tube([TIE + (0.15 * np.cos(t), 0.0 + 0.035 * np.sin(4 * t + j * np.pi) + 0.03 * j, 0.15 * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 25)], [0.045] * 2, 24, bone='mane', mat='gold', k=0.008))
    # 馬尾：中間一團（細溝由 push_head 刻），外面一束束從環口散開、順著長到尾端，越後面越散
    R = np.random.RandomState(4); c = tube(TAIL[2:46], np.interp(np.linspace(0.04, 0.95, 12), q, WD) * 0.86, 20, mat='hair', k=0.04); c.skin = tail_skin; g.add(c); LOCKS.append((TAIL[2:46:4], (0, 1, 0)))
    for i in range(44):
        a = i * 2.399963; e = R.uniform(0.8, 1.0) if i % 3 else R.uniform(0.45, 0.75); js = np.linspace(1, 48 * e, 10).astype(int); wob, amp, out = R.uniform(0, 6.3), R.uniform(0.05, 0.12), R.uniform(0.0, 0.5) * (i % 3 == 0); P = np.array([TAIL[j] + round_(j, a + 0.7 * q[j] + 0.16 * np.sin(wob + 7 * q[j])) * WD[j] * (0.93 * (1 + amp * np.sin(wob + 9 * q[j])) + out * (q[j] / e) ** 3) for j in js]); P[-1] += (R.uniform(-0.1, 0.1), R.uniform(-0.05, 0.14), 0); lock(g, P, np.array([0.025, 0.04, 0.05, 0.058, 0.06, 0.056, 0.05, 0.04, 0.026, 0.004]) * R.uniform(0.8, 1.25), round_(js[4], a), 0.55, 22, 0.01, tail_skin)
    # 鬢髮：每撮三束絞在一起，根部貼著頭皮長出來；左右長短、彎法不一樣
    for pts, w in SIDE:
        for sx in (1, -1):
            C = np.array(pts); n = len(C); f = np.linspace(0, 1, n); C = C + (f[:, None] ** 1.5) * R.uniform(-0.09, 0.09, 3) + np.column_stack([0.03 * np.sin(f * 9 + R.uniform(0, 6)), 0.03 * np.sin(f * 8 + R.uniform(0, 6)), 0 * f]) * smooth(0.15, 0.5, f)[:, None]; tg = np.gradient(C, axis=0); u = np.cross(tg, (0, 0.2, 1.0)); u /= np.linalg.norm(u, axis=1, keepdims=True)
            for ph, r, e in ((0.3, 1.0, R.uniform(0.92, 1.0)), (2.4, 0.72, R.uniform(0.8, 0.95)), (4.4, 0.6, R.uniform(0.62, 0.85))):
                o = u * (np.sin(ph + 4.6 * f) * w * 0.66 * smooth(0, 0.25, f))[:, None] + np.array([0, 0, 1.0]) * (np.cos(ph + 4.6 * f) * w * 0.42)[:, None]; c = catmull(C + o, 24)[:int(24 * e) + 1][::3]; m = len(c); lock(g, [at(*x) * (sx, 1, 1) for x in c], np.interp(np.linspace(0, 1, m), [0, 0.12, 0.35, 0.75, 1], [0.03, 0.9, 1.0, 0.62, 0.04]) * w * r, dr(0.25 * sx, 0.2, 1), 0.62, 14, 0.009)


SIDE = (([(0.2, 0.42, 0.08), (0.36, 0.32, 0.22), (0.43, 0.16, 0.34), (0.42, -0.14, 0.44), (0.37, -0.42, 0.53), (0.41, -0.68, 0.6), (0.39, -0.9, 0.64), (0.43, -1.08, 0.66)], 0.058),
        ([(0.24, 0.42, -0.1), (0.44, 0.42, -0.04), (0.68, 0.53, 0.06), (0.92, 0.45, 0.14), (1.14, 0.47, 0.14), (1.34, 0.62, 0.1)], 0.042),
        ([(0.28, 0.38, -0.12), (0.47, 0.29, -0.02), (0.68, 0.22, 0.16), (0.9, 0.02, 0.32), (1.12, -0.06, 0.4), (1.3, -0.24, 0.44), (1.37, -0.45, 0.5), (1.36, -0.66, 0.54)], 0.06))      # 臉旁垂下的、耳後往外飛的、往外彎再垂下的


def cards(bones):
    """髮絲：雕出來的髮束外面再披一層鏤空的髮絲卡片（馬尾、髮際往後梳的頭頂、鬢髮），邊緣才會細。"""
    from plume import Plume
    p = Plume(bones, {f'tress{i}': (i * 170, 0, 170, 1024) for i in range(3)}, (512, 1024), (0x7d777e, 0x979197, 0xa9a3a6, 0xb0aba9, 0x9a949b)); r = np.random.RandomState(12); kind = lambda: f'tress{r.randint(3)}'; h = {'head': 1.0}
    for u0, L, n in ((0.04, 0.4, 7), (0.22, 0.42, 8), (0.42, 0.42, 7), (0.6, 0.42, 6), (0.7, 0.44, 4)):      # 馬尾：一段段往後疊，尾端散開
        for i in range(n):
            a = (i + r.uniform(0.1, 0.9)) / n * 2 * np.pi; us = u0 + np.linspace(0, L * r.uniform(0.85, 1.1), 6); fl = np.linspace(0, 1, 6) ** 2 * r.uniform(0.0, 0.16 + 0.3 * (u0 > 0.65)); j = np.clip(us * 48, 0, 48).astype(int); pts = np.array([TAIL[k] + round_(k, a + 0.7 * q[k]) * (max(WD[k], 0.06) * 1.03 + f) for k, f in zip(j, fl)]) + np.maximum(us - 1, 0)[:, None] * TT[-1] * 3 + np.linspace(0, 1, 6)[:, None] ** 2 * r.uniform(-0.1, 0.1, 3); u = u0 + L * 0.45; A, B = smooth(0.16, 0.38, u), smooth(0.44, 0.7, u); p.add(kind(), pts, 0.11 * (1 - 0.5 * u0), round_(int(u * 48), a), {'mane': 1 - A, 'mane2': A * (1 - B), 'mane3': A * B}, side=False, rows=7, cup=0.35)
    for i in range(5):      # 頭頂：從髮際線往後梳進金環
        a = 0.3 + i / 4 * 1.2; x = np.sin(a) * 0.42; p.add(kind(), [at(x * 0.95, 0.31 + np.cos(a) * 0.1 - 0.1 * (a > 1.1), 0.3 - 0.3 * a / 1.5), at(x * 0.98, 0.41 + np.cos(a) * 0.05 - 0.03 * a, 0.12 - 0.17 * a), at(x * 0.7, 0.48, -0.08 - 0.08 * a), at(x * 0.3, 0.48, -0.24)], 0.11, dr(np.sin(a), np.cos(a), 0.3), h, rows=6, cup=0.4)
    for pts, w in SIDE:      # 鬢髮外面飄著的細絲
        for sx in (1, -1):
            for i in range(1 + (w > 0.05)): f = np.linspace(0, 1, len(pts))[:, None]; q_ = np.array(pts) + r.uniform(-0.04, 0.04, 3) * (0.3 + 1.5 * f) + f ** 2 * r.uniform(-0.16, 0.16, 3); p.add(kind(), [at(*c) * (sx, 1, 1) for c in q_], w * r.uniform(0.75, 1.1), dr(0.35 * sx, 0.25, 1), h, side=False, rows=10, cup=0.45)
    return [p.prim('titan_hair')]


def scalp(V):
    """頭皮上的頭髮。回傳 (有頭髮的程度 0～1, 離金環的角度, 離金環的距離)：髮際線正中高、兩鬢低，往後蓋到後頸。"""
    L = local(V); x, y, z = np.abs(L[:, 0]), L[:, 1], L[:, 2]; line = np.interp(z, [-0.45, -0.15, 0.05, 0.2, 0.34, 0.44], [-0.15, -0.02, 0.14, 0.23, 0.33, 0.42]) - 0.2 * smooth(0.18, 0.4, x) * smooth(0.0, 0.25, z); T = L - local(TIE); return y - line, np.arctan2(T[:, 0], T[:, 2] + 0.1), np.linalg.norm(T, axis=1)
