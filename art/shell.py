"""硬邊甲片：直接用控制點拉出曲面片（有折線、厚度、倒角），不經過距離場，邊角才會利。
sheet() 做一片、Kit 收集很多片、Kit.part() 交給 bake.finish。座標與 sculpt 相同：+x 右、+y 上、+z 正面。"""
import numpy as np
from sculpt import F, v3, smooth, normals, curvature

ex = lambda x: np.exp(-x * x)
pos = lambda x: np.maximum(x, 0)


def spline(P, m, breaks=()):
    """沿第 0 軸把控制點 (k, …) 內插成 m+1 個樣本。breaks：在這些控制點折一下（兩側各自平滑）；全部折就是直線段。回傳 (樣本, 每個樣本的控制點座標 0～k-1)。"""
    P = np.asarray(P, np.float64); k = len(P); cut = sorted({0, k - 1, *[b % k for b in breaks]})
    u = np.linspace(0, k - 1, m + 1); i = np.round(u * 0).astype(int); out = np.empty((m + 1,) + P.shape[1:])
    for b in cut[1:-1]: u[np.argmin(np.abs(u - b))] = b      # 折線一定要有一排頂點
    for a, b in zip(cut, cut[1:]):
        s = (u >= a) & (u <= b); q = P[a:b + 1]; n = b - a
        if n == 1: t = (u[s] - a).reshape((-1,) + (1,) * (P.ndim - 1)); out[s] = q[0] + (q[1] - q[0]) * t; continue
        e = np.concatenate([[2 * q[0] - q[1]], q, [2 * q[-1] - q[-2]]]); i = np.minimum((u[s] - a).astype(int), n - 1); t = (u[s] - a - i).reshape((-1,) + (1,) * (P.ndim - 1))
        A, B, C, D = e[i], e[i + 1], e[i + 2], e[i + 3]; out[s] = 0.5 * (2 * B + (C - A) * t + (2 * A - 5 * B + 4 * C - D) * t * t + (3 * B - A - 3 * C + D) * t ** 3)
    return out, u


def sheet(rows, th=0.05, step=0.03, cr=(), cc=(), out=None, disp=None, bevel=0.35, close=False):
    """一片甲。rows：控制點 [列][行] = (x, y, z)，每列點數相同；同一列全部寫同一點就收成尖角。
    cr／cc：哪幾列／哪幾行是折線（硬稜）；close：每一列頭尾相接（護臂、領圈這種整圈的），此時首尾不必重複。
    th：厚度（往背面長）；out：大概的正面方向，用來決定哪一面朝外；bevel：邊緣倒角佔厚度的比例。
    disp(r, c, P)：正面往外推多少，r、c 是控制點座標（0～列數-1、0～行數-1），用來加溝槽與稜線。
    回傳 dict(V, F, T, r, c)：T 是離邊的距離（0 在邊上、離邊 0.25 以上為 1），背面的 T = -1。"""
    R = np.asarray(rows, np.float64); nr, nc = R.shape[:2]
    if close: R = np.concatenate([R, R[:, :1]], 1); nc += 1
    L0 = np.linalg.norm(np.diff(R, axis=0), axis=2).sum(0).max(); L1 = np.linalg.norm(np.diff(R, axis=1), axis=2).sum(1).max(); m, n = max(6, int(L0 / step)), max(6, int(L1 / step))
    if close:      # 整圈：前後多接三點再切掉，接縫才平滑
        k = nc - 1; W = np.concatenate([R[:, k - 3:k], R[:, :k], R[:, :4]], 1); cb = [c + 3 for c in cc] + [c % k + 3 + k for c in cc if c % k == 0]; full, u = spline(W.swapaxes(0, 1), int(n * (k + 6) / k), cb); s = (u >= 3 - 1e-6) & (u <= 3 + k + 1e-6); full, uc = full[s], u[s] - 3; full[-1] = full[0]; G = full.swapaxes(0, 1)
    else: full, uc = spline(R.swapaxes(0, 1), n, cc); G = full.swapaxes(0, 1)
    G, ur = spline(G, m, cr); m, n = G.shape[0] - 1, G.shape[1] - 1; du, dv = np.gradient(G, axis=0), np.gradient(G, axis=1)
    if close: dv[:, 0] = dv[:, -1] = (G[:, 1] - G[:, -2]) / 2
    N = np.cross(dv, du); ln = np.linalg.norm(N, axis=2, keepdims=True); bad = ln[..., 0] < 1e-9
    N = np.where(ln > 1e-9, N / np.maximum(ln, 1e-9), 0)
    if bad.any():      # 收成一點的地方沒有法線：借最近一排的
        from scipy import ndimage
        ix = ndimage.distance_transform_edt(bad, return_distances=False, return_indices=True); N = N[ix[0], ix[1]]
    if out is not None:
        o = v3(out); o = np.broadcast_to(o, G.shape) if o.shape == (3,) else o
        if (N * o).sum(2).mean() < 0: N = -N
    d0 = np.cumsum(np.r_[np.zeros((1, n + 1)), np.linalg.norm(np.diff(G, axis=0), axis=2)], 0); d1 = np.cumsum(np.c_[np.zeros((m + 1, 1)), np.linalg.norm(np.diff(G, axis=1), axis=2)], 1)
    d = np.minimum(d0, d0[-1:] - d0)
    if not close: d = np.minimum(d, np.minimum(d1, d1[:, -1:] - d1))
    rr, cc_ = np.meshgrid(ur, uc, indexing='ij'); h = -th * bevel * (1 - np.clip(d / (th * 0.8), 0, 1)) ** 2
    if disp is not None: h = h + disp(rr, cc_, G) * smooth(0, th * 0.6, d)
    top, bot = G + N * h[..., None], G - N * (th * np.clip(0.45 + d / 0.12, 0, 1))[..., None]
    q = (m + 1) * (n + 1); I = np.arange(q).reshape(m + 1, n + 1); a, b, c, e = I[:-1, :-1].ravel(), I[1:, :-1].ravel(), I[1:, 1:].ravel(), I[:-1, 1:].ravel(); f = np.vstack([np.c_[a, b, c], np.c_[a, c, e]]); fs = [f, f[:, ::-1] + q]
    ring = [I[0, :], I[-1, ::-1]] if close else [np.r_[I[0, :], I[1:, -1], I[-1, -2::-1], I[-2:0:-1, 0], I[0, 0]]]
    for r in ring: x, y = r[:-1], r[1:]; fs += [np.c_[x, y, y + q], np.c_[x, y + q, x + q]]
    V = np.vstack([top.reshape(-1, 3), bot.reshape(-1, 3)]); Fc = np.vstack(fs)
    if ((np.cross(V[f[:, 1]] - V[f[:, 0]], V[f[:, 2]] - V[f[:, 0]])) * N.reshape(-1, 3)[f[:, 0]]).sum() < 0: Fc = Fc[:, ::-1]
    # 收成一點、整圈接縫的重複頂點併起來
    from scipy.spatial import cKDTree
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    pr = cKDTree(V).query_pairs(1e-5, output_type='ndarray'); g = connected_components(coo_matrix((np.ones(len(pr)), (pr[:, 0], pr[:, 1])), (len(V), len(V))), directed=False)[1]; _, first = np.unique(g, return_index=True); Fc = g[Fc]; Fc = Fc[(Fc[:, 0] != Fc[:, 1]) & (Fc[:, 1] != Fc[:, 2]) & (Fc[:, 2] != Fc[:, 0])]
    t = np.r_[np.clip(d / 0.25, 0, 1).ravel(), np.full(q, -1.0)]
    return dict(V=V[first].astype(F), F=Fc.astype(np.int32), T=t[first].astype(F), r=np.r_[rr.ravel(), rr.ravel()][first].astype(F), c=np.r_[cc_.ravel(), cc_.ravel()][first].astype(F))


def lathe(pts, rad, sides=6, up=(0, 1, 0), step=0.03, sharp=True, twist=0.0, flat=1.0, disp=None):
    """沿曲線的多角柱（爪、角、獠牙、指節、關節環）。pts：中心線控制點；rad：沿長度的半徑控制點（尾端給 0 就收尖）；sides：斷面幾角；sharp：硬稜；flat：up 方向壓扁的倍率。回傳同 sheet。"""
    from sculpt import catmull
    n = max(8, int(np.linalg.norm(np.diff(v3(pts), axis=0), axis=1).sum() / step)); c = catmull(pts, n); r = np.interp(np.linspace(0, 1, n + 1), np.linspace(0, 1, len(rad)), rad); r = np.maximum(r, 1e-6)
    t = np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); u = v3(up) - t * (t @ v3(up))[:, None]; u /= np.maximum(np.linalg.norm(u, axis=1, keepdims=True), 1e-6); s = np.cross(t, u)
    k = max(sides * 2, int(2 * np.pi * r.max() / step)); k += -k % sides; a = np.arange(k) / k * 2 * np.pi; q = np.linspace(0, 1, n + 1)[:, None] * twist
    w = np.cos(np.pi / sides) / np.cos((a % (2 * np.pi / sides)) - np.pi / sides) if sharp else np.ones(k)
    R = r[:, None] * w[None]; P = c[:, None] + s[:, None] * (np.cos(a + q) * R)[..., None] + u[:, None] * (np.sin(a + q) * R * flat)[..., None]
    if disp is not None: o = P - c[:, None]; o /= np.maximum(np.linalg.norm(o, axis=2, keepdims=True), 1e-6); P = P + o * disp(np.linspace(0, 1, n + 1)[:, None], a[None])[..., None]
    V = np.vstack([P.reshape(-1, 3), c[:1], c[-1:]]); I = np.arange((n + 1) * k).reshape(n + 1, k); J = np.roll(I, -1, 1); A, B, C, D = I[:-1].ravel(), J[:-1].ravel(), J[1:].ravel(), I[1:].ravel(); e = (n + 1) * k
    Fc = np.vstack([np.c_[A, B, C], np.c_[A, C, D], np.c_[np.full(k, e), J[0], I[0]], np.c_[np.full(k, e + 1), I[-1], J[-1]]]); a_, b_, c_ = V[Fc[:, 0]], V[Fc[:, 1]], V[Fc[:, 2]]
    if (np.einsum('ij,ij->i', a_, np.cross(b_, c_))).sum() < 0: Fc = Fc[:, ::-1]
    T = np.r_[np.repeat(np.linspace(0, 1, n + 1), k), 0, 1]; return dict(V=V.astype(F), F=Fc.astype(np.int32), T=T.astype(F), r=T.astype(F), c=np.r_[np.tile(a, n + 1), 0, 0].astype(F))


def mirror(p): return dict(p, V=p['V'] * np.array((-1, 1, 1), F), F=p['F'][:, ::-1])


class Kit:
    """收集甲片。add(片, 骨頭, 材質, side, 標記=值)：side=True 左右各一份（骨頭自動加 .R／.L，中線的骨頭不加）。標記（gold、trim、dark…）與 片['x'] = {名稱: 每個頂點的值} 都會變成上色用的欄位。"""
    def __init__(self, names): self.names, self.items = names, []
    def add(self, p, bone, mat='plate', side=True, **tag):
        for m in ((0, 1) if side else (0,)):
            b = bone if isinstance(bone, dict) else {bone: 1.0}; self.items.append((mirror(p) if m else p, {(k if k in self.names else k + ('.L' if m else '.R')): w for k, w in b.items()}, mat, tag))
        return p
    def merged(self):
        """回傳 V, F, 欄位（各材質 0/1、T、r、c、id）、骨頭權重。"""
        o = np.cumsum([0] + [len(p['V']) for p, *_ in self.items]); V = np.vstack([p['V'] for p, *_ in self.items]); Fc = np.vstack([p['F'] + k for (p, *_), k in zip(self.items, o)]); f = {k: np.concatenate([p[k] for p, *_ in self.items]) for k in ('T', 'r', 'c')}; f['id'] = np.repeat(np.arange(len(self.items), dtype=F), np.diff(o)); W = {}
        for i, (p, bones, mat, tag) in enumerate(self.items):
            s = slice(o[i], o[i + 1])
            for k, v in {mat: 1.0, **tag, **p.get('x', {})}.items(): f.setdefault(k, np.zeros(len(V), F))[s] = v
            for k, w in bones.items():
                if k not in self.names: raise KeyError(k)
                W.setdefault(k, np.zeros(len(V), F))[s] = w
        return V, Fc, f, W
    def part(self, look, tris, cage, it=4, **kw):
        V, Fc, f, W = self.merged(); f['cv'] = curvature(V, Fc, it); N = normals(V, Fc); col, rough, metal, emi, _ = look(V, N, f)
        return dict(V=V, F=Fc, col=np.clip(col, 0, 1), rough=rough, metal=metal, emi=np.clip(emi, 0, 1), weights=W, look=look, fields=f, tris=tris, cage=cage, soften=0, **kw)
