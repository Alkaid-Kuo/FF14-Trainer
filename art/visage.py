"""迦樓羅的臉：以 VRoid 官方樣本角色（CC0，跟 head.py 同一批）的女性臉為底——尖下巴、流暢的側臉弧線——
再照原圖的比例拉長、放大眼睛，鼻子與嘴唇抹平後重新塑形，眼睛換成整顆霧灰的眼球。
長度單位是兩眼中心的距離 D，原點在兩眼正中間：u＝橫、v＝直（往上為正）、+z 朝前。"""
import numpy as np
from scipy.sparse import coo_matrix, diags, identity
from scipy.sparse.linalg import spsolve
import bake, head
from sculpt import smooth, catmull

FACE = 'Sendagaya_Shino'
MOUTH = -0.885      # 嘴縫的高度


def rims(F):
    """開口邊緣（只屬於一個三角形的邊）→ 每一圈的頂點編號。"""
    e = np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); s = {tuple(x) for x in e.tolist()}; nxt = {a: b for a, b in s if (b, a) not in s}; out = []
    while nxt:
        a, b = nxt.popitem(); loop = [a]
        while b in nxt: loop.append(b); b = nxt.pop(b)
        out.append(np.array(loop))
    return out


def base():
    """→ (頂點, 三角形)：只留臉這一張皮（不要耳朵、眼白、口腔），嘴巴的開口補起來。"""
    v = head.source(FACE); o = head.origin(v); q = max((q for q in v.prims('Face') if 'Face_00_SKIN' in q['name']), key=lambda q: len(q['F'])); w = next(q['V'] for q in v.prims('Face') if 'EyeWhite' in q['name']) - o
    w = w[w[:, 0] > 0]; e = (w.min(0) + w.max(0)) / 2; V = (q['V'] - o - (0, e[1], e[2])) / (2 * e[0]); _, i, inv = np.unique(np.round(V * 2e4), axis=0, return_index=True, return_inverse=True); V, F = V[i], inv.reshape(-1)[q['F']]; F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 2] != F[:, 0])]
    for r in rims(F):
        c = V[r].mean(0)
        if abs(c[0]) < 0.1 and -0.9 < c[1] < -0.5: F = np.vstack([F, np.column_stack([r, np.full(len(r), len(V)), np.roll(r, -1)])]); V = np.vstack([V, c])
    return V, F


def dense(V, F, levels):
    import bpy
    ob = bake.to_object('face', V, F); bake.only(ob); m = ob.modifiers.new('s', 'SUBSURF'); m.levels = levels; bpy.ops.object.modifier_apply(modifier='s'); m = ob.modifiers.new('t', 'TRIANGULATE'); bpy.ops.object.modifier_apply(modifier='t'); P, I = bake.tris(ob); bpy.data.objects.remove(ob); return P.astype(float), I


def refill(V, F, hole):
    """hole 裡的頂點丟掉原本的起伏，換成跟周圍平順相接的曲面（雙調和）。"""
    e = np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); A = coo_matrix((np.ones(len(e) * 2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (len(V),) * 2).tocsr(); A.data[:] = 1; L = identity(len(V)) - diags(1 / np.asarray(A.sum(1)).ravel()) @ A; M = (L.T @ L).tocsr()
    i, k = np.flatnonzero(hole), np.flatnonzero(~hole); V = V.copy(); V[i] = spsolve(M[i][:, i].tocsc(), -(M[i][:, k] @ V[k])); return V


def curve(v, *p):
    """通過控制點 (v, 值) 的平滑曲線；兩端以外維持端點值。"""
    from scipy.interpolate import PchipInterpolator
    x, y = np.array(sorted(p)).T; return PchipInterpolator(x, y)(np.clip(v, x[0], x[-1]))


def build(levels=3):
    """→ dict：skin／eye＝(頂點, 三角形)、up／low＝+x 那隻眼的上／下眼瞼（由眼頭到眼尾）。"""
    V, F = base(); s = np.where(V[:, 0] < 0, -1.0, 1.0); u, v, z = np.abs(V[:, 0]), V[:, 1].copy(), V[:, 2].copy()
    w = np.exp(-(((u - 0.5) / 0.36) ** 2 + (v / 0.3) ** 2) ** 1.5); u, v = u + 0.32 * w * (u - 0.5), v + 0.06 * w * (u - 0.5) - 0.06 * w * v      # 眼睛拉寬、眼尾微揚
    v = v - 0.33 * np.maximum(-v - 0.1, 0); u = u * curve(v, (0.6, 1.0), (0.0, 1.03), (-0.5, 1.08), (-0.85, 1.12), (-1.15, 1.2), (-1.36, 1.32)); V, F = dense(np.column_stack([s * u, v, z]), F, levels)      # 眼睛以下拉長到原圖的比例
    # 鼻子與嘴：先抹平，再疊上圓滑的鼻樑（剖面是鐘形，沒有稜線）、鼻頭、鼻翼與雙唇
    u, v = V[:, 0], V[:, 1]; V = refill(V, F, (np.abs(u) < 0.29) & (v < -0.06) & (v > -1.08) & (np.abs(u) < 0.29 * np.sqrt(np.clip(1 - ((v + 0.57) / 0.52) ** 4, 0, 1)) + 0.02) & (V[:, 2] > 0)); u, v = np.abs(V[:, 0]), V[:, 1]; g = lambda a, b, p=2: np.exp(-np.abs(a / b) ** p)
    nose = curve(v, (0.3, 0), (0.12, 0.012), (0.0, 0.042), (-0.13, 0.078), (-0.27, 0.123), (-0.38, 0.165), (-0.455, 0.184), (-0.515, 0.157), (-0.578, 0.066), (-0.65, 0)) * g(u, curve(v, (0.1, 0.115), (-0.1, 0.092), (-0.3, 0.095), (-0.455, 0.106), (-0.57, 0.114)))
    wing = 0.046 * g(u - 0.1, 0.04) * g(v + 0.505, 0.046); m = MOUTH + 0.12 * u ** 2; lips = 0.034 * g(v - m - 0.034, 0.03) * g(u, 0.165, 3) * (1 - 0.3 * g(u, 0.022)) + 0.044 * g(v - m + 0.042, 0.036) * g(u, 0.135, 2.5) - 0.02 * g(v - m, 0.013) * g(u, 0.2, 4) - 0.012 * g(v - m + 0.12, 0.04) * g(u, 0.12)
    V[:, 2] += nose + wing + lips
    eye = min(rims(F), key=lambda r: np.linalg.norm(V[r].mean(0)[:2] - (0.5, 0))); R = V[eye]; a, b = R[np.argmin(R[:, 0])], R[np.argmax(R[:, 0])]; t = (R[:, 0] - a[0]) / (b[0] - a[0]); top = R[:, 1] > a[1] + (b[1] - a[1]) * t; line = lambda k: (lambda q: catmull(q[np.argsort(q[:, 0])][::2], 80))(np.vstack([R[k], a, b]))
    # 眼球：順著眼瞼開口的弧面，中間再鼓一點
    f = lambda x, y: np.column_stack([x * 0 + 1, x, y, x * x, y * y]); k = np.linalg.lstsq(f(R[:, 0], R[:, 1]), R[:, 2], rcond=None)[0]; c, h = (R.min(0) + R.max(0)) / 2, np.ptp(R, axis=0) / 2; n = 40; r, th = np.meshgrid(np.linspace(0, 1.18, 22), np.linspace(0, 2 * np.pi, n, endpoint=False), indexing='ij'); x, y = c[0] + h[0] * (r * np.cos(th)).ravel(), c[1] + h[1] * (r * np.sin(th)).ravel()
    E = np.column_stack([x, y, f(x, y) @ k - 0.03 + 0.045 * np.clip(1 - r.ravel() ** 2, 0, 1)]); i = np.arange(22 * n).reshape(22, n); p, q = i[:-1], i[1:]; T = np.vstack([np.column_stack([p.ravel(), q.ravel(), np.roll(q, -1, 1).ravel()]), np.column_stack([p.ravel(), np.roll(q, -1, 1).ravel(), np.roll(p, -1, 1).ravel()])])
    T = np.where(T < n, 0, T - n + 1); T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]; E = np.vstack([E[:1], E[n:]])      # 正中央的 n 個重疊點併成一個，烘焙才不會留下像瞳孔的黑點
    return dict(skin=(V, F), eye=(np.vstack([E, E * (-1, 1, 1)]), np.vstack([T, T[:, ::-1] + len(E)])), up=line(top), low=line(~top))
