"""究極神兵：四足半人馬的黑鋼機械龍。四條獸腿撐著細長的後身，前面立起一個人形上半身；胸口掛獸骨面具，腰下垂著紅色腹囊，
小龍頭後面拖兩支捲角，前臂是十字形的三爪砲，背上一對鐮刀翼。比例從多張圖反推相機量出來，零件與貼圖全部自己畫。
部位：ultima_head／chest／arms／hand／body／legs，共用的骨頭與上色在 ultima_rig；硬甲是曲面片（shell），肌肉與皮是雕刻（sculpt）。"""
import bpy      # mathutils 要先載入 bpy 才有
import numpy as np
from mathutils.bvhtree import BVHTree
import shell, ultima_rig as rig, ultima_head, ultima_chest, ultima_arms, ultima_hand, ultima_body, ultima_legs
from sculpt import Sculpt, part, smooth

H = 0.03; VIEW = ((0, 4.2, -0.8), 22); BONES, NAMES = rig.BONES, rig.NAMES
HARD, HAND, SOFT, HEAD = 35000, 8000, 10000, 4000      # 三角形數（埋在裡面看不到的還會再扣掉約四分之一）
MIRROR = True      # 左右共用貼圖


def dense(c):
    """像素密度：臉與手放大，翅膀與看不太到的肚子底下縮小。"""
    x, y, z = np.abs(c[:, 0]), c[:, 1], c[:, 2]
    return 1 + 0.75 * smooth(6.45, 6.75, y) * smooth(1.0, 0.7, x) + 0.25 * smooth(2.3, 2.7, x) * smooth(0.4, 0.8, z) * smooth(3.4, 3.8, y) - 0.25 * smooth(2.6, 3.4, x) * smooth(-1.2, -2.0, z) * smooth(4.2, 4.8, y)


def buried(parts):
    """埋在別的零件裡、從哪個方向都看不到的頂點：往四面八方射線，全被擋住就算。"""
    off = np.cumsum([0] + [len(p['V']) for p in parts]); V = np.concatenate([p['V'] for p in parts]); F = np.concatenate([p['F'] + o for p, o in zip(parts, off)]); tree = BVHTree.FromPolygons(V.tolist(), F.tolist())
    i = np.arange(40); y = 1 - 2 * (i + 0.5) / 40; a = i * 2.399963; r = np.sqrt(1 - y * y); D = np.column_stack([r * np.cos(a), y, r * np.sin(a)]).tolist(); E = np.array(D)
    return lambda P: np.array([all(tree.ray_cast(q, d)[0] is not None for q, d in zip((p + 0.02 * E).tolist(), D)) for p in P])


def surface(h):
    K, S, G = shell.Kit(NAMES), Sculpt(), Sculpt()
    for m in (ultima_head, ultima_chest, ultima_arms, ultima_body, ultima_legs): m.build(K, S, G)
    H = shell.Kit(NAMES); ultima_hand.build(H, S, G)
    out = [K.part(rig.look(), HARD, 0.02, gain=dense), H.part(rig.look(), HAND, 0.012, gain=lambda c: 1.5 * dense(c))]
    for s, q, f, n in ((S, 1.0, 1.0, SOFT), (G, 2.0, 0.5, HEAD)):
        if s.prims: out.append({**part(s, h * f, NAMES, rig.push(q), rig.look(q), n, 0.035 * (0.6 + 0.4 * f), sharp=None, soft=0.008, bone_soft=0.05, more=lambda k: {'soft': np.ones(len(k.V), np.float32)}), 'gain': dense})
    hide = buried(out); return [{**p, 'hide': hide} for p in out]
