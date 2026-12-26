"""讀 VRoid 的 VRM 檔（glTF 二進位）：取出網格、貼圖。只讀靜止姿勢，表情與彈簧骨不管。
座標轉成本專案的：+y 上、+z 正面、公尺。"""
import io, json, struct
import numpy as np
from PIL import Image

COMP = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; SIZE = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)


class Vrm:
    def __init__(self, path):
        b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; self.g = json.loads(b[20:20 + n]); self.bin = b[28 + n:]
        meta = self.g['extensions']['VRM']['meta']; assert (meta['licenseName'], meta['commercialUssageName'], meta['allowedUserName']) == ('CC0', 'Allow', 'Everyone'), meta   # 只收 CC0 的
        self.images = {}

    def view(self, i): v = self.g['bufferViews'][i]; o = v.get('byteOffset', 0); return self.bin[o:o + v['byteLength']], v.get('byteStride')

    def acc(self, i):
        a = self.g['accessors'][i]; n, t = SIZE[a['type']], COMP[a['componentType']]; b, st = self.view(a['bufferView']); o = a.get('byteOffset', 0); w = n * np.dtype(t).itemsize
        if st and st != w: r = np.lib.stride_tricks.as_strided(np.frombuffer(b, np.uint8, offset=o), (a['count'], w), (st, 1)).copy(); return np.frombuffer(r.tobytes(), t).reshape(-1, n)
        return np.frombuffer(b, t, a['count'] * n, o).reshape(-1, n)

    def image(self, i):
        if i not in self.images: self.images[i] = np.asarray(Image.open(io.BytesIO(self.view(self.g['images'][i]['bufferView'])[0])).convert('RGBA'), np.float32) / 255
        return self.images[i]

    def prims(self, mesh):
        """某個網格（Face／Body／Hair）的每一塊：dict(name, V, N, UV, F, tex, morphs)。"""
        for M in self.g['meshes']:
            if not M['name'].startswith(mesh): continue
            for q in M['primitives']:
                at = q['attributes']; mt = self.g['materials'][q['material']]; F = self.acc(q['indices']).reshape(-1, 3).astype(np.int64); u, inv = np.unique(F, return_inverse=True); flip = np.array((-1, 1, -1), np.float32)
                tx = mt['pbrMetallicRoughness'].get('baseColorTexture'); im = self.g['textures'][tx['index']]['source'] if tx else None; names = M.get('extras', {}).get('targetNames', q.get('extras', {}).get('targetNames', []))
                yield dict(name=mt['name'], V=self.acc(at['POSITION'])[u] * flip, N=self.acc(at['NORMAL'])[u] * flip, UV=self.acc(at['TEXCOORD_0'])[u], F=inv.reshape(-1, 3), tex=im, alpha=mt.get('alphaMode', 'OPAQUE'),
                           joints=self.acc(at['JOINTS_0'])[u], weights=self.acc(at['WEIGHTS_0'])[u], morphs={n: (lambda t: self.acc(t['POSITION'])[u] * flip)(t) for n, t in zip(names, q.get('targets', []))})
