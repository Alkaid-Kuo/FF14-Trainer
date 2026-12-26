"""各職位的服裝。每件都是獨立的一片：VRoid 身體當底，盔甲有厚度和鑲邊，布料用模擬或褶線做出皺褶。"""
import numpy as np
import body, head
from tailor import *
from assemble import islands, build as assemble

PI = np.pi


def tree(V, Fc):
    from mathutils.bvhtree import BVHTree
    return BVHTree.FromPolygons(np.asarray(V).tolist(), np.asarray(Fc).tolist())


def part(p, names, keep):
    """只取主要跟著某些骨頭的面。"""
    i = [names.index(b) for b in keep]; ok = p['W'][:, i].sum(1) > 0.5; return p['V'], p['F'][ok[p['F']].all(1)]


def lum(im): return im[..., :3].mean(-1)


def tint(col, lo, hi, a, b, rough, metal=0.0, relief=0.0):
    """沿用原貼圖畫好的皺褶與縫線，換成自己的顏色：亮度 a～b 對應暗～亮。"""
    def f(im, o): g = lum(im); k = np.clip((g - a) / (b - a), 0, 1)[..., None]; c = rgb(col); o['col'][:] = mix(c * lo, np.minimum(c * hi + 0.01, 1), k); o['rough'][:] = rough; o['metal'][:] = metal; o['height'][:] = ndimage.gaussian_filter(k[..., 0], 1.0) * relief
    return f


class Suit:
    """量身用的資料：身體各部位的表面與關節位置。所有左右對稱的零件都做在 +x 那一側再鏡像。"""

    def __init__(self, src, bones, curl):
        import bake
        bake.reset(); self.b = b = body.Body(src, bones, curl); self.p, self.names = b.pos, b.names; g = lambda k, *q: part(b.parts[k], self.names, q); self.torso = tree(*g('SKIN', 'chest', 'spine', 'hips')); self.leg = tree(*g('SKIN', 'legU.R', 'legL.R', 'foot.R')); self.foot = tree(*g('Shoes', 'foot.R')); self.arm = tree(*g('SKIN', 'armU.R', 'armL.R')); self.hand = tree(*g('SKIN', 'hand.R')); self.pelvis = tree(*g('Bottoms', 'hips', 'legU.R', 'legU.L')) if 'Bottoms' in b.parts else self.torso
        self.pieces, self.raws = [], []

    def add(self, *p): self.pieces += p

    def fit(self, key, amount, off):
        """原本寬鬆的衣褲往身體收：amount(點) 0～1，off 離皮膚多遠。皺褶照樣留著。"""
        from mathutils import Vector
        q = self.b.parts[key]; k = self.b.parts['SKIN']; t = tree(k['V'], k['F']); V = q['V']; a = amount(V); X = V.copy()
        for i in np.where(a > 0)[0]: c, n, _, _ = t.find_nearest(Vector(V[i])); X[i] = np.array(c + n * off)
        q['V'] = V + (X - V) * a[:, None]

    def trunk(self, y): p = self.p; k = ('hips', 'spine', 'chest'); s, c = smooth(p['C_Hips'][1], p['C_Spine'][1], y), smooth(p['C_Spine'][1], p['C_Chest'][1] + 0.03, y); return dict(zip(k, (1 - s, s * (1 - c), c)))


def hang(P, y0=1.05):
    """裙片的權重：上面跟臀部、下面跟著兩條腿。"""
    y, x = P[..., 1], P[..., 0]; d = smooth(y0, 0.45, y) * 0.8; r = smooth(-0.1, 0.1, x); low = smooth(0.62, 0.2, y) * 0.5; return {'hips': 1 - d, 'legU.R': d * r * (1 - low), 'legU.L': d * (1 - r) * (1 - low), 'legL.R': d * r * low, 'legL.L': d * (1 - r) * low}


def D1(L, bones):
    """近戰：深鋼輕甲、紅戰裙與圍巾、巨劍。"""
    s = Suit('HairSample_Male', bones, {1: 0.3, -1: 1.0}); p, B = s.p, s.b.parts; red, dark, steel_, au, gem = L['cloth'], 0x2b2932, L['plate'], L['trim'], L['gem']; lea = 0x5b3a26; V3 = lambda *a: np.array(a, float)
    sh, el, wr = p['L_UpperArm'], p['L_LowerArm'], p['L_Hand']; hip, kn, an = p['L_UpperLeg'], p['L_LowerLeg'], p['L_Foot']
    s.fit('Tops', lambda V: 0.97 - 0.37 * smooth(0.18, 0.21, np.abs(V[:, 0])) * smooth(0.31, 0.27, np.abs(V[:, 0])), 0.006); s.fit('Bottoms', lambda V: 0.35 + 0.63 * smooth(0.66, 0.56, V[:, 1]), 0.005)
    # ---- 底子：手套、袖子、褲子、靴子
    hands = [s.names.index('hand.' + q) for q in 'LR']; s.raws += islands(B['SKIN'], lambda q: q['W'][:, hands].sum(1) > 0.5, tint(0x3a2a22, 0.5, 1.5, 0.45, 0.95, 0.6, 0, 0.0006), 1.1)
    arms = [s.names.index(b + '.' + q) for b in ('armU', 'armL') for q in 'LR']
    def sleeve(q): f = ((np.abs(q['V']) * (1, 0, 0) + q['V'] * (0, 1, 1) - el) @ (wr - el)) / ((wr - el) @ (wr - el)); return (q['W'][:, arms].sum(1) > 0.004) & (q['V'][:, 1] < 1.53) & ~((f > 0.37) & (f < 0.9))   # 臂甲蓋住的那段袖子不做
    s.raws += islands(B['Tops'], sleeve, tint(dark, 0.35, 2.0, 0.35, 0.95, 0.85, 0, 0.0016), 0.9) + islands(B['Bottoms'], lambda q: q['V'][:, 1] > 0.53, tint(0x34303a, 0.35, 2.1, 0.02, 0.2, 0.8, 0, 0.0014), 0.85) + islands(B['Shoes'], lambda q: q['V'][:, 1] > -1, tint(0x3a2c26, 0.45, 1.7, 0.03, 0.3, 0.5, 0.0, 0.001), 1.0)
    # ---- 軀幹：絎縫內襯、腰帶布
    phi = np.linspace(-PI, PI, 49); y = np.linspace(1.5, 1.02, 22); A, Z = V3(0, 1.5, -0.012), V3(0, 1.02, 0.0); t = lambda y: (1.5 - np.asarray(y)) / 0.48
    def quilt(c, o): cloth(c, o, dark, 0.5); k = np.minimum(np.abs(((c.s + c.t) / 0.035) % 1 - 0.5), np.abs(((c.s - c.t) / 0.035) % 1 - 0.5)); put(o, smooth(0.05, 0.0, k) * 0.7, rgb(dark) * 0.3); o['height'] += 0.0022 * np.sqrt(np.clip(k * 2, 0, 1))
    P = wrap(s.torso, A, Z, phi, t(y), 0.007); s.add(Piece(P, s.trunk(P[..., 1]), quilt, 0.003, 0.004, closed=True, gain=0.6))
    ys = np.linspace(1.185, 1.075, 15); P = wrap(s.torso, A, Z, phi, t(ys), lambda a, u: 0.02 + 0.0055 * np.sin((u * 0.48 + 0.02 * np.sin(a * 1.5 + 0.6)) * 2 * PI / 0.027) + 0.004 * np.sin(a * 5 + u * 30) - 0.006 * smooth(0.02, 0, np.minimum(u - t(1.185), t(1.075) - u) * 0.48), 1.0)
    s.add(Piece(P, s.trunk(P[..., 1]), lambda c, o: cloth(c, o, red, 0.8), 0.006, 0.01, 0.003, closed=True, gain=0.8, cover=True))
    def trim(c, o, w, d=None):   # 金邊：外亮內暗，旁邊一道刻線
        d = c.d if d is None else d; gold(c, o, band(d, -0.01, w), au); put(o, band(d, w * 0.36, w * 0.62), rgb(au) * 0.5, 0.45, 1.0, -0.0005); put(o, band(d, w + 0.0032, w + 0.0046), rgb(steel_[0]) * 0.35, height=-0.0007)
    def rivets(c, o, at, gap): k = np.hypot((c.s / gap % 1 - 0.5) * gap, c.dt - at); gold(c, o, smooth(0.0034, 0.0026, k) * (c.ds > at), au, 0.0012)
    def lame(c, o): steel(c, o, *steel_); trim(c, o, 0.0085)
    def foot_lame(c, o): steel(c, o, *steel_); trim(c, o, 0.006)
    def strap(c, o): put(o, np.ones_like(c.s), rgb(lea) * (0.8 + 0.5 * np.clip(c.d / 0.006, 0, 1)[..., None]), 0.55, 0); stitch(c, o, c.dt, 0.004, c.s, 0xc9a26a)
    # ---- 胸甲、背甲：下緣往中間收成尖，中線有稜
    def breast(w, lo, hi, dip, neck, keel):
        ph = np.linspace(-w, w, 31); q = np.abs(ph) / w; top = hi - neck * (1 - smooth(0.0, 0.62, q)) - 0.05 * smooth(0.72, 1.0, q); bot = lo + dip * smooth(0.0, 0.8, q); v = lines(0.27, 0.017, (0.003, 0.0115, 0.0145)); return ph, top[None] + (bot - top)[None] * v[:, None], keel
    def plate(c, o):
        steel(c, o, *steel_); trim(c, o, 0.0125); m = np.abs(c.s - c.w / 2)
        r = np.hypot(m, (c.t - c.h * 0.36) * 1.0); th = np.arctan2(c.t - c.h * 0.36, m); wing = band(r, 0.034, 0.0365) * (th < 0.9) + band(r - 0.02 * np.cos(th * 5) ** 2, 0.043, 0.0452) * (th < 0.55) * (th > -1.35)
        ray = band(np.abs(((th + 1.4) / 0.28) % 1 - 0.5) * r * 0.28, 0, 0.0011) * (r > 0.052) * (r < 0.074 + 0.02 * np.cos(th * 2)) * (th < 0.4) * (th > -1.35); gold(c, o, (wing + ray) * (c.d > 0.02), au, 0.0006)
    for f0, args in ((0, (1.2, 1.145, 1.468, 0.065, 0.045, 0.016)), (PI, (1.15, 1.17, 1.475, 0.04, 0.02, 0.004))):
        ph, yy, keel = breast(*args); P = wrap(s.torso, A, Z, ph + f0, t(yy), lambda a, u: 0.02 + keel * np.exp(-((a - f0) / 0.13) ** 2) * smooth(0.02, 0.3, u) + 0.006 * np.cos((a - f0) * 1.2), 1.6); s.add(Piece(P, dict(chest=1), plate, 0.006, 0.014, 0.0022, (0.0125, 0.0028), gain=1.25, cover=True, name='cuirass'))
    ph = np.linspace(-1.12, 1.12, 27); q = np.abs(ph) / 1.12; v = lines(0.13, 0.013, (0.003, 0.0095, 0.012)); top = 1.262 + 0.052 * (1 - smooth(0, 0.42, q)) - 0.014 * q; bot = 1.128 + 0.05 * smooth(0, 0.85, q); P = wrap(s.torso, A, Z, ph, t(top[None] + (bot - top)[None] * v[:, None]), lambda a, u: 0.0275 + 0.016 * np.exp(-(a / 0.13) ** 2) + 0.006 * np.cos(a * 1.2), 1.6)
    def plack(c, o): steel(c, o, *steel_); trim(c, o, 0.0105); m = np.abs(c.s - c.w / 2); x = m - 0.016 - 0.045 * (1 - c.v) ** 2; gold(c, o, band(np.abs(x), 0, 0.0014) * (c.d > 0.016), au, 0.0005); rivets(c, o, 0.0175, 0.028)
    s.add(Piece(P, dict(chest=1), plack, 0.005, 0.012, 0.0022, (0.0105, 0.0026), gain=1.2, cover=True, name='plackart'))
    # 胸口寶石與座
    def disc(cen, n, r, h, W, paint, **k):
        n = unit(np.asarray(n, float)); x = unit(np.cross((0, 1, 0), n)); yv = np.cross(n, x); a = np.linspace(0, 2 * PI, 17); q = np.linspace(1, 0.02, 6); Aq, Qr = np.meshgrid(-a, q); return Piece(np.asarray(cen) + (x * np.cos(Aq)[..., None] + yv * np.sin(Aq)[..., None]) * (Qr * r)[..., None] + n * (h * np.sqrt(np.maximum(1 - Qr ** 2, 0)))[..., None], W, paint, 0.004, 0.001, 0.001, closed=True, open_ends=(True, False), **k)
    # 斜背帶（背劍用）
    u = np.linspace(0, 1, 41); yy = 1.485 - 0.315 * u; pa = -0.62 + 1.75 * u; w_ = 0.0165; rows = []
    for k in (1, 0.6, -0.6, -1): rows.append(wrap(s.torso, A, Z, pa + k * w_ * 4.2, [t(yy + k * w_ * 0.85)], 0.041, (0, 2.0))[0])
    s.add(Piece(np.stack(rows), dict(chest=1), strap, 0.004, 0.003, 0.0012, gain=0.9, name='baldric'))
    front = lambda y, off=0.0: wrap(s.torso, A, Z, [-0.05, 0, 0.05], [t(y)], off, 0.5)[0, 1]; g0 = front(1.37, 0.036)
    s.add(disc(g0, (0, 0.12, 1), 0.021, 0.006, dict(chest=1), lambda c, o: gold(c, o, np.ones_like(c.s), au), gain=1.2))
    def jewel(c, o): put(o, np.ones_like(c.s), rgb(gem) * (0.25 + 0.9 * c.v[..., None]), 0.08, 0.0); o['emi'][:] = rgb(gem) * (0.15 + 0.25 * c.v[..., None])
    s.add(disc(g0 + (0, 0, 0.004), (0, 0.12, 1), 0.0135, 0.008, dict(chest=1), jewel, gain=1.2))
    # 側邊皮帶扣
    for yb in (1.29, 1.235): P = wrap(s.torso, A, Z, np.linspace(1.0, 2.2, 13), t(np.linspace(yb + 0.011, yb - 0.011, 4)), 0.017); s.add(Piece(P, dict(chest=1), strap, 0.004, 0.004, 0.001, mirror=True, gain=0.9))
    # ---- 皮帶、扣環、腰包
    def belt(c, o): put(o, np.ones_like(c.s), rgb(lea) * (0.75 + 0.45 * np.clip(c.dt / 0.008, 0, 1)[..., None]), 0.5, 0); stitch(c, o, c.dt, 0.005, c.s, 0xc9a26a); x = np.hypot((c.s / 0.03 % 1 - 0.5) * 0.03, c.t - c.h / 2); gold(c, o, smooth(0.0042, 0.0034, x), au, 0.0012)
    bt = lambda y: (1.2 - np.asarray(y)) / 0.4; Ab, Zb = V3(0, 1.2, 0.0), V3(0, 0.8, 0.0); P = wrap(s.pelvis, Ab, Zb, phi, bt([1.094, 1.082, 1.064, 1.052]), 0.024, 1.2); s.add(Piece(P, dict(hips=1), belt, 0.008, 0.01, 0.0025, closed=True, gain=1.0))
    tilt = np.linspace(0, 1, 4)[:, None] * 0.034; P = wrap(s.pelvis, Ab, Zb, phi, bt(1.066 - tilt - 0.034 * np.sin(phi - 0.4)[None]), 0.031, 1.2); s.add(Piece(P, dict(hips=1), belt, 0.006, 0.01, 0.002, closed=True, gain=0.9))
    def frame(cen, w, h, r, W, col, **k):   # 方形扣環
        a = np.linspace(0, 2 * PI, 25); e = 0.45; q = np.stack([np.sign(np.cos(a)) * np.abs(np.cos(a)) ** e * w, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** e * h, np.zeros_like(a)], -1) + cen; P = sweep(q, r, 8, up=(0, 0, 1), closed=False); P[-1] = P[0]; return Piece(P[:, ::-1] if normals_in(P, cen) else P, W, lambda c, o: gold(c, o, np.ones_like(c.s), col), 0.001, 0.0005, 0.0005, closed=True, open_ends=(False, False), **k)
    bz = wrap(s.pelvis, Ab, Zb, [-0.05, 0, 0.05], [bt(1.073)], 0.034, 0.5)[0, 1]; s.add(frame(bz, 0.026, 0.023, 0.0052, dict(hips=1), au, gain=1.1), frame(bz + (0, 0, 0.002), 0.0032, 0.021, 0.003, dict(hips=1), au))
    def bag(c, o): put(o, np.ones_like(c.s), rgb(0x6b4630) * (0.7 + 0.5 * (1 - c.v)[..., None]), 0.6, 0); f = c.h * 0.46; put(o, band(c.t, f - 0.0012, f + 0.0012), rgb(lea) * 0.25, height=-0.001); stitch(c, o, np.abs(c.t - f + 0.006), 0.0, c.s, 0xc9a26a); gold(c, o, smooth(0.008, 0.0065, np.hypot(c.s - c.w / 2, c.t - f + 0.012)), au, 0.001)
    P = wrap(s.pelvis, Ab, Zb, np.linspace(-2.65, -1.95, 15), bt(np.linspace(1.05, 0.955, 13)), lambda a, u: 0.03 + 0.042 * (1 - np.clip(np.abs((a + 2.3) / 0.35), 0, 1) ** 4) ** 0.5 * (1 - np.abs((u - bt(1.0)) / 0.12) ** 6 * 0.7), 0.6); s.add(Piece(P, dict(hips=0.8, **{'legU.L': 0.2}), bag, 0.012, 0.004, 0.003, gain=0.9))
    # ---- 戰裙：後面到兩側一整片布，前面開衩；金邊加菱紋
    import bake
    hipV, hipF = B['Bottoms']['V'], B['Bottoms']['F']; ph = np.linspace(0.78, 2 * PI - 0.78, 73); top = wrap(s.pelvis, Ab, Zb, ph, bt([1.062]), 0.02, 1.0)[0]; ln = 0.56; v = np.linspace(0, 1, 34); d = unit(top * (1, 0, 1)); flare = 0.13 + 0.05 * np.cos(ph * 7); P = top[None] + d[None] * (v[:, None] ** 0.8 * flare[None])[..., None] - V3(0, 1, 0) * (v * ln)[:, None, None]
    P = drape(P, [(hipV + unit(B['Bottoms']['N']) * 0.004, hipF)], 2, 40, 5.0); P = ndimage.gaussian_filter(P, (0.6, 0.6, 0), mode='nearest')
    def coat(c, o): cloth(c, o, red, 0.75); e = np.minimum(c.ds, c.h - c.t); gold(c, o, band(e, -1, 0.004) + band(e, 0.0205, 0.0235), au, 0.0006); put(o, band(e, 0.004, 0.0205), rgb(0x3a1210), 0.7); motif(c, o, au, np.where(c.ds < c.h - c.t, c.t, c.s), e, 0.0122, 0.018)
    s.add(Piece(P, hang(P), coat, 0.003, 0.006, 0.0012, gain=0.85, name='coat'))
    # ---- 腿甲：掛在皮帶下的腰側甲（兩片疊）、護膝、脛甲
    for i, (y0, y1, o0) in enumerate(((0.985, 0.88, 0.024), (1.055, 0.95, 0.036))):
        ph = np.linspace(0.62, 1.92, 17); q = np.abs((ph - 1.27) / 0.65); v = lines(y0 - y1, 0.014, (0.003, 0.0078, 0.0098)); yy = y0 + (y1 + 0.022 * q ** 2 - y0) * v[:, None]; P = wrap(s.pelvis, Ab, Zb, ph, bt(yy), lambda a, u: o0 + 0.012 * np.cos((a - 1.27) * 1.6) + 0.07 * np.maximum(u - 0.42, 0), 1.2); s.add(Piece(P, {'hips': 0.45, 'legU.R': 0.55}, lame, 0.005, 0.01, 0.0018, (0.0085, 0.002), mirror=True, gain=1.0, name='tasset'))
    lt = lambda y: (hip[1] - np.asarray(y)) / (hip[1] - kn[1]); P = wrap(tree(*part(B['Bottoms'], s.names, ('legU.R', 'legL.R'))), hip, kn, phi[::2], lt(np.linspace(0.8, 0.772, 4)), 0.004, 0.8); s.add(Piece(P, {'legU.R': 1}, strap, 0.004, 0.006, 0.001, closed=True, mirror=True, gain=0.8))
    kt = lambda y: (kn[1] - np.asarray(y)) / (kn[1] - an[1]); v = lines(0.40, 0.03, (0.003, 0.0105, 0.013)); yy = 0.565 + (0.165 - 0.565) * v
    P = wrap(s.leg, kn, an, phi[::2], kt(yy), lambda a, u: 0.0135 + 0.011 * np.exp(-(a / 0.18) ** 2) + 0.012 * smooth(0.14, 0.0, u - kt(0.565)) + 0.007 * smooth(kt(0.23), kt(0.165), u), (1.4, 0.8))
    def greave(c, o):
        steel(c, o, *steel_); trim(c, o, 0.0115, c.dt); x = np.abs(c.s - c.w / 2); gold(c, o, band(np.abs(x - 0.038 + 0.022 * c.v + 0.012 * smooth(0.25, 0.0, c.v)), 0, 0.0015) * (c.dt > 0.018), au, 0.0006); put(o, band(np.abs(np.minimum(c.s, c.w - c.s) - 0.05), 0, 0.0011) * (c.dt > 0.014), rgb(steel_[0]) * 0.3, height=-0.0008)
        e = np.minimum(c.s, c.w - c.s)
        for yb in (0.3, 0.68): b = np.abs(c.v - yb) * c.h; put(o, band(b, 0, 0.0085) * (e < 0.045), rgb(lea) * (0.8 + 0.4 * smooth(0.0085, 0.004, b)[..., None]), 0.55, 0.0, 0.0012); gold(c, o, band(np.maximum(b, np.abs(e - 0.05)), 0, 0.0095), au, 0.0015)
    s.add(Piece(P, {'legL.R': 1}, greave, 0.006, 0.012, 0.002, (0.0115, 0.0024), closed=True, mirror=True, gain=1.0, cover=True, name='greave'))
    ph = np.linspace(-1.35, 1.35, 21); v = lines(0.15, 0.013, (0.003, 0.0085, 0.0105)); q = np.abs(ph) / 1.35; yy = 0.688 - 0.035 * q ** 2 + (-0.135 + 0.06 * q ** 2) * v[:, None]; P = wrap(s.leg, hip, an, ph, (hip[1] - yy) / (hip[1] - an[1]), lambda a, u: 0.026 + 0.024 * np.exp(-(a / 0.55) ** 2 - ((hip[1] - u * (hip[1] - an[1]) - 0.618) / 0.045) ** 2), 1.2); s.add(Piece(P, {'legU.R': 0.45, 'legL.R': 0.55}, lame, 0.006, 0.012, 0.002, (0.0085, 0.0022), mirror=True, gain=1.0, name='knee'))
    P = wrap(s.leg, kn, an + V3(0, -0.06, 0), phi[::2], (kn[1] - np.linspace(0.225, 0.085, 13)) / (kn[1] - an[1] + 0.06), lambda a, u: 0.014 + 0.0035 * np.sin(u * 95 + np.cos(a) * 1.2) + 0.006 * smooth(0.95, 1.0, u), 1.0)
    s.add(Piece(P, {'legL.R': 0.35, 'foot.R': 0.65}, lambda c, o: cloth(c, o, 0x3a2c26, 0.9, 0.55), 0.004, 0.006, 0.002, closed=True, mirror=True, gain=0.8, fine=0.5, cover=True, name='boot'))
    h0, t0 = V3(an[0], 0.045, an[2] + 0.02), V3(p['L_ToeBase_end'][0] + 0.004, 0.028, 0.178); U = V3(0, 1, 0.12)
    for i, (a0, a1, o0) in enumerate(((0.50, 0.96, 0.006), (0.30, 0.56, 0.0105), (0.08, 0.36, 0.015))):
        ph = np.linspace(-1.2, 1.2, 15); q = np.abs(ph) / 1.2; v = lines((a1 - a0) * 0.19, 0.01, (0.002, 0.006, 0.0075)); P = wrap(s.foot, h0, t0, ph, a0 + (a1 - a0) * v[:, None] * (1 - 0.18 * q ** 2), lambda a, u: o0 + 0.004 * np.exp(-(a / 0.2) ** 2), 1.0, U, 0.25)
        if normals_out(P, h0): P = P[:, ::-1]
        s.add(Piece(P, {'foot.R': 1}, foot_lame, 0.003, 0.005, 0.0014, (0.006, 0.0016), mirror=True, gain=0.9, fine=0.55, name='sabaton'))
    # ---- 臂甲、手背甲、護肘
    ax = unit(wr - el); L1 = np.linalg.norm(wr - el); out = unit(V3(0.9, 0.35, 0.0)); v = lines(0.2, 0.02, (0.003, 0.0095, 0.0118)); at = 0.30 + 0.66 * v
    P = wrap(s.arm, el, wr, phi[::2], at, lambda a, u: 0.012 + 0.016 * smooth(0.55, 0.3, u) + 0.006 * smooth(0.86, 0.96, u) + 0.006 * np.exp(-(a / 0.2) ** 2), 1.0, out)
    def vamb(c, o): steel(c, o, *steel_); trim(c, o, 0.0105, c.dt); x = np.abs(c.s - c.w / 2); gold(c, o, band(np.abs(x - 0.024 * np.sin(PI * c.v)), 0, 0.0015) * (c.dt > 0.016), au, 0.0006); put(o, band(np.minimum(c.s, c.w - c.s), 0, 0.001), rgb(steel_[0]) * 0.3)
    s.add(Piece(P, {'armL.R': 1}, vamb, 0.005, 0.01, 0.0018, (0.0105, 0.0022), closed=True, mirror=True, gain=1.1, cover=True, name='vambrace'))
    k1 = p['L_Middle1']; v = lines(0.075, 0.011, (0.002, 0.006, 0.0075)); P = wrap(s.hand, wr, k1 + (k1 - wr) * 0.1, np.linspace(-1.15, 1.15, 13), 0.06 + 0.9 * v, lambda a, u: 0.006 + 0.004 * np.cos(a), 1.0, V3(0.85, 0.5, 0), 0.2); s.add(Piece(P, {'hand.R': 1}, lame, 0.003, 0.005, 0.0012, (0.006, 0.0014), mirror=True, gain=1.1, name='handplate'))
    P = wrap(s.arm, sh, wr, np.linspace(-1.2, 1.2, 15), np.linspace(0.42, 0.6, 11), lambda a, u: 0.024 + 0.02 * np.exp(-(a / 0.5) ** 2 - ((u - 0.505) / 0.045) ** 2), 1.0, out); s.add(Piece(P, {'armU.R': 0.5, 'armL.R': 0.5}, lame, 0.005, 0.008, 0.0018, (0.0085, 0.002), mirror=True, gain=0.9, name='elbow'))
    # ---- 肩甲：三片往下疊
    ua = unit(el - sh); O = unit(V3(0.854, 0.52, 0) - ua * (V3(0.854, 0.52, 0) @ ua)); F0 = np.cross(ua, O)
    def cap(c, o): lame(c, o); x = np.abs(c.s - c.w / 2); gold(c, o, band(np.abs(x - 0.012 - 0.05 * c.v), 0, 0.0017) * (c.d > 0.014), au, 0.0006)
    for i, (l0, l1, r0, r1, hw) in enumerate(((0.075, 0.15, 0.071, 0.078, 1.35), (0.035, 0.105, 0.079, 0.088, 1.5), (-0.052, 0.062, 0.018, 0.099, 1.7))):
        L2 = l1 - l0; v = lines(L2 * 1.25, 0.0115, (0.003, 0.0085, 0.0105)); a = np.linspace(-hw, hw, 27); q = np.abs(a) / hw; prof = r0 + (r1 - r0) * (np.sin(v * PI / 2) ** (0.62 if i == 2 else 1)); l = l0 + L2 * v[:, None] * (1 - 0.16 * q ** 2) + (0.012 * (1 - q) ** 2 * v[:, None]); R = prof[:, None] * (1 + 0.05 * np.exp(-(a / 0.14) ** 2)); P = sh + V3(0.004, 0.006, -0.002) + ua * l[..., None] + (O * np.cos(a)[None, :, None] + F0 * np.sin(a)[None, :, None] * (1.12 if i == 2 else 1.08)) * R[..., None]
        if normals_out(P, sh): P = P[:, ::-1]
        s.add(Piece(P, {'armU.R': (1.0, 0.85, 0.62)[i], 'chest': (0.0, 0.15, 0.38)[i]}, cap if i == 2 else lame, 0.005, 0.012, 0.002, (0.0085, 0.0024), mirror=True, gain=1.15, name='pauldron'))
    # ---- 圍巾：兩圈布捲，加兩條往後飄的長尾
    def scarf(c, o): cloth(c, o, red, 0.85)
    for (y0, r, th, ph0, tl) in ((1.545, 0.093, 0.036, 0.4, 0.018), (1.508, 0.112, 0.04, 2.2, 0.03)):
        a = np.linspace(0, 2 * PI, 61); path = np.stack([np.sin(a) * r * 1.02, y0 - tl * np.cos(a - 0.15) - 0.01 * np.cos(2 * a), -0.012 + np.cos(a) * r * 0.98], -1)
        P = sweep(path, lambda A_, U: th * (1 + 0.13 * np.sin(A_ * 3 + U * 2 * PI * 3 + ph0) + 0.09 * np.sin(A_ * 5 - U * 2 * PI * 5 + ph0 * 2) + 0.06 * np.sin(U * 2 * PI * 7 + ph0)), 26, squash=0.86, closed=True); P[-1] = P[0]
        if normals_out2(P, path): P = P[:, ::-1]
        s.add(Piece(P, dict(chest=0.75, neck=0.25), scarf, 0.001, 0.0005, 0.0005, closed=True, open_ends=(False, False), gain=0.75, name='scarf'))
    for i, (x0, x1, ln, dz) in enumerate(((-0.045, -0.13, 0.86, 0.0), (0.05, 0.12, 0.98, 0.018))):
        v = np.linspace(0, 1, 40); wv = np.linspace(-1, 1, 11); hw = 0.032 + 0.045 * v ** 0.7; cx = x0 + (x1 - x0) * v; yy = 1.515 - ln * v; cz = -0.125 - dz - 0.17 * v ** 0.75; Wv, Vv = np.meshgrid(wv, v)
        P = np.stack([cx[:, None] + hw[:, None] * Wv, yy[:, None] - 0.02 * Wv * (1 if i else -1) * Vv, cz[:, None] - 0.017 * np.sin(Wv * 3.6 + Vv * 4 + i * 2) * (0.35 + Vv) + 0.02 * np.sin(Vv * 9 + i) * Vv], -1)[:, ::-1]
        def tail(c, o): cloth(c, o, red, 0.8); e = c.h - c.t; gold(c, o, band(e, 0.012, 0.0155) + band(e, 0.05, 0.0535), au, 0.0006); motif(c, o, au, c.s, e, 0.033, 0.03); put(o, band(e, -1, 0.012) * (np.sin(c.s * 900) > 0), rgb(red) * 0.45, height=-0.0006)
        u = smooth(1.2, 0.85, P[..., 1]); top = smooth(1.42, 1.5, P[..., 1]); s.add(Piece(P, dict(chest=top, cape1=(1 - top) * (1 - u), cape2=(1 - top) * u), tail, 0.003, 0.004, 0.0012, gain=0.8, name='tail'))
    greatsword(s, 'L', 1.34, 0.085, steel_, au, red, gem)
    return s


def normals_in(P, cen): n = normals(P, True); return (n * (P - P.mean(1, keepdims=True))).sum() < 0


def normals_out(P, c): n = normals(P); return (n * (P - np.asarray(c))).sum() < 0


def normals_out2(P, path): n = normals(P, True); return (n * (P - path[:, None])).sum() < 0


def greatsword(s, q, L, w, st, au, grip, gem):
    """巨劍：劍身有血槽與開刃斜面，直立拿在手上（角度由動作決定）。"""
    x, y, z = s.b.grip({'L': 'R', 'R': 'L'}[q]); W = {f'wp.{q}': 1}; y0 = y + 0.12
    v = np.r_[0, 0.02, 0.05, np.linspace(0.1, 0.84, 12), 0.88, 0.92, 0.95, 0.975, 0.99, 1.0]; hw = w * (1 - 0.14 * v) * np.where(v < 0.86, 1, np.sqrt(np.maximum(1 - ((v - 0.86) / 0.14) ** 2 * 0.985, 0))) * (1 - 0.18 * np.exp(-(v / 0.03) ** 2)); yy = y0 + L * v
    k = np.array([1, 0.985, 0.62, 0.6, 0.24, 0.2, 0, -0.2, -0.24, -0.6, -0.62, -0.985, -1]); th = np.array([0.0006, 0.0014, 0.0085, 0.0088, 0.0095, 0.0062, 0.006, 0.0062, 0.0095, 0.0088, 0.0085, 0.0014, 0.0006]); zz = np.r_[k, k[::-1][1:-1], k[:1]]; xx = np.r_[th, -th[::-1][1:-1], th[:1]] * 1.15
    P = np.stack([x + xx[None] * (1 - 0.35 * v[:, None]) * np.ones_like(hw)[:, None], np.broadcast_to(yy[:, None], (len(v), len(zz))), z + hw[:, None] * zz[None]], -1)[::-1]
    if (normals(P, True) * (P - P.mean(1, keepdims=True))).sum() < 0: P = P[:, ::-1]
    def blade(c, o):
        zc = np.abs(c.P[..., 2] - z) / np.interp(c.P[..., 1], yy, hw).clip(1e-3); g = np.clip(0.45 + 0.35 * np.sin(c.P[..., 1] * 3 + c.P[..., 2] * 7), 0, 1)[..., None]; put(o, np.ones_like(c.s), mix(rgb(0x8d98aa), rgb(0xe9eef6), g), 0.2, 1.0); put(o, smooth(0.6, 0.64, zc), rgb(0xf4f8ff), 0.12, 1.0); put(o, smooth(0.23, 0.2, zc) * (c.P[..., 1] < y0 + L * 0.8), rgb(st[0]) * 0.8, 0.35, 1.0)
        yb = c.P[..., 1] - y0; z0 = np.abs(c.P[..., 2] - z); gold(c, o, band(zc, 0.215, 0.25, 0.008) * (yb < L * 0.8), au, 0.0005); u = yb / 0.05; k = np.abs(yb - 0.17 + z0 * 1.6); gold(c, o, (band(k, 0, 0.0045) + band(np.abs(yb - 0.195 + z0 * 1.6), 0, 0.002)) * (zc < 0.6), au, 0.0006); put(o, (yb + z0 * 1.6 < 0.165) * (zc < 0.6), rgb(0x2c2a33), 0.35, 1.0); gold(c, o, band(np.hypot(yb - 0.085, z0 * 1.35), 0.019, 0.0235) + band(np.abs(yb - 0.085) + z0 * 1.35, 0, 0.0075), au, 0.0006)
        put(o, band(zc, 0.6, 0.625, 0.006), rgb(st[0]), 0.3, 1.0)
    P2 = P.copy(); s.add(Piece(P2, W, blade, 0.001, 0.0005, 0.0004, closed=True, open_ends=(False, False), gain=0.75, name='blade'))
    def ring(path, R, paint, n=14, **a):
        G = sweep(path, R, n, up=(1, 0, 0) if abs(np.ptp(np.asarray(path)[:, 0])) < 0.05 else (0, 0, 1), squash=a.pop('squash', 1.0))
        if normals_out2(G, np.asarray(path, float)): G = G[:, ::-1]
        s.add(Piece(G, W, paint, 0.001, 0.0008, 0.0006, closed=True, **a))
    au_ = lambda c, o: gold(c, o, np.ones_like(c.s), au); m = 33; zs = 0.17 * np.sin(np.linspace(-PI / 2, PI / 2, m)); u = np.abs(zs) / 0.17; path = np.stack([np.full(m, x), y0 + 0.002 + 0.055 * u ** 2.4, z + zs], -1); ring(path, (0.021 * (1 - 0.42 * u ** 0.8) + 0.009 * np.exp(-((u - 0.9) / 0.07) ** 2) + 0.008 * np.exp(-(u / 0.14) ** 2)) * np.sqrt(np.clip(1.0004 - np.clip((u - 0.88) / 0.12, 0, 1) ** 2, 0, 1)), au_, 12, gain=0.9, fine=1.8, name='guard')
    ys = np.linspace(y0 - 0.005, y - 0.17, 30); path = np.stack([np.full(30, x), ys, np.full(30, z)], -1)
    def wrapg(c, o): t = (c.t / 0.017 + c.u * 1.0) % 1; put(o, np.ones_like(c.s), rgb(0x4a1512) * (0.55 + 0.7 * np.sin(PI * t)[..., None]), 0.65, 0); o['height'] += 0.0015 * np.sin(PI * t)
    ring(path, 0.0145 + 0.0012 * np.sin(np.linspace(0, 30, 30)), wrapg, 12, gain=0.9, name='grip'); ys = np.linspace(y - 0.165, y - 0.215, 13); q_ = np.linspace(-1, 1, 13); ring(np.stack([np.full(13, x), ys, np.full(13, z)], -1), 0.0003 + 0.024 * np.sqrt(np.maximum(1 - q_ ** 2, 0)), au_, 14, gain=0.9, name='pommel')
    for sx in (1, -1):
        a = np.linspace(0, 2 * PI, 17); r = np.linspace(1, 0.02, 6); A_, Rr = np.meshgrid(-a * sx, r); G = np.stack([x + sx * (0.017 + 0.007 * np.sqrt(np.maximum(1 - Rr ** 2, 0))), y0 + 0.006 + np.sin(A_) * Rr * 0.017, z + sx * -np.cos(A_) * Rr * 0.017], -1)
        if (normals(G, True)[..., 0] * sx).sum() < 0: G = G[:, ::-1]
        s.add(Piece(G, W, lambda c, o: (put(o, np.ones_like(c.s), rgb(gem) * (0.25 + 0.9 * c.v[..., None]), 0.08, 0), o['emi'].__iadd__(rgb(gem) * 0.3)), 0.003, 0.0006, 0.0006, closed=True, open_ends=(True, False), gain=0.9))


SUITS = dict(D1=D1)


def make(job, L, bones, size=1024):
    s = SUITS[job](L, bones); rig = s.b.bones((0, 1.72, -0.095)); return s, rig


class Skin:
    """給 head.build 用：到衣服表面的距離（裡面是負的）。"""

    def __init__(self, meshes):
        V, Fc, n = [], [], 0
        for m in meshes: V.append(m[0]); Fc.append(m[3] + n); n += len(m[0])
        self.t = tree(np.vstack(V), np.vstack(Fc))

    def dist(self, P):
        from mathutils import Vector
        d = np.empty(len(P))
        for i, q in enumerate(P): c, n, _, r = self.t.find_nearest(Vector(q)); d[i] = r if (Vector(q) - c).dot(n) > 0 else -r
        return d


def bake_job(name, job, L, bones, size):
    s, rig = make(job, L, bones); near = [m for p in s.pieces if p.name not in ('blade', 'guard', 'grip', 'pommel', 'tail') for m in p.meshes()[:2] if m[0][:, 1].max() > 1.2]; hd = head.build(job, L, rig, Skin(near)); return assemble(name, rig, s.pieces, s.raws, size, [hd])
