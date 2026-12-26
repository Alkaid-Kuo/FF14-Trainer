"""服裝零件庫：量好身體後，一件件做出內襯、胸甲、肩甲、皮帶、袍子、披風……各職位（outfit.py）只挑零件、給顏色和尺寸。
高度都用模型座標（腳底 0、頭關節 1.64）；角度 phi：0＝正面、往 +x（角色的左手邊）增加。左右對稱的零件只做 +x 那一側再鏡像。"""
import numpy as np
import body
from tailor import *
from assemble import islands

PI = np.pi; PHI = np.linspace(-PI, PI, 49); V3 = lambda *a: np.array(a, float); OPEN = dict(open_ends=(False, False))


def tree(V, Fc):
    from mathutils.bvhtree import BVHTree
    return BVHTree.FromPolygons(np.asarray(V).tolist(), np.asarray(Fc).tolist())


def part(p, names, keep):
    """只取主要跟著某些骨頭的面。"""
    i = [names.index(b) for b in keep]; ok = p['W'][:, i].sum(1) > 0.5; return p['V'], p['F'][ok[p['F']].all(1)]


def tint(col, lo, hi, a, b, rough, metal=0.0, relief=0.0, extra=None):
    """沿用原貼圖畫好的皺褶與縫線，換成自己的顏色：亮度 a～b 對應暗～亮。"""
    def f(im, o):
        g = im[..., :3].mean(-1); k = np.clip((g - a) / (b - a), 0, 1)[..., None]; c = rgb(col); o['col'][:] = mix(c * lo, np.minimum(c * hi + 0.01, 1), k); o['rough'][:] = rough; o['metal'][:] = metal; o['height'][:] = ndimage.gaussian_filter(k[..., 0], 1.0) * relief
        if extra: extra(o)
    return f


def outward(P, c, closed=False):
    """格子的法線要朝外；c：中心點或中心線（每列一點）。反了就把左右倒過來。"""
    c = np.asarray(c, float); c = c[:, None] if c.ndim == 2 else c; return P[:, ::-1] if (normals(P, closed) * (P - c)).sum() < 0 else P


def hang(P, y0=1.05, k=0.8):
    """裙片、袍子的權重：上面跟臀部、下面跟著兩條腿。"""
    y, x = P[..., 1], P[..., 0]; d = smooth(y0, 0.45, y) * k; r = smooth(-0.1, 0.1, x); low = smooth(0.62, 0.2, y) * 0.5; return {'hips': 1 - d, 'legU.R': d * r * (1 - low), 'legU.L': d * (1 - r) * (1 - low), 'legL.R': d * r * low, 'legL.L': d * (1 - r) * low}


def flow(P, y0=1.5, y1=1.42):
    """披風、飄帶的權重。"""
    u = smooth(1.2, 0.85, P[..., 1]); top = smooth(y1, y0, P[..., 1]); return dict(chest=top, cape1=(1 - top) * (1 - u), cape2=(1 - top) * u)


class Suit:
    def __init__(self, job, src, bones, curl, L, dark=0x2b2932, lea=0x5b3a26, steel_=None):
        import bake
        bake.reset(); self.job, self.L, self.female = job, L, src == 'HairSample_Female'; self.b = b = body.Body(src, bones, curl); self.p, self.names, self.parts = b.pos, b.names, b.parts; self.posture() if self.female else None; g = lambda k, *q: part(b.parts[k], self.names, q)
        self.torso = tree(*g('SKIN', 'chest', 'spine', 'hips')); self.leg = tree(*g('SKIN', 'legU.R', 'legL.R', 'foot.R')); self.foot = tree(*g('Shoes', 'foot.R')); self.arm = tree(*g('SKIN', 'armU.R', 'armL.R')); self.hand = tree(*g('SKIN', 'hand.R')); self.pelvis = tree(*g('SKIN' if self.female else 'Bottoms', 'hips', 'legU.R', 'legU.L'))
        self.pieces, self.raws = [], []; self.cloth, self.steel, self.au, self.gem, self.dark, self.lea = L['cloth'], steel_ or L['plate'], L['trim'], L['gem'], dark, lea
        p = self.p; self.sh, self.el, self.wr, self.hip, self.kn, self.an = (p['L_' + n] for n in ('UpperArm', 'LowerArm', 'Hand', 'UpperLeg', 'LowerLeg', 'Foot')); self.out = unit(V3(0.9, 0.35, 0.0))

    def posture(self):
        for q in self.parts.values(): V = q['V']; w = self.bone_w(q, 'hips', 'spine', 'chest'); y, z = V[:, 1], V[:, 2]; z2 = z - 0.024 * smooth(1.08, 1.22, y) * smooth(1.5, 1.38, y); z2 = np.where(z2 > 0.084, 0.084 + (z2 - 0.084) * 0.42, z2); V[:, 2] = z + (z2 - z) * w

    def add(self, P, W, paint, thick=0.004, lip=0.006, bevel=0.0015, rim=None, **k): q = Piece(P, W, paint, thick, lip, bevel, rim, **k); self.pieces.append(q); return q

    def fit(self, key, amount, off):
        """原本寬鬆的衣褲往身體收：amount(點) 0～1，off 離皮膚多遠。皺褶照樣留著。"""
        from mathutils import Vector
        q = self.parts[key]; k = self.parts['SKIN']; t = tree(k['V'], k['F']); arm = tree(*part(k, self.names, ('armU.L', 'armU.R', 'armL.L', 'armL.R', 'hand.L', 'hand.R'))); on = self.bone_w(q, 'armU.L', 'armU.R', 'armL.L', 'armL.R', 'hand.L', 'hand.R') > 0.85; V = q['V']; a = amount(V); X = V.copy()   # 袖子只貼手臂，不要吸到腰上
        for i in np.where(a > 0)[0]: c, n, _, _ = (arm if on[i] else t).find_nearest(Vector(V[i])); X[i] = np.array(c + n * off)
        q['V'] = V + (X - V) * a[:, None]

    def trunk(self, y): p = self.p; k = ('hips', 'spine', 'chest'); s, c = smooth(p['C_Hips'][1], p['C_Spine'][1], y), smooth(p['C_Spine'][1], p['C_Chest'][1] + 0.03, y); return dict(zip(k, (1 - s, s * (1 - c), c)))

    def around(self, bvh, phi, y, off, soft=1.2):
        """繞著身體的直立面。y：每列的高度，或 rows×cols；off：離皮膚多遠，或 f(角度, 高度)。"""
        o = (lambda a, u: off(a, 1.6 * (1 - u))) if callable(off) else off; return wrap(bvh, V3(0, 1.6, -0.014), V3(0, 0, 0.026), phi, 1 - np.asarray(y, float) / 1.6, o, soft)

    def along(self, bvh, a, b, phi, t, off, soft=1.0, front=(0, 0, 1), reach=0.5): return wrap(bvh, a, b, phi, t, off, soft, front, reach)

    def spot(self, phi, y, off, bvh=None): return self.around(bvh or self.torso, [phi - 0.05, phi, phi + 0.05], [y], off, 0.5)[0, 1]

    # ------------------------------------------------------------ 畫法
    def trim(self, c, o, w, d=None):   # 金邊：外亮內暗，旁邊一道刻線
        d = c.d if d is None else d; gold(c, o, band(d, -0.01, w), self.au); put(o, band(d, w * 0.36, w * 0.62), rgb(self.au) * 0.5, 0.45, 1.0, -0.0005); put(o, band(d, w + 0.0032, w + 0.0046), rgb(self.steel[0]) * 0.35, height=-0.0007)

    def crease(self, c, o, k=1.0, gap=0.045, seed=1.0):
        """布料上的直向皺褶：暗溝旁邊帶一道亮面，長短粗細不一。"""
        n = max(3, int(c.w / gap)); R = np.random.RandomState(int(c.w * 1000 + seed * 77)); dark, lite = np.zeros_like(c.s), np.zeros_like(c.s)
        for i in range(n):
            x0 = (i + R.uniform(0.15, 0.85)) / n * c.w; w = R.uniform(0.003, 0.0085); up = R.rand() < 0.45; ln = R.uniform(0.35, 0.95); f = smooth(ln, ln * 0.45, c.v) if up else smooth(1 - ln, 1 - ln * 0.45, c.v); x = c.s - x0 - 0.009 * np.sin(c.t * R.uniform(6, 13) + R.uniform(0, 6)) - (c.v - 0.5) * R.uniform(-0.03, 0.03); a = R.uniform(0.5, 1.0)
            dark = np.maximum(dark, a * f * np.exp(-(x / w) ** 2)); lite = np.maximum(lite, a * f * np.exp(-((x - w * 1.9) / (w * 1.3)) ** 2))
        o['col'] = o['col'] * (1 - 0.42 * k * dark + 0.24 * k * lite)[..., None]; o['height'] = o['height'] - 0.0016 * k * dark + 0.0009 * k * lite

    def rivets(self, c, o, at, gap): k = np.hypot((c.s / gap % 1 - 0.5) * gap, c.dt - at); gold(c, o, smooth(0.0034, 0.0026, k) * (c.ds > at), self.au, 0.0012)

    def lame(self, w=0.0085, side=True):
        def f(c, o): steel(c, o, *self.steel); self.trim(c, o, w, c.d if side else c.dt)
        return f

    def strap(self, col=None, w=0.004):
        def f(c, o): put(o, np.ones_like(c.s), rgb(col or self.lea) * (0.8 + 0.5 * np.clip(c.d / 0.006, 0, 1)[..., None]), 0.55, 0); stitch(c, o, c.dt, w, c.s, 0xc9a26a)
        return f

    def gild(self, c, o): gold(c, o, np.ones_like(c.s), self.au)

    def plain(self, col, fold=0.75, rough=0.82, lo=0.45, crease=0.0): return lambda c, o: (cloth(c, o, col, fold, rough, lo), self.crease(c, o, crease) if crease else None)

    def hem(self, col, edge=0x2a1a18, w=0.0235, sides=True, bottom=True, top=False, fold=0.75, figure=None, lo=0.45, pattern=True, crease=0.0):
        """布料＋滾邊：金線、暗色底帶、菱形花紋。figure(c, o)：另外畫的圖案。"""
        def f(c, o):
            cloth(c, o, col, fold, lo=lo); e = np.minimum(c.ds if sides else 9.0, np.minimum(c.h - c.t if bottom else 9.0, c.t if top else 9.0)); k = w / 0.0235
            if crease: self.crease(c, o, crease)
            if figure: figure(c, o)
            put(o, band(e, -1, w), rgb(edge), 0.7); gold(c, o, band(e, -1, 0.004 * k) + band(e, 0.0205 * k, w), self.au, 0.0006)
            if pattern: motif(c, o, self.au, np.where(c.ds < np.minimum(c.h - c.t, c.t if top else 9.0), c.t, c.s) if sides else c.s, e, 0.0122 * k, 0.018 * k)
        return f

    # ------------------------------------------------------------ 底子（VRoid 的身體、袖子、褲子、鞋）
    def bone_w(self, q, *names): return q['W'][:, [self.names.index(n) for n in names]].sum(1)

    def gloves(self, col=0x3a2a22, skin=False): self.raws += islands(self.parts['SKIN'], lambda q: self.bone_w(q, 'hand.L', 'hand.R') > 0.5, self.skin() if skin else tint(col, 0.5, 1.5, 0.45, 0.95, 0.6, 0, 0.0006), 1.0); self.wristband(col, skin)

    def wristband(self, col, skin):
        if skin: return
        t = tree(*part(self.parts['SKIN'], self.names, ('armL.R', 'hand.R'))); d = unit(self.wr - self.el); P = self.along(t, self.wr - d * 0.045, self.wr + d * 0.03, PHI[::2], np.linspace(0, 1, 6), lambda a, u: 0.0042 + 0.004 * smooth(0.35, 0.0, u), 0.7, self.out, 0.2); u = np.linspace(0, 1, 6)[:, None]
        self.add(P, {'armL.R': 1 - u * 0.75, 'hand.R': u * 0.75}, lambda c, o: (put(o, np.ones_like(c.s), rgb(col) * 0.8, 0.6, 0), gold(c, o, band(c.t, 0.004, 0.0075), self.au, 0.0008)), 0.002, 0.004, 0.0008, closed=True, mirror=True, gain=0.7, name='glove')

    def skin(self): return tint(self.L['skin'], 0.62, 1.12, 0.55, 0.95, 0.6)

    def arm_t(self, V): e, w = self.el, self.wr; return ((np.abs(V) * (1, 0, 0) + V * (0, 1, 1) - e) @ (w - e)) / ((w - e) @ (w - e))   # 沿前臂的位置：0＝手肘、1＝手腕

    def sleeves(self, col, cut=(0.37, 0.9), bare=False, tight=0.6, lo=0.35, hi=2.0):
        """袖子；cut：被臂甲蓋住、不用做的那一段。bare：直接露出手臂。"""
        arms = ('armU.L', 'armU.R', 'armL.L', 'armL.R'); hide = lambda q: (self.arm_t(q['V']) > cut[0]) & (self.arm_t(q['V']) < cut[1])
        if bare: self.raws += islands(self.parts['SKIN'], lambda q: (self.bone_w(q, *arms) > 0.004) & (self.bone_w(q, 'hand.L', 'hand.R') < 0.98) & ~hide(q), self.skin() if bare is True else tint(col, 0.5, 1.5, 0.45, 0.95, 0.7, 0, 0.0006), 0.8); return
        x = lambda V: np.abs(V[:, 0]); self.fit('Tops', lambda V: (0.97 - (0.97 - tight) * smooth(0.18, 0.21, x(V)) * smooth(0.31, 0.27, x(V))) * (self.bone_w(self.parts['Tops'], *arms) > 0.004), 0.006)
        a, b = (0.35, 0.95) if not self.female else (0.45, 0.95); self.raws += islands(self.parts['Tops'], lambda q: (self.bone_w(q, *arms) > 0.004) & (q['V'][:, 1] < 1.53) & ~hide(q), tint(col, lo, hi, a, b, 0.85, 0, 0.0016), 0.9)

    def pants(self, col, y=0.53, lo=0.35, hi=2.1, top=1.12):
        if self.female: self.raws += islands(self.parts['SKIN'], lambda q: (self.bone_w(q, 'legU.L', 'legU.R', 'legL.L', 'legL.R', 'hips') > 0.5) & (q['V'][:, 1] > y) & (q['V'][:, 1] < top), tint(col, 0.55, 1.35, 0.4, 0.95, 0.7, 0, 0.0004), 0.7); return
        self.fit('Bottoms', lambda V: 0.35 + 0.63 * smooth(0.66, 0.56, V[:, 1]), 0.005); self.raws += islands(self.parts['Bottoms'], lambda q: (q['V'][:, 1] > y) & (q['V'][:, 1] < max(top, 0.6) + 9 * (top > 1)), tint(col, lo, hi, 0.02, 0.2, 0.8, 0, 0.0014), 0.85)

    def shoes(self, col=0x3a2c26): self.raws += islands(self.parts['Shoes'], lambda q: q['V'][:, 1] > -1, tint(col, 0.45, 1.7, 0.03, 0.3, 0.5, 0.0, 0.001) if not self.female else tint(col, 0.5, 1.5, 0.2, 0.95, 0.5, 0.0, 0.001), 1.0)

    # ------------------------------------------------------------ 軀幹
    def quilt(self, col=None, y0=1.5, y1=1.02, plain=False):
        col = col or self.dark
        def f(c, o):
            cloth(c, o, col, 0.5)
            if plain: return
            k = np.minimum(np.abs(((c.s + c.t) / 0.035) % 1 - 0.5), np.abs(((c.s - c.t) / 0.035) % 1 - 0.5)); put(o, smooth(0.05, 0.0, k) * 0.7, rgb(col) * 0.3); o['height'] += 0.0022 * np.sqrt(np.clip(k * 2, 0, 1))
        P = self.around(self.torso, PHI, np.linspace(y0, y1, 22), 0.007, 1.5); self.add(P, self.trunk(P[..., 1]), plain if callable(plain) else f, 0.003, 0.004, closed=True, gain=0.6)

    def vest(self, y0, y1, open_, off, paint, dip=0.0, cover=True, soft=1.4, rim=None, gain=0.9, name='vest'):
        """貼身的上衣、背心、外套身片。open_：前面開口的半角（0＝整圈）；dip：前緣往下收尖的長度。"""
        ph = PHI if not open_ else np.linspace(open_, 2 * PI - open_, 49); v = np.linspace(0, 1, 20); f = np.exp(-(np.minimum(ph % (2 * PI), 2 * PI - ph % (2 * PI)) / 0.5) ** 2); yy = y0 + ((y1 - dip * f) - y0) * v[:, None]
        P = self.around(self.torso, ph, yy, off, soft); return self.add(P, self.trunk(P[..., 1]), paint, 0.005, 0.01, 0.002, rim, closed=not open_, gain=gain, cover=cover, name=name)

    def sash(self, col=None, y0=1.185, y1=1.075, off=0.02, n=4):
        """腰帶布：一圈一圈纏起來的皺褶。"""
        h = y0 - y1; P = self.around(self.torso, PHI, np.linspace(y0, y1, 15), lambda a, y: off + 0.0055 * np.sin(((y0 - y) + 0.02 * np.sin(a * 1.5 + 0.6)) * 2 * PI * n / h) + 0.004 * np.sin(a * 5 - y * 62) - 0.006 * smooth(0.02, 0, np.minimum(y0 - y, y - y1)), 1.0)
        self.add(P, self.trunk(P[..., 1]), self.plain(col or self.cloth, 0.8), 0.006, 0.01, 0.003, closed=True, gain=0.8, cover=True)

    def cuirass(self, back=True, sun=True, off=0.02, front=(1.2, 1.145, 1.468, 0.065, 0.045, 0.016), figure=None):
        def paint(c, o, figure=figure):
            steel(c, o, *self.steel); self.trim(c, o, 0.0125); m = np.abs(c.s - c.w / 2)
            if figure and c.P[..., 2].mean() > 0: figure(c, o)
            if not sun: return
            r = np.hypot(m, (c.t - c.h * 0.36) * 1.0); th = np.arctan2(c.t - c.h * 0.36, m); wing = band(r, 0.034, 0.0365) * (th < 0.9) + band(r - 0.02 * np.cos(th * 5) ** 2, 0.043, 0.0452) * (th < 0.55) * (th > -1.35)
            ray = band(np.abs(((th + 1.4) / 0.28) % 1 - 0.5) * r * 0.28, 0, 0.0011) * (r > 0.052) * (r < 0.074 + 0.02 * np.cos(th * 2)) * (th < 0.4) * (th > -1.35); gold(c, o, (wing + ray) * (c.d > 0.02), self.au, 0.0006)
        for f0, (w, lo, hi, dip, neck, keel) in ((0, front), (PI, (1.15, 1.17, 1.475, 0.04, 0.02, 0.004)))[:2 if back else 1]:
            ph = np.linspace(-w, w, 31); q = np.abs(ph) / w; top = hi - neck * (1 - smooth(0.0, 0.62, q)) - 0.05 * smooth(0.72, 1.0, q); bot = lo + dip * smooth(0.0, 0.8, q); v = lines(0.27, 0.017, (0.003, 0.0115, 0.0145))
            P = self.around(self.torso, ph + f0, top[None] + (bot - top)[None] * v[:, None], lambda a, y: off + keel * np.exp(-((a - f0) / 0.13) ** 2) * smooth(hi, hi - 0.14, y) + 0.006 * np.cos((a - f0) * 1.2), 1.6); self.add(P, dict(chest=1), paint, 0.006, 0.014, 0.0022, (0.0125, 0.0028), gain=1.25, cover=True, name='cuirass')

    def plackart(self, w=1.12, y0=1.262, y1=1.128, off=0.0275):
        ph = np.linspace(-w, w, 27); q = np.abs(ph) / w; v = lines(y0 - y1, 0.013, (0.003, 0.0095, 0.012)); top = y0 + 0.052 * (1 - smooth(0, 0.42, q)) - 0.014 * q; bot = y1 + 0.05 * smooth(0, 0.85, q); P = self.around(self.torso, ph, top[None] + (bot - top)[None] * v[:, None], lambda a, y: off + 0.016 * np.exp(-(a / 0.13) ** 2) + 0.006 * np.cos(a * 1.2), 1.6)
        def f(c, o): steel(c, o, *self.steel); self.trim(c, o, 0.0105); m = np.abs(c.s - c.w / 2); x = m - 0.016 - 0.045 * (1 - c.v) ** 2; gold(c, o, band(np.abs(x), 0, 0.0014) * (c.d > 0.016), self.au, 0.0005); self.rivets(c, o, 0.0175, 0.028)
        self.add(P, dict(chest=1), f, 0.005, 0.012, 0.0022, (0.0105, 0.0026), gain=1.2, cover=True, name='plackart')

    def tape(self, path, w, off, paint, W=None, soft=1.8, n=41, bvh=None, **k):
        """貼著身體走的帶子（斜背帶、衣領、交叉皮帶）。path：[(角度, 高度)…]；w：半寬。"""
        p = np.array(path, float); u = np.linspace(0, 1, len(p)); x = np.linspace(0, 1, n); a, y = (ndimage.gaussian_filter1d(np.interp(x, u, p[:, i]), n / 14, mode='nearest') for i in (0, 1)); R = 0.13; d = unit(np.column_stack([np.gradient(a) * R, np.gradient(y)])); m = np.column_stack([-d[:, 1], d[:, 0]])
        P = np.stack([self.around(bvh or self.torso, a + q * w * m[:, 0] / R, [y + q * w * m[:, 1]], off, (0, soft))[0] for q in (1, 0.6, -0.6, -1)]); P = outward(P, (0, y.mean(), 0)); return self.add(P, W or self.trunk(P[..., 1]), paint, 0.004, 0.003, 0.0012, name=k.pop('name', 'tape'), **k)

    def disc(self, cen, n, r, h, W, paint, **k):
        n = unit(np.asarray(n, float)); x = unit(np.cross((0, 1, 0), n)); yv = np.cross(n, x); a = np.linspace(0, 2 * PI, 17); q = np.linspace(1, 0.02, 6); Aq, Qr = np.meshgrid(-a, q); P = np.asarray(cen) + (x * np.cos(Aq)[..., None] + yv * np.sin(Aq)[..., None]) * (Qr * r)[..., None] + n * (h * np.sqrt(np.maximum(1 - Qr ** 2, 0)))[..., None]
        return self.add(outward(P, np.asarray(cen) - n * 0.02, True), W, paint, 0.004, 0.001, 0.001, closed=True, open_ends=(True, False), gain=k.pop('gain', 1.2), **k)

    def jewel(self, c, o): put(o, np.ones_like(c.s), rgb(self.gem) * (0.25 + 0.9 * c.v[..., None]), 0.08, 0.0); o['emi'][:] = rgb(self.gem) * (0.15 + 0.25 * c.v[..., None])

    def brooch(self, cen, n, r=0.021, W=None): W = W or dict(chest=1); n = unit(np.asarray(n, float)); self.disc(cen, n, r, r * 0.29, W, self.gild); self.disc(np.asarray(cen) + n * 0.004, n, r * 0.64, r * 0.38, W, self.jewel)

    def buttons(self, phi, ys, off, r=0.008, W=None):
        for y in ys: self.disc(self.spot(phi, y, off), (np.sin(phi), 0.05, np.cos(phi)), r, r * 0.55, W or dict(chest=1), self.gild, gain=0.8, fine=0.6)

    # ------------------------------------------------------------ 腰
    def belt(self, y=1.073, hw=0.021, off=0.024, tilt=0.0, col=None, studs=True, gain=1.0, thick=0.008):
        def f(c, o):
            put(o, np.ones_like(c.s), rgb(col or self.lea) * (0.75 + 0.45 * np.clip(c.dt / 0.008, 0, 1)[..., None]), 0.5, 0); stitch(c, o, c.dt, 0.005, c.s, 0xc9a26a)
            if studs: x = np.hypot((c.s / 0.03 % 1 - 0.5) * 0.03, c.t - c.h / 2); gold(c, o, smooth(0.0042, 0.0034, x), self.au, 0.0012)
        P = self.around(self.pelvis, PHI, y + hw * np.array([1, 0.43, -0.43, -1])[:, None] - tilt * np.sin(PHI - 0.4)[None], off, 1.2); self.add(P, dict(hips=1), f, thick, 0.01, 0.0025, closed=True, gain=gain, name='belt')

    def buckle(self, y=1.073, w=0.026, h=0.023, off=0.034, r=0.0052, pin=True, col=None):
        c = self.spot(0, y, off, self.pelvis); self.frame(c, w, h, r, dict(hips=1), gain=1.1)
        if pin: self.frame(c + (0, 0, 0.002), 0.0032, h * 0.92, r * 0.58, dict(hips=1))

    def frame(self, cen, w, h, r, W, **k):   # 方形扣環
        a = np.linspace(0, 2 * PI, 25); e = 0.45; q = np.stack([np.sign(np.cos(a)) * np.abs(np.cos(a)) ** e * w, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** e * h, np.zeros_like(a)], -1) + cen; P = sweep(q, r, 8, up=(0, 0, 1)); P[-1] = P[0]; self.add(outward(P, q, True), W, self.gild, 0.001, 0.0005, 0.0005, closed=True, **OPEN, **k)

    def pouch(self, phi=-2.3, y=1.0, w=0.35, h=0.048, d=0.042, col=0x6b4630, W=None):
        def f(c, o): put(o, np.ones_like(c.s), rgb(col) * (0.7 + 0.5 * (1 - c.v)[..., None]), 0.6, 0); q = c.h * 0.46; put(o, band(c.t, q - 0.0012, q + 0.0012), rgb(self.lea) * 0.25, height=-0.001); stitch(c, o, np.abs(c.t - q + 0.006), 0.0, c.s, 0xc9a26a); gold(c, o, smooth(0.008, 0.0065, np.hypot(c.s - c.w / 2, c.t - q + 0.012)), self.au, 0.001)
        P = self.around(self.pelvis, np.linspace(phi - w, phi + w, 15), np.linspace(y + h, y - h, 13), lambda a, q: 0.03 + d * (1 - np.clip(np.abs((a - phi) / w), 0, 1) ** 4) ** 0.5 * (1 - np.abs((q - y) / h) ** 6 * 0.7), 0.6); self.add(P, W or {'hips': 0.8, ('legU.L' if np.sin(phi) < 0 else 'legU.R'): 0.2}, f, 0.012, 0.004, 0.003, gain=0.9, name='pouch')

    def tassets(self, rows=((0.985, 0.88, 0.024), (1.055, 0.95, 0.036)), mid=1.27, hw=0.65, paint=None):
        for y0, y1, o0 in rows:
            ph = np.linspace(mid - hw, mid + hw, 17); q = np.abs((ph - mid) / hw); v = lines(y0 - y1, 0.014, (0.003, 0.0078, 0.0098)); P = self.around(self.pelvis, ph, y0 + (y1 + 0.022 * q ** 2 - y0) * v[:, None], lambda a, y: o0 + 0.012 * np.cos((a - mid) * 1.6) + 0.175 * np.maximum(1.032 - y, 0), 1.2); self.add(P, {'hips': 0.45, 'legU.R': 0.55}, paint or self.lame(), 0.005, 0.01, 0.0018, (0.0085, 0.002), mirror=True, name='tasset')

    # ------------------------------------------------------------ 裙、袍、披風
    def coat(self, paint, y0=1.062, ln=0.56, open_=0.78, flare=0.13, amp=0.05, folds=7, off=0.02, gain=0.85, frames=40, name='coat'):
        """開衩的布裙片：用布料模擬垂下來。"""
        ph = np.linspace(open_, 2 * PI - open_, 73); top = self.around(self.pelvis, ph, [y0], off, 1.0)[0]; v = np.linspace(0, 1, 34); d = unit(top * (1, 0, 1)); fl = flare + amp * np.cos(ph * folds); P = top[None] + d[None] * (v[:, None] ** 0.8 * fl[None])[..., None] - V3(0, 1, 0) * (v * ln)[:, None, None]
        q = self.parts['SKIN' if self.female else 'Bottoms']; P = drape(P, [(q['V'] + unit(q['N']) * 0.004, q['F'])], 2, frames, 5.0); P = ndimage.gaussian_filter(P, (0.6, 0.6, 0), mode='nearest'); self.add(P, hang(P), paint, 0.003, 0.006, 0.0012, gain=gain, name=name)

    def robe(self, paint, y0=1.1, y1=0.06, off=0.018, flare=0.24, amp=0.035, folds=9, open_=0.0, seed=0.0, power=1.55, cols=97, rows=26, gain=0.7, thick=0.004, name='robe', wave=0.0, squash=0.88, k=0.92, waist=0.35, hips=0.03):
        """長袍：從腰往下張開，褶子越往下越深；圓背尖谷，才像布而不是波浪板。"""
        ph = np.linspace(open_, 2 * PI - open_, cols) if open_ else np.linspace(-PI, PI, cols); top = self.around(self.pelvis, ph, [y0], off, 1.4)[0]; v = np.linspace(0, 1, rows); d = unit(top * (1, 0, 1)); g = v[:, None]
        w = folds * ph[None] / 2 + 0.35 * np.sin(2 * ph + seed) + 0.25 * np.sin(3 * ph + seed * 2 + g * 1.5); f = np.abs(np.cos(w)) ** 0.8 - 0.55 + 0.3 * np.cos(ph * 2 + seed) * g; hips = hips * smooth(0, waist * 0.5, g * (y0 - y1)) * (1 - g); R = hips + flare * g ** power + amp * f * smooth(0.02, 0.7, g) * (1 + 0.5 * g)
        P = top[None] + d[None] * (V3(1, 0, squash)) * R[..., None] - V3(0, 1, 0) * (g[..., None] * (y0 - y1 + wave * np.cos(ph * 4 + seed)[None, :, None]))
        if not open_: P[:, -1] = P[:, 0]
        return self.add(P, hang(P, k=k), paint, thick, 0.008, 0.0015, closed=not open_, gain=gain, name=name)

    def panel(self, paint, phi0, phi1, y0, y1, off=0.03, flare=0.1, taper=0.0, point=0.0, gain=0.9, n=15, bvh=None, W=None, mirror=False, curl=0.008, name='panel'):
        """垂下來的一條布（前襟、後襟、飄帶）。point：下緣中間收尖。"""
        ph = np.linspace(phi0, phi1, n); q = np.linspace(-1, 1, n); top = self.around(bvh or self.pelvis, ph, [y0], off, 1.0)[0]; m = (phi0 + phi1) / 2; nrm = V3(np.sin(m), 0, np.cos(m)); v = np.linspace(0, 1, 24)[:, None]; mid = top.mean(0); ln = (y0 - y1) + point * (1 - np.abs(q)) - point / 2
        P = mid + (top - mid)[None] * (1 + taper * v)[..., None] + nrm * (flare * v ** 1.2 + curl * np.sin(q[None] * 3.4 + v * 2.5) * smooth(0.1, 0.8, v))[..., None] - V3(0, 1, 0) * (v * ln[None])[..., None]; return self.add(P, W or hang(P), paint, 0.003, 0.005, 0.0012, gain=gain, mirror=mirror, name=name)

    def cape(self, paint, y1=0.35, w0=0.17, w1=0.34, y0=1.5, z0=-0.115, z1=-0.36, folds=4.5, amp=0.026, wrapf=0.12, gain=0.75, rows=30, cols=45, hem=0.0, name='cape'):
        """披風：上緣披在肩上，往下散開。"""
        q, v = np.meshgrid(np.linspace(-1, 1, cols), np.linspace(0, 1, rows)); w = w0 + (w1 - w0) * v ** 0.75; x = q * w; f = np.abs(np.cos(q * folds * PI / 2 + 0.3 * np.sin(q * 3 + v * 2))) ** 0.8 - 0.5; z = z0 + (z1 - z0) * v ** 0.85 + wrapf * np.abs(q) ** 2.4 * (1 - 0.6 * v) - amp * f * smooth(0.0, 0.6, v) * (0.5 + v); y = y0 - (y0 - y1) * v - 0.02 * np.abs(q) ** 2 * (1 - v) + hem * np.cos(q * PI * 5) * v
        P = np.stack([x, y, z], -1); P = outward(P, (0, 1, 0.6)); return self.add(P, flow(P, y0, y0 - 0.08), paint, 0.003, 0.006, 0.0012, gain=gain, name=name)

    def roll(self, y0, r, th, paint, ph0=0.4, tl=0.018, front=1.0, back=1.0, lump=1.0, W=None, z0=-0.012, squash=0.86, gain=0.75, name='scarf', sx=1.02, sz=0.98):
        """繞脖子一圈的布捲（圍巾、放下來的兜帽、毛領）。front／back：前後的粗細倍率；tl：前低後高的程度。"""
        a = np.linspace(0, 2 * PI, 61); path = np.stack([np.sin(a) * r * sx, y0 - tl * np.cos(a - 0.15) - 0.01 * np.cos(2 * a), z0 + np.cos(a) * r * sz], -1); k = lambda U: back + (front - back) * (0.5 + 0.5 * np.cos(U * 2 * PI))
        P = sweep(path, lambda A_, U: th * k(U) * (1 + lump * (0.13 * np.sin(A_ * 3 + U * 2 * PI * 3 + ph0) + 0.09 * np.sin(A_ * 5 - U * 2 * PI * 5 + ph0 * 2) + 0.06 * np.sin(U * 2 * PI * 7 + ph0))), 26, squash=squash, closed=True); P[-1] = P[0]; return self.add(outward(P, path, True), W or dict(chest=0.75, neck=0.25), paint, 0.001, 0.0005, 0.0005, closed=True, **OPEN, gain=gain, name=name)

    def tails(self, paint, specs=((-0.045, -0.13, 0.86, 0.0), (0.05, 0.12, 0.98, 0.018)), y0=1.515, w=(0.032, 0.045), z=0.17):
        """圍巾往後飄的長尾：(上端 x, 下端 x, 長度, 往後多退多少)。"""
        for i, (x0, x1, ln, dz) in enumerate(specs):
            v = np.linspace(0, 1, 40); hw = w[0] + w[1] * v ** 0.7; cx = x0 + (x1 - x0) * v; yy = y0 - ln * v; cz = -0.125 - dz - z * v ** 0.75; Wv, Vv = np.meshgrid(np.linspace(-1, 1, 11), v); P = np.stack([cx[:, None] + hw[:, None] * Wv, yy[:, None] - 0.02 * Wv * (1 if i else -1) * Vv, cz[:, None] - 0.017 * np.sin(Wv * 3.6 + Vv * 4 + i * 2) * (0.35 + Vv) + 0.02 * np.sin(Vv * 9 + i) * Vv], -1)[:, ::-1]; self.add(P, flow(P), paint, 0.003, 0.004, 0.0012, gain=0.8, name='tail')

    def fringe(self, col):
        def f(c, o): cloth(c, o, col, 0.8); e = c.h - c.t; gold(c, o, band(e, 0.012, 0.0155) + band(e, 0.05, 0.0535), self.au, 0.0006); motif(c, o, self.au, c.s, e, 0.033, 0.03); put(o, band(e, -1, 0.012) * (np.sin(c.s * 900) > 0), rgb(col) * 0.45, height=-0.0006)
        return f

    def collar(self, y0, y1, r0, r1, paint, open_=0.0, z0=-0.016, peak=0.0, tilt=0.0, W=None, closed=None, gain=1.0, thick=0.005, rim=None, squash=0.95, name='collar', rows=9):
        """立領、護頸：y0 上緣、y1 下緣，半徑 r0（上）r1（下）。peak：背後高出來多少；tilt：前緣往下多少。"""
        ph = np.linspace(open_, 2 * PI - open_, 41) if open_ else np.linspace(-PI, PI, 41); b = 0.5 - 0.5 * np.cos(ph); v = lines(max(y0 - y1, 0.02), (y0 - y1) / rows, (0.003, rim[0], rim[0] + 0.0025) if rim else ()); g = v[:, None]; R = r0 + (r1 - r0) * g ** 0.8; y = (y0 + peak * b - tilt * (1 - b)) * (1 - g) + (y1 - tilt * 0.6 * (1 - b)) * g
        P = np.stack([np.sin(ph) * R, y, z0 + np.cos(ph) * R * squash], -1); return self.add(outward(P, (0, y1, z0), not open_), W or dict(chest=0.8, neck=0.2), paint, thick, 0.006, 0.0018, rim, closed=not open_, gain=gain, name=name)

    def fur(self, y0, r, ln, cols, n=30, layers=4, W=None, tilt=0.03, z0=-0.012, squash=0.85, lift=0.034):
        """毛領：幾層鋸齒狀的毛束疊起來。"""
        for i in range(layers):
            c = n * 2 + 1; a = np.linspace(-PI, PI, c); zig = np.where((np.arange(c) + i) % 2, 1.0, 0.62) * (0.9 + 0.2 * np.sin(np.arange(c) * 2.4 + i * 2)) * (1 - 0.12 * i); zig[-1] = zig[0]; v = np.linspace(0, 1, 7)[:, None]; L = ln * zig[None]; y = y0 + 0.012 * i - tilt * (0.5 + 0.5 * np.cos(a))[None]; R = r * (1 - 0.1 * i) + L * (1 - (1 - v) ** 2) * 0.8
            P = np.stack([np.sin(a)[None] * R, y + lift * np.sin(np.clip(v * 2.2, 0, PI / 2)) - L * v ** 2 * 0.85, z0 + np.cos(a)[None] * R * squash], -1)
            def f(c_, o): k = np.clip(0.25 + 0.75 * c_.v + 0.25 * np.sin(c_.s * 900 + np.sin(c_.t * 160) * 1.5) * np.sin(c_.s * 2300), 0, 1)[..., None]; put(o, np.ones_like(c_.s), mix(rgb(cols[0]), rgb(cols[1]), k), 0.9, 0); o['height'] += 0.0008 * k[..., 0]
            self.add(outward(P, (0, y0 - 0.1, z0), True), W or dict(chest=1), f, 0.003, 0.002, 0.0008, closed=True, gain=0.8, fine=2.2, name='fur')

    def mantle(self, paint, e0=58, e1=-6, off=0.02, flare=0.03, points=0, dip=8, open_=0.0, front=4, folds=0, gain=0.85, name='mantle'):
        """披肩：從脖子往外蓋住肩膀的短斗篷。e0／e1：上緣、下緣的仰角（度）；points：下緣幾個尖；front：前後多垂多少度。"""
        from mathutils import Vector
        q = self.parts['SKIN']; w = self.bone_w(q, 'chest', 'spine', 'armU.L', 'armU.R', 'armL.L', 'armL.R', 'neck'); V, F = q['V'], q['F']; t = tree(V, F[(w > 0.5)[F].all(1)]); ph = np.linspace(open_, 2 * PI - open_, 65) if open_ else np.linspace(-PI, PI, 65); v = np.linspace(0, 1, 15)[:, None]; C = V3(0, 1.405, -0.004)
        low = e1 + front * np.cos(ph) ** 2 - (dip * (1 - np.abs(((ph * points / (2 * PI)) % 1) * 2 - 1)) if points else 0); e = np.radians(e0 + (low - e0)[None] * v); D = np.stack([np.sin(ph)[None] * np.cos(e), np.sin(e), np.cos(ph)[None] * np.cos(e)], -1); R = np.array([[0.7 - (t.ray_cast(Vector(C + d * 0.7), Vector(-d), 0.7)[3] or 0.6) for d in r] for r in D])
        R = ndimage.gaussian_filter(R, (1.2, 2.2), mode=('nearest', 'nearest' if open_ else 'wrap')); R += off + flare * v ** 2 + (0.007 * np.cos(ph * folds)[None] * v if folds else 0); P = C + D * R[..., None]
        if not open_: P[:, -1] = P[:, 0]
        a = smooth(0.13, 0.22, np.abs(P[..., 0])) * 0.55; r = P[..., 0] > 0; self.add(outward(P, C, not open_), {'chest': 1 - a, 'armU.R': a * r, 'armU.L': a * ~r}, paint, 0.004, 0.012, 0.0015, closed=not open_, gain=gain, name=name)

    def lapels(self, open_, hem, y0=1.535, y1=1.17, w=0.36, off=0.03):
        """翻領：沿著外套開口往外翻的兩片。"""
        v = np.linspace(0, 1, 20)[:, None]; u = np.linspace(0, 1, 9)[None]; ww = w * (0.5 + 0.75 * v - 0.9 * smooth(0.42, 0.5, v) * 0.45 - 0.75 * v ** 2 * 0.95); ph = open_ + ww * u; P = self.around(self.torso, np.linspace(0, 1, 9), np.broadcast_to(y0 + (y1 - y0) * v, ph.shape), 0.0); R = np.empty(ph.shape)
        for i in range(len(v)): q = self.around(self.torso, ph[i], [y0 + (y1 - y0) * v[i, 0]], lambda a, y: off + 0.007 * np.sin((a - open_) / max(ww[i, 0], 1e-3) * PI), (0, 0.6))[0]; P[i] = q
        P = outward(ndimage.gaussian_filter(P, (1.0, 0.4, 0), mode='nearest'), (0, 1.35, 0)); self.add(P, self.trunk(P[..., 1]), hem, 0.004, 0.006, 0.0014, mirror=True, gain=1.0, name='lapel')

    def cravat(self, col, y=1.525, y1=1.36, ring=0.071):
        """領巾：脖子一圈加上胸前幾層荷葉邊。"""
        self.roll(y + 0.022, ring, 0.019 if ring > 0.065 else 0.014, self.plain(col, 0.8, lo=0.6), tl=0.012, lump=0.5, name='cravat'); n = 3; h = (y - y1) / n
        for i in range(n)[::-1]:
            u = np.linspace(-1, 1, 21); v = np.linspace(0, 1, 9)[:, None]; w = 0.026 + 0.018 * v + 0.006 * i; c = self.spot(0, y - h * i, 0.03); P = np.stack([u * w, c[1] - v * h * 1.45 + 0.012 * np.abs(u) * v, c[2] + 0.004 * (n - i) + 0.012 * v + 0.0075 * np.cos(u * PI * 3.5 + i) * v ** 0.8 - 0.016 * u ** 2], -1); self.add(outward(P, (0, y, 0)), dict(chest=1), self.hem(col, col, 0.006, sides=False, pattern=False, lo=0.6), 0.002, 0.004, 0.001, gain=0.9, fine=1.3, name='cravat')
        self.brooch(self.spot(0, y - 0.004, 0.046), (0, 0.1, 1), 0.015)

    # 畫在布上的圖案
    def crest(self, r=0.04, up=0.13):
        """徽記：圓環、菱形、放射線與兩側的葉片。r：半徑；up：離下緣多高。"""
        def f(c, o):
            x, y = c.s - c.w / 2, c.h - c.t - up; q = np.hypot(x, y); th = np.arctan2(y, x); k = np.abs(x) + np.abs(y) * 0.7; w = r * 0.05; ray = band(np.abs((th / (PI / 4) + 0.5) % 1 - 0.5) * q * PI / 4, 0, w * 0.7) * (q > r * 0.62) * (q < r * 0.9)
            leaf = sum(band(np.abs(np.hypot(np.abs(x) - r * 0.2, y + r * (0.55 + 0.28 * i)) - r * (0.95 + 0.1 * i)), 0, w * 0.8) * (np.abs(x) > r * 0.75) * (y < r * 0.1) * (y > -r * 1.5) for i in range(2)); tip = band(np.abs(x), 0, w * 0.6) * ((y > r * 1.12) * (y < r * 2.2) + (y < -r * 1.12) * (y > -r * 2.2)); gold(c, o, band(np.abs(q - r), 0, w) + band(k, r * 0.42, r * 0.52) + smooth(r * 0.24, r * 0.2, k) + ray + leaf + tip, self.au, 0.0005)
        return f

    def claws(self, c, o):
        x = np.abs(c.s - c.w / 2)
        for i in range(3): gold(c, o, band(np.abs(c.t - c.h * (0.28 + 0.17 * i) - x * 0.55 + 0.25 * (x - 0.03) ** 2 / 0.05), 0, 0.0024 * (1 - x / c.w)) * (x > 0.012) * (x < 0.085 - 0.012 * i) * (c.d > 0.02), self.au, 0.0008)

    def waistcoat(self, col):
        def f(c, o): cloth(c, o, col, 0.7); x = np.abs(c.P[..., 0]) + 9.0 * (c.P[..., 2] < 0); put(o, band(np.abs(x), 0, 0.0012), rgb(col) * 0.3, height=-0.0008); gold(c, o, band(np.abs(c.dt), -1, 0.003), self.au, 0.0006); k = np.abs(((c.s / 0.03) % 1) - 0.5) + np.abs(((c.t / 0.03) % 1) - 0.5); put(o, band(k, 0, 0.09, 0.03) * 0.5, np.minimum(rgb(col) * 1.9, 1))
        return f

    def kimono(self, col, inner):
        """左右交叉的前襟。"""
        def f(c, o):
            cloth(c, o, col, 0.85); X, Y = c.P[..., 0], c.P[..., 1]; fr = c.P[..., 2] > 0; a = X * 1.0 - (Y - 1.28) * 0.42; b = -X - (Y - 1.28) * 0.42; put(o, ((a < 0) & (b < 0) & (Y > 1.28) & fr) * 1.0, rgb(inner), 0.8); m = lambda q, on: (put(o, band(q, 0, 0.022) * fr * on, rgb(inner) * 1.6, 0.75, 0, 0.0008), gold(c, o, (band(q, 0.0, 0.0024) + band(q, 0.02, 0.0225)) * fr * on, self.au, 0.0006)); m(b, (Y > 1.265)); m(a, 1.0)
        return f

    def laced(self, col, inner):
        def f(c, o): cloth(c, o, col, 0.8); x = np.abs(c.P[..., 0]); fr = c.P[..., 2] > 0; put(o, band(x, -1, 0.03) * fr, rgb(inner), 0.8); gold(c, o, (band(x, 0.029, 0.032) + band(np.abs(x - 0.026 * np.abs((c.t / 0.032 % 2) - 1)), 0, 0.0016)) * fr, self.au, 0.0007)
        return f

    # 肩上的裝飾
    def cape_clasps(self): [self.brooch(self.spot(a * 0.95, 1.468, 0.036), (a * 0.8, 0.35, 0.6), 0.024) for a in (1, -1)]

    def spike(self, pts, r, paint, W, squash=1.0, n=12, m=22, power=0.7, up=(0, 0, 1), **k):
        from scipy.interpolate import CubicSpline
        p = np.asarray(pts, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; path = CubicSpline(d, p)(np.linspace(0, d[-1], m)); t = np.linspace(0, 1, m); self.add(outward(sweep(path, r * (1 - t) ** power + 0.0005, n, up=up, squash=squash), path, True), W, paint, 0.001, 0.0006, 0.0005, closed=True, mirror=True, **OPEN, gain=k.pop('gain', 0.85), name=k.pop('name', 'spike'))

    def horns(self):
        def f(c, o): k = np.clip(c.v * 1.1, 0, 1)[..., None]; put(o, np.ones_like(c.s), mix(rgb(0x4a3a2c), rgb(0xe2d2b0), k), 0.45, 0); o['height'] += 0.0012 * np.abs(np.sin(c.t * 260)) * (1 - c.v); gold(c, o, band(c.t, -1, 0.016), self.au, 0.0015)
        ua = unit(self.el - self.sh); O = unit(V3(0.854, 0.52, 0) - ua * (V3(0.854, 0.52, 0) @ ua)); top = self.sh + O * 0.098
        for z, dn, k, r in ((0.026, -0.012, 1.0, 0.026), (-0.034, 0.03, 0.8, 0.022)): b0 = top + ua * dn + V3(0, 0, z); self.spike((b0, b0 + V3(0.05, 0.035, z * 0.35) * k, b0 + V3(0.088, 0.095, z * 0.55) * k, b0 + V3(0.098, 0.17, z * 0.5) * k), r, f, {'armU.R': 0.62, 'chest': 0.38})

    def spikes(self, red):
        for i, (dx, dy, dz, r) in enumerate(((0.25, 0.19, -0.045, 0.062), (0.24, 0.1, -0.02, 0.058), (0.205, 0.02, 0.005, 0.052))):
            def f(c, o, i=i): cloth(c, o, red if i == 1 else 0x2a2434, 0.6); e = np.abs(((c.u * 2) % 1) - 0.5); gold(c, o, band(e, 0.0, 0.03, 0.01) + band(e, 0.39, 0.43, 0.01) + band(e, 0.3, 0.315, 0.01) + smooth(0.8, 0.82, c.v), self.au, 0.0008)
            self.spike(((0.085, 1.535 - 0.012 * i, -0.02), (0.17, 1.572 - 0.028 * i, -0.02), (0.1 + dx * 0.68, 1.56 + dy * 0.5, dz), (0.1 + dx, 1.56 + dy, dz * 1.6)), r, f, {'chest': 0.85, 'armU.R': 0.15}, squash=0.3, up=(0, 0, 1), n=18, power=0.75, gain=0.9)

    # ------------------------------------------------------------ 手臂
    def vambrace(self, paint=None, t0=0.30, t1=0.96, off=0.012, bulge=0.016, metal=True):
        v = lines(0.2, 0.02, (0.003, 0.0095, 0.0118)); P = self.along(self.arm, self.el, self.wr, PHI[::2], t0 + (t1 - t0) * v, lambda a, u: off + bulge * smooth(t0 + 0.25, t0, u) + 0.006 * smooth(t1 - 0.1, t1, u) + 0.006 * np.exp(-(a / 0.2) ** 2) * metal, 1.0, self.out)
        def f(c, o): steel(c, o, *self.steel); self.trim(c, o, 0.0105, c.dt); x = np.abs(c.s - c.w / 2); gold(c, o, band(np.abs(x - 0.024 * np.sin(PI * c.v)), 0, 0.0015) * (c.dt > 0.016), self.au, 0.0006); put(o, band(np.minimum(c.s, c.w - c.s), 0, 0.001), rgb(self.steel[0]) * 0.3)
        self.add(P, {'armL.R': 1}, paint or f, 0.005, 0.01, 0.0018, (0.0105, 0.0022), closed=True, mirror=True, gain=1.1, cover=True, name='vambrace')

    def bracer(self, col=None, laces=True):
        """皮護腕。"""
        def f(c, o):
            q = rgb(col or self.lea); put(o, np.ones_like(c.s), q * (0.75 + 0.5 * np.clip(c.dt / 0.02, 0, 1)[..., None] - 0.2 * c.v[..., None]), 0.55, 0); stitch(c, o, c.dt, 0.006, c.s, 0xc9a26a); gold(c, o, band(c.dt, -0.01, 0.0035), self.au); e = np.minimum(c.s, c.w - c.s)
            for yb in (0.27, 0.73): b = np.abs(c.v - yb) * c.h; put(o, band(b, 0, 0.0075), q * 0.5, 0.5, 0, 0.0012); gold(c, o, band(np.maximum(b, np.abs(np.abs(c.s - c.w / 2) - 0.02)), 0, 0.0085), self.au, 0.0015)
        self.vambrace(f, bulge=0.006, off=0.008, metal=False)

    def handplate(self): wr = self.wr; k1 = self.p['L_Middle1']; v = lines(0.075, 0.011, (0.002, 0.006, 0.0075)); P = self.along(self.hand, wr, k1 + (k1 - wr) * 0.1, np.linspace(-1.15, 1.15, 13), 0.06 + 0.9 * v, lambda a, u: 0.006 + 0.004 * np.cos(a), 1.0, V3(0.85, 0.5, 0), 0.2); self.add(P, {'hand.R': 1}, self.lame(0.006), 0.003, 0.005, 0.0012, (0.006, 0.0014), mirror=True, gain=1.1, name='handplate')

    def elbow(self): P = self.along(self.arm, self.sh, self.wr, np.linspace(-1.2, 1.2, 15), np.linspace(0.42, 0.6, 11), lambda a, u: 0.024 + 0.02 * np.exp(-(a / 0.5) ** 2 - ((u - 0.505) / 0.045) ** 2), 1.0, self.out); self.add(P, {'armU.R': 0.5, 'armL.R': 0.5}, self.lame(), 0.005, 0.008, 0.0018, (0.0085, 0.002), mirror=True, gain=0.9, name='elbow')

    def cuff(self, paint, t0, t1, off, soft=0.6, name='cuff', t_out=0.0, gain=0.9, rim=None): P = self.along(self.arm, self.el, self.wr, PHI[::2], np.linspace(t0, t1, 8), lambda a, u: off + t_out * smooth(t0, t1, u), soft, self.out); self.add(P, {'armL.R': 1}, paint, 0.004, 0.008, 0.0015, rim, closed=True, mirror=True, gain=gain, name=name)

    def bell(self, paint, t0=0.15, t1=1.02, r1=0.085, droop=0.09, folds=5, amp=0.012, gain=0.85, lining=None, off=0.012):
        """寬袖：前臂往外張開，下緣往下垂。"""
        el, wr = self.el, self.wr; ax = unit(wr - el); L = np.linalg.norm(wr - el); a = np.linspace(-PI, PI, 33); v = np.linspace(0, 1, 18)[:, None]; base = self.along(self.arm, el, wr, a, [t0], off, 0.8, self.out)[0]; c0 = el + ax * L * t0; d0 = base - c0; r0 = np.linalg.norm(d0, axis=1); d = d0 / r0[:, None]; under = 0.5 - 0.5 * np.cos(a)
        w = folds * a[None] / 2 + 0.4 * np.sin(a * 2 + v * 1.4); R = r0 + (r1 - r0) * v ** 1.5 + amp * (np.abs(np.cos(w)) ** 0.8 - 0.5) * smooth(0.1, 0.9, v) + droop * under * v ** 2.2; P = c0 + ax * (L * (t1 - t0) * v)[..., None] + d[None] * R[..., None]; P[:, -1] = P[:, 0]
        self.add(outward(P, c0 + ax * (L * (t1 - t0) * v), True), {'armL.R': 1}, paint, 0.003, 0.02, 0.0015, closed=True, mirror=True, gain=gain, name='bell')

    def pauldron(self, layers=((0.075, 0.15, 0.071, 0.078, 1.35), (0.035, 0.105, 0.079, 0.088, 1.5), (-0.052, 0.062, 0.018, 0.099, 1.7)), size=1.0, paint=None, cap=None, W=((1.0, 0.0), (0.85, 0.15), (0.62, 0.38)), sides=None, rim=(0.0085, 0.0024), lift=0.0):
        """肩甲：由下往上疊的弧片，最上面一片包住肩頭。layers：(起點, 終點, 起點半徑, 終點半徑, 半角)。"""
        sh = self.sh; ua = unit(self.el - sh); O = unit(V3(0.854, 0.52, 0) - ua * (V3(0.854, 0.52, 0) @ ua)); F0 = np.cross(ua, O); lame = paint or self.lame(); n = len(layers)
        def top(c, o): lame(c, o); x = np.abs(c.s - c.w / 2); gold(c, o, band(np.abs(x - 0.012 - 0.05 * c.v), 0, 0.0017) * (c.d > 0.014), self.au, 0.0006)
        for i, (l0, l1, r0, r1, hw) in enumerate(layers):
            l0, l1, r0, r1 = (x * size for x in (l0, l1, r0, r1)); last = i == n - 1; L2 = l1 - l0; v = lines(L2 * 1.25, 0.0115, (0.003, 0.0085, 0.0105)); a = np.linspace(-hw, hw, 27); q = np.abs(a) / hw; prof = r0 + (r1 - r0) * (np.sin(v * PI / 2) ** (0.62 if last else 1)); l = l0 + L2 * v[:, None] * (1 - 0.16 * q ** 2) + (0.012 * (1 - q) ** 2 * v[:, None])
            R = prof[:, None] * (1 + 0.05 * np.exp(-(a / 0.14) ** 2)); P = sh + V3(0.004, 0.006 + lift, -0.002) + ua * l[..., None] + (O * np.cos(a)[None, :, None] + F0 * np.sin(a)[None, :, None] * (1.12 if last else 1.08)) * R[..., None]; w = W[min(i, len(W) - 1) if n > 1 else -1]; self.add(outward(P, sh), {'armU.R': w[0], 'chest': w[1]}, (cap or top) if last else lame, 0.005, 0.012, 0.002, rim, mirror=True, gain=1.15, name='pauldron')

    def puff(self, paint, t1=0.42, r=0.075, folds=9, amp=0.006, gain=0.8):
        """蓬起來的上臂袖。"""
        sh, el = self.sh, self.el; ua = unit(el - sh); L = np.linalg.norm(el - sh); a = np.linspace(-PI, PI, 33); v = np.linspace(0, 1, 16)[:, None]; O = unit(V3(0.854, 0.52, 0) - ua * (V3(0.854, 0.52, 0) @ ua)); F0 = np.cross(ua, O); R = r * (0.62 + 0.42 * np.sin(np.clip(v * 1.15 + 0.12, 0, 1) * PI) ** 0.7) + amp * (np.abs(np.cos(folds * a / 2 + 0.3 * np.sin(a * 2))) - 0.5) * np.sin(v * PI); c = sh + ua * ((-0.06 + (t1 * L + 0.06) * v))[..., None]
        P = c + (O * np.cos(a)[None, :, None] + F0 * np.sin(a)[None, :, None]) * R[..., None]; P[:, -1] = P[:, 0]; self.add(outward(P, c[:, 0], True), {'armU.R': 0.8, 'chest': 0.2}, paint, 0.003, 0.004, 0.0015, closed=True, mirror=True, gain=gain, name='puff')

    # ------------------------------------------------------------ 腿
    def lt(self, y): return (self.hip[1] - np.asarray(y)) / (self.hip[1] - self.kn[1])

    def kt(self, y): return (self.kn[1] - np.asarray(y)) / (self.kn[1] - self.an[1])

    def garter(self, y=0.786, hw=0.014, off=0.004, col=None):
        if self.female: t, off = self.leg, off + 0.006
        else: t = tree(*part(self.parts['Bottoms'], self.names, ('legU.R', 'legL.R')))
        P = self.along(t, self.hip, self.kn, PHI[::2], self.lt(np.linspace(y + hw, y - hw, 4)), off, 0.8); self.add(P, {'legU.R': 1}, self.strap(col), 0.004, 0.006, 0.001, closed=True, mirror=True, gain=0.8)

    def cuisse(self, y0=0.9, y1=0.665, off=0.016):
        """大腿甲。"""
        v = lines(y0 - y1, 0.024, (0.003, 0.0095, 0.0118)); P = self.along(self.leg, self.hip, self.kn, np.linspace(-1.7, 1.7, 23), self.lt(y0 + (y1 - y0) * v), lambda a, u: off + 0.008 * np.exp(-(a / 0.2) ** 2), 1.2); self.add(P, {'legU.R': 1}, self.lame(0.0095), 0.005, 0.01, 0.002, (0.0095, 0.0022), mirror=True, name='cuisse')

    def greave(self, y0=0.565, y1=0.165):
        kt = self.kt; v = lines(y0 - y1, 0.03, (0.003, 0.0105, 0.013)); P = self.along(self.leg, self.kn, self.an, PHI[::2], kt(y0 + (y1 - y0) * v), lambda a, u: 0.0135 + 0.011 * np.exp(-(a / 0.18) ** 2) + 0.012 * smooth(0.14, 0.0, u - kt(y0)) + 0.007 * smooth(kt(y1 + 0.065), kt(y1), u), (1.4, 0.8))
        def f(c, o):
            steel(c, o, *self.steel); self.trim(c, o, 0.0115, c.dt); x = np.abs(c.s - c.w / 2); gold(c, o, band(np.abs(x - 0.038 + 0.022 * c.v + 0.012 * smooth(0.25, 0.0, c.v)), 0, 0.0015) * (c.dt > 0.018), self.au, 0.0006); e = np.minimum(c.s, c.w - c.s); put(o, band(np.abs(e - 0.05), 0, 0.0011) * (c.dt > 0.014), rgb(self.steel[0]) * 0.3, height=-0.0008)
            for yb in (0.3, 0.68): b = np.abs(c.v - yb) * c.h; put(o, band(b, 0, 0.0085) * (e < 0.045), rgb(self.lea) * (0.8 + 0.4 * smooth(0.0085, 0.004, b)[..., None]), 0.55, 0.0, 0.0012); gold(c, o, band(np.maximum(b, np.abs(e - 0.05)), 0, 0.0095), self.au, 0.0015)
        self.add(P, {'legL.R': 1}, f, 0.006, 0.012, 0.002, (0.0115, 0.0024), closed=True, mirror=True, cover=True, name='greave')

    def knee(self):
        hip, an = self.hip, self.an; ph = np.linspace(-1.35, 1.35, 21); v = lines(0.15, 0.013, (0.003, 0.0085, 0.0105)); q = np.abs(ph) / 1.35; yy = 0.688 - 0.035 * q ** 2 + (-0.135 + 0.06 * q ** 2) * v[:, None]; k = self.kn[1] - 0.612
        P = self.along(self.leg, hip, an, ph, (hip[1] - yy - k) / (hip[1] - an[1]), lambda a, u: 0.026 + 0.024 * np.exp(-(a / 0.55) ** 2 - ((hip[1] - u * (hip[1] - an[1]) - 0.618 - k) / 0.045) ** 2), 1.2); self.add(P, {'legU.R': 0.45, 'legL.R': 0.55}, self.lame(), 0.006, 0.012, 0.002, (0.0085, 0.0022), mirror=True, name='knee')

    def boot(self, y0=0.225, col=0x3a2c26, off=0.014, top=None, paint=None, fine=0.5, cover=True):
        """靴筒：y0 上緣。top：上緣反摺或鑲邊的畫法由 paint 決定。"""
        kn, an = self.kn, self.an; n = 13 if y0 < 0.3 else 22; e = an + V3(0, -0.06, 0); t = lambda y: (kn[1] - np.asarray(y)) / (kn[1] - e[1]); hi = y0 > self.kn[1] - 0.02; a0 = self.hip if hi else kn; T = (lambda y: (a0[1] - np.asarray(y)) / (a0[1] - e[1])) if hi else t; lo = an[1] - 0.043
        P = self.along(self.leg, a0, e, PHI[::2], T(np.linspace(y0, lo, n)), lambda a, u: off + 0.0032 * np.sin((a0[1] - u * (a0[1] - e[1])) * 170 + np.cos(a) * 1.2) * smooth(T(0.32), T(0.2), u) + 0.006 * smooth(T(lo + 0.02), 1.0, u) + 0.004 * smooth(T(y0 - 0.05), T(y0), u) * (y0 > 0.3) - (0.008 * smooth(T(0.165), T(0.18), u) if y0 < 0.3 else 0), 1.0)
        y = P[..., 1]; u = smooth(self.kn[1] + 0.05, self.kn[1] - 0.05, y); f = smooth(0.24, 0.1, y) * 0.65; self.add(P, {'legU.R': 1 - u, 'legL.R': u * (1 - f), 'foot.R': u * f}, paint or (lambda c, o: cloth(c, o, col, 0.9, 0.55)), 0.004, 0.006, 0.002, closed=True, mirror=True, gain=0.8, fine=fine, cover=cover, name='boot')

    def boot_paint(self, col, cuff=0.03, laces=False, lace_col=0xc9a26a):
        def f(c, o):
            cloth(c, o, col, 0.8, 0.5); put(o, band(c.t, -1, cuff), rgb(col) * 0.6, 0.55, 0, 0.001); gold(c, o, band(c.t, cuff - 0.002, cuff + 0.002) + band(c.t, -1, 0.003), self.au, 0.0008); x = np.abs(c.s - c.w / 2)
            if laces: g = c.t / 0.03; m = (c.t > cuff + 0.015) * (c.v < 0.86); put(o, band(np.abs(x - 0.017 * np.abs((g % 2) - 1)), 0, 0.0018) * m, rgb(lace_col), 0.7, 0, 0.001); gold(c, o, smooth(0.0034, 0.0024, np.hypot(x - 0.02, ((g % 1) - 0.5) * 0.03)) * m, self.au, 0.001)
        return f

    def sabaton(self):
        an, p = self.an, self.p; dy = p['L_ToeBase'][1] - 0.047; h0, t0 = V3(an[0], 0.045 + dy, an[2] + 0.02), V3(p['L_ToeBase_end'][0] + 0.004, 0.028 + dy * 0.6, 0.178); U = V3(0, 1, 0.12)
        for a0, a1, o0 in ((0.50, 0.96, 0.006), (0.30, 0.56, 0.0105), (0.08, 0.36, 0.015)):
            ph = np.linspace(-1.2, 1.2, 15); q = np.abs(ph) / 1.2; v = lines((a1 - a0) * 0.19, 0.01, (0.002, 0.006, 0.0075)); P = self.along(self.foot, h0, t0, ph, a0 + (a1 - a0) * v[:, None] * (1 - 0.18 * q ** 2), lambda a, u: o0 + 0.004 * np.exp(-(a / 0.2) ** 2), 1.0, U, 0.25); self.add(outward(P, h0), {'foot.R': 1}, self.lame(0.006), 0.003, 0.005, 0.0014, (0.006, 0.0016), mirror=True, gain=0.9, fine=0.55, name='sabaton')
