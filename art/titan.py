"""泰坦：像山一樣的岩石巨人。"""
import numpy as np
from sculpt import *
import shell, titan_body, titan_head, titan_gear, titan_skin as skin
from titan_body import SHO, ELB, WRI, HIP, KNE, ANK
from titan_head import TIE, TAIL, MB, at

H = 0.028; VIEW = ((0, 3.9, 0), 20)
PR = ('armU', 'armL', 'legU', 'legL'); f3 = lambda p: tuple(float(x) for x in p)
BONES = [('root', None, (0, 0, 0)), ('hips', 'root', (0, 2.7, 0)), ('spine', 'hips', (0, 3.2, 0)), ('chest', 'spine', (0, 4.4, 0)), ('neck', 'chest', (0, 5.7, 0.3)), ('head', 'neck', (0, 5.85, 0.7)), ('jaw', 'head', f3(at(0, -0.22, 0.05))), ('mane', 'head', f3(TIE)), ('mane2', 'mane', f3(TAIL[MB[0]])), ('mane3', 'mane2', f3(TAIL[MB[1]]))]
BONES += pair('armU', 'chest', f3(SHO)) + pair('armL', 'armU', f3(ELB), PR) + pair('hand', 'armL', f3(WRI), PR)
BONES += pair('legU', 'hips', f3(HIP)) + pair('legL', 'legU', f3(KNE), PR) + pair('foot', 'legL', f3(ANK), PR)
NAMES = [b[0] for b in BONES]


def surface(h):
    s, g, K = Sculpt(), Sculpt(), shell.Kit(NAMES); surf, nrm = titan_body.build(s); titan_head.build(g); titan_gear.build(K, surf, nrm)
    return [part(s, h, NAMES, skin.push, skin.look(), 13000, 0.1, sharp=None, soft=0.012, bone_soft=0.2, dense=lambda c: 1 + 0.7 * np.exp(-(((np.abs(c) * (1, 0, 0) + c * (0, 1, 1) - (SHO[0] - 0.35, SHO[1] - 0.65, 0.0)) / (0.45, 0.6, 0.9)) ** 2).sum(1)), more=skin.fields), part(g, h * 0.5, NAMES, skin.push_head, skin.look(2.4), 5800, 0.03, dense=lambda c: np.where((c[:, 2] > 1.0) & (c[:, 1] < 6.5), 1.7, 1.15), sharp=None, soft=0.008, bone_soft=0.06), K.part(titan_gear.look, 2500, 0.02)]


def extra(): return titan_head.cards(BONES)
