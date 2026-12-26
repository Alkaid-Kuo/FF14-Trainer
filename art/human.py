"""有真正肌肉結構的底模：MakeHuman 的人體網格與體型變形檔（CC0），調體型、逐骨縮放、擺姿勢後轉成距離場，
就能跟 sculpt 的零件（岩甲、羽毛、爪子）融合。來源檔第一次用時自動下載到 .cache/，並核對雜湊。
骨頭名沿用 MakeHuman；座標換成我們的：+x 是 .R。"""
import hashlib, json, os, urllib.request
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
from sculpt import Prim, euler, normals, v3, F

URL = 'https://raw.githubusercontent.com/makehumancommunity/makehuman/a8bc2d54ff0ac92e78ff71431b1023eda42bf482/makehuman/data/'
FILES = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'human.json')))
SKIN = 13380   # 前 13380 個頂點是皮膚，後面是關節方塊與衣服輔助網格


def source(path):
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.cache', 'makehuman', path)
    if not os.path.exists(p): os.makedirs(os.path.dirname(p), exist_ok=True); urllib.request.urlretrieve(URL + path, p)
    raw = open(p, 'rb').read(); assert hashlib.sha256(raw).hexdigest() == FILES[path], path + '：雜湊不符'
    return raw.decode()


def base():
    V, Q, g = [], [], ''
    for l in source('3dobjs/base.obj').splitlines():
        t = l.split()
        if not t: continue
        if t[0] == 'v': V.append([float(x) for x in t[1:4]])
        elif t[0] == 'g': g = t[1]
        elif t[0] == 'f' and g == 'body': Q.append([int(x.split('/')[0]) - 1 for x in t[1:]])
    return np.array(V), np.array(Q)


def target(V, name, w):
    d = np.array([[float(x) for x in l.split()] for l in source(f'targets/{name}.target').splitlines() if l and l[0] != '#']); V[d[:, 0].astype(int)] += d[:, 1:] * w


def subdivide(V, Q, W):
    """Catmull–Clark 細分一次（封閉的四邊形網格；邊界點不動）。"""
    n, m = len(V), len(Q); X = np.hstack([V, W]); fp = X[Q].mean(1)
    e = np.sort(np.stack([Q, np.roll(Q, -1, 1)], -1).reshape(-1, 2), 1); E, inv, cnt = np.unique(e, axis=0, return_inverse=True, return_counts=True); inv = inv.ravel(); mid = X[E].mean(1)
    fs = np.zeros((len(E), X.shape[1])); np.add.at(fs, inv, np.repeat(fp, 4, 0)); ep = np.where((cnt == 2)[:, None], (mid * 2 + fs) / 4, mid)
    val = np.bincount(E.ravel(), minlength=n); vf = np.bincount(Q.ravel(), minlength=n); fa, ea = np.zeros_like(X), np.zeros_like(X)
    np.add.at(fa, Q.ravel(), np.repeat(fp, 4, 0)); np.add.at(ea, E.ravel(), np.repeat(mid, 2, 0)); k = np.maximum(val, 3)[:, None]
    vp = (fa / np.maximum(vf, 1)[:, None] + 2 * ea / np.maximum(val, 1)[:, None] + (k - 3) * X) / k; vp = np.where((val == vf)[:, None] & (vf > 2)[:, None], vp, X)
    ei = inv.reshape(m, 4) + n; fi = np.arange(m) + n + len(E)
    Q2 = np.stack([np.stack([Q[:, i], ei[:, i], fi, ei[:, i - 1]], 1) for i in range(4)], 1).reshape(-1, 4); X = np.vstack([vp, ep, fp]); return X[:, :3], Q2, X[:, 3:]


class Human:
    """shape：{變形檔: 權重}；pose：{骨頭: dict(rot=(rx,ry,rz), size=(粗x, 長, 粗z), move=(x,y,z), grow=連同子骨一起放大)}（只寫 .R，左邊自動鏡射）。
    names：{我們的骨頭: [MakeHuman 骨頭…]}，沒列到的骨頭跟著父骨。scale：公分 → 我們的單位；floor：腳底貼到 y=0。"""
    def __init__(self, shape, pose, names, scale=1.0, levels=2, floor=True):
        V, Q = base()
        for n, w in shape.items(): target(V, n, w)
        rig = json.loads(source('rigs/default.mhskel')); bones, joints = rig['bones'], rig['joints']; J = {k: V[i].mean(0) for k, i in joints.items()}
        flip = lambda b: b[:-1] + {'L': 'R', 'R': 'L'}[b[-1]] if b[-2:] in ('.L', '.R') else b     # MakeHuman 的 .L 在 +x，我們的 .R 在 +x
        order, seen = [], set()
        def visit(b):
            if b in seen: return
            if bones[b]['parent']: visit(bones[b]['parent'])
            seen.add(b); order.append(b)
        for b in bones: visit(b)
        T = {}; self.J = {}
        for b in order:
            h, t = J[bones[b]['head']], J[bones[b]['tail']]; p = bones[b]['parent']; o = flip(b); left = o.endswith('.L'); k = dict(pose.get(o[:-1] + 'R' if left else o, {}))
            if left and 'rot' in k: k['rot'] = (k['rot'][0], -k['rot'][1], -k['rot'][2])
            if left and 'move' in k: k['move'] = (-k['move'][0], *k['move'][1:])
            A, c, hp = T[p][:3] if p else (np.eye(3), np.zeros(3), np.zeros(3))      # 父骨的旋轉（含連帶放大）
            at = T[p][3](h) if p else h.copy(); at = at + v3(k.get('move', (0, 0, 0)))
            G = euler(*k.get('rot', (0, 0, 0))) @ A * k.get('grow', 1.0)
            y = (t - h) / np.linalg.norm(t - h); z = np.array([0, 0, 1.0]) if abs(y[2]) < 0.9 else np.array([0, 1.0, 0]); x = np.cross(y, z); x /= np.linalg.norm(x); z = np.cross(x, y); B = np.column_stack([x, y, z])
            s = k.get('size', (1, 1, 1)); M = G @ B @ np.diag(s) @ B.T; f = lambda P, M=M, at=at, h=h: (P - h) @ M.T + at
            T[b] = (G, at, h, f); self.J[o] = (at, f(t))
        n = SKIN; W = np.zeros((n, len(names))); X = np.zeros((n, 3)); tot = np.zeros(n); own = {m: i for i, l in enumerate(names.values()) for m in l}; self.names = list(names)
        w = json.loads(source('rigs/default_weights.mhw'))['weights']
        def ours(b):
            while flip(b) not in own: b = bones[b]['parent']
            return own[flip(b)]
        for b, l in w.items():
            a = np.array(l); i = a[:, 0].astype(int); q = i < n; i, a = i[q], a[q, 1]
            if len(i): X[i] += T[b][3](V[i]) * a[:, None]; W[i, ours(b)] += a; tot[i] += a
        X /= tot[:, None]; W /= tot[:, None]; X = X * scale; self.J = {k: tuple(p * scale for p in v) for k, v in self.J.items()}
        self.lift = -X[:, 1].min() if floor else 0.0; X[:, 1] += self.lift; self.J = {k: tuple(p + (0, self.lift, 0) for p in v) for k, v in self.J.items()}
        for _ in range(levels): X, Q, W = subdivide(X, Q, W)
        self.V, self.Q, self.W = X, Q, W; self.F = np.vstack([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]).astype(np.int32)

    def warp(self, f):
        """整體再變形一次：f(頂點) → 頂點（關節跟著走）。"""
        self.V = f(self.V); self.J = {k: tuple(f(np.array([a, b]))) for k, (a, b) in self.J.items()}; return self

    def on(self, P, lift=0.0):
        """把點貼到身體表面，再往外抬 lift：甲片、羽片才會服貼。回傳 (點, 法線)。"""
        if not hasattr(self, 'tree'): self.tree = cKDTree(self.V); self.N = normals(self.V.astype(F), self.F)
        i = self.tree.query(np.asarray(P, float))[1]; return self.V[i] + self.N[i] * np.asarray(lift)[..., None], self.N[i]

    def prim(self, h=0.03, band=0.5, **kw):
        """轉成距離場零件：先在格子上算好（正負號用射線判斷），之後取樣用內插。"""
        from pysdf import SDF
        lo, hi = self.V.min(0) - band, self.V.max(0) + band; n = np.ceil((hi - lo) / h).astype(int) + 1; ax = [lo[i] + np.arange(n[i]) * h for i in range(3)]
        P = np.stack(np.meshgrid(*ax, indexing='ij'), -1).reshape(-1, 3); near = np.zeros(n, bool); i = np.round((self.V - lo) / h).astype(int); near[tuple(i.T)] = True; near = ndimage.binary_dilation(near, iterations=max(2, int(0.16 / h))).ravel()
        sdf = SDF(self.V.astype(F), self.F.astype(np.uint32)); D = np.zeros(len(P), F); D[near] = -sdf(P[near].astype(F))
        far = ~near; inside = sdf.contains(P[far].astype(F)); D[far] = np.where(inside, -0.16, 0.16); d = cKDTree(self.V[::4]).query(P[far], workers=-1, distance_upper_bound=band)[0]; D[far] = np.sign(D[far]) * np.maximum(np.minimum(d, band), 0.12)
        D = D.reshape(n); tree = cKDTree(self.V); W, names = self.W.astype(F), self.names
        def f(X, Y, Z):
            X, Y, Z = np.broadcast_arrays(X, Y, Z); s = X.shape; c = np.stack([(X - lo[0]) / h, (Y - lo[1]) / h, (Z - lo[2]) / h]).reshape(3, -1); return ndimage.map_coordinates(D, c, order=1, mode='nearest').reshape(s).astype(F), None
        p = Prim(f, lo + band * 0.6, hi - band * 0.6, **kw); p.skin = lambda V: {k: W[j, i] for j in [tree.query(V, workers=-1)[1]] for i, k in enumerate(names)}; p.human = self; return p
