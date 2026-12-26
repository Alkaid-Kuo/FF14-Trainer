"""輕量版網格（「流暢」畫質用）：每個 GLB 的每一塊多存一組三角形較少的索引，頂點與貼圖都共用原本的，檔案只多一點點。
  python lod.py                 重算 assets/ 全部 GLB（可重複執行，舊的會先拿掉）
  python lod.py char_d1 …       只算指定的
bake.write_glb 寫完檔會自動呼叫 add()，重新烘焙後不用另外跑。需要 numpy、scipy、meshoptimizer。"""
import ctypes, glob, json, os, struct, sys
import numpy as np
import meshoptimizer as mo
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from meshoptimizer import simplifier

# 這個套件沒有宣告 C 函式的參數型別，不補會把浮點數與 64 位元長度傳錯
_p, _n = ctypes.c_void_p, ctypes.c_size_t
simplifier.lib.meshopt_simplifyWithAttributes.argtypes = [_p, _p, _n, _p, _n, _n, _p, _n, _p, _n, _p, _n, ctypes.c_float, ctypes.c_uint, _p]
simplifier.lib.meshopt_simplifyWithAttributes.restype = _n

ASSETS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets')
TYPE = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5120: np.int8, 5126: np.float32}; SIZE = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)

# 頭的合併貼圖配置（head.py 也用這張表）：部位 → (x, y, 寬, 高)，整張 ATLAS×ATLAS
ATLAS = 1024
SLOT = dict(face=(0, 0, 512, 512), hair=(512, 0, 384, 768), back=(0, 768, 256, 256), iris=(0, 512, 512, 256), brow=(256, 768, 512, 85), line=(256, 853, 512, 85), lash=(256, 938, 512, 86), white=(896, 0, 128, 64), mouth=(896, 64, 128, 128), skin=(896, 192, 128, 128))
# 頭的各部位減到幾個三角形、最多可以偏離原本多少公尺。眼睛周圍疊了好幾層薄片，只准動一點點，不然會互相穿過去
HEAD = dict(face=(620, 0.0025), hair=(1500, 0.006), back=(120, 0.01), iris=(60, 0.0003), brow=(120, 0.0001), line=(300, 0.0001), lash=(110, 0.0006), white=(48, 0.0003), mouth=(40, 0.003), skin=(90, 0.005))
BOSS = dict(garuda=10000, ifrit=6000, titan=6000, ultima=7500)


def budget(name, tris, total, head):
    """一塊網格減到幾個三角形（同一個模型的各塊照原本的比例分）。"""
    if name.startswith('char_') or name == 'lahabrea': return int((4200 if head else 6000) * tris / total)   # head：頭另外算
    return int(BOSS[name] * tris / total) if name in BOSS else max(int(tris * 0.5), 250)


def tips(I, P):
    """每一束頭髮最低的那個點（髮尾）：減面時不准動。回傳每頂點 0／1。"""
    _, w = np.unique(np.round(P * 1e5).astype(np.int64), axis=0, return_inverse=True); w = w.ravel(); T = w[I].reshape(-1, 3); n = w.max() + 1
    c = connected_components(coo_matrix((np.ones(len(T) * 2), (np.concatenate([T[:, 0], T[:, 0]]), np.concatenate([T[:, 1], T[:, 2]]))), (n, n)), directed=False)[1]
    y = np.full(n, np.inf); y[w[I]] = P[I, 1]; o = np.lexsort((y, c)); first = o[np.r_[True, c[o][1:] != c[o][:-1]]]; k = np.zeros(n, np.uint8); k[first] = 1; return k[w]


def simplify(I, P, N, UV, tris, err, lock=False, surf=1.0, keep=None):
    """收合到既有頂點。err：公尺；法線與 UV 也算進誤差（surf 倍），貼圖才不會被拉歪。頭髮只在乎外形，surf 給小一點，髮尾才不會被削掉。"""
    if len(I) <= tris * 3: return I
    P = np.ascontiguousarray(P, np.float32); size = float(np.ptp(P[I], axis=0).max()); out = np.zeros(len(I), np.uint32); opt = mo.SIMPLIFY_ERROR_ABSOLUTE | (mo.SIMPLIFY_LOCK_BORDER if lock else mo.SIMPLIFY_PRUNE)
    n = mo.simplify_with_attributes(out, I.astype(np.uint32), P, np.column_stack([N, UV]).astype(np.float32), np.array([0.05, 0.05, 0.05, 0.6, 0.6], np.float32) * min(size, 1) * surf, target_index_count=tris * 3, target_error=err, options=opt, vertex_lock=keep)
    return out[:n]


def add(path):
    """讀 GLB、算出輕量索引、寫回同一個檔。"""
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; g = json.loads(b[20:20 + n]); B = bytearray(b[28 + n:]); name = os.path.splitext(os.path.basename(path))[0]
    base = g.pop('extras', {}).get('lod')   # 之前加過：截掉尾巴重算
    if base: del g['bufferViews'][base[0]:], g['accessors'][base[1]:], B[base[2]:]
    base = [len(g['bufferViews']), len(g['accessors']), len(B)]
    def acc(i): a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; t = np.dtype(TYPE[a['componentType']]); k = SIZE[a['type']]; st = v.get('byteStride', t.itemsize * k); r = np.frombuffer(bytes(B[v['byteOffset']:v['byteOffset'] + v['byteLength']]), np.uint8).reshape(-1, st)[:, :t.itemsize * k]; return np.frombuffer(r.tobytes(), t).reshape(-1, k)
    prims = g['meshes'][0]['primitives']; is_head = [g['materials'][q['material']]['name'].endswith('_head') for q in prims]; count = [g['accessors'][q['indices']]['count'] // 3 for q in prims]; total = sum(c for c, h in zip(count, is_head) if not h); log = []
    for q, h, c in zip(prims, is_head, count):
        at = q['attributes']; I = acc(q['indices']).ravel().astype(np.uint32); P, N, UV = acc(at['POSITION']), acc(at['NORMAL'])[:, :3] / 127.0, acc(at['TEXCOORD_0']) / 65535.0
        if h:
            mid = UV[I.reshape(-1, 3)].mean(1) * ATLAS; part = []
            for k, (x, y, w, d) in SLOT.items():
                T = I.reshape(-1, 3)[(mid[:, 0] >= x) & (mid[:, 0] < x + w) & (mid[:, 1] >= y) & (mid[:, 1] < y + d)].ravel()
                if len(T): part.append(simplify(T, P, N, UV, *HEAD[k], lock=k == 'face', **(dict(surf=0.12, keep=tips(T, P)) if k == 'hair' else {})))
            L = np.concatenate(part)
        else: L = simplify(I, P, N, UV, budget(name, c, total, any(is_head)), 0.05 * float(np.ptp(P, axis=0).max()))
        out = np.zeros(len(L), np.uint32); mo.optimize_vertex_cache(out, L.astype(np.uint32), len(L), len(P)); log.append(f'{c}→{len(L) // 3}')
        ct = g['accessors'][q['indices']]['componentType']; data = out.astype(TYPE[ct]).tobytes()
        while len(B) % 4: B.append(0)
        g['bufferViews'].append(dict(buffer=0, byteOffset=len(B), byteLength=len(data), target=34963)); B.extend(data); g['accessors'].append(dict(bufferView=len(g['bufferViews']) - 1, componentType=ct, count=len(out), type='SCALAR')); q['extras'] = dict(lod=len(g['accessors']) - 1)
    while len(B) % 4: B.append(0)
    g['buffers'][0]['byteLength'] = len(B); g['extras'] = dict(lod=base); j = json.dumps(g, separators=(',', ':'), ensure_ascii=False).encode(); j += b' ' * (-len(j) % 4)
    with open(path, 'wb') as f: f.write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(B)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(B), b'BIN\0') + B)
    print(f'{name} 輕量版三角形：' + '、'.join(log))


if __name__ == '__main__':
    for p in [os.path.join(ASSETS, n + '.glb') for n in sys.argv[1:]] or sorted(glob.glob(os.path.join(ASSETS, '*.glb'))): add(p)
