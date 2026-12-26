"""把一片片的衣服、盔甲和身體底子拼成一個模型：排貼圖、畫貼圖、算遮蔽、寫出 GLB。"""
import os
import numpy as np
from PIL import Image
from scipy import ndimage
import bake
from bake import srgb
from tailor import unit


def pack(rects, size, pad=4):
    """長方形排進正方形貼圖：找出放得下的最大密度（像素／公尺）。rects：[(寬, 高) 公尺]。回傳 [(x, y, w, h)], 密度。"""
    order = sorted(range(len(rects)), key=lambda i: -rects[i][1])
    def fit(k):
        out, sky = {}, [(0, 0, size)]   # 天際線法：每次放在最低、最左的位置
        for i in order:
            w, h = (max(4, int(round(v * k))) for v in rects[i]); W, H = w + pad * 2, h + pad * 2; best = None
            for a in range(len(sky)):
                x = sky[a][0]
                if x + W > size: continue
                y, b, end = 0, a, x + W
                while b < len(sky) and sky[b][0] < end: y = max(y, sky[b][1]); b += 1
                if y + H <= size and (best is None or (y + H, x) < best[0]): best = ((y + H, x), x, y)
            if best is None: return None
            _, x, y = best; out[i] = (x + pad, y + pad, w, h); new = []
            for sx, sy, sw in sky:
                if sx + sw <= x or sx >= x + W: new.append((sx, sy, sw)); continue
                if sx < x: new.append((sx, sy, x - sx))
                if sx + sw > x + W: new.append((x + W, sy, sx + sw - x - W))
            sky = sorted(new + [(x, y + H, W)])
        return [out[i] for i in range(len(rects))]
    lo, hi, best = 10.0, 6000.0, None
    for _ in range(22):
        k = (lo * hi) ** 0.5; r = fit(k)
        if r: lo, best = k, (r, k)
        else: hi = k
    return best


def islands(part, keep, paint, gain=1.0, cover=False):
    """把一件衣服照 UV 島拆開（外框重疊的併在一起），空白的地方就不佔貼圖。"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    ok = keep(part); F = part['F'][ok[part['F']].all(1)]; n = len(part['V']); e = np.vstack([F[:, :2], F[:, 1:]]); lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)), directed=False)[1]; UV = part['UV']; box = {i: [UV[F[lab[F[:, 0]] == i]].min((0, 1)), UV[F[lab[F[:, 0]] == i]].max((0, 1)), {i}] for i in np.unique(lab[F[:, 0]])}; again = True
    while again:
        again = False; ks = list(box)
        for x in range(len(ks)):
            for y in range(x + 1, len(ks)):
                a, b = box[ks[x]], box[ks[y]]; lo, hi = np.minimum(a[0], b[0]), np.maximum(a[1], b[1])
                if np.prod(hi - lo) < 1.25 * (np.prod(a[1] - a[0]) + np.prod(b[1] - b[0])) or (np.minimum(a[1], b[1]) > np.maximum(a[0], b[0])).all(): box[ks[x]] = [lo, hi, a[2] | b[2]]; del box[ks[y]]; again = True; break
            if again: break
    return [Raw(part, lambda q, s=s: ok & np.isin(lab, list(s)), paint, gain, cover) for _, _, s in box.values()]


class Raw:
    """已經有 UV 的網格（VRoid 的身體、褲子、鞋子）。paint(圖, h, w)：把原貼圖那一塊重新上色成 {col, rough, metal, height, emi}。"""

    def __init__(self, part, keep, paint, gain=1.0, cover=False):
        F = part['F'][keep(part)[part['F']].all(1)]; u, inv = np.unique(F, return_inverse=True); self.V, self.N, self.F = part['V'][u], part['N'][u], inv.reshape(-1, 3); uv = part['UV'][u]; self.W = part['W'][u]; self.gain, self.paint, self.cover = gain, paint, cover
        self.lo, self.hi = uv.min(0), uv.max(0); self.st = (uv - self.lo) / (self.hi - self.lo); T = self.F; A3 = np.linalg.norm(np.cross(self.V[T[:, 1]] - self.V[T[:, 0]], self.V[T[:, 2]] - self.V[T[:, 0]]), axis=1).sum(); d1, d2 = uv[T[:, 1]] - uv[T[:, 0]], uv[T[:, 2]] - uv[T[:, 0]]
        self.k = np.sqrt(A3 / np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]).sum()); h, w = part['tex'].shape[:2]; self.img = part['tex'][int(self.lo[1] * h):int(np.ceil(self.hi[1] * h)), int(self.lo[0] * w):int(np.ceil(self.hi[0] * w))]

    def rect(self): return tuple((self.hi - self.lo) * self.k)

    def tex(self, w, h): im = np.asarray(Image.fromarray((self.img * 255).astype(np.uint8)).resize((w, h), Image.LANCZOS), float) / 255; o = dict(col=np.zeros((h, w, 3)), rough=np.full((h, w), 0.7), metal=np.zeros((h, w)), height=np.zeros((h, w)), emi=np.zeros((h, w, 3))); self.paint(im, o); return o


def cull(raw, covers, reach=0.05):
    """蓋在盔甲、衣服底下看不到的面拿掉：省面數，動起來也不會穿出來。"""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    V, Fc, n = [], [], 0
    for m in covers: V.append(m[0]); Fc.append(m[3] + n); n += len(m[0])
    t = BVHTree.FromPolygons(np.vstack(V).tolist(), np.vstack(Fc).tolist()); hid = np.array([t.ray_cast(Vector(p + q * 0.0005), Vector(q), reach)[0] is not None for p, q in zip(raw.V, raw.N)]); raw.F = raw.F[~hid[raw.F].all(1)]


def ao_map(meshes, size, spp=32, dist=0.09):
    """整隻一起算環境遮蔽（鏡像與背面的 UV 移到圖外，不重複算）。"""
    import bpy
    s = bake.reset(); s.world.light_settings.distance = dist; n = np.cumsum([0] + [len(m[0]) for m in meshes]); ob = bake.to_object('all', np.vstack([m[0] for m in meshes]), np.vstack([m[3] + o for m, o in zip(meshes, n)])); uv = np.vstack([m[2] + (0 if m[5] else 1, 0) for m in meshes]); F = np.vstack([m[3] + o for m, o in zip(meshes, n)])
    ob.data.uv_layers.new(name='uv').data.foreach_set('uv', uv[F].reshape(-1, 2).astype(np.float32).ravel()); mt = bpy.data.materials.new('m'); mt.use_nodes = True; ob.data.materials.append(mt); im = bpy.data.images.new('ao', size, size, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; nd = mt.node_tree.nodes.new('ShaderNodeTexImage'); nd.image = im; mt.node_tree.nodes.active = nd; bake.only(ob); s.cycles.samples = spp
    bpy.ops.object.bake(type='AO', margin=0, use_clear=True); a = np.empty(size * size * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(size, size, 4)[::-1]; ok = a[..., 3] > 0.5; i = ndimage.distance_transform_edt(~ok, return_distances=False, return_indices=True); return ndimage.gaussian_filter(a[..., 0][i[0], i[1]], 0.7)


def build(name, bones, pieces, raws, size, extra=(), ao_mix=0.6, budget=17000):
    names = [b[0] for b in bones]; covers = [m for p in pieces if p.cover for m in p.meshes()]
    for r in raws:
        if not r.cover: cull(r, covers)
    raws = [r for r in raws if len(r.F)]; items = list(pieces) + raws; plans = [p.plan() for p in pieces]; left = budget - sum(len(r.F) for r in raws); lo, hi = 1e-5, 0.03
    for _ in range(18):
        mid = (lo * hi) ** 0.5
        if sum(p.tris(q, mid) for p, q in zip(pieces, plans)) > left: lo = mid
        else: hi = mid
    print('  base', sum(len(r.F) for r in raws), f'tol {hi * 1000:.2f} mm'); rects = [tuple(v * p.gain for v in p.rect()) for p in items]; slots, k = pack(rects, size)
    m = dict(col=np.zeros((size, size, 3)), orm=np.ones((size, size, 3)), nrm=np.zeros((size, size, 3)) + (0.5, 0.5, 1), emi=np.zeros((size, size, 3))); used = np.zeros((size, size), bool); out = []
    for p, (x, y, w, h) in zip(items, slots):
        o = p.tex(w, h); s = (slice(y, y + h), slice(x, x + w)); used[s] = True; m['col'][s] = o['col']; m['emi'][s] = o['emi']; m['orm'][s] = np.dstack([np.ones((h, w)), np.clip(o['rough'], 0.05, 1), np.clip(o['metal'], 0, 1)])
        gy, gx = np.gradient(ndimage.gaussian_filter(o['height'], 0.6)); q = k * p.gain; m['nrm'][s] = unit(np.dstack([-gx * q * 1.7, gy * q * 1.7, np.ones((h, w))])) * 0.5 + 0.5; at = lambda st: np.column_stack([(x + 0.5 + st[:, 0] * (w - 1)) / size, 1 - (y + 0.5 + st[:, 1] * (h - 1)) / size])
        if hasattr(p, 'meshes'):
            p.thin(plans[items.index(p)], hi)
            for i, (V, N, st, Fc, W, mir) in enumerate(p.meshes()): out.append((V, N, at(st), Fc, np.column_stack([np.broadcast_to(W.get(b, 0.0), len(V)) for b in names]), i == 0))
        else: out.append((p.V, p.N, at(p.st), p.F, p.W, True))
    i = ndimage.distance_transform_edt(~used, return_distances=False, return_indices=True); m = {q: a[i[0], i[1]] for q, a in m.items()}; ao = ao_map(out, size // 2); ao = np.asarray(Image.fromarray(ao.astype(np.float32)).resize((size, size), Image.BICUBIC)); ao = np.clip(0.3 + 0.75 * ao, 0, 1)
    col = m['col'] * (1 - ao_mix + ao_mix * ao[..., None]); m['orm'][..., 0] = ao; n = np.cumsum([0] + [len(a[0]) for a in out]); J, Q = bake.top4(np.vstack([a[4] for a in out]) + 1e-9)
    tex = dict(col=bake.webp(srgb(col), 88, size), nrm=bake.webp(m['nrm'], 86, size), orm=bake.webp(m['orm'], 80, size // 2)); 
    if m['emi'].max() > 0: tex['emi'] = bake.webp(srgb(m['emi']), 80, size // 4)
    if os.environ.get('ART_DEBUG'): [Image.fromarray((np.clip(srgb(a) if q == 'col' else a, 0, 1) * 255).astype(np.uint8)).save(f'{bake.TMP}/{name}_{q}.png') for q, a in m.items()]
    tris = sum(len(a[3]) for a in out)
    if os.environ.get('ART_DEBUG'): cnt = {}; [cnt.__setitem__(p.name, cnt.get(p.name, 0) + sum(len(m[3]) for m in p.meshes())) for p in pieces]; print('  ', cnt)
    print(f'  body {tris} tris  {k:.0f} px/m  used {used.mean() * 100:.0f}%  tex', {q: len(a) // 1024 for q, a in tex.items()}, 'KB')
    return bake.write_glb(name, [dict(pos=np.vstack([a[0] for a in out]).astype(np.float32), nrm=np.vstack([a[1] for a in out]).astype(np.float32), uv=np.vstack([a[2] for a in out]), idx=np.vstack([a[3] + q for a, q in zip(out, n)]), joints=J, weights=Q, tex=tex, mat=dict(doubleSided=True)), *extra], bones)
