"""角色的頭：VRoid Studio 官方樣本角色（CC0，可自由使用與修改）的臉、眼睛、頭髮、脖子，換膚色、髮色、瞳色後接到我們的身體上。
輸出一塊獨立的網格＋一張合併貼圖（鏤空的睫毛、眉毛用 alpha test）。來源檔第一次用時自動下載到 .cache/，並核對雜湊。"""
import hashlib, os, urllib.request
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
import bake
from bake import srgb
from sculpt import rgb, mix, smooth
from vrm import Vrm

URL = 'https://raw.githubusercontent.com/madjin/vrm-samples/e16eb187100149a315ad92c3c9968f1d5baa6c7d/vroid/beta/'
FILES = {
    'Sendagaya_Shino': '1e177c1a7b14f783a9c48395831db8616260d3bddd4154cb2784b779adca49b5', 'Sendagaya_Shibu': 'b7bcad5e5890abc4d7c65f9afc31da2445db03197d44f1ec10447f9db5abeaff',
    'HairSample_Female': 'adfd242317aaabc773f31f7fff7b013979fbb5baa47e97427a78913d9cb4e979', 'HairSample_Male': '7aeca142dabbc26ba0f5b9c998c8f3cb6df341287d67788427ac837223785a3f',
    'Sakurada_Fumiriya': 'd8fb05f33e377df028cb6b9d58c441ce68326c41fa23f6c735d40c65ae3dc710', 'Victoria_Rubin': 'b1372131bdbf233f46320146d565f342a7e4f6f4b8f2aefb301f1a283ec07e1e',
    'Vita': 'f2bf78f28a24e2f75f5ca0b6c3b646654c394e4b03592dfaa0d0633ef0972b4d',
}
# 每個角色用誰的臉、誰的頭髮。scale：頭的大小；eye：眼睛縮小的比例；tris：頭髮三角形上限；skip：不要的頭髮材質（髮飾）；drop：不要的髮束編號（呆毛、貓耳、髮飾）
# tail＝(誰的, 左側髮束, 右側髮束, 往後轉幾度, 位移, 放大)：把雙馬尾併到腦後變成一束；hat＝(帽口高度, 半徑, 高, 前後傾斜)：帽子裡的頭髮壓平；mark：臉上的紅紋
TAIL = (tuple(range(50, 54)) + tuple(range(58, 62)), tuple(range(54, 58)) + tuple(range(62, 66)))
HEADS = {
    'MT': dict(face='Sakurada_Fumiriya', hair='Sakurada_Fumiriya', scale=0.95, eye=0.04, tris=5000),
    'OT': dict(face='HairSample_Male', hair='Sakurada_Fumiriya', scale=0.95, eye=0.1, tris=5200, tail=('HairSample_Female', *TAIL, 78, (0, 0.0, -0.045), 1.0)),
    'H1': dict(face='Sendagaya_Shino', hair='Sendagaya_Shino', scale=0.96, eye=0.14, tris=5500, skip='HAIR_02'),
    'H2': dict(face='Sakurada_Fumiriya', hair='HairSample_Male', scale=0.95, eye=0.02, tris=4600, drop=(23,), hat=(0.146, 0.108, 0.068, 0.1)),
    'D1': dict(face='HairSample_Male', hair='HairSample_Male', scale=0.95, eye=0.04, tris=5000, drop=(23,)),
    'D2': dict(face='HairSample_Female', hair='HairSample_Female', scale=0.96, eye=0.12, tris=5200, drop=(0, 1, 2, 3, 4, 5) + TAIL[0] + TAIL[1], tail=('HairSample_Female', *TAIL, 80, (0, 0.035, -0.05), 1.15)),
    'D3': dict(face='Victoria_Rubin', hair='HairSample_Female', scale=0.96, eye=0.12, tris=5500, drop=(0, 1, 2, 3, 4, 5) + TAIL[0] + TAIL[1], tail=('HairSample_Female', *TAIL, 14, (0, -0.085, -0.012), 1.35), hat=(0.152, 0.109, 0.1, 0.1)),
    'D4': dict(face='Sendagaya_Shibu', hair='Sendagaya_Shibu', scale=0.96, eye=0.13, tris=4800, drop=(40, 41, 42), hat=(0.154, 0.109, 0.13, 0.13)),
    'LA': dict(face='Sakurada_Fumiriya', hair='Vita', scale=0.96, eye=0.16, tris=5200, drop=(51, 52, 56, 64), mark=0xa81c20),
    'GA': dict(face='Sendagaya_Shino', hair='Sendagaya_Shino', scale=0.96, eye=0.16, tris=0, lid=0x2f6a4c, slit=(0.38, 0.3), fierce=0.5, glow=0.6, pale=0.9),   # 迦樓羅：只借臉（細長上挑的眼），頭髮與羽冠用羽毛做
}
JOINT = np.array([0, 1.64, -0.005])   # 頭的關節在我們骨架上的位置（對準 VRoid 的頭骨）
# 合併貼圖 1024×1024 的配置：(x, y, 寬, 高)
SLOT = dict(face=(0, 0, 512, 512), hair=(512, 0, 384, 768), back=(0, 768, 256, 256), iris=(0, 512, 512, 256), brow=(256, 768, 512, 85), line=(256, 853, 512, 85), lash=(256, 938, 512, 86), white=(896, 0, 128, 64), mouth=(896, 64, 128, 128), skin=(896, 192, 128, 128))
SIZE = 1024


def source(name):
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.cache', name + '.vrm')
    if not os.path.exists(p): os.makedirs(os.path.dirname(p), exist_ok=True); urllib.request.urlretrieve(URL + name + '.vrm', p)
    assert hashlib.sha256(open(p, 'rb').read()).hexdigest() == FILES[name], name + '：雜湊不符'
    return Vrm(p)


def lin(a): return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)


def grade(t, *c):
    """0～1 → 依序經過幾個線性顏色的漸層。"""
    x = np.linspace(0, 1, len(c)); return np.stack([np.interp(t, x, [q[i] for q in c]) for i in range(3)], -1)


def resize(a, w, h):
    """縮放 RGBA（顏色先乘 alpha，鏤空的邊才不會混進底色）。a 的顏色是線性的。"""
    p = np.dstack([a[..., :3] * a[..., 3:], a[..., 3]]); p = np.dstack([np.asarray(Image.fromarray(p[..., i].astype(np.float32)).resize((w, h), Image.BOX if w < a.shape[1] else Image.BICUBIC)) for i in range(4)])
    al = p[..., 3:]; c = p[..., :3] / np.maximum(al, 1e-4); hole = al[..., 0] < 0.02
    if hole.any() and not hole.all(): i = ndimage.distance_transform_edt(hole, return_distances=False, return_indices=True); c = c[i[0], i[1]]   # 透明處填上最近的顏色
    return np.dstack([np.clip(c, 0, 1), np.clip(al, 0, 1)])


def paint(face, hair, L, mark=None, lid=None, pale=0):
    """各部位的貼圖重新上色 → {部位: 線性 RGBA}。"""
    tex = {}; skin, dark, light, gem = rgb(L['skin']), *map(rgb, L['hair']), rgb(L['gem'])
    def img(src, mesh, key):
        q = next(q for q in src.prims(mesh) if key in q['name'] and np.ptp(src.image(q['tex'])[..., 3]) + src.image(q['tex'])[..., 3].max() > 0); a = src.image(q['tex']); return np.dstack([lin(a[..., :3]), a[..., 3]])
    grey = lambda a: srgb(a[..., :3]).mean(-1)
    f = img(face, 'Face', 'Face_00_SKIN'); base = np.median(f[300:620, 300:724, :3].reshape(-1, 3), 0); tone = np.minimum(skin * 1.1, 0.95) / base; f[..., :3] = np.clip(f[..., :3] * tone, 0, 1); tex['face'] = f
    if pale: g_ = (f[..., :3] / np.maximum(np.minimum(skin * 1.1, 0.95), 1e-3)).mean(-1, keepdims=True); f[..., :3] = mix(f[..., :3], np.minimum(skin * 1.1, 0.95) * g_ ** 1.6, pale)     # 去掉人類皮膚的紅潤，陰影壓深
    if lid is not None:   # 眼影：眼睛上方往外側挑，唇色加深
        h, w = f.shape[:2]; Y, X = np.mgrid[0:h, 0:w]; x = np.abs((X + 0.5) / w - 0.5) / 4.02; y = (0.757 - 0.03 - (Y + 0.5) / h) / 3.96; up = y - 0.068 - 0.28 * (x - 0.034); m = smooth(0.022, 0.004, np.abs(up)) * smooth(0.012, 0.03, x) * smooth(0.085, 0.055, x); m = np.maximum(m, smooth(0.0035, 0.0008, np.abs(y - 0.05 - 0.55 * (x - 0.05))) * smooth(0.05, 0.056, x) * smooth(0.082, 0.07, x))[..., None] * 0.75; f[..., :3] = f[..., :3] * (1 - m) + rgb(lid) * m
    if mark:   # 臉上的紅紋：額頭一道尖紋、眼睛下面各兩道爪痕（貼圖座標約為 u＝0.5＋4.02x、v＝0.757−3.96y−0.37z）
        h, w = f.shape[:2]; Y, X = np.mgrid[0:h, 0:w]; x = np.abs((X + 0.5) / w - 0.5) / 4.02; y = (0.757 - 0.03 - (Y + 0.5) / h) / 3.96; line = lambda x0, y0, x1, y1, r: smooth(0.0011, -0.0004, np.hypot(x - x0 - (x1 - x0) * (t := np.clip(((x - x0) * (x1 - x0) + (y - y0) * (y1 - y0)) / ((x1 - x0) ** 2 + (y1 - y0) ** 2), 0, 1)), y - y0 - (y1 - y0) * t) - r * (1 - t))
        m = np.max([line(0.034, 0.036, 0.045, -0.004, 0.0034), line(0.05, 0.038, 0.06, 0.006, 0.0028), line(0.0, 0.118, 0.0, 0.088, 0.0038), line(0.013, 0.122, 0.008, 0.1, 0.0026)], 0)[..., None]; f[..., :3] = f[..., :3] * (1 - m * 0.92) + rgb(mark) * m * 0.92
    tex['skin'] = np.dstack([np.tile(np.minimum(skin * 1.0, 0.95), (8, 8, 1)), np.ones((8, 8))])
    def hairy(a):   # 原圖髮根髮尾有很重的漸層，抹掉大半只留髮絲，再套上兩個髮色
        g = grey(a); row = g.mean(1, keepdims=True); g = g - (row - row.mean()) * 0.93; mid = np.median(g[a[..., 3] > 0.5]); wide = max(np.ptp(np.percentile(g[a[..., 3] > 0.5], (3, 97))), 0.62); return np.dstack([grade(np.clip(0.62 + (g - mid) / wide, 0, 1), dark * 0.85, mix(dark, light, 0.55), light), a[..., 3]])
    tex['hair'] = hairy(img(hair, 'Hair', 'HAIR')); tex['back'] = hairy(img(hair, 'Body', 'HairBack')) if any('HairBack' in q['name'] for q in hair.prims('Body')) else tex['hair']
    a = img(face, 'Face', 'EyeIris'); g = grey(a); c = grade(np.clip(g * 1.25, 0, 1), gem * 0.01 + 0.002, gem * 0.1 + 0.004, gem * 0.75, gem * 0.55 + 0.45); h = img(face, 'Face', 'EyeHighlight'); w = np.clip(h[..., 3:] * 1.2, 0, 1) * (grey(h) > 0.6)[..., None]
    tex['iris'] = np.dstack([mix(c, np.ones(3), w), np.maximum(a[..., 3], w[..., 0])])
    line = mix(dark, np.array([0.05, 0.016, 0.014]), 0.6) * 0.8
    for k, key in (('line', 'FaceEyeline'), ('lash', 'FaceEyelash')):
        a = next(q for q in face.prims('Face') if key in q['name']); a = face.image(a['tex']); g = a[..., :3].mean(-1, keepdims=True); tex[k] = np.dstack([line * (0.15 + 1.5 * g), a[..., 3]])
    a = img(face, 'Face', 'FaceBrow'); tex['brow'] = np.dstack([np.broadcast_to(mix(dark, light, 0.3) * 0.7, a[..., :3].shape), np.clip(a[..., 3] * 1.6, 0, 1)])
    a = img(face, 'Face', 'EyeWhite'); tex['white'] = np.dstack([np.clip(a[..., :3] * 0.92, 0, 1), a[..., 3]]); tex['mouth'] = np.dstack([np.tile(skin * (0.28, 0.1, 0.09), (8, 8, 1)), np.ones((8, 8))])   # 嘴一直閉著：裡面全部用唇縫的顏色，才不會露出一條白牙
    return tex


def decimate(V, T, UV, target):
    """頭髮減面：丟掉朝頭裡面的那一側（材質是雙面的，看不出來），再用 Blender 收合。回傳 (V, T, UV)，頂點已依 UV 拆開。"""
    import bpy
    n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); a = np.linalg.norm(n, axis=1); n /= np.maximum(a, 1e-12)[:, None]; T = T[(a > 1e-9) & ((n * outward(V[T].mean(1))).sum(1) > -0.3)]
    ob = bake.to_object('hair', V, T); me = ob.data; lay = me.uv_layers.new(name='uv'); lay.data.foreach_set('uv', UV[T].reshape(-1, 2).astype(np.float32).ravel()); bake.only(ob)
    m = ob.modifiers.new('w', 'WELD'); m.merge_threshold = 1e-5; bpy.ops.object.modifier_apply(modifier='w')
    if len(me.polygons) > target: m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = target / len(me.polygons); bpy.ops.object.modifier_apply(modifier='d')
    m = ob.modifiers.new('t', 'TRIANGULATE'); bpy.ops.object.modifier_apply(modifier='t'); me = ob.data
    P, I = bake.tris(ob); uv = np.empty(len(I) * 6, np.float32); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); bpy.data.objects.remove(ob)
    key = np.column_stack([I.ravel(), np.round(uv * 8192).astype(np.int64)]); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    return P[I.ravel()[first]], inv.reshape(-1, 3), uv[first]


def outward(P):
    """從頭（往下延伸成身體中軸）朝外的方向。"""
    c = np.column_stack([np.zeros(len(P)), np.clip(P[:, 1], -9, JOINT[1] + 0.09), np.full(len(P), -0.005)]); d = P - c; return d / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6)


def push(P, dist):
    """把插進身體、衣服裡的頭髮推到表面外；越往下留越多空隙（會晃）。最後把位移抹勻，不會在肩膀上折一道。"""
    P = P.astype(np.float64); Q = P.copy(); e = 0.004; low = np.flatnonzero(P[:, 1] < JOINT[1] + 0.02); gap = 0.01 + 0.022 * smooth(JOINT[1] - 0.04, JOINT[1] - 0.2, P[:, 1])
    near = cKDTree(P[low]).query(P[low], k=min(40, len(low)))[1]
    def out(times):
        for _ in range(times):
            d = dist(Q[low]); i, d = low[d < gap[low]], d[d < gap[low]]
            if not len(i): break
            g = np.column_stack([dist(Q[i] + np.eye(3)[k] * e) - dist(Q[i] - np.eye(3)[k] * e) for k in range(3)]); g = g * (1, 0.15, 1) + outward(Q[i]) * (1, 0, 1) * 1e-3; Q[i] += g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9) * np.minimum(gap[i] - d, 0.03)[:, None]
    out(8)
    for _ in range(3): D = (Q - P)[low]; Q[low] = P[low] + np.where(np.linalg.norm(D, axis=1, keepdims=True) > 1e-5, 0.35, 0.0) * D + D[near].mean(1) * np.where(np.linalg.norm(D, axis=1, keepdims=True) > 1e-5, 0.65, 1.0); out(2)
    return Q


def origin(v):
    """VRoid 頭關節的位置。"""
    g = v.g['nodes']; par = {c: i for i, x in enumerate(g) for c in x.get('children', [])}; i = next(i for i, x in enumerate(g) if x.get('name') == 'J_Bip_C_Head'); p = np.zeros(3)
    while i is not None: p += g[i].get('translation', (0, 0, 0)); i = par.get(i)
    return p * (-1, 1, -1)


def placed(job):
    """擺好位置的臉 (V, F)，給面罩量身用。"""
    o = HEADS[job]; v = source(o['face']); q = next(q for q in v.prims('Face') if 'Face_00_SKIN' in q['name']); V, F, n = [], [], 0
    for q in v.prims('Face'):
        if 'Face_00_SKIN' in q['name']: V.append((q['V'] - origin(v)) * o['scale'] + JOINT); F.append(q['F'] + n); n += len(q['V'])
    return np.vstack(V), np.vstack(F)


def under_hat(V, hat):
    """帽口以上的頭髮壓進帽子裡。"""
    y0, R, H, tl = hat; p = V - JOINT; h = p[:, 1] - y0 - tl * p[:, 2]; k = smooth(-0.03, 0.004, h); q = np.sqrt((p[:, 0] ** 2 + p[:, 2] ** 2) / R ** 2 + (np.maximum(h, 0) / H) ** 2); f = np.minimum(1, 0.96 / np.maximum(q, 1e-6)); f = 1 - k * (1 - f); return JOINT + np.column_stack([p[:, 0] * f, p[:, 1] - np.maximum(h, 0) * (1 - f), p[:, 2] * f])


def build(job, L, bones, body):
    """→ write_glb 用的一塊：{ pos, nrm, uv, idx, joints, weights, tex, mat }。body：身體的 Sculpt（用來避開衣服）。"""
    o = HEADS[job]; face = source(o['face']); hair = source(o['hair']) if o['hair'] != o['face'] else face; names = [b[0] for b in bones]; out = []
    def fit(v, V): return (V - origin(v)) * o['scale'] + JOINT
    white = fit(face, next(q['V'] for q in face.prims('Face') if 'EyeWhite' in q['name'])); eye = white[white[:, 0] > 0].mean(0)
    def small(V):   # 眼睛縮小一點（眼皮、睫毛、眼珠一起，往外漸漸不動）
        V = V.copy(); c = eye * np.where(V[:, :1] > 0, 1, -1) ** np.array([1, 0, 0]); d = np.linalg.norm((V - c) * (0.75, 1, 0.5), axis=1); k = 1 - o['eye'] * smooth(0.062, 0.026, d); V[:, :2] = c[:, :2] + (V[:, :2] - c[:, :2]) * k[:, None]
        if 'slit' in o: f = smooth(0.06, 0.024, d); q = V - c; V[:, 1] = c[:, 1] + q[:, 1] * (1 - o['slit'][0] * f) + o['slit'][1] * f * (np.abs(V[:, 0]) - eye[0])   # 眼睛壓扁、眼尾往上挑
        return V
    def calm(V, N, k=0.72): r = (V - JOINT - (0, 0.075, -0.012)) / (0.09, 0.13, 0.11); N = N * (1 - k) + r / np.linalg.norm(r, axis=1, keepdims=True) * k; return N / np.linalg.norm(N, axis=1, keepdims=True)   # 臉照一顆蛋的形狀受光：明暗是一整片，鼻子嘴巴旁不會有髒陰影
    def add(slot, V, N, T, UV, W): out.append((slot, V, N, T, UV, W))
    def one(n, **kw): W = np.zeros((n, len(names))); [W.__setitem__((slice(None), names.index(k)), w) for k, w in kw.items()]; return W
    # 臉、耳朵、眼睛
    KEY = dict(Face_00_SKIN='face', FaceMouth='mouth', EyeWhite='white', EyeIris='iris', FaceEyeline='line', FaceEyelash='lash', FaceBrow='brow')
    for q in face.prims('Face'):
        k = next((s for key, s in KEY.items() if key in q['name']), None)
        if k is None or face.image(q['tex'])[..., 3].max() == 0: continue   # 反光點已畫進虹膜；男生沒有睫毛
        V = small(fit(face, q['V']))
        if k == 'brow' and 'fierce' in o: V[:, 1] += o['fierce'] * (np.abs(V[:, 0]) - eye[0]) - 0.005   # 眉頭壓低、眉尾揚起
        add(k, V, calm(V, q['N']), q['F'], q['UV'], one(len(q['V']), head=1))
    # 脖子與頭皮：權重照原本的，胸口以下蓋在衣服裡的不要
    sj = [face.g['nodes'][i].get('name') for i in face.g['skins'][0]['joints']]; to = lambda n: 'head' if n == 'J_Bip_C_Head' else 'neck' if n == 'J_Bip_C_Neck' else 'chest'; idx = np.array([names.index(to(n)) for n in sj])
    for q in face.prims('Body'):
        if 'Body_00_SKIN' not in q['name']: continue
        V = fit(face, q['V']); keep = (V[:, 1] > JOINT[1] - 0.2) & (np.abs(V[:, 0]) < 0.1); T = q['F'][keep[q['F']].all(1)]
        if not len(T): continue
        inside = body.dist(V) < -0.008; T = T[~inside[T].all(1)]
        W = np.zeros((len(V), len(names))); [np.add.at(W, (np.arange(len(V)), idx[q['joints'][:, c]]), q['weights'][:, c]) for c in range(4)]
        low = smooth(JOINT[1] - 0.05, JOINT[1] - 0.12, V[:, 1]); r = np.hypot(V[:, 0], V[:, 2] + 0.02); f = mix(1, np.minimum(1, 0.05 / np.maximum(r, 1e-6)), low); V = np.column_stack([V[:, 0] * f, V[:, 1], (V[:, 2] + 0.02) * f - 0.02])   # 脖子根收窄，直直插進領口，不要露出裁切邊
        u, inv = np.unique(T, return_inverse=True); scalp = q['V'][:, 1].min() > origin(face)[1]
        add('hair' if scalp else 'skin', V[u], q['N'][u], inv.reshape(-1, 3), np.full((len(u), 2), 0.5) if not scalp else np.column_stack([q['UV'][u, 0], np.full(len(u), 0.3)]), W[u])
    def strands():
        # 頭髮：每束的 UV 收進 0～1，減面後把穿進衣服的推出來；越往下越跟著 hair 骨頭晃
        P, T, U, n = [], [], [], 0
        for i, q in enumerate(hair.prims('Hair')):
            if i in o.get('drop', ()) or o.get('skip') and o['skip'] in q['name']: continue
            uv = q['UV'] - np.floor(q['UV'].min(0) + 1e-3); uv = uv / np.maximum(uv.max(0), 1); P.append(fit(hair, q['V'])); T.append(q['F'] + n); U.append(uv); n += len(uv)
        if 'tail' in o:   # 雙馬尾轉到腦後併成一束
            src, *sides, deg, off, grow = o['tail']; hs = list(source(src).prims('Hair'))
            for sg, ids in zip((1, -1), sides):
                a = np.radians(deg) * sg; c, s = np.cos(a), np.sin(a); R = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
                for i in ids: q = hs[i]; v = (fit(source(src), q['V']) - JOINT) @ R.T; v = (v - (0, 0.17, -0.07)) * (1, grow, 1) + (0, 0.17, -0.07) + off; uv = q['UV'] - np.floor(q['UV'].min(0) + 1e-3); P.append(v + JOINT); T.append(q['F'] + n); U.append(uv / np.maximum(uv.max(0), 1)); n += len(v)
        V, T, U = decimate(np.vstack(P), np.vstack(T), np.vstack(U), o['tris']); V = push(V, body.dist); V = under_hat(V, o['hat']) if 'hat' in o else V
        fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); N = np.zeros_like(V); [np.add.at(N, T[:, c], fn) for c in range(3)]; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
        same = cKDTree(V).query(V, k=6, distance_upper_bound=1e-5)[1]; N = sum(np.vstack([N, np.zeros(3)])[same[:, c]] for c in range(6)); N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9) * 0.55 + outward(V) * 0.45; N /= np.linalg.norm(N, axis=1, keepdims=True)   # 混入朝外的方向：亮暗才是一整片，不會每束各閃各的
        w = smooth(JOINT[1] + 0.05, JOINT[1] - 0.14, V[:, 1]) * mix(0.35, 1.0, smooth(0.03, -0.03, V[:, 2])); add('hair', V, N, T, U, one(len(V), head=1 - w, hair=w))
    if o['tris']: strands()
    for q in hair.prims('Body'):   # 貼著頭皮的底層頭髮
        if 'HairBack' in q['name']: add('back', under_hat(fit(hair, q['V']), o['hat']) if 'hat' in o else fit(hair, q['V']), q['N'], q['F'], q['UV'], one(len(q['V']), head=1))
    # 合併：UV 搬到大貼圖上的位置（留半格邊）
    tex = paint(face, hair, L, o.get('mark'), o.get('lid'), o.get('pale', 0)); A = np.zeros((SIZE, SIZE, 4)); emi = np.zeros((SIZE, SIZE, 3)); orm = np.zeros((SIZE, SIZE, 3)) + (1, 0.62, 0); GLOW = dict(face=(0.13, 0.085, 0.075), skin=(0.12, 0.078, 0.068), white=0.09, iris=o.get('glow', 0.1), hair=0.03, back=0.025)
    for k, (x, y, w, h) in SLOT.items():
        s = (slice(y, y + h), slice(x, x + w)); A[s] = resize(tex[k], w, h); emi[s] = A[s][..., :3] * GLOW.get(k, 0.02); orm[s] = (1, dict(hair=0.62, back=0.7, iris=0.35, white=0.5).get(k, 0.78), 0)
        if k in ('face', 'skin', 'white', 'mouth'): A[s][..., 3] = 1
    pos, nrm, uvs, tri, wts, n = [], [], [], [], [], 0
    for k, V, N, T, U, W in out:
        x, y, w, h = SLOT[k]; U = np.clip(U, 0, 1); pos.append(V); nrm.append(N); uvs.append(np.column_stack([(x + 0.5 + U[:, 0] * (w - 1)) / SIZE, 1 - (y + 0.5 + U[:, 1] * (h - 1)) / SIZE])); tri.append(T + n); wts.append(W); n += len(V)
    J, Q = bake.top4(np.vstack(wts) + 1e-9 * (np.arange(len(names)) == names.index('head'))); im = lambda a, q, s: bake.webp(np.asarray(a), q, s)
    print('  head', sum(map(len, tri)), 'tris', {k: sum(len(t[3]) for t in out if t[0] == k) for k in SLOT})
    return dict(name=job.lower() + '_head', pos=np.vstack(pos).astype(np.float32), nrm=np.vstack(nrm).astype(np.float32), uv=np.vstack(uvs), idx=np.vstack(tri), joints=J, weights=Q, mat=dict(alphaMode='MASK', doubleSided=True),
                tex=dict(col=im(np.dstack([srgb(A[..., :3]), A[..., 3]]), 88, SIZE), nrm=im(np.full((4, 4, 3), (0.5, 0.5, 1.0)), 90, 4), orm=im(orm, 80, 256), emi=im(srgb(emi), 82, 512)))
