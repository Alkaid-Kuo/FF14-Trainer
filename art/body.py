"""角色的身體底子：VRoid 官方樣本角色（CC0）的身體、手、衣褲，換成遊戲的站姿與骨架。
原本是 T 字站姿；這裡把手臂放下、手指彎成握拳，再把權重併到我們的骨頭上。"""
import numpy as np
import head

# 骨頭 .L 在 -x（角色的右手）、.R 在 +x。VRoid 的 L 在 +x。
SIDE = dict(L=('R', 1), R=('L', -1))
ARM_U, ARM_L = np.array([0.52, -0.854, 0.0]), np.array([0.45, -0.885, 0.11])   # 手臂放下後的方向（+x 那一側）


def rot(axis, a):
    x, y, z = np.asarray(axis, float) / np.linalg.norm(axis); c, s = np.cos(a), np.sin(a); C = 1 - c
    return np.array([[c + x * x * C, x * y * C - z * s, x * z * C + y * s], [y * x * C + z * s, c + y * y * C, y * z * C - x * s], [z * x * C - y * s, z * y * C + x * s, c + z * z * C]])


def swing(a, b):
    """把方向 a 轉到 b 的最短旋轉。"""
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b); return rot(np.cross(a, b), np.arccos(np.clip(a @ b, -1, 1)))


class Body:
    """pos：{VRoid 骨頭: 擺好姿勢後的位置}；parts：{部位: dict(V, N, UV, F, W, tex)}。curl：{+1／-1 側: 手指彎曲程度 0～1}。"""

    def __init__(self, name, bones, curl):
        v = self.src = head.source(name); g = v.g['nodes']; par = {c: i for i, x in enumerate(g) for c in x.get('children', [])}; self.names = [b[0] for b in bones]
        rest = {}
        def at(i):
            if i not in rest: rest[i] = np.array(g[i].get('translation', (0, 0, 0)), float) * (-1, 1, -1) + (at(par[i]) if i in par else 0)
            return rest[i]
        jid = v.g['skins'][0]['joints']; nm = {i: g[i].get('name', '') for i in jid}; idx = {n: i for i, n in nm.items()}; [at(i) for i in jid]; B = lambda n: at(idx['J_Bip_' + n])
        s = self.scale = head.JOINT[1] / B('C_Head')[1]; loc = {}
        for q, (_, sx) in SIDE.items():
            m = np.array([sx, 1, 1]); up = B(q + '_LowerArm') - B(q + '_UpperArm'); lo = B(q + '_Hand') - B(q + '_LowerArm'); c = curl[sx]
            loc[q + '_Shoulder'] = rot((0, 0, 1), -0.07 * sx); loc[q + '_UpperArm'] = swing(up, ARM_U * m); loc[q + '_LowerArm'] = swing(lo, ARM_L * m)
            loc[q + '_UpperLeg'] = rot((0, 0, 1), 0.03 * sx)
            for f, k in (('Index', 0.92), ('Middle', 1.0), ('Ring', 1.05), ('Little', 1.1)):
                for j, a in ((1, 1.25), (2, 1.5), (3, 0.9)): loc[f'{q}_{f}{j}'] = ('rel', rot((0, 0, 1), -a * k * c * sx))
            for f, d in (('Thumb1', (0.05, -0.8, 0.5)), ('Thumb2', (0.35, -0.9, 0.12)), ('Thumb3', (0.8, -0.5, -0.12))): loc[f'{q}_{f}'] = ('to', B(f'{q}_{f[:5]}{int(f[5]) + 1}' if f[5] != '3' else f'{q}_Thumb3_end') - B(f'{q}_{f}'), np.array(d) * m, c)
        G, T = {}, {}
        def aim(H, d, to, c): d = H @ d; d = d / np.linalg.norm(d); return swing(d, d * (1 - c) + to / np.linalg.norm(to) * c + (0, 1e-6, 0)) @ H   # 拇指：照手掌的方向，再往指定方向扣
        def pose(i):   # 'rel' 疊在上一節之上、'to' 是拇指；其餘直接指定世界方向
            if i in G: return
            p = par.get(i); n = nm.get(i, '')[6:]
            if p is None or p not in nm: G[i], T[i] = np.eye(3), at(i) * s
            else:
                pose(p); T[i] = T[p] + G[p] @ (at(i) - at(p)) * s; r = loc.get(n); G[i] = G[p] if r is None else r if isinstance(r, np.ndarray) else G[p] @ r[1] if r[0] == 'rel' else aim(G[idx['J_Bip_' + n[0] + '_Hand']], *r[1:])
        for i in jid: pose(i)
        off = head.JOINT - T[idx['J_Bip_C_Head']]; self.pos = {n[6:]: T[i] + off for n, i in idx.items() if n.startswith('J_Bip_')}; self.turn = {n[6:]: G[i] for n, i in idx.items() if n.startswith('J_Bip_')}
        def ours(i):
            n = nm[i]
            while not n.startswith('J_Bip_'):   # 裙襬、帽繩之類的附屬骨頭跟著上一層走；最上層的 Root 算臀部
                if i not in par or par[i] not in nm: return 'hips'
                i = par[i]; n = nm[i]
            n = n[6:]; sd, _, part = n.partition('_')
            if sd == 'C': return {'Hips': 'hips', 'Spine': 'spine', 'Neck': 'neck', 'Head': 'head'}.get(part, 'chest')
            k = {'Shoulder': 'chest', 'UpperArm': 'armU', 'LowerArm': 'armL', 'UpperLeg': 'legU', 'LowerLeg': 'legL', 'Foot': 'foot', 'ToeBase': 'foot'}.get(part.replace('_end', ''), 'hand'); return k if k == 'chest' else k + '.' + SIDE[sd][0]
        GM, PM, TM = np.stack([G[i] for i in jid]), np.stack([at(i) for i in jid]), np.stack([T[i] for i in jid]) + off
        self.names = [b[0] for b in self.bones((0, 0, 0))]; self.parts = {}
        for q in v.prims('Body'):
            key = next((k for k in ('SKIN', 'Tops', 'Bottoms', 'Shoes') if k in q['name']), None)
            if key is None: continue
            col = np.array([self.names.index(ours(i)) for i in jid]); w = q['weights'] / q['weights'].sum(1, keepdims=True); V, N, W = np.zeros((len(w), 3)), np.zeros((len(w), 3)), np.zeros((len(w), len(self.names)))
            for c in range(4):
                j, a = q['joints'][:, c], w[:, c:c + 1]; V += a * (np.einsum('nij,nj->ni', GM[j], (q['V'] - PM[j]) * s) + TM[j]); N += a * np.einsum('nij,nj->ni', GM[j], q['N']); np.add.at(W, (np.arange(len(w)), col[j]), a[:, 0])
            N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); d = self.parts.setdefault(key, dict(V=[], N=[], UV=[], F=[], W=[], tex=v.image(q['tex']), n=0)); [d[k].append(a) for k, a in (('V', V), ('N', N), ('UV', q['UV']), ('F', q['F'] + d['n']), ('W', W))]; d['n'] += len(V)
        for d in self.parts.values(): d.update({k: np.vstack(d[k]) for k in ('V', 'N', 'UV', 'F', 'W')})

    def bones(self, hair):
        """這副身體的骨架（名稱與層級跟原本一樣，位置照這副身體）。hair：頭髮骨頭的位置。"""
        p = self.pos; out = [('root', None, (0, 0, 0)), ('hips', 'root', p['C_Hips']), ('spine', 'hips', p['C_Spine']), ('chest', 'spine', p['C_Chest']), ('neck', 'chest', p['C_Neck']), ('head', 'neck', head.JOINT), ('hair', 'head', hair), ('cape1', 'chest', p['C_UpperChest'] + (0, 0.1, -0.13)), ('cape2', 'cape1', (0, 0.98, -0.22))]
        for q, (s, _) in SIDE.items():
            for a, par, b in (('armU', 'chest', 'UpperArm'), ('armL', 'armU', 'LowerArm'), ('hand', 'armL', 'Hand')): out.append((f'{a}.{s}', par if par == 'chest' else f'{par}.{s}', p[f'{q}_{b}']))
            out.append((f'wp.{s}', f'hand.{s}', self.grip(q))); out += [(f'legU.{s}', 'hips', p[q + '_UpperLeg']), (f'legL.{s}', f'legU.{s}', p[q + '_LowerLeg']), (f'foot.{s}', f'legL.{s}', p[q + '_Foot'])]
        return out

    def grip(self, q):
        """拳心：握把從這裡穿過去。"""
        p = self.pos; return (p[q + '_Middle1'] + p[q + '_Middle2'] + p[q + '_Middle3'] + p[q + '_Ring1'] + p[q + '_Ring2'] + p[q + '_Ring3']) / 6
