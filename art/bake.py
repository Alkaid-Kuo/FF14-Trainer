"""Blender 部分：高模 → 減面 → 展 UV → 烘焙貼圖 → 寫出 GLB（骨頭不帶旋轉，遊戲裡直接用模型座標轉）。"""
import io, json, os, struct, sys, time
import numpy as np
import bpy
from PIL import Image
from scipy import ndimage

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'assets')
TMP = os.environ.get('ART_TMP', '/tmp/ff14-art'); os.makedirs(TMP, exist_ok=True)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 1; s.cycles.use_denoising = False
    s.world = bpy.data.worlds.new('w'); s.view_settings.view_transform = 'Standard'
    return s


def to_object(name, V, Fc, attrs=None):
    me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co', np.asarray(V, np.float32).ravel())
    me.loops.add(len(Fc) * 3); me.loops.foreach_set('vertex_index', np.asarray(Fc, np.int32).ravel())
    me.polygons.add(len(Fc)); me.polygons.foreach_set('loop_start', np.arange(len(Fc), dtype=np.int32) * 3)
    me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.ones(len(Fc), bool))
    for k, a in (attrs or {}).items():
        c = np.ones((len(V), 4), np.float32); c[:, :a.shape[1]] = a
        me.attributes.new(k, 'FLOAT_COLOR', 'POINT').data.foreach_set('color', c.ravel())
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    return ob


def only(ob, *more):
    for o in bpy.context.view_layer.objects: o.select_set(False)
    for o in more: o.select_set(True)
    ob.select_set(True); bpy.context.view_layer.objects.active = ob


KEEP = 0.25      # 保留網格的力道


def lowpoly(V, Fc, tris, soften=2, keep=None):
    """減面到指定三角形數；先稍微磨平，三角形才不會浪費在表面雜訊上（細節在貼圖裡）。keep：每個頂點 0～1，越高網格留得越密（大片光滑的皮膚抽太稀，光影會一塊一塊的）。"""
    from sculpt import smoother
    S = smoother(len(V), Fc); X = np.asarray(V, np.float64)
    for _ in range(soften): X = X + 0.6 * (S @ X - X); X = X - 0.62 * (S @ X - X)
    lo = to_object('low', X, Fc); only(lo)
    m = lo.modifiers.new('d', 'DECIMATE'); m.ratio = tris / len(Fc)
    if keep is not None:
        g = lo.vertex_groups.new(name='keep'); q = np.round(np.asarray(keep) * 4).astype(int)      # 最高只到 0.5：權重到 1 會完全不減面
        [g.add(np.flatnonzero(q == k).tolist(), k / 8, 'REPLACE') for k in range(1, 5) if (q == k).any()]; m.vertex_group = 'keep'; m.invert_vertex_group = True; m.vertex_group_factor = KEEP
    bpy.ops.object.modifier_apply(modifier='d')
    if keep is not None:      # 細長的碎三角形會把周圍的法線帶歪，光滑的皮膚上看得很清楚
        import bmesh
        bm = bmesh.new(); bm.from_mesh(lo.data)
        d = bm.verts.layers.deform.active
        for _ in range(3): bmesh.ops.dissolve_degenerate(bm, dist=0.005, edges=[e for e in bm.edges if all(v[d].get(0, 0) > 0.2 for v in e.verts)]); bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.to_mesh(lo.data); bm.free(); lo.data.update()
    return lo


def overlaps(t):
    """平面三角形 (n,3,2) 之中互相重疊的配對（共用邊或頂點不算）。"""
    from scipy.spatial import cKDTree
    e1, e2 = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]; t = np.where((e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0] < 0)[:, None, None], t[:, ::-1], t)
    c = t.mean(1); r = np.linalg.norm(t - c[:, None], axis=2).max(1); order = np.argsort(r); tree = cKDTree(c); I, J = [], []
    for chunk in np.array_split(order, max(1, len(t) // 400)):   # 大小相近的一起查，候選才不會太多
        near = tree.query_ball_point(c[chunk], r[chunk] + r.max()); n = np.fromiter(map(len, near), int); i = np.repeat(chunk, n); j = np.concatenate([np.asarray(x, int) for x in near]); ok = (i < j) & (np.linalg.norm(c[i] - c[j], axis=1) < r[i] + r[j]); I.append(i[ok]); J.append(j[ok])
    i, j = np.concatenate(I), np.concatenate(J); hit = np.ones(len(i), bool)
    for A, B in ((t[i], t[j]), (t[j], t[i])):
        for k in range(3):
            a, d = A[:, k], A[:, (k + 1) % 3] - A[:, k]; q = B - a[:, None]; cr = d[:, None, 0] * q[..., 1] - d[:, None, 1] * q[..., 0]; hit &= cr.max(1) > 0.02 * np.linalg.norm(d, axis=1) * np.minimum(r[i], r[j])
    return i[hit], j[hit]


def split_islands(uv, isl, a, b):
    """攤平後自己疊到自己的塊（外套下擺蓋著腿）拆開：從一片開始往外長，會疊到的留給下一塊。"""
    from collections import deque
    out = isl.copy(); nxt = isl.max() + 1; nf = len(isl); nb = [[] for _ in range(nf)]
    for x, y in zip(a, b):
        if isl[x] == isl[y]: nb[x].append(y); nb[y].append(x)
    for i in range(isl.max() + 1):
        f = np.flatnonzero(isl == i)
        if len(f) < 3: continue
        p, q = overlaps(uv[f]); p, q = f[p], f[q]
        if not len(p): continue
        clash = {}
        for x, y in zip(p, q): clash.setdefault(x, []).append(y); clash.setdefault(y, []).append(x)
        left = set(f.tolist()); first = True
        while left:
            me = i if first else nxt; nxt += not first; first = False; s = min(left, key=lambda x: len(clash.get(x, ()))); todo = deque([s]); seen = {s}; mine = set()
            while todo:
                x = todo.popleft()
                if any(y in mine for y in clash.get(x, ())): continue
                mine.add(x); out[x] = me
                for y in nb[x]:
                    if y in left and y not in seen: seen.add(y); todo.append(y)
            left -= mine
    return out


def bisect(lo):
    """只留 x ≥ 0 的一半（左右共用貼圖用）；切口的頂點剛好落在中線上。"""
    import bmesh
    bm = bmesh.new(); bm.from_mesh(lo.data); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5, plane_co=(0, 0, 0), plane_no=(1, 0, 0), clear_inner=True); bmesh.ops.triangulate(bm, faces=bm.faces[:])
    for v in bm.verts:
        if abs(v.co.x) < 1e-4: v.co.x = 0
    bm.to_mesh(lo.data); bm.free(); lo.data.update()


def crop(p, x0=-0.5):
    """高模丟掉 x < x0 的部分，三角形預算照比例縮。"""
    n = len(p['V']); F = p['F'][p['V'][p['F'], 0].max(1) > x0]; u, inv = np.unique(F, return_inverse=True); cut = lambda a: np.asarray(a)[u] if len(a) == n else a
    q = {k: ({a: cut(b) for a, b in v.items()} if isinstance(v, dict) else cut(v) if isinstance(v, np.ndarray) and k != 'F' else v) for k, v in p.items()}; q['F'] = inv.reshape(-1, 3).astype(np.int32); q['tris'] = int(p['tris'] * len(F) / len(p['F'])); return q


def charts(p, P, I):
    """甲片（欄位裡有 id 與 T）：每片的正面、背面各自展成一整塊；彎超過半圈的（護環、尖角）回傳 -1，交給 unwrap 依朝向切。也回傳是不是看不太到的背面。"""
    from scipy.spatial import cKDTree
    from sculpt import normals
    f = p['fields']; Nh = normals(p['V'], p['F']); c = P[I].mean(1); n = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); ar = np.linalg.norm(n, axis=1) + 1e-12; n /= ar[:, None]
    j = cKDTree(p['V']).query(c, k=8, workers=-1)[1]; j = j[np.arange(len(c)), (np.einsum('ijk,ik->ij', Nh[j], n) > 0.4).argmax(1)]; back = f['T'][j] < -0.5; g = np.unique(f['id'][j] * 2 + back, return_inverse=True)[1]
    m = np.column_stack([np.bincount(g, n[:, i] * ar) for i in range(3)]); m /= np.linalg.norm(m, axis=1, keepdims=True) + 1e-9; flat = np.bincount(g, ar * ((n * m[g]).sum(1) > 0.1)) / np.bincount(g, ar) > 0.93
    thin = f.get('web', 0 * f['T']) + f.get('fin', 0 * f['T']) + f.get('claw', 0 * f['T']); return np.where(flat[g], 10 + back, -1), back & (thin[j] < 0.5)


def unwrap(lo, size, min_faces=24, front=None, gain=None, chart=None):
    """展 UV：依平滑後的法線把表面分成幾個朝向的大塊，太小的併進鄰居，再攤平、排列。
    front：這些面朝前的部分自成一塊（臉中間才不會有接縫）；gain：每個面的像素密度倍率；chart：指定每個面屬於哪一塊（-1＝不指定）。"""
    from scipy.sparse import coo_matrix, diags
    from scipy.sparse.csgraph import connected_components
    me = lo.data; nf, ne = len(me.polygons), len(me.edges); only(lo)
    fn = np.empty(nf * 3, np.float32); me.polygons.foreach_get('normal', fn); fn = fn.reshape(-1, 3); ar = np.empty(nf, np.float32); me.polygons.foreach_get('area', ar)
    le = np.empty(nf * 3, np.int32); me.loops.foreach_get('edge_index', le); face = np.repeat(np.arange(nf), 3); o = np.argsort(le, kind='stable'); le, face = le[o], face[o]
    two = np.flatnonzero(le[:-1] == le[1:]); a, b, ed = face[two], face[two + 1], le[two]
    A = coo_matrix((np.ones(len(a)), (a, b)), (nf, nf)).tocsr(); A = A + A.T; W = A @ diags(ar + 1e-9)
    n = fn.copy()
    for _ in range(4): n = 0.4 * n + 0.6 * (W @ n) / np.maximum(np.asarray(W.sum(1)), 1e-9); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6)
    D = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]], float)
    L = (n @ D.T).argmax(1)
    for _ in range(6):   # 邊界修平：跟著多數鄰居走（但不能偏離自己的朝向太多）
        vote = A @ np.eye(6)[L] + 1.2 * np.eye(6)[L]; vote[n @ D.T < 0.15] = -1; L = vote.argmax(1)
    for _ in range(12):  # 小碎片併進接觸最多的鄰居
        same = L[a] == L[b]; cc = connected_components(coo_matrix((np.ones(same.sum()), (a[same], b[same])), (nf, nf)), directed=False)[1]; cnt = np.bincount(cc)
        small = cnt[cc] < min_faces
        if not small.any(): break
        x = ~same; C = coo_matrix((np.ones(2 * x.sum()), (np.r_[cc[a[x]], cc[b[x]]], np.r_[L[b[x]], L[a[x]]])), (len(cnt), 6)).toarray(); best = C.argmax(1); ok = small & (C.max(1)[cc] > 0)
        nl = np.where(ok, best[cc], L)
        if (nl == L).all(): break
        L = nl
    if front is not None: L[front & (n[:, 2] > 0.1)] = 6
    if chart is not None: L = np.where(chart >= 0, chart, L)
    seam = np.zeros(ne, bool); seam[ed[L[a] != L[b]]] = True; me.edges.foreach_set('use_seam', seam); me.update()
    me.uv_layers.new(name='uv'); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.unwrap(method='ANGLE_BASED', fill_holes=False, margin=0); bpy.ops.object.mode_set(mode='OBJECT')
    keep = ~seam[ed]; isl = connected_components(coo_matrix((np.ones(keep.sum()), (a[keep], b[keep])), (nf, nf)), directed=False)[1]; ni = isl.max() + 1
    # 求解失敗（攤平後翻面、縮成一點）的塊改用正投影
    lay = me.uv_layers['uv'].data; uv = np.empty(nf * 6, np.float32); lay.foreach_get('uv', uv); uv = uv.reshape(nf, 3, 2); vi = np.empty(nf * 3, np.int32); me.loops.foreach_get('vertex_index', vi); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); P = co.reshape(-1, 3)[vi].reshape(nf, 3, 3)
    e1, e2 = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]; sa = 0.5 * (e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]); ua = np.bincount(isl, np.abs(sa), ni); ns = np.bincount(isl, sa, ni); wa = np.bincount(isl, ar, ni)
    dens = np.sqrt(np.abs(sa) / np.maximum(ar, 1e-9)); lo_, hi_ = np.empty(ni), np.empty(ni)
    for i in range(ni): f = np.flatnonzero(isl == i); f = f[np.argsort(dens[f])]; q = np.cumsum(ar[f]) / ar[f].sum(); lo_[i], hi_[i] = dens[f[np.searchsorted(q, (0.1, 0.9)).clip(0, len(f) - 1)]]      # 依面積算，零星的碎三角形不算數
    bad = (np.abs(ns) < 0.8 * ua) | (ua / np.maximum(wa, 1e-9) < 1e-5) | (hi_ > 6 * np.maximum(lo_, 1e-9))
    span = lambda uv: (np.array([np.ptp(uv[isl == i].reshape(-1, 2), 0).max() for i in range(ni)]), np.array([np.ptp(P[isl == i].reshape(-1, 3), 0).max() for i in range(ni)]))
    ext, ex3 = span(uv); bad |= np.sqrt(wa / np.maximum(ua, 1e-12)) * ext > 3.4 * ex3   # 有頂點飛出去的尖刺，會害整塊縮得很小
    cyl = np.bincount(isl, L == 6, ni) > 0; bad &= ~cyl
    for i in np.flatnonzero(cyl): f = isl == i; uv[f] = np.stack([np.arctan2(P[f][..., 0], P[f][..., 2] + 0.02) * max(0.11, float(np.hypot(P[f][..., 0], P[f][..., 2] + 0.02).mean())), P[f][..., 1]], -1)   # 臉、軀幹正面用圓柱投影攤平
    fb = bad[isl]; mn = np.column_stack([np.bincount(isl, fn[:, i] * ar, ni) for i in range(3)]); mn /= np.linalg.norm(mn, axis=1, keepdims=True) + 1e-9; D6 = np.where(fb & ((fn * mn[isl]).sum(1) < 0.4), (fn @ D.T).argmax(1), -1); keep2 = keep & (D6[a] == D6[b])   # 投影的塊裡，和投影方向差太多的面（帽簷、刀背的側面）另外成塊，才不會被拉成條紋
    sub = connected_components(coo_matrix((np.ones(keep2.sum()), (a[keep2], b[keep2])), (nf, nf)), directed=False)[1]; isl = np.unique(np.where(fb, sub + ni, isl), return_inverse=True)[1].ravel(); ni = isl.max() + 1; bad = np.bincount(isl, fb, ni) > 0; keep = isl[a] == isl[b]
    for i in np.flatnonzero(bad):
        f = isl == i; m = (fn[f] * ar[f, None]).sum(0); m /= np.linalg.norm(m) + 1e-9; u = np.cross(m, (0, 1, 0) if abs(m[1]) < 0.9 else (1, 0, 0)); u /= np.linalg.norm(u) + 1e-9; uv[f] = np.stack([P[f] @ u, P[f] @ np.cross(m, u)], -1)
    print('  islands', ni, 'projected', bad.sum(), end=' '); isl = split_islands(uv, isl, a[keep], b[keep]); ni = isl.max() + 1; wa = np.bincount(isl, ar, ni); print('split', ni)
    # 每一塊依實際面積縮放，像素密度才會一致（退化的碎三角形會縮成一點，不佔貼圖）
    e1, e2 = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]; ua = np.bincount(isl, 0.5 * np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]), ni); ext, ex3 = span(uv)
    k = np.minimum(np.sqrt(wa / np.maximum(ua, 1e-12)), 2.6 * ex3 / np.maximum(ext, 1e-9)) / np.sqrt(wa.sum()); uv = uv * k[isl][:, None, None] + (np.column_stack([np.arange(ni) % 40, np.arange(ni) // 40]) * 3.0)[isl][:, None]   # 各塊先錯開，排列時才會當成不同塊
    if gain is not None: g = np.bincount(isl, ar * gain, ni) / np.maximum(wa, 1e-12); m0 = np.column_stack([np.bincount(isl, uv.mean(1)[:, i], ni) for i in (0, 1)]) / np.bincount(isl, minlength=ni)[:, None]; uv = (uv - m0[isl][:, None]) * g[isl][:, None, None] + m0[isl][:, None]
    lay.foreach_set('uv', uv.ravel()); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=3 / size, shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT')


def _emit_mat(attr):
    m = bpy.data.materials.new('emit_' + attr); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = attr; e = nt.nodes.new('ShaderNodeEmission'); o = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(a.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], o.inputs[0]); return m


def _attr(ob, name, a):
    at = ob.data.color_attributes.new(name, 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.column_stack([a, np.ones(len(a))]).astype(np.float32).ravel())


def nearest(Vh, Nh, P, N, w, k=24):
    """每個點對應的高模頂點：位置最近、而且朝同一側的（薄布另一面、裡面的腿都不算）；附近都沒有才用法線加權去找。"""
    from scipy.spatial import cKDTree
    out = np.empty(len(P), np.int64); tree = cKDTree(Vh); lost = []
    for i in range(0, len(P), 200000):
        s = slice(i, i + 200000); j = tree.query(P[s], k=k, workers=-1)[1]; ok = np.einsum('ijk,ik->ij', Nh[j], N[s]) > 0.35; a = ok.argmax(1)
        out[s] = j[np.arange(len(j)), a]; lost.append(np.flatnonzero(~ok.any(1)) + i)
    lost = np.concatenate(lost)
    if len(lost): out[lost] = cKDTree(np.column_stack([Vh, Nh * w])).query(np.column_stack([P[lost], N[lost] * w]), workers=-1)[1]
    return out


def detail(P, N, near_k, used, look, fields, nrm):
    """直接在貼圖的每個像素上畫：把高模的材質、曲率內插到像素，再算紋路、顏色與細凹凸（不受高模格距限制，才會清楚）。回傳 (col, rough, metal, emi, 加上細凹凸的 nrm)。"""
    j, w = near_k; f = {k: (np.asarray(a)[j] * w).sum(1) for k, a in fields.items()}; col, rough, metal, emi, h = look(P, N, f); size = used.shape[0]
    idx = ndimage.distance_transform_edt(~used, return_distances=False, return_indices=True); img = np.zeros((size, size)); img[used] = h; img = img[idx[0], idx[1]]
    pos = np.zeros((size, size, 3)); pos[used] = P; ok = ndimage.binary_erosion(used, np.ones((3, 3))); step = np.sqrt(np.linalg.norm(np.gradient(pos, axis=1), axis=2) * np.linalg.norm(np.gradient(pos, axis=0), axis=2)); i2 = ndimage.distance_transform_edt(~ok, return_distances=False, return_indices=True); step = ndimage.median_filter(step[i2[0], i2[1]], 5); mid = np.median(step[used]); step = np.clip(step, 0.3 * mid, 3 * mid)
    gy, gx = np.gradient(img); sx, sy = (np.clip(g / step, -1.6, 1.6)[used] for g in (gx, gy)); n = nrm * 2 - 1; n = np.column_stack([n[:, 0] - sx * n[:, 2], n[:, 1] + sy * n[:, 2], n[:, 2]]); n /= np.linalg.norm(n, axis=1, keepdims=True); print(f'  detail {1 / mid:.0f} px/unit'); return col, rough, metal, emi, n * 0.5 + 0.5


def bake(hi, lo, size, cage, ao=24, attrs=('col', 'orm', 'emi'), paint=None, look=None, fields=None):
    """高模的頂點顏色、法線、環境遮蔽 → 低模貼圖。回傳 {名稱: (size,size,3) float 陣列（已上下翻正）}。
    薄片（披風、裙擺）的射線常打到背面或落空：用打到的位置與法線檢查，打錯的像素改用同方向的最近高模頂點。
    回傳 (貼圖, 這一件用到的像素)。"""
    s = bpy.context.scene; out = {}; lo.hide_render = False
    lm = bpy.data.materials.new('low'); lm.use_nodes = True
    def run(key, kind, spp, own=None):
        m = own or lm; lo.data.materials.clear(); lo.data.materials.append(m); tex = m.node_tree.nodes.new('ShaderNodeTexImage')
        only(lo) if own else only(lo, hi)
        img = bpy.data.images.new(key, size, size, alpha=False, float_buffer=True); img.colorspace_settings.name = 'Non-Color'
        tex.image = img; m.node_tree.nodes.active = tex; s.cycles.samples = spp
        bpy.ops.object.bake(type=kind, use_selected_to_active=not own, cage_extrusion=cage, max_ray_distance=cage * 2.5, margin=0, use_clear=True, normal_space='TANGENT')
        a = np.empty(size * size * 4, np.float32); img.pixels.foreach_get(a); out[key] = a.reshape(size, size, 4)[::-1, :, :3].copy(); bpy.data.images.remove(img); m.node_tree.nodes.remove(tex)
    get = lambda ob, k: (lambda a: (getattr(ob.data, 'vertex_normals' if k == 'normal' else 'vertices').foreach_get('vector' if k == 'normal' else 'co', a), a.reshape(-1, 3))[1])(np.empty(len(ob.data.vertices) * 3, np.float32))
    Vh, Nh, Vl, Nl = get(hi, 'co'), get(hi, 'normal'), get(lo, 'co'), get(lo, 'normal'); c0, sc = Vh.min(0), np.ptp(Vh, 0).max(); enc = lambda p: (p - c0) / sc * 0.8 + 0.1
    _attr(hi, 'hn', Nh * 0.4 + 0.5); _attr(hi, 'hp', enc(Vh)); _attr(lo, 'lp', enc(Vl)); _attr(lo, 'ln', Nl * 0.4 + 0.5)
    plain = bpy.data.materials.new('plain'); plain.use_nodes = True
    for k in (*attrs, 'hn', 'hp'):
        hi.data.materials.clear(); hi.data.materials.append(_emit_mat(k)); run(k, 'EMIT', 4)
    run('lp', 'EMIT', 1, _emit_mat('lp')); run('ln', 'EMIT', 1, _emit_mat('ln'))
    hi.data.materials.clear(); hi.data.materials.append(plain)
    run('nrm', 'NORMAL', 4)
    if ao:   # 遮蔽只算高模自己（一起算的話，浮在高模外面一點點的低模會把它整片擋黑），每個頂點算一次再轉到貼圖
        _attr(hi, 'ao', np.ones_like(Vh)); hi.data.color_attributes.active_color = hi.data.color_attributes['ao']; lo.hide_render = True; only(hi); s.cycles.samples = int(np.clip(ao * 2 * 3e5 / len(Vh), 8, ao * 2))      # 每個頂點有約六個角各取樣一次，頂點很多時不用那麼多
        bpy.ops.object.bake(type='AO', target='VERTEX_COLORS', use_selected_to_active=False, use_clear=True); lo.hide_render = False
        av = np.empty(len(Vh) * 4, np.float32); hi.data.color_attributes['ao'].data.foreach_get('color', av)
        ed = np.empty(len(hi.data.edges) * 2, np.int32); hi.data.edges.foreach_get('vertices', ed); i, j = np.r_[ed[::2], ed[1::2]], np.r_[ed[1::2], ed[::2]]; g = av[::4].copy(); n = np.maximum(np.bincount(i, minlength=len(g)), 1)
        for _ in range(4): m = np.bincount(i, g[j], len(g)) / n; g = np.where(g < m - 0.06, m, g)   # 比四周暗一截的單點是雜點，抹掉
        g = np.bincount(i, g[j], len(g)) / n * 0.5 + g * 0.5; av[:] = np.repeat(g, 4)
        hi.data.color_attributes['ao'].data.foreach_set('color', av)
        hi.data.materials.clear(); hi.data.materials.append(_emit_mat('ao')); run('ao', 'EMIT', 4)
    used = out['lp'].min(-1) > 0.05; P = (out['lp'][used] - 0.1) / 0.8 * sc + c0; N = (out['ln'][used] - 0.5) / 0.4; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-6); hn = (out['hn'][used] - 0.5) / 0.4
    bad = (out['orm'][used][:, 0] < 0.9) | ((hn * N).sum(1) < 0.25) | (out['nrm'][used][:, 2] < 0.55); w = 3 * cage
    near = nearest(Vh, Nh, P, N, w)
    hp = (out['hp'][used] - 0.1) / 0.8 * sc + c0; far = np.linalg.norm(hp - P, axis=1) > np.linalg.norm(Vh[near] - P, axis=1) + 0.3 * cage; bad |= far   # 打到前面另一層（例如垂在領口前的頭髮）
    for k in attrs:
        at = np.empty(len(Vh) * 4, np.float32); hi.data.color_attributes[k].data.foreach_get('color', at); a = out[k][used]; a[bad] = at.reshape(-1, 4)[near[bad], :3]; out[k][used] = a
    a = out['nrm'][used]; a[bad] = (0.5, 0.5, 1); out['nrm'][used] = a
    if ao: a = out['ao'][used]; a[bad] = av.reshape(-1, 4)[near[bad], :3]; out['ao'][used] = a
    if look:
        from scipy.spatial import cKDTree
        Q = np.where((bad & (np.linalg.norm(hp - P, axis=1) > cage))[:, None], P, hp); d, j = cKDTree(Vh).query(Q, k=4, workers=-1); w = (np.einsum('ijk,ik->ij', Nh[j], N) > 0.2) / (d + 1e-4); lone = w.sum(1) == 0; j[lone] = near[lone, None]; w[lone] = 1; w /= w.sum(1, keepdims=True); Nq = np.einsum('ijk,ij->ik', Nh[j], w); Nq /= np.maximum(np.linalg.norm(Nq, axis=1, keepdims=True), 1e-6)
        c, r, mt, e, n = detail(Q, Nq, (j, w), used, look, fields, out['nrm'][used]); out['col'], out['emi'] = np.zeros_like(out['nrm']), np.zeros_like(out['nrm']); out['col'][used] = c; out['emi'][used] = e; out['nrm'][used] = n; o = out['orm'][used]; o[:, 1], o[:, 2] = np.clip(r, 0.05, 1), np.clip(mt, 0, 1); out['orm'][used] = o
    med = ndimage.median_filter(out['nrm'], size=(3, 3, 1)); odd = np.abs(out['nrm'] - med).max(2) > 0.12; odd &= ndimage.uniform_filter(odd.astype(np.float32), 5) * 25 < 5.5; out['nrm'][odd] = med[odd]      # 射線偶爾打到別片的孤立壞點，在光滑的皮膚上會變成白點
    if fields and 'bare' in fields:      # 光滑的皮膚上，稍大的壞點也要清掉
        b = np.zeros(used.shape, np.float32); b[used] = (fields['bare'][j] * w).sum(1); med = ndimage.median_filter(out['nrm'], size=(11, 11, 1)); lab, n_ = ndimage.label(ndimage.binary_dilation((np.abs(out['nrm'] - med).max(2) > 0.035) & (b > 0.9))); odd = (np.bincount(lab.ravel(), minlength=n_ + 1) < 140)[lab] & (lab > 0); out['nrm'][odd] = med[odd]
    print(f'  used {used.mean() * 100:.0f}%  miss {(out["orm"][used][:, 0] < 0.9).mean() * 100:.1f}%  back {((hn * N).sum(1) < 0.25).mean() * 100:.1f}%  other {far.mean() * 100:.1f}%  fixed {bad.mean() * 100:.1f}%')
    if paint:
        a, o = out['col'][used], out['orm'][used]; paint(P, N, near, a, o); out['col'][used] = a; out['orm'][used] = o
    lo.hide_render = True; return out, used


def half(a): return a.reshape(a.shape[0] // 2, 2, a.shape[1] // 2, 2, -1).mean((1, 3))


def srgb(a): a = np.clip(a, 0, 1); return np.where(a <= 0.0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - 0.055)


def arrays(lo):
    """低模 → 依（頂點, UV）拆開的頂點陣列。"""
    me = lo.data; me.calc_loop_triangles(); nl = len(me.loops)
    co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    vi = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', vi)
    uv = np.empty(nl * 2, np.float32); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
    nr = np.empty(nl * 3, np.float32); me.corner_normals.foreach_get('vector', nr); nr = nr.reshape(-1, 3)
    tl = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('loops', tl)
    ln = np.linalg.norm(nr, axis=1); nr[ln < 0.5] = (0, 1, 0)   # 退化三角形沒有法線
    key = np.column_stack([vi, np.round(uv * 16384).astype(np.int32), np.round(nr * 64).astype(np.int32)])
    _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.ravel()
    return co[vi[first]], nr[first], uv[first], inv[tl].reshape(-1, 3), vi[first]


def _img(a, q, mode='WEBP'):
    b = io.BytesIO(); Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)).save(b, mode, quality=q, method=6); return b.getvalue()


def webp(a, q, size):
    """0～1 的 RGB(A) 陣列 → 指定邊長的 WebP（透明處的顏色照樣保留）。"""
    b = io.BytesIO(); im = Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)); im = im if im.width == size else im.resize((size, size), Image.BOX); im.save(b, 'WEBP', quality=q, method=6, exact=True); return b.getvalue()


def write_glb(name, prims, bones=None):
    """prims：[{ pos, nrm, uv, idx, joints?, weights?, tex: {col,nrm,orm,emi}, mat: {...} }]；bones：[(名稱, 父, 世界座標)]。"""
    bin_, views, accs, images, textures, mats, meshes = bytearray(), [], [], [], [], [], []
    def view(data, target=None):
        while len(bin_) % 4: bin_.append(0)
        views.append(dict(buffer=0, byteOffset=len(bin_), byteLength=len(data), **({'target': target} if target else {}))); bin_.extend(data); return len(views) - 1
    def acc(a, ctype, typ, norm=False, target=34962, mm=False):
        d = dict(bufferView=view(a.tobytes(), target), componentType=ctype, count=len(a) if typ != 'SCALAR' else a.size, type=typ)
        if norm: d['normalized'] = True
        if mm: d['min'] = [float(x) for x in a.min(0)]; d['max'] = [float(x) for x in a.max(0)]
        accs.append(d); return len(accs) - 1
    def tex(data):
        images.append(dict(bufferView=view(data), mimeType='image/webp')); textures.append(dict(extensions=dict(EXT_texture_webp=dict(source=len(images) - 1)))); return len(textures) - 1
    for p in prims:
        big = len(p['pos']) > 65535
        at = dict(POSITION=acc(p['pos'].astype('<f4'), 5126, 'VEC3', mm=True),
                  NORMAL=acc(np.pad((p['nrm'] * 127).round().astype(np.int8), ((0, 0), (0, 1))), 5120, 'VEC3', True),
                  TEXCOORD_0=acc((np.clip(np.column_stack([p['uv'][:, 0], 1 - p['uv'][:, 1]]), 0, 1) * 65535).round().astype('<u2'), 5123, 'VEC2', True))
        views[accs[at['NORMAL']]['bufferView']]['byteStride'] = 4
        if bones: at['JOINTS_0'] = acc(p['joints'].astype(np.uint8), 5121, 'VEC4'); at['WEIGHTS_0'] = acc(p['weights'].astype(np.uint8), 5121, 'VEC4', True)
        idx = acc(p['idx'].astype('<u4' if big else '<u2').ravel(), 5125 if big else 5123, 'SCALAR', target=34963)
        m = dict(name=p.get('name', name), pbrMetallicRoughness=dict(baseColorTexture=dict(index=tex(p['tex']['col'])), metallicRoughnessTexture=dict(index=tex(p['tex']['orm']))), normalTexture=dict(index=tex(p['tex']['nrm'])))
        if 'emi' in p['tex']: m['emissiveTexture'] = dict(index=tex(p['tex']['emi'])); m['emissiveFactor'] = [1, 1, 1]
        m.update(p.get('mat', {})); mats.append(m)
        meshes.append(dict(attributes=at, indices=idx, material=len(mats) - 1))
    g = dict(asset=dict(version='2.0', generator='ff14-trainer art'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(name=name, mesh=0)], meshes=[dict(primitives=meshes)],
             materials=mats, images=images, textures=textures, extensionsUsed=['EXT_texture_webp'], extensionsRequired=['EXT_texture_webp'])
    if bones:
        names = [b[0] for b in bones]; pos = {b[0]: np.array(b[2], float) for b in bones}
        for n, par, p in bones:
            g['nodes'].append(dict(name=n, translation=[float(x) for x in (pos[n] - (pos[par] if par else 0))], **({'children': [names.index(c[0]) + 1 for c in bones if c[1] == n]} if any(c[1] == n for c in bones) else {})))
        ibm = np.array([[1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, -pos[n][0], -pos[n][1], -pos[n][2], 1] for n in names], '<f4')
        g['skins'] = [dict(joints=list(range(1, len(names) + 1)), inverseBindMatrices=acc(ibm, 5126, 'MAT4', target=None))]
        g['nodes'][0]['skin'] = 0; g['scenes'][0]['nodes'] += [i + 1 for i, b in enumerate(bones) if not b[1]]
    g['bufferViews'] = views; g['accessors'] = accs
    while len(bin_) % 4: bin_.append(0)
    g['buffers'] = [dict(byteLength=len(bin_))]
    j = json.dumps(g, separators=(',', ':'), ensure_ascii=False).encode(); j += b' ' * (-len(j) % 4)
    os.makedirs(OUT, exist_ok=True); path = os.path.join(OUT, name + '.glb')
    with open(path, 'wb') as f: f.write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(bin_)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(bin_), b'BIN\0') + bin_)
    print(f'{name}.glb {os.path.getsize(path) // 1024} KB'); return path


def top4(W):
    """(n, 骨頭數) 權重 → 每頂點 4 根骨頭，8 位元、總和 255。"""
    W = np.pad(W, ((0, 0), (0, max(0, 4 - W.shape[1]))))
    i = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, i, 1); w = w / w.sum(1, keepdims=True); q = np.round(w * 255).astype(int); q[:, 0] += 255 - q.sum(1)
    i[q == 0] = 0   # 沒用到的欄位一律指向第 0 根骨頭
    return i, q


def tris(ob):
    me = ob.data; co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); vi = np.empty(len(me.polygons) * 3, np.int32); me.loops.foreach_get('vertex_index', vi)
    return co.reshape(-1, 3), vi.reshape(-1, 3)


def finish(name, parts, bones, size=1024, ao_mix=0.75, extra=(), mirror=False):
    """整條流程：高模 → assets/<name>.glb。parts：一或多件，各自減面、各自烘焙（互不沾色），最後合成同一張貼圖、同一個網格；extra：另外附上、已經有貼圖的塊（頭）。每件：
    V、F、col、rough、metal、emi；weights：{骨頭: 每個高模頂點的權重}；tris 三角形數；cage 射線往外退多少；normal(P, N)：自訂頂點法線（不烘凹凸），要一起給 ao 遮蔽的強度；soften 減面前磨平次數；
    hide(P)：回傳要丟掉的頂點（整片三角形都看不見就不要）；front(中心)：自成一塊 UV 的面；gain(中心)：像素密度倍率；paint：直接畫貼圖；look(P, N, fields)：每個像素重新算顏色與細凹凸（fields 是高模頂點上的材質、曲率）。"""
    from scipy.spatial import cKDTree
    t = time.time(); reset(); his, low = [], []
    if mirror: parts = [crop(p) for p in parts]      # 左右完全對稱：只烘右半邊，最後複製到左邊、共用貼圖
    for i, p in enumerate(parts):
        n = len(p['V']); his.append(to_object(f'hi{i}', p['V'], p['F'], dict(col=np.asarray(p['col']), orm=np.column_stack([np.ones(n), p['rough'], p['metal']]), emi=np.asarray(p['emi']))))
        lo = lowpoly(p['V'], p['F'], p['tris'], p.get('soften', 2), p.get('keep')); mirror and bisect(lo); P, I = tris(lo); bpy.data.objects.remove(lo); bpy.context.view_layer.update()
        if 'hide' in p: I = I[~p['hide'](P)[I].all(1)]; u, inv = np.unique(I, return_inverse=True); P, I = P[u], inv.reshape(-1, 3).astype(np.int32)
        low.append((P, I))
    nv, nf = np.cumsum([0] + [len(P) for P, _ in low]), np.cumsum([0] + [len(I) for _, I in low]); cen = [P[I].mean(1) for P, I in low]
    pick = lambda k, dflt: np.concatenate([p[k](c) if k in p else np.full(len(c), dflt) for p, c in zip(parts, cen)])
    ch = [charts(p, P, I) if 'id' in p.get('fields', {}) else (np.full(len(I), -1), np.zeros(len(I), bool)) for p, (P, I) in zip(parts, low)]; chart, back = (np.concatenate(x) for x in zip(*ch))
    lo = to_object('low', np.vstack([P for P, _ in low]), np.vstack([I + o for (_, I), o in zip(low, nv)])); unwrap(lo, size, front=pick('front', False), gain=pick('gain', 1.0) * np.where(back, 0.6, 1), chart=chart); lo.hide_render = True
    uv = np.empty(nf[-1] * 6, np.float32); lo.data.uv_layers['uv'].data.foreach_get('uv', uv); uv = uv.reshape(-1, 6); print(f'  low {nf[-1]} tris  {time.time() - t:.0f}s')
    m, used = {}, np.zeros((size, size), bool); alls = tris(lo)[1]
    for i, p in enumerate(parts):
        f = slice(nf[i], nf[i + 1]); one = to_object(f'lo{i}', low[i][0], alls[f] - nv[i]); one.data.uv_layers.new(name='uv').data.foreach_set('uv', uv[f].ravel())
        out, u = bake(his[i], one, size, p['cage'], attrs=('orm',) if 'look' in p else ('col', 'orm', 'emi'), paint=p.get('paint'), look=p.get('look'), fields=p.get('fields')); used |= u
        if 'normal' in p: out['nrm'][:] = (0.5, 0.5, 1); out['ao'] = 1 - p['ao'] * (1 - out['ao'])
        for k, a in out.items(): m.setdefault(k, np.zeros_like(a))[u] = a[u]
    idx = ndimage.distance_transform_edt(~used, return_distances=False, return_indices=True)   # 塊的外圍往外延伸，縮小貼圖時才不會滲進黑邊
    m = {k: a[idx[0], idx[1]] for k, a in m.items()}; print(f'  baked {time.time() - t:.0f}s')
    P, N, UV, I, src = arrays(lo); names = [b[0] for b in bones]; J, Q = np.zeros((len(P), 4), int), np.zeros((len(P), 4), int)
    for i, p in enumerate(parts):
        s = (src >= nv[i]) & (src < nv[i + 1]); Wh = np.column_stack([p['weights'].get(k, np.zeros(len(p['V']))) for k in names]); W = Wh[cKDTree(p['V']).query(P[s], k=12, workers=-1)[1]].mean(1)
        if 'normal' in p: N[s] = p['normal'](P[s], N[s])
        W[W < 0.02] = 0; J[s], Q[s] = top4(W + 1e-9 * (np.arange(len(names)) == 0))
    if mirror:
        mid = np.abs(P[:, 0]) < 1e-5; N[mid, 0] = 0; N[mid] /= np.linalg.norm(N[mid], axis=1, keepdims=True) + 1e-9; flip = np.array((-1, 1, 1), P.dtype); swap = np.array([names.index(k[:-1] + {'R': 'L', 'L': 'R'}[k[-1]] if k.endswith(('.R', '.L')) else k) for k in names])
        I = np.concatenate([I, I[:, ::-1] + len(P)]) if I.ndim == 2 else np.concatenate([I, I.reshape(-1, 3)[:, ::-1].ravel() + len(P)]); P, N, UV, J, Q = np.concatenate([P, P * flip]), np.concatenate([N, N * flip]), np.concatenate([UV, UV]), np.concatenate([J, swap[J]]), np.concatenate([Q, Q])
    a = m['ao'][..., :1]; c = m['col'] * (1 - ao_mix + ao_mix * a)
    orm = m['orm'].copy(); orm[..., 0] = a[..., 0]
    tex = dict(col=_img(srgb(c), 84), nrm=_img(m['nrm'], 86), orm=_img(half(orm), 78))
    if max(np.max(p['emi']) for p in parts) > 0: tex['emi'] = _img(half(srgb(m['emi'])), 80)
    if os.environ.get('ART_DEBUG'):
        for k, a in m.items(): Image.fromarray((np.clip(srgb(a) if k in ('col', 'emi') else a, 0, 1) * 255).astype(np.uint8)).save(f'{TMP}/{name}_{k}.png')
    path = write_glb(name, [dict(pos=P, nrm=N, uv=UV, idx=I, joints=J, weights=Q, tex=tex), *extra], bones); print(f'  {time.time() - t:.0f}s'); return path
