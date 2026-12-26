"""臉：立體的五官（眼窩、眼球、眼皮、鼻樑、嘴唇、下顎、耳朵）與直接畫在貼圖上的細節（瞳孔、睫毛、眉毛、唇色）。
整張臉是一個距離函式，面罩之類貼著臉的東西可以直接拿它往外推。座標同 chara.py（右左對稱，只算 |x|）。"""
import numpy as np
from scipy.interpolate import PchipInterpolator
from sculpt import *

EYE = np.array([0.0335, 1.801, 0.0562]); BALL = 0.0235


def smin(a, b, k): t = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - t * t * k * 0.25
def smax(a, b, k): return -smin(-a, -b, k)


def shape(male):
    """男女臉型的差別都在這裡。hw／hu／hl：眼睛開口的半寬、上高、下高；tilt：眼尾上揚。
    line：由下往上每個高度的（高度, 半寬, 最前面的 z, 最後面的 z），臉的輪廓就是把這些橫切面連起來。"""
    if male: return dict(neck=(0.043, 0.037), brow=0.0046, nose=0.0058, hw=0.0184, hu=0.0084, hl=0.0056, tilt=0.09, lip=0.0027, chin_y=1.7065, line=(
        (1.7065, 0.0175, 0.0865, 0.055), (1.716, 0.0295, 0.0905, 0.033), (1.728, 0.0415, 0.0877, 0.009), (1.7405, 0.0502, 0.0882, -0.01), (1.756, 0.0568, 0.0887, -0.021), (1.774, 0.0618, 0.0887, -0.032), (1.795, 0.0638, 0.0885, -0.05), (1.815, 0.0665, 0.0895, -0.06), (1.835, 0.069, 0.0925, -0.06), (1.87, 0.07, 0.0915, -0.06)))
    return dict(neck=(0.035, 0.0295), brow=0.0022, nose=0.0045, hw=0.0196, hu=0.0112, hl=0.0072, tilt=0.13, lip=0.003, chin_y=1.711, line=(
        (1.711, 0.0125, 0.0855, 0.06), (1.719, 0.0235, 0.089, 0.039), (1.73, 0.0355, 0.0868, 0.014), (1.7415, 0.0452, 0.0872, -0.006), (1.756, 0.0535, 0.0877, -0.019), (1.774, 0.0602, 0.0877, -0.032), (1.795, 0.0642, 0.0877, -0.05), (1.815, 0.0662, 0.0887, -0.06), (1.835, 0.068, 0.092, -0.06), (1.87, 0.069, 0.0915, -0.06)))


def loft(x, Y, Z, line):
    """把一疊橫切面（略方的橢圓）連成的形體，近似距離。"""
    t = np.array(line); w, zf, zb = (PchipInterpolator(t[:, 0], t[:, i])(np.clip(Y, t[0, 0], t[-1, 0])) for i in (1, 2, 3)); c, e = (zf + zb) / 2, (zf - zb) / 2
    u, v = x / w, np.abs(Z - c) / e; n = 2.35; m = (u ** n + v ** n + 1e-9) ** (1 / n); q = np.sqrt((u / w) ** 2 + (v / e) ** 2) / np.maximum(np.sqrt(u * u + v * v), 1e-6)
    return smax(smax((m - 1) / q, t[0, 0] - Y, 0.011), Y - t[-1, 0], 0.03) * 0.9


def lids(ex, ey, p):
    """眼睛開口：(到上緣的高度差, 到下緣的高度差)，兩個都是負的就在開口裡。"""
    y = ey - p['tilt'] * ex; q = 1 - (ex / p['hw']) ** 2; sk = 1 + 0.25 * ex / p['hw']
    return y - p['hu'] * np.maximum(q, -1) * (2 - sk), -y - p['hl'] * np.maximum(q, -1) * sk


def sdf(X, Y, Z, male):
    p = shape(male); x = np.sqrt(X * X + 1e-7); E = lambda c, r, rot=(0, 0, 0): blob(c, r, rot).f(x, Y, Z)[0]; C = lambda a, b, ra, rb: limb(a, b, ra, rb).f(x, Y, Z)[0]; cy = p['chin_y']
    d = smin(E((0, 1.84, -0.012), (0.08, 0.09, 0.1)), loft(x, Y, Z, p['line']), 0.02)                                     # 顱骨＋臉的輪廓
    d = smin(d, E((0, cy + 0.0125, 0.0765), (0.013 if male else 0.0085, 0.011, 0.0125)), 0.012)                           # 下巴尖
    d = smin(d, C((0.016, 1.829, 0.0865), (0.047, 1.8295, 0.067), p['brow'], p['brow'] * 0.8), 0.016)                     # 眉骨
    d = smin(d, E((0, 1.7415, 0.0735), (0.0215, 0.0155, 0.0155)), 0.016)                                                  # 嘴巴周圍
    d = smax(d, -E((0.0345, 1.8035, 0.0945), (0.022, 0.0135, 0.0145), (0, 0.35, 0)), 0.016)                               # 眼窩（淺淺的）
    n = p['nose']; nose = smin(C((0, 1.81, 0.0845), (0, 1.775, 0.0975), 0.0036, n * 0.8), E((0, 1.7715, 0.0985), (n, n * 0.85, n * 1.05)), 0.006); d = smin(d, E((0, 1.7725, 0.0865), (0.0098, 0.0105, 0.0095)), 0.011)
    nose = smin(nose, E((n * 1.1, 1.7692, 0.0915), (0.0036, 0.0038, 0.007), (0, 0.25, 0)), 0.005); nose = smax(nose, -E((0.0036, 1.7646, 0.0965), (0.0018, 0.0016, 0.0038)), 0.002)
    d = smin(d, nose, 0.0085)
    l = p['lip']; w = 0.0175 if male else 0.0148                                                                         # 嘴唇：上唇有唇峰，下唇厚一點
    lips = smin(C((w, 1.7405, 0.0815), (0.0055, 1.7434, 0.0885), 0.001, l * 0.8), C((0.0055, 1.7434, 0.0885), (0, 1.7425, 0.0893), l * 0.8, l * 0.75), 0.003)
    d = smin(d, lips, 0.0045); d = smin(d, C((w * 0.8, 1.7388, 0.0818), (0, 1.7356, 0.0878), 0.001, l * 0.95), 0.0045)
    d = smax(d, -C((w * 1.02, 1.7405, 0.0855), (0, 1.7397, 0.097), 0.0006, 0.001), 0.002)
    d = smax(d, -E((0, 1.754, 0.0935), (0.002, 0.0045, 0.0018)), 0.004)                                              # 人中
    # 眼皮：比眼球大一圈的殼，再挖出杏仁形開口，最後放眼球
    ex, ey = x - EYE[0], Y - EYE[1]; r = np.sqrt(ex ** 2 + ey ** 2 + (Z - EYE[2]) ** 2); a, b = lids(ex, ey, p)
    d = smin(d, r - BALL - 0.0026 - 0.0007 * smooth(-0.004, 0.006, ey), 0.007)
    d = smax(d, -np.maximum(np.maximum(a, b) * 0.8, EYE[2] - Z), 0.0011); d = np.minimum(d, r - BALL)
    # 耳朵：外圈、耳窩、耳垂
    ear = E((0.0835, 1.7985, -0.012), (0.0075, 0.0275, 0.0165), (0.18, 0.42, -0.12)); ear = smax(ear, -E((0.0925, 1.8, -0.0065), (0.0055, 0.0195, 0.0095), (0.18, 0.42, -0.12)), 0.004); ear = smin(ear, E((0.0835, 1.792, -0.001), (0.0045, 0.0055, 0.004)), 0.005)
    d = smin(d, ear, 0.006)
    n0, n1 = p['neck']; neck = smin(C((0, 1.47, -0.026), (0, 1.735, -0.012), n0, n1), C((n0 * 0.55, 1.5, n0 * 0.35), (n1 * 1.12, 1.735, -0.02), 0.009, 0.007), 0.018)                       # 脖子（含兩側的筋）
    if male: neck = smin(neck, E((0, 1.655, 0.017), (0.007, 0.012, 0.007)), 0.014)
    return smin(d, neck, 0.012), None


def shading(male):
    """動畫臉的打光：明暗用平滑的臉型來算，只留一點點五官的起伏（脖子完全平滑），陰影才會是乾淨的一整塊。回傳 f(P, N) → 新的法線。"""
    line = shape(male)['line']; n0, n1 = shape(male)['neck']
    def g(x, y, z): x = np.abs(x); return smin(smin(blob((0, 1.84, -0.012), (0.08, 0.09, 0.1)).f(x, y, z)[0], loft(x, y, z, line), 0.04), limb((0, 1.47, -0.026), (0, 1.735, -0.012), n0, n1).f(x, y, z)[0], 0.02)
    def f(P, N):
        x, y, z = P.astype(float).T; e = 0.005; S = np.column_stack([g(x + e, y, z) - g(x - e, y, z), g(x, y + e, z) - g(x, y - e, z), g(x, y, z + e) - g(x, y, z - e)]); S /= np.linalg.norm(S, axis=1, keepdims=True) + 1e-9
        w = np.maximum(0.22 * smooth(1.7, 1.72, y) * smooth(0.0, 0.03, z), smooth(0.072, 0.08, np.abs(x)))[:, None]; S = S * (1 - w) + N * w; return (S / (np.linalg.norm(S, axis=1, keepdims=True) + 1e-9)).astype(np.float32)   # 耳朵照原本的
    return f


def prim(male, off=0.0, clip=None, **kw):
    """整張臉（或往外推 off 的殼，clip(x, y, z) < 0 的範圍才留）。"""
    def f(X, Y, Z):
        d = sdf(X, Y, Z, male)[0] - off
        return (np.maximum(d, clip(X, Y, Z)) if clip else d), np.clip((Y - 1.7) / 0.2, 0, 1)
    return custom(f, (-0.11, 1.44, -0.13), (0.11, 1.945, 0.135), **kw)


def painter(L, male, mark=False):
    """五官的細節直接畫在貼圖像素上（高模的格子也沒這麼細）。P：位置，N：法線；col／orm 就地修改。"""
    p = shape(male); sk, hr, gem = np.minimum(rgb(L['skin']) * (1.12, 1.06, 1.04), 0.95), rgb(L['hair'][0]), rgb(L['gem'])
    def paint(P, N, near, col, orm):
        f = np.flatnonzero((P[:, 1] > 1.69) & (P[:, 1] < 1.87) & (P[:, 2] > 0.03) & (N[:, 2] > -0.1)); x, y, z = np.abs(P[f, 0]), P[f, 1], P[f, 2]; c, o = col[f], orm[f]
        put = lambda m, v: np.copyto(c, mix(c, np.asarray(v, F), np.clip(m, 0, 1)[:, None])); edge = lambda d, w=0.0005: smooth(w, -w, d); G = lambda cx, cy, rx, ry: np.exp(-((x - cx) / rx) ** 2 - ((y - cy) / ry) ** 2)
        ex, ey = x - EYE[0], y - EYE[1]; a, b = lids(ex, ey, p); hw, r = p['hw'], np.sqrt(ex ** 2 + ey ** 2 + (z - EYE[2]) ** 2); ball = edge(r - BALL - 0.0011, 0.0006) * edge(np.maximum(a, b) - 0.0004)
        if not male: put(G(0.044, 1.773, 0.013, 0.0075) * 0.5, np.minimum(sk * (1.12, 0.86, 0.84), 1))                                                                              # 腮紅：只偏粉、不變暗
        # 眼睛：眼白（上方有眼皮的影子）→ 虹膜 → 瞳孔 → 反光點
        ir = np.hypot(ex + 0.0008, (ey - 0.0006) * 0.94); R = 0.0092 if male else 0.0114; up = smooth(0.0055, -0.0005, -a); put(ball, (0.8, 0.79, 0.8)); put(ball * edge(ir - R), gem * 0.12 + 0.004); t = np.clip((ey + R * 0.75) / (1.6 * R), 0, 1)[:, None]
        put(ball * edge(ir - R * 0.86), mix(gem * 0.95 + 0.06, gem * 0.22 + 0.008, t ** 0.8)); put(ball * edge(ir - R * 0.42), (0.004, 0.004, 0.007)); put(ball * up * 0.62, (0.03, 0.025, 0.04))
        put(ball * edge(np.hypot(ex - 0.0032, ey - 0.0036) - 0.0021), (1, 1, 1)); put(ball * edge(np.hypot(ex + 0.0036, ey + 0.0034) - 0.0011) * 0.7, (0.9, 0.95, 1))
        # 睫毛：上緣一條往眼尾變粗的深色，眼尾多一撇；下緣淡淡的
        u = np.clip(ex / hw, -1.2, 1.35); th = (0.0012 if male else 0.0017) * (1 + 0.55 * u); put(edge(np.maximum(np.abs(a - th * 0.75) - th, np.abs(ex) - hw * 1.06)) * (1 - ball * 0.999), hr * 0.12 + 0.002)
        if not male: put(edge(np.maximum(np.abs(ey - p['tilt'] * ex - 0.0026 - 0.42 * (ex - hw)) - 0.0015 * np.clip((hw * 1.3 - ex) / 0.006, 0, 1), np.abs(ex - hw * 1.12) - hw * 0.18)), hr * 0.12 + 0.002)
        put(edge(np.maximum(np.abs(b - 0.0005) - 0.0005, np.abs(ex - 0.003) - hw * 0.85)) * (0.45 if male else 0.6), sk * (0.35, 0.18, 0.17)); put(edge(np.maximum(np.abs(a - 0.0048) - 0.0005, np.abs(ex) - hw * 0.9), 0.0008) * 0.5, sk * (0.5, 0.3, 0.28))
        # 眉毛
        v = (x - 0.012) / 0.044; yb = (1.8262 if male else 1.8292) + (0.0058 if male else 0.0056) * np.sin(np.clip(v, 0, 1) * 2.3); tb = (0.0029 if male else 0.0019) * np.clip(1.15 - v, 0.12, 1) * np.clip(v * 9 + 0.35, 0, 1)
        put(edge(np.maximum(np.abs(y - yb) - tb, np.maximum(-v, v - 1) * 0.044), 0.0008) * 0.88, hr * 0.55)
        # 嘴：唇色、唇縫
        w = 0.0175 if male else 0.0148; q = np.clip(x / w, 0, 1); hi = 1.7405 + 0.0052 * (1 - q ** 2.2) - 0.0011 * np.exp(-(x / 0.003) ** 2); lo = 1.7402 - (0.0072 if male else 0.0082) * (1 - q ** 2)
        put(edge(np.maximum(np.maximum(y - hi, lo - y), x - w), 0.0011) * (0.42 if male else 0.72), sk * ((0.92, 0.5, 0.45) if male else (0.95, 0.36, 0.36))); put(edge(np.maximum(np.abs(y - 1.7401 - 0.0012 * q ** 2) - 0.00065, x - w * 1.02), 0.0006) * 0.85, sk * (0.3, 0.1, 0.09))
        put(G(0.004, 1.7636, 0.0021, 0.0012) * 0.4, sk * (0.4, 0.2, 0.17))                                                                                                      # 鼻孔
        if mark:   # 拉哈布雷亞的紅色面紋
            put(edge(np.maximum(np.abs(x - 0.047 + 0.12 * (y - 1.78)) - 0.0042 * np.clip((y - 1.715) / 0.05, 0, 1), 1.715 - y), 0.0008) * edge(y - 1.786, 0.001) * 0.95, rgb(L['scarf']))
            put(edge(np.maximum(x - 0.0042 * np.clip((y - 1.832) / 0.02, 0, 1), 1.832 - y), 0.0008) * 0.95, rgb(L['scarf']))
        o[:, 1] = mix(o[:, 1], 0.32, ball); o[:, 1] = mix(o[:, 1], 0.38, edge(np.maximum(np.maximum(y - hi, lo - y), x - w), 0.001) * (0.3 if male else 0.8)); col[f] = c; orm[f] = o
    return paint


if __name__ == '__main__':   # 單獨看臉：python face.py <f|m> <輸出.png>
    import sys, preview
    from chara import LOOK
    male = sys.argv[1] == 'm'; L = LOOK['D1' if male else 'H1']; s = Sculpt().add(prim(male)); V, Fc = s.mesh(0.0016); N = normals(V, Fc); n = len(V)
    col = np.tile(rgb(L['skin']), (n, 1)); orm = np.column_stack([np.ones(n), np.full(n, 0.5), np.zeros(n)]); painter(L, male)(V, N, None, col, orm)
    emi = np.minimum(rgb(L['skin']) * (0.95, 0.5, 0.36) * 0.03, 1) * np.ones((n, 1))
    preview.shot(V, Fc, col, orm[:, 1], orm[:, 2], emi, sys.argv[2], nrm=shading(male)(V, N), center=(0, 1.79, 0), dist=0.62, size=440, views=((0.0, 0.02), (0.75, 0.05), (1.57, 0.0), (0.4, -0.3)), spp=10)
