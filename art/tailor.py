"""裁縫工具：把盔甲、布料、皮帶做成一片片獨立的格子曲面，每片有自己的厚度、倒角與貼圖格子，邊界才會俐落。
一片（Piece）＝ rows×cols 的點；貼圖直接在格子的（s, t）公尺座標上畫，不經過頂點顏色，所以鑲邊、縫線、花紋都是清楚的。"""
import numpy as np
from scipy import ndimage
from sculpt import rgb, mix, smooth, noise, fbm

unit = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)


def lines(L, step, marks=()):
    """0～L 的格線：平均間距約 step，並在 marks（從兩端算起的距離）加線，鑲邊的高低差才有邊可站。"""
    x = np.linspace(0, L, max(2, int(round(L / step)) + 1)); m = np.array([v for d in marks for v in (d, L - d)])
    if len(m): x = np.sort(np.r_[x[np.abs(x[:, None] - m[None]).min(1) > step * 0.35], m]); x = np.unique(np.r_[0, x, L])
    return x / L


def normals(P, closed=False):
    """格子的平滑法線（依面積加權，大面平、倒角順）。"""
    a, b, c, d = P[:-1, :-1], P[:-1, 1:], P[1:, 1:], P[1:, :-1]; n = np.cross(c - a, b - d); N = np.zeros_like(P)
    N[:-1, :-1] += n; N[:-1, 1:] += n; N[1:, 1:] += n; N[1:, :-1] += n
    if closed: N[:, 0] += N[:, -1]; N[:, -1] = N[:, 0]
    if np.allclose(P[0], P[-1]): N[0] += N[-1]; N[-1] = N[0]   # 頭尾相接的圈（圍巾、扣環）
    return unit(N)


class Piece:
    """P：外表面的點（rows, cols, 3），法線朝外＝ cross(往下, 往右) 的方向。thick 厚度、lip 內側收邊寬、bevel 倒角半徑、rim=(寬, 高) 凸起的鑲邊。
    W：權重 {骨頭: 數值或 rows×cols}；paint(c)：畫貼圖；mirror：左右各一份（共用貼圖）；gain：貼圖密度倍率；fine：減面時保留細節的倍率。"""

    def __init__(self, P, W, paint, thick=0.006, lip=0.012, bevel=0.002, rim=None, closed=False, mirror=False, gain=1.0, fine=1.0, cover=False, open_ends=(True, True), name=''):
        P = np.asarray(P, float); self.closed, self.paint, self.mirror, self.gain, self.fine, self.cover, self.name = closed, paint, mirror, gain, fine, cover, name; r, c = P.shape[:2]
        S = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2).mean(0))]; T = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2).mean(1))]; self.w, self.h = S[-1], T[-1]
        W = {k: np.broadcast_to(np.asarray(v, float), (r, c)) for k, v in W.items()}; N = normals(P, closed)
        ds = np.full((r, c), 9.0) if closed else np.minimum(S, S[-1] - S)[None].repeat(r, 0); dt = np.minimum(T if open_ends[0] else np.full(r, 9.0), T[-1] - T if open_ends[1] else np.full(r, 9.0))[:, None].repeat(c, 1); d = np.minimum(ds, dt); up = 0.0
        if rim: up = rim[1]; P = P + N * (up * smooth(rim[0] + 0.0012, rim[0] - 0.0012, d))[..., None]
        b, t = bevel, thick + up; self.sheet = P.copy()
        def grow(P, N, W, S, axis):   # 往外多長幾圈：倒角 → 邊 → 內側收邊
            P, N = (np.moveaxis(a, axis, 0) for a in (P, N)); W = {k: np.moveaxis(v, axis, 0) for k, v in W.items()}
            def side(p, q, n): e = unit(p - q); return [p + e * b * 0.75 - n * b * 0.25, p + e * b - n * b, p + e * b - n * t, p - e * lip - n * t]
            A, Z = side(P[0], P[1], N[0]), side(P[-1], P[-2], N[-1]); m = [b, b, t - b, lip]; k = np.cumsum(m)
            P2 = np.concatenate([np.stack(A[::-1]), P, np.stack(Z)]); N2 = np.concatenate([np.repeat(N[:1], 4, 0), N, np.repeat(N[-1:], 4, 0)]); W2 = {q: np.concatenate([np.repeat(v[:1], 4, 0), v, np.repeat(v[-1:], 4, 0)]) for q, v in W.items()}; S2 = np.r_[S[0] - k[::-1], S, S[-1] + k]
            return np.moveaxis(P2, 0, axis), np.moveaxis(N2, 0, axis), {q: np.moveaxis(v, 0, axis) for q, v in W2.items()}, S2
        if any(open_ends): P, N, W, T = grow(P, N, W, T, 0)
        if not closed: P, N, W, S = grow(P, N, W, S, 1)
        self.P, self.N, self.W, self.S, self.T, self.ends = P, normals(P, closed), W, S, T, open_ends; self.sides = [1, -1] if mirror else [1]

    def rect(self): return self.S[-1] - self.S[0], self.T[-1] - self.T[0]

    def plan(self):
        """整列／整行可以省略的順序：[(誤差, 軸, 編號)]。平的地方先省，倒角和皺褶留著；法線沿用原本的細格，所以看起來一樣圓。"""
        out = []
        for ax in (0, 1):
            P, N = (np.moveaxis(a, ax, 0) for a in (self.P, self.N)); x = (self.T, self.S)[ax]; keep = list(range(len(P))); lost = {i: [] for i in keep}; floor = 0.0
            def cost(k):
                a, i, b = keep[k - 1], keep[k], keep[k + 1]; m = np.array(sorted(lost[a] + [i] + lost[i])); f = ((x[m] - x[a]) / max(x[b] - x[a], 1e-9))[:, None, None]
                return np.sqrt(((P[m] - P[a] * (1 - f) - P[b] * f) ** 2).sum(-1).mean(1)).max() * 0.5 + np.linalg.norm(P[m] - P[a] * (1 - f) - P[b] * f, axis=-1).max() * 0.5 + 0.0011 * np.linalg.norm(N[m] - unit(N[a] * (1 - f) + N[b] * f), axis=-1).mean(1).max()
            c = [cost(k) for k in range(1, len(keep) - 1)]
            while len(keep) > (7 if self.closed and ax else 3):
                k = int(np.argmin(c)) + 1; floor = max(floor, c[k - 1] * self.fine); a, i = keep[k - 1], keep[k]; out.append((floor, ax, i)); lost[a] += [i] + lost[i]; del keep[k], c[k - 1]
                for j in (k - 1, k):
                    if 1 <= j < len(keep) - 1: c[j - 1] = cost(j)
        return out

    def tris(self, plan, tol):
        r, c = (self.P.shape[a] - sum(1 for e, x, _ in plan if x == a and e < tol) for a in (0, 1)); return (r - 1) * (c - 1) * 2 * len(self.sides)

    def thin(self, plan, tol):
        for ax in (0, 1):
            k = np.setdiff1d(np.arange(self.P.shape[ax]), [i for e, x, i in plan if x == ax and e < tol]); self.P, self.N = self.P.take(k, ax), self.N.take(k, ax); self.W = {q: v.take(k, ax) for q, v in self.W.items()}
            if ax: self.S = self.S[k]
            else: self.T = self.T[k]

    def tex(self, w, h):
        """w×h 像素的貼圖：{col, rough, metal, height, emi}。"""
        s = self.S[0] + (np.arange(w) + 0.5) / w * (self.S[-1] - self.S[0]); t = self.T[0] + (np.arange(h) + 0.5) / h * (self.T[-1] - self.T[0]); s, t = np.meshgrid(s, t); c = Ctx(); c.s, c.t, c.w, c.h = s, t, self.w, self.h
        ds = np.full_like(s, 9.0) if self.closed else np.minimum(s, self.w - s); dt = np.minimum(t if self.ends[0] else 9.0, self.h - t if self.ends[1] else 9.0); c.d = np.minimum(ds, dt); c.u, c.v = s / self.w, t / self.h; c.ds, c.dt = ds, dt
        i, j = np.interp(t, self.T, np.arange(len(self.T))), np.interp(s, self.S, np.arange(len(self.S))); g = lambda A: ndimage.map_coordinates(A, [i, j], order=1); c.P = np.stack([g(self.P[..., k]) for k in range(3)], -1)
        Q = self.sheet; L = np.zeros(Q.shape[:2]); n = normals(Q, self.closed); step = 0.012
        for ax, X in ((0, self.T), (1, self.S)):   # 皺褶的凹凸：和左右鄰居的平均比，凹下去的地方壓暗
            q = np.gradient(np.gradient(Q, axis=ax), axis=ax); L += (q * n).sum(-1) / np.maximum(np.linalg.norm(np.gradient(Q, axis=ax), axis=-1), 1e-4) ** 2 * step
        L = ndimage.gaussian_filter(L, 0.8); y = np.interp(t, np.linspace(0, self.h, Q.shape[0]), np.arange(Q.shape[0])); x = np.interp(s, np.linspace(0, self.w, Q.shape[1]), np.arange(Q.shape[1])); c.cav = np.clip(ndimage.map_coordinates(L, [y, x], order=1), -1, 1)
        o = dict(col=np.zeros((h, w, 3)), rough=np.full((h, w), 0.6), metal=np.zeros((h, w)), height=np.zeros((h, w)), emi=np.zeros((h, w, 3))); self.paint(c, o); return o

    def meshes(self):
        """→ [(V, N, st(0～1), F, {骨頭: 權重}, 鏡像?)]。"""
        r, c = self.P.shape[:2]; i = np.arange(r * c).reshape(r, c); a, b, d, e = i[:-1, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, 1:].ravel(), i[1:, :-1].ravel(); F = np.concatenate([np.column_stack([a, e, d]), np.column_stack([a, d, b])]); out = []
        st = np.stack(np.meshgrid((self.S - self.S[0]) / (self.S[-1] - self.S[0]), (self.T - self.T[0]) / (self.T[-1] - self.T[0])), -1).reshape(-1, 2); V, N = self.P.reshape(-1, 3), self.N.reshape(-1, 3); W = {k: v.reshape(-1) for k, v in self.W.items()}
        ar = np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1); F = F[ar > 1e-10]
        for sx in self.sides:
            m = np.array([sx, 1, 1]); sw = {k if sx > 0 else k.replace('.R', '.#').replace('.L', '.R').replace('.#', '.L'): v for k, v in W.items()}; out.append((V * m, N * m, st, F if sx > 0 else F[:, ::-1], sw, sx < 0))
        return out


class Ctx: pass


# ---------------------------------------------------------------- 曲面
def wrap(bvh, A, B, phi, t, off=0.01, soft=1.5, front=(0, 0, 1), reach=0.5):
    """沿著 A→B 這條軸，從外往內量到身體表面，再往外推 off：貼身的甲片、皮帶、袖口。phi：角度（0＝正面，往 +x 增加）；t：0～1 的位置（每列一個，或 rows×cols）。"""
    from mathutils import Vector
    A, B, f = (np.asarray(x, float) for x in (A, B, front)); ax = unit(B - A); f = unit(f - ax * (f @ ax)); s = np.cross(f, ax); t = np.asarray(t, float); t = np.broadcast_to(t[:, None], (len(t), len(phi))) if t.ndim == 1 else t; R = np.zeros(t.shape)
    for i in range(len(t)):
        for j, a in enumerate(phi): c = A + (B - A) * t[i, j]; d = f * np.cos(a) + s * np.sin(a); hit = bvh.ray_cast(Vector(c + d * reach), Vector(-d), reach); R[i, j] = reach - hit[3] if hit[0] is not None else np.nan
    if np.isnan(R).any(): k = ndimage.distance_transform_edt(np.isnan(R), return_distances=False, return_indices=True); R = R[k[0], k[1]]
    full = abs(phi[-1] - phi[0]) > 6.2; R = ndimage.gaussian_filter(R, soft, mode=('nearest', 'wrap' if full else 'nearest'))
    if full: R[:, -1] = R[:, 0]
    a, u = np.broadcast_to(phi, t.shape), t; R = R + (off(a, u) if callable(off) else off); c = A + (B - A) * u[..., None]; return c + (f * np.cos(a)[..., None] + s * np.sin(a)[..., None]) * R[..., None]


def sweep(path, radius, n=16, phase=0.0, squash=1.0, up=(0, 1, 0), closed=False):
    """沿路徑掃出管子（布捲、握把、繩子）。path (m,3)；radius：常數、(m,) 或 f(角度, 位置)。"""
    p = np.asarray(path, float); tg = unit(np.gradient(p, axis=0) if not closed else np.roll(p, -1, 0) - np.roll(p, 1, 0)); up = np.asarray(up, float); x = unit(np.cross(tg, up)); y = np.cross(x, tg); a = np.linspace(0, 2 * np.pi, n + 1) + phase; u = np.linspace(0, 1, len(p))
    A, U = np.meshgrid(a, u); R = radius(A, U) if callable(radius) else np.broadcast_to(np.asarray(radius, float).reshape(-1, 1), A.shape); return p[:, None] + x[:, None] * (np.cos(A) * R)[..., None] + y[:, None] * (np.sin(A) * R * squash)[..., None]


def drape(P, bodies, pins=1, frames=45, stiff=6.0, mass=0.25, wind=(0, 0, 0), gap=0.006, sub=0):
    """布料模擬：上緣 pins 列固定，其餘自然垂下、碰到身體會滑開。回傳同樣排列的點。bodies：[(V, F)]。"""
    import bpy, bake
    s = bpy.context.scene; r, c = P.shape[:2]; i = np.arange(r * c).reshape(r, c); quads = np.column_stack([i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(), i[:-1, 1:].ravel()]); obs = []
    Z = lambda V: np.column_stack([V[:, 0], -V[:, 2], V[:, 1]])   # Blender 的重力往 -z
    for V, Fc in bodies: o = bake.to_object('col', Z(V), Fc); o.modifiers.new('c', 'COLLISION'); o.collision.thickness_outer = gap; o.collision.cloth_friction = 12; obs.append(o)
    me = bpy.data.meshes.new('cloth'); me.from_pydata(Z(P.reshape(-1, 3)).tolist(), [], quads.tolist()); ob = bpy.data.objects.new('cloth', me); s.collection.objects.link(ob); g = ob.vertex_groups.new(name='pin'); g.add(i[:pins].ravel().tolist(), 1.0, 'REPLACE')
    m = ob.modifiers.new('cloth', 'CLOTH'); q = m.settings; q.quality = 6; q.mass = mass; q.tension_stiffness = q.compression_stiffness = 18; q.shear_stiffness = 8; q.bending_stiffness = stiff * 0.1; q.air_damping = 2; q.vertex_group_mass = 'pin'; m.collision_settings.collision_quality = 3; m.collision_settings.distance_min = gap; m.point_cache.frame_start, m.point_cache.frame_end = 1, frames
    if np.any(wind): q.effector_weights.gravity = 1.0
    s.frame_start, s.frame_end = 1, frames
    for f in range(1, frames + 1): s.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get(); ev = ob.evaluated_get(dg); X = np.empty(r * c * 3, np.float32); ev.data.vertices.foreach_get('co', X); X = X.reshape(-1, 3).astype(float); s.frame_set(1)
    for o in (*obs, ob): bpy.data.objects.remove(o)
    bpy.context.view_layer.update()
    return np.column_stack([X[:, 0], X[:, 2], -X[:, 1]]).reshape(r, c, 3)


# ---------------------------------------------------------------- 貼圖筆刷
def band(d, a, b, w=0.0006): return smooth(a - w, a + w, d) * smooth(b + w, b - w, d)


def put(o, m, col, rough=None, metal=None, height=0.0):
    m = np.clip(m, 0, 1); o['col'] = mix(o['col'], np.asarray(col), m[..., None]) if np.ndim(col) < 3 else o['col'] * (1 - m[..., None]) + col * m[..., None]
    if rough is not None: o['rough'] = o['rough'] * (1 - m) + rough * m
    if metal is not None: o['metal'] = o['metal'] * (1 - m) + metal * m
    o['height'] = o['height'] + height * m


def steel(c, o, dark, light, rough=0.32, edge=True):
    """甲片：由上往下的明暗＋亮邊，乾淨不髒。"""
    x = c.u + 0.10 * (c.v - 0.5); g = 0.42 - 0.34 * c.v + 0.55 * np.exp(-((x - 0.34) / 0.075) ** 2) - 0.26 * np.exp(-((x - 0.55) / 0.13) ** 2) + 0.2 * np.exp(-((x - 0.80) / 0.05) ** 2) - 0.3 * smooth(0.25, 0.0, np.minimum(c.u, 1 - c.u)); col = mix(rgb(dark), rgb(light), np.clip(g, 0, 1)[..., None])   # 畫上去的反光帶
    put(o, np.ones_like(c.s), col, rough + 0.1, 0.9)
    if edge: put(o, smooth(0.0022, 0.0002, c.d) * 0.7, np.minimum(rgb(light) * 1.5, 1), 0.22, 1.0)


def gold(c, o, m, col, h=0.0): put(o, m, rgb(col) * (1.05 - 0.25 * c.v[..., None]), 0.3, 1.0, h)


def cloth(c, o, col, fold=0.55, rough=0.82, lo=0.45):
    """布：皺褶凹處壓暗、凸處提亮，加一點很細的織紋。"""
    k = np.clip(0.5 + c.cav * -fold, 0, 1)[..., None]; base = rgb(col); put(o, np.ones_like(c.s), mix(base * lo, np.minimum(base * 1.32 + 0.012, 1), k), rough, 0.0); o['height'] += 0.00005 * np.sin(c.s * 5200) * np.sin(c.t * 5200)


def stitch(c, o, d, at, along, col, w=0.0011, gap=0.007): put(o, band(d, at - w / 2, at + w / 2, 0.0003) * (np.sin(along / gap * 2 * np.pi) > -0.2), rgb(col), 0.7, 0.0, 0.0003)


def motif(c, o, col, along, d, at, size, h=0.0004):
    """鑲邊裡的菱形連續花紋。"""
    x = (along / size) % 1 - 0.5; y = (d - at) / size; k = np.abs(x) + np.abs(y) * 1.1; gold(c, o, band(k, 0.2, 0.3, 0.03) + smooth(0.1, 0.06, k), col, h)
