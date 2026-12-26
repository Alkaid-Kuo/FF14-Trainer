"""羽毛：一根一張弧面卡片，輪廓、羽枝、裂口都畫在貼圖上（鏤空），邊緣才會又細又利。所有羽毛共用一張貼圖。"""
import numpy as np
from scipy import ndimage
import bake
from bake import srgb
from sculpt import rgb, mix, smooth, noise, fbm, ramp, catmull, v3

SIZE = 1024
# 種類：(貼圖左上角 x, y, 寬, 高)；長度方向是直的，上面是根部
SLOT = dict(scythe=(0, 0, 176, 1024), prime=(176, 0, 144, 1024), second=(320, 0, 144, 620), second2=(464, 0, 144, 620), cover=(320, 620, 144, 404), cover2=(464, 620, 144, 404), lesser=(608, 0, 128, 256), down=(608, 256, 128, 512), crest=(736, 0, 144, 1024), tress=(880, 0, 144, 1024), down2=(608, 768, 128, 256))

# 迦樓羅的頭羽另外用：框臉的大絨羽、貼著皮膚長的短絨、灰綠長羽、羽冠與頸後的羽片（接在共用那張的下面）
HEAD_SLOT = {**SLOT, 'fluff': (0, 1024, 256, 512), 'fluff2': (256, 1024, 256, 512), 'fur': (512, 1024, 128, 256), 'fur2': (640, 1024, 128, 256), 'sail': (768, 1024, 256, 512), 'quill': (512, 1280, 128, 256), 'brown': (640, 1280, 128, 256), 'plate': (608, 768, 128, 256)}
SOFT = {'fluff': (0xa39a91, 0xc9c4bd, 0xe4e4e1, 0xf3f6f7), 'fur': (0x8f8176, 0xb7ada4, 0xdcd9d5, 0xf3f5f6), 'sail': (0x8f9a86, 0x9dab92, 0x8ba287, 0x6f917c), 'quill': (0xdfe2d0, 0xdde2c0, 0xccd6a8, 0xb9c897), 'brown': (0x2c231b, 0x5a4837, 0x7d6852, 0x9a8870)}


def draw(kind, w, h, seed, stops=None):
    """畫一根羽毛 → (線性 RGB, alpha, 高度, 自發光, 粗糙度)。u：-1～1 橫向（正的是前緣），v：0～1 由根到尖。"""
    kind = kind.rstrip('0123456789') if kind.startswith(('tress', 'fluff', 'fur')) else kind; r = np.random.RandomState(seed); v, u = np.meshgrid((np.arange(h) + 0.5) / h, (np.arange(w) + 0.5) / w * 2 - 1, indexing='ij'); a = np.abs(u); asp = h / w; P = lambda k, s: np.column_stack([(v * k * asp).ravel(), (u * s).ravel(), np.full(v.size, seed * 7.7)]); N = lambda k, s: noise(P(k, s)).reshape(v.shape)
    tip = lambda p, q=1.0: np.maximum(1 - np.clip((v - q * 0.35) / (1 - q * 0.35), 0, 1) ** p, 0) ** 0.62; root = smooth(-0.03, 0.12, v) * 0.62 + 0.38 * smooth(0.0, 0.3, v)
    if kind == 'scythe': up, dn = 0.62 * root * tip(1.7) ** 1.25, 0.96 * root * tip(1.35) ** 1.3
    elif kind == 'prime': up, dn = 0.6 * root * tip(2.2), 0.95 * root * tip(1.9)
    elif kind.startswith('second'): up, dn = 0.88 * root * tip(3.0), 0.94 * root * tip(2.6)
    elif kind.startswith('cover'): up, dn = 0.94 * (0.5 + 0.5 * root) * tip(2.6), 0.94 * (0.5 + 0.5 * root) * tip(2.6)
    elif kind == 'lesser': up, dn = 0.95 * tip(2.2), 0.95 * tip(2.2)
    elif kind == 'crest': up, dn = (0.72 * smooth(-0.05, 0.3, v) * tip(1.25) ** 1.1,) * 2
    elif kind == 'fluff': up, dn = 0.95 * (0.3 + 0.7 * smooth(-0.05, 0.38, v)) * tip(1.9), 0.95 * (0.3 + 0.7 * smooth(-0.05, 0.38, v)) * tip(1.9)
    elif kind == 'sail': up, dn = 0.42 * smooth(-0.1, 0.15, v) * tip(1.8), 0.98 * (0.35 + 0.65 * smooth(-0.05, 0.3, v)) * tip(1.4)
    elif kind in ('quill', 'brown'): up, dn = (0.94 * (0.45 + 0.55 * smooth(-0.05, 0.35, v)) * tip(1.5),) * 2
    elif kind == 'plate': up, dn = 0.8 * (0.5 + 0.5 * smooth(-0.05, 0.4, v)) * tip(1.35), 0.95 * (0.5 + 0.5 * smooth(-0.05, 0.4, v)) * tip(1.6)
    elif kind == 'tress': up, dn = (0.9 * (0.55 + 0.45 * smooth(0, 0.25, v)) * tip(1.5),) * 2
    else: up, dn = (0.92 * (0.45 + 0.55 * smooth(0, 0.3, v)) * tip(1.8),) * 2
    lim = np.where(u > 0, up, dn); k = a / np.maximum(lim, 1e-4); lean = v * asp * 2 - a * (1.1 if kind != 'tress' else 0.0)   # 羽枝往尖端斜
    nb = dict(lesser=16, cover=22, cover2=22, down=20, down2=14).get(kind, 34); jag = noise(np.column_stack([(lean * nb * 0.18).ravel(), np.where(u > 0, 3.0, 9.0).ravel(), np.full(v.size, seed * 3.1)])).reshape(v.shape); fluffy = kind.startswith('down') or kind == 'tress'
    if kind in SOFT: comb = noise(np.column_stack([(lean * 9).ravel(), np.where(u > 0, 3.0, 9.0).ravel(), np.full(v.size, seed * 3.1)])).reshape(v.shape); jag = 0.7 * comb + 0.75 * noise(np.column_stack([(lean * 26).ravel(), np.where(u > 0, 5.0, 11.0).ravel(), np.full(v.size, seed * 3.7)])).reshape(v.shape); fluffy = True
    cut = 1 - (0.05 if not fluffy else 0.3 if kind in ('fluff', 'sail') else 0.16) * (jag + 0.6) * smooth(0.05, 0.3, v)
    for _ in range(dict(scythe=3, prime=4, second=3, second2=4, crest=7, tress=0, lesser=0, plate=1).get(kind, 2)):   # 羽片裂口
        at, sd, dp = r.uniform(0.3, 0.92), r.choice([-1, 1]), r.uniform(0.18, 0.5); line = np.abs(v - (at + 0.5 * a / asp * lim) - 0.0); cut = np.where((np.sign(u) == sd) & (k > 1 - dp), np.minimum(cut, 1 - dp + smooth(0.0, 0.012 + 0.012 * (1 - k), line) * dp), cut)
    if kind == 'tress': cut = np.ones_like(v); lim = 0.94 * smooth(-0.1, 0.22, v) * (1 - 0.55 * v ** 2.2); k = a / np.maximum(lim, 1e-4); ends = 1 - 0.3 * a - 0.42 * np.abs(noise(np.column_stack([(u * 7 + 0.5 * v).ravel(), np.full(v.size, seed * 2.3), np.zeros(v.size)]))).reshape(v.shape); lim = np.where(v < ends, lim, 0)   # 髮束：尾端一縷一縷長短不齊
    al = smooth(1.0, 0.94, k / np.maximum(cut, 0.1)) * (lim > 0.012); barb = noise(np.column_stack([(lean * nb).ravel(), (u * 1.5).ravel(), np.full(v.size, seed * 1.7)])).reshape(v.shape); barb2 = noise(np.column_stack([(lean * nb * 2.6).ravel(), (u * 2).ravel(), np.full(v.size, seed * 4.7)])).reshape(v.shape)
    if kind == 'tress': barb = noise(np.column_stack([(u * 9 + 0.6 * np.sin(v * 5 + seed)).ravel(), (v * 3).ravel(), np.full(v.size, seed * 1.7)])).reshape(v.shape); barb2 = noise(np.column_stack([(u * 24 + 1.2 * np.sin(v * 5 + seed)).ravel(), (v * 5).ravel(), np.full(v.size, seed * 4.7)])).reshape(v.shape)
    if kind == 'fur':   # 短絨：一撮往尖端分岔的細毛
        lim = 0.96 * smooth(-0.12, 0.4, v) * (1 - 0.35 * v); k = a / np.maximum(lim, 1e-4); st = noise(np.column_stack([(u * 6 + 0.3 * v).ravel(), np.full(v.size, seed * 2.3), np.zeros(v.size)])).reshape(v.shape); al = smooth(1.0, 0.9, k) * (v < 0.98 - 0.4 * a ** 1.5 - 0.34 * np.abs(st)); barb = noise(np.column_stack([(u * (13 - 3 * v)).ravel(), (v * 2.5).ravel(), np.full(v.size, seed * 1.7)])).reshape(v.shape); barb2 = noise(np.column_stack([(u * 30).ravel(), (v * 4).ravel(), np.full(v.size, seed * 4.7)])).reshape(v.shape)
    q = smooth(0.055 * (1.15 - v), 0.02 * (1.15 - v), a) * (kind not in ('tress', 'fur')) * (not fluffy or 0.4); edge = smooth(0.72, 1.0, k); t = v + 0.1 * barb + 0.05 * edge; f = lambda *c: ramp(np.clip(t, 0, 1).ravel(), *c).reshape(h, w, 3)
    if kind in SOFT: t = 0.72 * v + (0.3 * k if kind != 'fur' else 0.0) + 0.14 * barb + 0.02; c = f(*SOFT[kind]); c = mix(c, rgb(0xe6f2e2), (smooth(0.0, 0.3, u) * 0.55 * (kind == 'sail'))[..., None])
    elif kind in ('scythe', 'prime'): c = f(0x3e3c1c, 0x6f8450, 0x8fc09a, 0xc2ecd2, 0xeafff2); c = mix(c, rgb(0x0c1c18), (smooth(0.5, 0.86, k) * (u > 0) * (0.95 if kind == 'scythe' else 0.55))[..., None])
    elif kind.startswith('second'): c = f(0x2e230e, 0x5c4a1c, 0x8c9450, 0xc4e2b0, 0xeefff0); c = mix(c, c * 0.45, (smooth(0.8, 0.98, k) * smooth(0.75, 0.4, v) * 0.7)[..., None])
    elif kind.startswith('cover'): c = f(0x211808, 0x5a4618, 0x957c34, 0xc8b45c) * (0.72 + 0.5 * (1 - k)[..., None] * 0.6); c = mix(c, rgb(0x140f06), (smooth(0.82, 0.98, k) * 0.8)[..., None])
    elif kind == 'lesser': c = f(0x2a200c, 0x6e5a24, 0xb09a4c, 0xd8cc84); c = mix(c, rgb(0x161006), (smooth(0.78, 0.98, k) * 0.85)[..., None])
    elif kind == 'crest': c = f(0xb9c6b4, 0xd2dfcc, 0xb4d4b4, 0x7fb892, 0x4f9a70)
    elif kind == 'plate': c = f(0x3f4442, 0x7e8580, 0xb9bfb9, 0xe2e6e1, 0xf6f8f6); c = mix(c, c * 0.42, (smooth(0.8, 1.0, k) * 0.75)[..., None]); barb, barb2 = 0.35 * barb, 0.4 * barb2      # 貼身的羽甲片：根部壓在上一片底下所以暗，往尖端亮，邊緣乾淨
    elif kind == 'down2': c = f(0xb4c0ae, 0xb0c4a4, 0x94b488, 0x5e8f62)
    else: c = f(0x66736a, 0x98a698, 0xb6c2b2, 0xc6d0c0) if kind == 'down' else f(*(stops or (0x718076, 0x9aa89e, 0xb8c4ba, 0xb0c2b2, 0x86ac8e)))
    if kind in SOFT and kind != 'fur': wisp = noise(np.column_stack([(lean * 70).ravel(), (u * 2.5).ravel(), np.full(v.size, seed * 6.1)])).reshape(v.shape); barb, barb2 = 0.3 * barb + 0.25 * noise(np.column_stack([(lean * 6).ravel(), (u * 1.2).ravel(), np.full(v.size, seed * 8.3)])).reshape(v.shape), 0.55 * wisp     # 絨羽的羽枝要細、要淡，不然像蕨葉
    c = c * (1 + 0.32 * barb + 0.22 * barb2 - 0.16 * smooth(0.3, 0.0, a) * (1 - q))[..., None]; c = mix(c, mix(rgb(0xe8dca8), rgb(0xfaffea), v[..., None]), (q * (0.75 if kind not in SOFT else 0.35))[..., None]); hgt = 0.0035 * barb + 0.002 * barb2 + 0.008 * q
    return np.clip(c, 0, 1), al, hgt, c * (0.03 if kind in ('scythe', 'prime', 'crest') else 0.008), 0.5 - 0.1 * barb + 0.2 * fluffy


class Plume:
    def __init__(self, bones, slot=SLOT, size=(SIZE, SIZE), stops=None): self.names = [b[0] for b in bones]; self.out = []; self.slot, self.size, self.stops = slot, size, stops   # stops：髮束由根到尖的顏色

    def add(self, kind, pts, w, n, W, side=True, rows=8, cup=0.25, twist=0.0, flip=False):
        """pts：羽軸的控制點；w：半寬；n：正面朝向；W：{骨頭: 權重}；cup：兩側往後彎多少；flip：左右翻（前緣換邊）。"""
        c = catmull(pts, rows - 1); tg = np.gradient(c, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True); n = v3(n) * np.ones((rows, 1)); n = n - (n * tg).sum(1, keepdims=True) * tg; n /= np.linalg.norm(n, axis=1, keepdims=True); a = np.cross(tg, n) * (-1 if flip else 1)
        us = np.array([-1, -0.45, 0, 0.45, 1]) if rows > 5 else np.array([-1, 0, 1]); V = c[:, None] + a[:, None] * (us * w)[None, :, None] - n[:, None] * (us ** 2 * w * cup)[None, :, None]; N = n[:, None] + a[:, None] * (us * 0.55)[None, :, None]; N = N / np.linalg.norm(N, axis=2, keepdims=True); N = np.broadcast_to(N, V.shape)
        m = len(us); i = np.arange(rows * m).reshape(rows, m); p, q, r_, s = i[:-1, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, 1:].ravel(), i[1:, :-1].ravel(); F = np.concatenate([np.column_stack([p, s, r_]), np.column_stack([p, r_, q])]); x, y, sw, sh = self.slot[kind]; V, N = V.reshape(-1, 3), N.reshape(-1, 3)
        if (np.cross(V[F[0, 1]] - V[F[0, 0]], V[F[0, 2]] - V[F[0, 0]]) @ N[F[0, 0]]) < 0: F = F[:, ::-1]
        uv = np.stack(np.meshgrid((us + 1) / 2, np.linspace(0, 1, rows)), -1).reshape(-1, 2); uv = np.column_stack([(x + 0.5 + uv[:, 0] * (sw - 1)) / self.size[0], 1 - (y + 0.5 + uv[:, 1] * (sh - 1)) / self.size[1]])
        for sx in ((1, -1) if side else (1,)):
            M = np.array([sx, 1, 1]); K = np.zeros((len(V), len(self.names)))
            for b, k in W.items(): K[:, self.names.index(b if b in self.names else b + ('.R' if sx > 0 else '.L'))] += k
            self.out.append((V * M, N * M, uv, F if sx > 0 else F[:, ::-1], K))

    def prim(self, name):
        W, H = self.size
        col, al, nrm, emi, orm = np.zeros((H, W, 3)) + 0.3, np.zeros((H, W)), np.zeros((H, W, 3)) + (0.5, 0.5, 1), np.zeros((H, W, 3)), np.ones((H, W, 3)) * (1, 0.55, 0)
        for i, (k, (x, y, w, h)) in enumerate(self.slot.items()):
            s = (slice(y, y + h), slice(x, x + w)); c, a, hg, e, r = draw(k, w - 6, h - 6, i + 1, self.stops); pad = lambda z: np.pad(z, ((3, 3), (3, 3)) + ((0, 0),) * (z.ndim - 2), mode='edge'); c, a, hg, e, r = map(pad, (c, a, hg, e, r)); a[:1] = a[-1:] = 0; j = ndimage.distance_transform_edt(a < 0.5, return_distances=False, return_indices=True)
            col[s] = np.where((a < 0.5)[..., None], c[j[0], j[1]], c); al[s] = a; emi[s] = e; orm[s][..., 1] = r; gy, gx = np.gradient(hg * 260); q = np.dstack([-gx, gy, np.ones_like(gx)]); nrm[s] = q / np.linalg.norm(q, axis=2, keepdims=True) * 0.5 + 0.5
        n = np.cumsum([0] + [len(o[0]) for o in self.out]); J, Q = bake.top4(np.vstack([o[4] for o in self.out]) + 1e-9); cat = lambda i: np.vstack([o[i] for o in self.out]); F = np.vstack([o[3] + k for o, k in zip(self.out, n)]); print('  plume', len(self.out), 'cards', len(F), 'tris')
        return dict(name=name, pos=cat(0).astype(np.float32), nrm=cat(1).astype(np.float32), uv=cat(2), idx=F, joints=J, weights=Q, mat=dict(alphaMode='MASK', doubleSided=True), tex=dict(col=bake.webp(np.dstack([srgb(col), al]), 88, max(W, H)), nrm=bake.webp(nrm, 84, max(W, H)), orm=bake.webp(orm, 78, 512), emi=bake.webp(srgb(emi), 78, 256)))
