"""雕刻工具：用距離場（SDF）堆出身體，算出高模、材質顏色與骨架權重。
座標與遊戲相同：+x 右、+y 上、+z 正面，腳底在 y = 0，單位是遊戲的「格」。"""
import numpy as np
from scipy.sparse import coo_matrix, diags
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
from skimage import measure

F = np.float32
v3 = lambda p: np.asarray(p, dtype=np.float64)
smooth = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
mix = lambda a, b, t: a + (b - a) * t


def rgb(h):
    """#rrggbb（sRGB）→ 線性 RGB。"""
    c = np.array([(h >> 16 & 255), (h >> 8 & 255), (h & 255)], dtype=np.float64) / 255
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def euler(rx, ry, rz):
    """繞 x、y、z 的旋轉矩陣（各欄是零件自己的 x、y、z 軸）。"""
    cx, sx, cy, sy, cz, sz = np.cos(rx), np.sin(rx), np.cos(ry), np.sin(ry), np.cos(rz), np.sin(rz)
    return np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])


def axes(y, z):
    """零件的 +y 朝 y、+z 盡量朝 z 的旋轉矩陣，可以直接當 rot 用。"""
    y = v3(y) / np.linalg.norm(y); z = v3(z) - y * (v3(z) @ y); z = z / np.linalg.norm(z); return np.column_stack([np.cross(y, z), y, z])


def turn(rot): return rot if isinstance(rot, np.ndarray) else euler(*rot)


def catmull(pts, n):
    """通過所有點的平滑曲線，取 n+1 個樣本。"""
    p = np.asarray(pts, dtype=np.float64)
    if len(p) == 2: return p[0] + (p[1] - p[0]) * np.linspace(0, 1, n + 1)[:, None]
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for u in np.linspace(0, len(p) - 1, n + 1):
        i = min(int(u), len(p) - 2); t = u - i
        a, b, c, d = q[i], q[i + 1], q[i + 2], q[i + 3]
        out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out)


# ---------------------------------------------------------------- 距離函式：f(X, Y, Z) → (距離, 沿長度參數 t 或 None)
def _round_cone(X, Y, Z, a, b, r1, r2):
    ba = b - a; l2 = float(ba @ ba); rr = r1 - r2; a2 = l2 - rr * rr; il2 = 1 / l2
    px, py, pz = X - a[0], Y - a[1], Z - a[2]
    y = px * ba[0] + py * ba[1] + pz * ba[2]; z = y - l2
    x2 = (px * l2 - ba[0] * y) ** 2 + (py * l2 - ba[1] * y) ** 2 + (pz * l2 - ba[2] * y) ** 2
    y2 = y * y * l2; z2 = z * z * l2; k = np.sign(rr) * rr * rr * x2
    d = (np.sqrt(np.maximum(x2 * a2 * il2, 0)) + y * rr) * il2 - r1
    d = np.where(np.sign(y) * a2 * y2 < k, np.sqrt(x2 + y2) * il2 - r1, d)
    d = np.where(np.sign(z) * a2 * z2 > k, np.sqrt(x2 + z2) * il2 - r2, d)
    return d, np.clip(y * il2, 0, 1)


class Prim:
    def __init__(self, f, lo, hi, **kw):
        self.f, self.lo, self.hi = f, v3(lo), v3(hi)
        self.k = kw.get('k', 0.1); self.op = kw.get('op', 'add')
        self.bone = kw.get('bone'); self.mat = kw.get('mat', 'skin'); self.side = kw.get('side', False); self.sym = kw.get('sym', True); self.skin = None


def _squash(X, Y, Z, c, n, s):
    """沿方向 n 壓扁成 s 倍（以 c 為中心）。"""
    g = ((X - c[0]) * n[0] + (Y - c[1]) * n[1] + (Z - c[2]) * n[2]) * (1 / s - 1)
    return X + n[0] * g, Y + n[1] * g, Z + n[2] * g


def limb(a, b, ra, rb, flat=None, **kw):
    """錐形肢段；flat = (方向, 倍率) 可壓扁。"""
    a, b = v3(a), v3(b); m = max(ra, rb)
    if flat: n = v3(flat[0]); n = n / np.linalg.norm(n); s = flat[1]
    def f(X, Y, Z):
        if not flat: return _round_cone(X, Y, Z, a, b, ra, rb)
        d, t = _round_cone(*_squash(X, Y, Z, (a + b) / 2, n, s), a, b, ra, rb)
        return d * min(1, s), t
    return Prim(f, np.minimum(a, b) - m, np.maximum(a, b) + m, **kw)


def blob(c, r, rot=(0, 0, 0), **kw):
    """橢球（肌肉塊）。"""
    c, r = v3(c), v3(r); R = turn(rot); e = np.sqrt(((R * r) ** 2).sum(1))
    def f(X, Y, Z):
        x, y, z = X - c[0], Y - c[1], Z - c[2]
        u, v, w = (R[0, 0] * x + R[1, 0] * y + R[2, 0] * z) / r[0], (R[0, 1] * x + R[1, 1] * y + R[2, 1] * z) / r[1], (R[0, 2] * x + R[1, 2] * y + R[2, 2] * z) / r[2]
        k0 = np.sqrt(u * u + v * v + w * w); k1 = np.sqrt((u / r[0]) ** 2 + (v / r[1]) ** 2 + (w / r[2]) ** 2)
        return k0 * (k0 - 1) / np.maximum(k1, 1e-6), None
    return Prim(f, c - e, c + e, **kw)


def box(c, b, rot=(0, 0, 0), r=0.03, taper=0.0, **kw):
    """圓角方塊（裝甲片）；taper：往 +y 端縮小的比例。"""
    c, b = v3(c), v3(b); R = turn(rot); e = np.abs(R * b).sum(1) + 0.02
    def f(X, Y, Z):
        x, y, z = X - c[0], Y - c[1], Z - c[2]
        u, v, w = R[0, 0] * x + R[1, 0] * y + R[2, 0] * z, R[0, 1] * x + R[1, 1] * y + R[2, 1] * z, R[0, 2] * x + R[1, 2] * y + R[2, 2] * z
        s = 1 - taper * np.clip(v / b[1] * 0.5 + 0.5, 0, 1) if taper else 1
        qx, qy, qz = np.abs(u) - b[0] * s + r, np.abs(v) - b[1] + r, np.abs(w) - b[2] * s + r
        return np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2 + np.maximum(qz, 0) ** 2) + np.minimum(np.maximum(qx, np.maximum(qy, qz)), 0) - r, np.clip(v / b[1] * 0.5 + 0.5, 0, 1)
    return Prim(f, c - e, c + e, **kw)


def tube(pts, radii, n=14, flat=None, **kw):
    """沿曲線的管子（角、尾巴、鬃毛）；radii 是沿長度的半徑控制點。"""
    c = catmull(pts, n); r = np.interp(np.linspace(0, 1, n + 1), np.linspace(0, 1, len(radii)), radii); m = r.max()
    if flat: fn = v3(flat[0]); fn = fn / np.linalg.norm(fn); s = flat[1]
    def f(X, Y, Z):
        best = tt = None
        for i in range(n):
            if flat: d, t = _round_cone(*_squash(X, Y, Z, (c[i] + c[i + 1]) / 2, fn, s), c[i], c[i + 1], r[i], r[i + 1]); d = d * min(1, s)
            else: d, t = _round_cone(X, Y, Z, c[i], c[i + 1], r[i], r[i + 1])
            t = (i + t) / n
            if best is None: best, tt = d, t
            else: near = d < best; best = np.where(near, d, best); tt = np.where(near, t, tt)
        return best, tt
    return Prim(f, c.min(0) - m, c.max(0) + m, **kw)


def strip(pts, radii, up, thin=0.45, n=10, **kw):
    """扁的髮束／布條：沿曲線走，厚度是寬度的 thin 倍，扁的那面朝 up（自動轉成垂直於曲線），接點處連續。"""
    c = catmull(pts, n); r = np.interp(np.linspace(0, 1, n + 1), np.linspace(0, 1, len(radii)), radii); m = r.max()
    tg = np.gradient(c, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True); u = v3(up) * np.ones((n + 1, 1)); u = u - (u * tg).sum(1, keepdims=True) * tg; u /= np.maximum(np.linalg.norm(u, axis=1, keepdims=True), 1e-6)
    def f(X, Y, Z):
        best = tt = None
        for i in range(n):
            a, ba = c[i], c[i + 1] - c[i]; px, py, pz = X - a[0], Y - a[1], Z - a[2]; t = np.clip((px * ba[0] + py * ba[1] + pz * ba[2]) / float(ba @ ba), 0, 1)
            qx, qy, qz = px - ba[0] * t, py - ba[1] * t, pz - ba[2] * t; ux, uy, uz = (u[i, k] + (u[i + 1, k] - u[i, k]) * t for k in range(3)); g = qx * ux + qy * uy + qz * uz
            d = (np.sqrt(np.maximum(qx * qx + qy * qy + qz * qz + g * g * (1 / thin ** 2 - 1), 0)) - r[i] - (r[i + 1] - r[i]) * t) * (thin + 0.25); t = (i + t) / n
            if best is None: best, tt = d, t
            else: near = d < best; best = np.where(near, d, best); tt = np.where(near, t, tt)
        return best, tt
    return Prim(f, c.min(0) - m, c.max(0) + m, **kw)


def blade(pts, width, thick, up, n=10, p=1.25, **kw):
    """有稜線、兩側開刃的刺（獠牙、骨刺、甲片尖角、羽毛）：半寬 width、半厚 thick 沿長度變化，扁面朝 up；p：1＝菱形斷面、2＝橢圓。"""
    c = catmull(pts, n); q = np.linspace(0, 1, n + 1); w, h = (np.maximum(np.interp(q, np.linspace(0, 1, len(a)), a), 0.004) for a in (width, thick)); m = max(w.max(), h.max())
    tg = np.gradient(c, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True); u = v3(up) * np.ones((n + 1, 1)); u = u - (u * tg).sum(1, keepdims=True) * tg; u /= np.maximum(np.linalg.norm(u, axis=1, keepdims=True), 1e-6); s = np.cross(tg, u)
    def f(X, Y, Z):
        best = tt = None
        for i in range(n):
            a, ba = c[i], c[i + 1] - c[i]; px, py, pz = X - a[0], Y - a[1], Z - a[2]; raw = (px * ba[0] + py * ba[1] + pz * ba[2]) / float(ba @ ba); t = np.clip(raw, 0, 1); e = np.abs(raw - t) * float(np.linalg.norm(ba))
            dot = lambda A: px * (A[i, 0] + (A[i + 1, 0] - A[i, 0]) * t) + py * (A[i, 1] + (A[i + 1, 1] - A[i, 1]) * t) + pz * (A[i, 2] + (A[i + 1, 2] - A[i, 2]) * t)
            W, H = w[i] + (w[i + 1] - w[i]) * t, h[i] + (h[i + 1] - h[i]) * t; k = ((np.abs(dot(s)) / W) ** p + (np.abs(dot(u)) / H) ** p) ** (1 / p); d = (k - 1) * W * H / np.sqrt(W * W + H * H) * 1.15
            d = np.where(e > 0, np.hypot(np.maximum(d, 0), e), d); t = (i + t) / n
            if best is None: best, tt = d, t
            else: near = d < best; best = np.where(near, d, best); tt = np.where(near, t, tt)
        return best, tt
    return Prim(f, c.min(0) - m, c.max(0) + m, **kw)


def plate(outline, o, n, up, form=None, th=0.035, seg=6, t=None, **kw):
    """照輪廓裁出來的一整片甲。outline：平面上的輪廓 [(u, v)…]，(u, v, 1) 是尖角、其他點之間是平滑曲線；v 朝 up、u 朝 up×n，正面朝 n，o 是原點。
    form(u, v)：每一點往正面隆起多少（弧度、中脊、翻邊）；th：半厚。T 預設是離邊的距離（0 在邊上、離邊 0.25 以上為 1），t(u, v, d) 可以換成別的。回傳的零件有 .at(u, v, lift)：甲面上的點。"""
    o, n = v3(o), v3(n); n = n / np.linalg.norm(n); up = v3(up) - n * (v3(up) @ n); up /= np.linalg.norm(up); r = np.cross(up, n); form = form or (lambda u, v: 0 * u)
    q = [tuple(p) for p in outline]; k = next((i for i, p in enumerate(q) if len(p) > 2), None)
    if k is None: m = len(q); C = catmull([p[:2] for p in q[-2:] + q + q[:2]], (m + 3) * seg)[2 * seg:(m + 2) * seg]
    else:
        q = q[k:] + q[:k + 1]; cut = [i for i, p in enumerate(q) if len(p) > 2]; C = np.vstack([catmull([p[:2] for p in q[a:b + 1]], (b - a) * seg if b - a > 1 else 1)[:-1] for a, b in zip(cut, cut[1:])])
    A, B = C, np.roll(C, -1, 0)
    def f(X, Y, Z):
        px, py, pz = X - F(o[0]), Y - F(o[1]), Z - F(o[2]); u, v, w = (px * F(a[0]) + py * F(a[1]) + pz * F(a[2]) for a in (r, up, n)); d = np.full(u.shape, 1e6, F); s = np.ones(u.shape, F)
        for (ax, ay), (bx, by) in zip(A.astype(F), B.astype(F)):
            ex, ey = bx - ax, by - ay; wx, wy = u - ax, v - ay; c = np.clip((wx * ex + wy * ey) / max(ex * ex + ey * ey, F(1e-9)), 0, 1); d = np.minimum(d, (wx - ex * c) ** 2 + (wy - ey * c) ** 2)
            c1, c2, c3 = v >= ay, v < by, ex * wy > ey * wx; s = np.where((c1 & c2 & c3) | (~c1 & ~c2 & ~c3), -s, s)
        d2 = s * np.sqrt(d); e = F(0.01); gu, gv = (form(u + e, v) - form(u - e, v)) / (2 * e), (form(u, v + e) - form(u, v - e)) / (2 * e); dw = np.abs(w - form(u, v)) / np.sqrt(1 + gu * gu + gv * gv) - th
        c = th * 0.6; a, b = d2 + c, dw + c; return np.hypot(np.maximum(a, 0), np.maximum(b, 0)) + np.minimum(np.maximum(a, b), 0) - c, np.clip(-d2 / 0.25, 0, 1) if t is None else t(u, v, d2)
    at = lambda u, v, lift=0.0: o + r * u + up * v + n * (float(form(np.float64(u), np.float64(v))) + lift)
    S_ = np.array([at(a * k, b * k) for a, b in C for k in (0.33, 0.66, 1.0)]); m = th + 0.06; p = Prim(f, S_.min(0) - m, S_.max(0) + m, **kw); p.at = at; return p


def cyl(a, b, r1, r2=None, r=0.004, **kw):
    """平口圓柱／圓台（護腕、束環、帽身）。"""
    a, b = v3(a), v3(b); r2 = r1 if r2 is None else r2; L = np.linalg.norm(b - a); d = (b - a) / L; m = max(r1, r2) + 0.01
    def f(X, Y, Z):
        x, y, z = X - a[0], Y - a[1], Z - a[2]; u = x * d[0] + y * d[1] + z * d[2]; q = np.sqrt(np.maximum(x * x + y * y + z * z - u * u, 0)); t = np.clip(u / L, 0, 1)
        dx, dy = q - (r1 + (r2 - r1) * t) + r, np.abs(u - L / 2) - L / 2 + r
        return np.sqrt(np.maximum(dx, 0) ** 2 + np.maximum(dy, 0) ** 2) + np.minimum(np.maximum(dx, dy), 0) - r, t
    return Prim(f, np.minimum(a, b) - m, np.maximum(a, b) + m, **kw)


def custom(f, lo, hi, **kw): return Prim(f, lo, hi, **kw)


# ---------------------------------------------------------------- 雜訊
_perm = np.random.RandomState(7).permutation(256).astype(np.int32); _perm = np.concatenate([_perm, _perm])
_grad = np.random.RandomState(8).normal(size=(256, 3)); _grad = (_grad / np.linalg.norm(_grad, axis=1, keepdims=True)).astype(F)


def noise(P):
    """3D 梯度雜訊，約 -1～1。"""
    P = np.asarray(P, dtype=F); i = np.floor(P).astype(np.int32); f = P - i; u = f * f * f * (f * (f * 6 - 15) + 10); i &= 255
    out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                h = _perm[_perm[_perm[(i[:, 0] + dx) & 255] + ((i[:, 1] + dy) & 255)] + ((i[:, 2] + dz) & 255)]
                g = _grad[h]; w = (u[:, 0] if dx else 1 - u[:, 0]) * (u[:, 1] if dy else 1 - u[:, 1]) * (u[:, 2] if dz else 1 - u[:, 2])
                out = out + w * (g[:, 0] * (f[:, 0] - dx) + g[:, 1] * (f[:, 1] - dy) + g[:, 2] * (f[:, 2] - dz))
    return out * 1.6


def fbm(P, octaves=4, gain=0.5):
    a, s, t = 1.0, 0, 0
    for o in range(octaves): s = s + a * noise(P * 2 ** o + 17.3 * o); t += a; a *= gain
    return s / t


def cells(P, size, seed=1, jitter=0.9, ids=False):
    """Voronoi：回傳 (到最近點距離, 到邊界的距離, 每格亂數)，都以 size 為 1。"""
    Q = np.asarray(P, dtype=np.float64) / size; lo = np.floor(Q.min(0)) - 1; n = (np.ceil(Q.max(0)) - lo + 2).astype(int)
    g = np.stack(np.meshgrid(*[np.arange(k) for k in n], indexing='ij'), -1).reshape(-1, 3) + lo + 0.5
    # 只留靠近表面的格子
    used = np.unique(np.floor(Q).astype(int), axis=0); near = cKDTree(used + 0.5).query(g, distance_upper_bound=1.8)[0] < 1.8
    r = np.random.RandomState(seed); s = g[near] + (r.rand(near.sum(), 3) - 0.5) * jitter
    d, i = cKDTree(s).query(Q, k=2, workers=-1)
    out = d[:, 0].astype(F), (d[:, 1] - d[:, 0]).astype(F), r.rand(len(s))[i[:, 0]].astype(F)
    return out + (i[:, 0],) if ids else out


def facet(V, N, ids, amount):
    """把每一格壓成平面：圓滾滾的表面變成一片片硬邊的鋼板／岩面。amount：每頂點 0～1。"""
    n = np.maximum(np.bincount(ids), 1); avg = lambda a: np.stack([np.bincount(ids, a[:, k]) / n for k in range(3)], 1)
    c, m = avg(V), avg(N); m /= np.maximum(np.linalg.norm(m, axis=1, keepdims=True), 1e-6); m = m[ids]
    off = ((V - c[ids]) * m).sum(1) * np.clip(((N * m).sum(1) - 0.35) / 0.4, 0, 1)     # 轉角處（法線差太多）不壓
    return (V - m * (off * amount)[:, None]).astype(F)


# ---------------------------------------------------------------- 雕刻體
class Sculpt:
    def __init__(self): self.prims = []
    def add(self, *ps):
        for p in ps: self.prims.append(p)
        return self

    def _all(self):
        """side=True 的零件左右各一份；(零件, 是否鏡射)。"""
        for p in self.prims:
            yield p, False
            if p.side: yield p, True

    @staticmethod
    def _eval(p, m, X, Y, Z): return p.f(-X if m else X, Y, Z)

    def mesh(self, h):
        """整隻左右對稱時只算 x ≥ 0 再鏡射；有單邊零件（sym=False，例如手上的劍）就整個算。回傳 (頂點, 三角形)。"""
        add = [p for p in self.prims if p.op == 'add']
        lo = np.min([p.lo for p in add], 0) - 4 * h; hi = np.max([p.hi for p in add], 0) + 4 * h
        sym = all(p.side or p.sym for p in self.prims); nx = int(np.ceil(max(hi[0], -lo[0]) / h)) + 1
        ax = np.arange(nx) * h if sym else np.arange(1 - nx, nx) * h; ay = np.arange(lo[1], hi[1], h); az = np.arange(lo[2], hi[2], h)
        D = np.full((len(ax), len(ay), len(az)), 1e3, dtype=F)
        for p, m in self._all():
            pl, ph = p.lo.copy(), p.hi.copy()
            if m: pl[0], ph[0] = -p.hi[0], -p.lo[0]
            g = p.k + 4 * h; sl = []
            for a, l, u in zip((ax, ay, az), pl - g, ph + g): sl.append(slice(*np.searchsorted(a, (l, u))))
            if any(s.stop <= s.start for s in sl): continue
            d, _ = self._eval(p, m, ax[sl[0]][:, None, None].astype(F), ay[sl[1]][None, :, None].astype(F), az[sl[2]][None, None, :].astype(F))
            cur = D[tuple(sl)]
            if p.op == 'add': t = np.maximum(p.k - np.abs(cur - d), 0) / p.k; D[tuple(sl)] = np.minimum(cur, d) - t * t * p.k * 0.25
            else: t = np.maximum(p.k - np.abs(cur + d), 0) / p.k; D[tuple(sl)] = np.maximum(cur, -d) + t * t * p.k * 0.25
        full = np.concatenate([D[:0:-1], D], 0) if sym else D
        v, f, _, _ = measure.marching_cubes(np.clip(full, -1, 1), 0)
        # 表面剛好擦過格點時會有好幾個頂點擠在一起，算法線與凹凸都會變成小黑點：併成一個
        g = connected_components(coo_matrix((np.ones(len(q := cKDTree(v).query_pairs(0.3, output_type='ndarray'))), (q[:, 0], q[:, 1])), (len(v), len(v))), directed=False)[1]; k = np.bincount(g)
        v = np.column_stack([np.bincount(g, v[:, i]) / k for i in range(3)]); f = g[f]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 2] != f[:, 0])]
        v = v * h + np.array([-(nx - 1) * h, lo[1], lo[2]])
        return v.astype(F), f.astype(np.int32)

    def dist(self, V):
        """任意點到整個雕刻體的距離（負的在裡面）。"""
        D = np.full(len(V), 1e3, F)
        for p, m in self._all():
            d = np.broadcast_to(self._eval(p, m, V[:, 0], V[:, 1], V[:, 2])[0], D.shape)
            if p.op == 'add': t = np.maximum(p.k - np.abs(D - d), 0) / p.k; D = np.minimum(D, d) - t * t * p.k * 0.25
            else: t = np.maximum(p.k - np.abs(D + d), 0) / p.k; D = np.maximum(D, -d) + t * t * p.k * 0.25
        return D

    def attribs(self, V, names, soft=0.03, bone_soft=0.07):
        """每個頂點的：材質權重 {名稱: w}、沿長度參數 t、骨頭權重 {名稱: w}。names：所有骨頭；左右成對的骨頭是 .R（+x）／.L。"""
        n = len(V); dmin = np.full(n, 1e3, F); rec = []
        for p, m in self._all():
            if p.op != 'add': continue
            pl, ph = p.lo.copy(), p.hi.copy()
            if m: pl[0], ph[0] = -p.hi[0], -p.lo[0]
            idx = np.where(np.all((V > pl - 0.45) & (V < ph + 0.45), 1))[0]
            if not len(idx): continue
            d, t = self._eval(p, m, V[idx, 0], V[idx, 1], V[idx, 2])
            d = d.astype(F); rec.append((p, m, idx, d, None if t is None else np.broadcast_to(t, d.shape).astype(F)))
            dmin[idx] = np.minimum(dmin[idx], d)
        mats, bones, T, W = {}, {}, np.zeros(n, F), np.zeros(n, F)
        for p, m, idx, d, t in rec:
            e = d - dmin[idx]
            w = np.exp(-e / soft); mats.setdefault(p.mat, np.zeros(n, F))[idx] += w; W[idx] += w
            if t is not None: T[idx] += w * t
            if p.bone:
                b = p.bone if p.bone in names else p.bone + ('.L' if m else '.R')
                if b not in names: raise KeyError(b)
                a = bones.setdefault(b, np.zeros(n, F)); a[idx] = np.maximum(a[idx], np.exp(-e / bone_soft))
            if p.skin:   # 底模自帶每個頂點的骨頭權重
                for b, w in p.skin(V[idx]).items(): a = bones.setdefault(b, np.zeros(n, F)); a[idx] = np.maximum(a[idx], w * np.exp(-e / bone_soft))
        for k in mats: mats[k] /= W
        return mats, T / W, bones


def normals(V, Fc):
    a, b, c = V[Fc[:, 0]], V[Fc[:, 1]], V[Fc[:, 2]]; fn = np.cross(b - a, c - a); N = np.zeros_like(V)
    for i in range(3):
        for k in range(3): N[:, k] += np.bincount(Fc[:, i], fn[:, k], len(V)).astype(F)
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)


def smoother(n, Fc):
    """沿網格取鄰居平均的稀疏矩陣。"""
    e = np.vstack([Fc[:, [0, 1]], Fc[:, [1, 2]], Fc[:, [2, 0]]]); a = coo_matrix((np.ones(len(e), F), (e[:, 0], e[:, 1])), (n, n)).tocsr(); a = a + a.T
    a = a + diags(np.full(n, 0.01, F))   # 沒有鄰居的孤立點維持原值
    return diags(1 / np.asarray(a.sum(1)).ravel()).astype(F) @ a


def curvature(V, Fc, it=6, S=None):
    """凸（正）凹（負）程度，約 -1～1：拿來做邊緣磨損與縫隙髒污。"""
    S = smoother(len(V), Fc) if S is None else S; X = V
    for _ in range(it): X = S @ X
    c = ((V - X) * normals(V, Fc)).sum(1); return np.clip(c / (np.percentile(np.abs(c), 97) + 1e-9), -1, 1).astype(F)


def sharpen(V, Fc, mask, it=60, gain=1.4, limit=0.05):
    """把大塊起伏（肌肉溝槽、眉骨）拉得更明顯：往平滑版的反方向推。mask：每頂點 0～1（尖角、爪子不要動）。"""
    S = smoother(len(V), Fc); X = V
    for _ in range(it): X = S @ X
    N = normals(X.astype(F), Fc); d = ((V - X) * N).sum(1)
    return (V + N * (np.tanh(d * gain / limit) * limit * mask)[:, None]).astype(F)


class Skin:
    """上色用：把常用的表面資訊算好放一起。"""
    def __init__(self, sculpt, h, names, it=5, sharp=('skin',), gain=1.4, limit=0.05, soft=0.03, bone_soft=0.07):
        self.V, self.F = sculpt.mesh(h); self.mats, self.T, self.bones = sculpt.attribs(self.V, names, soft, bone_soft); self.it = it
        if sharp: self.V = sharpen(self.V, self.F, np.clip(sum(self.g(k) for k in sharp), 0, 1), gain=gain, limit=limit)
        self.N = normals(self.V, self.F)
    def g(self, k): return self.mats.get(k, np.zeros(len(self.V), F))
    def push(self, d): self.V = (self.V + self.N * np.asarray(d)[:, None]).astype(F); self.cv = curvature(self.V, self.F, self.it); return self
    def wear(self, col, hi=0.9, lo=0.72): return np.clip(col * (1 + hi * np.clip(self.cv, 0, 1) - lo * np.clip(-self.cv, 0, 1))[:, None], 0, 1)


def crease(P, w=0.1):
    """細細的皺褶線（雜訊的零交界）：線上是 1。"""
    return smooth(w, 0.0, np.abs(noise(P)))


def warp(P, amp, freq): return P + amp * np.column_stack([noise(P * freq), noise(P * freq + 5.3), noise(P * freq + 9.7)])


def part(sculpt, h, names, push, look, tris, cage, dense=None, more=None, **kw):
    """一件：雕刻體 → 高模。push(k)：看得出輪廓的大起伏；look(P, N, f)：上色與細紋，回傳 (col, rough, metal, emi, 高度)，頂點（預覽）與貼圖像素（烘焙）都用它算。"""
    k = Skin(sculpt, h, names, **kw); push(k); f = {'T': k.T, 'cv': k.cv, **k.mats, **(more(k) if more else {})}; col, rough, metal, emi, _ = look(k.V, k.N, f)
    return dict(V=k.V, F=k.F, col=np.clip(col, 0, 1), rough=rough, metal=metal, emi=np.clip(emi, 0, 1), weights=k.bones, look=look, fields=f, tris=tris, cage=cage, **({'gain': dense} if dense else {}))


def ramp(t, *stops):
    """顏色漸層：stops 平均分布在 0～1。"""
    c = np.array([rgb(s) for s in stops]); u = np.clip(t, 0, 1) * (len(stops) - 1); i = np.minimum(u.astype(int), len(stops) - 2); f = (u - i)[:, None]
    return c[i] * (1 - f) + c[i + 1] * f


def grain(V, curves, n=16):
    """髮束、羽毛的紋路方向：每個頂點對應到最近的曲線 [(控制點, 扁面朝向)…]，回傳 (橫向距離, 厚度方向距離, 沿曲線的長度, 0～1 的位置, 第幾條)。"""
    P, A, U, L, Q, I = [], [], [], [], [], []
    for i, (pts, up) in enumerate(curves):
        c = catmull(pts, n); t = np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); u = v3(up) * np.ones((n + 1, 1)); u = u - (u * t).sum(1, keepdims=True) * t; u /= np.maximum(np.linalg.norm(u, axis=1, keepdims=True), 1e-6); P.append(c); U.append(u); A.append(np.cross(t, u)); L.append(np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]); Q.append(np.linspace(0, 1, n + 1)); I.append(np.full(n + 1, i))
    P, A, U, L, Q, I = map(np.concatenate, (P, A, U, L, Q, I)); d, j = cKDTree(P).query(V, k=3, workers=-1); w = 1 / (d + 1e-3); w = w * (I[j] == I[j[:, :1]]); w /= w.sum(1, keepdims=True); r = V[:, None] - P[j]
    return [(w * x).sum(1) for x in ((r * A[j]).sum(2), (r * U[j]).sum(2), L[j], Q[j])] + [I[j[:, 0]]]


def fibers(V, flow, q=1.0):
    """順著最近那條中線走的纖維（左右對稱）。flow：[(控制點, 扁面朝向)…]。回傳 (粗稜 -1～1, 細紋 -1～1, 深溝 0～1)。"""
    P = V * (np.where(V[:, :1] < 0, -1, 1) * (1, 0, 0) + (0, 1, 1)); ac, lf, al, _, ii = grain(warp(P, 0.05 / q, 2.2 * q), flow, 24); r = np.hypot(ac, lf) + 1e-4; u, v = ac / r, lf / r; k = np.clip(r / 0.32, 0.6, 2.6); sd = ii * 7.31
    c = lambda f, g_, o: noise(np.column_stack([u * f * k + sd + o, v * f * k, al * g_ * q])); big = c(4.2, 0.9, 0); fine = 0.6 * c(11, 1.7, 3) + 0.4 * c(24, 3.0, 5); gr = np.maximum(smooth(0.13, 0.0, np.abs(c(3.4, 0.7, 9))), 0.7 * smooth(0.16, 0.0, np.abs(c(7.5, 1.2, 12)))); return big, fine, gr


def pair(name, parent, p, paired=()):
    """左右成對的骨頭（+x 為 .R）；父骨頭若也成對就接同一側。"""
    s = parent in paired
    return [(name + '.R', parent + '.R' if s else parent, tuple(p)), (name + '.L', parent + '.L' if s else parent, (-p[0], p[1], p[2]))]


def chain(pts, radii, n, bone_of, **kw):
    """一串肢段（尾巴、觸手），bone_of(i) 決定每段的骨頭。回傳 (零件, 中心線, 半徑)。"""
    c = catmull(pts, n); r = np.interp(np.linspace(0, 1, n + 1), np.linspace(0, 1, len(radii)), radii)
    return [limb(c[i], c[i + 1], r[i], r[i + 1], bone=bone_of(i), **kw) for i in range(n)], c, r
