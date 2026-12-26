"""泰坦：寬肩大肚的岩石巨人。身體是有真正肌肉結構的底模（human）拉寬、縮腿、放大前臂，岩層裂紋沿著肌肉走向刻進去；
頭小、陷在兩肩之間，皺眉齜牙；白髮往後束成高高揚起的長馬尾；前臂像岩石護臂，裂縫透出熔光。"""
import numpy as np
from sculpt import *
from human import Human

H = 0.032; VIEW = ((0, 3.9, 0), 20)
S = dict(side=True); R = np.random.RandomState(4)


def human():
    m = 'macrodetails/'; b = lambda x, y, z, **k: dict(size=(x, y, z), **k)
    shape = {'macrodetails/caucasian-male-young': 1, 'macrodetails/universal-male-young-maxmuscle-maxweight': 1, 'torso/torso-muscle-pectoral-incr': 0.8, 'torso/torso-muscle-dorsi-incr': 1, 'stomach/stomach-tone-incr': 1, 'stomach/stomach-pregnant-incr': 0.35}
    pose = {
        'root': b(1.7, 0.9, 1.6), 'spine05': b(1.8, 1.1, 1.75), 'spine04': b(1.95, 1.15, 2.0), 'spine03': b(1.95, 1.2, 2.0), 'spine02': b(1.85, 1.2, 1.85), 'spine01': b(1.7, 1.0, 1.75, rot=(0.12, 0, 0)), 'breast.R': b(1.85, 1.8, 1.85),
        'neck01': b(1.8, 0.3, 1.6, rot=(0.7, 0, 0), move=(0, -1.0, 0.9)), 'neck02': b(1.6, 0.3, 1.5), 'neck03': b(1.4, 0.3, 1.4), 'head': dict(rot=(-0.7, 0, 0), grow=0.7, move=(0, -0.2, 0)),
        'clavicle.R': b(1.6, 1.45, 1.6), 'shoulder01.R': b(1.95, 1.2, 1.95), 'upperarm01.R': b(1.95, 1.35, 1.95, rot=(0, 0, 0.5)), 'upperarm02.R': b(1.85, 1.35, 1.85),
        'lowerarm01.R': b(2.7, 1.35, 2.6, rot=(0, 0, -0.38)), 'lowerarm02.R': b(3.5, 1.25, 3.3), 'wrist.R': dict(grow=2.35, rot=(0.25, 0, -0.12)),
        'pelvis.R': b(1.7, 1.5, 1.6), 'upperleg01.R': b(1.6, 0.56, 1.6, rot=(-0.12, 0, 0.14)), 'upperleg02.R': b(1.6, 0.42, 1.6), 'lowerleg01.R': b(1.75, 0.4, 1.7, rot=(0.2, 0, -0.14)), 'lowerleg02.R': b(2.4, 0.38, 2.1), 'foot.R': dict(grow=1.6),
    }
    for j in (1, 2, 3):
        for i in (2, 3, 4, 5): pose[f'finger{i}-{j}.R'] = b(1.75, 0.92, 1.75)
        pose[f'finger1-{j}.R'] = b(1.6, 1.0, 1.6)
    pose['finger5-1.R']['move'] = (0.12, 0.05, 0.35)      # 小指併進無名指：三根粗指
    sides = lambda *l: [f'{n}.{q}' for n in l for q in 'RL']
    names = {'hips': ['root'] + sides('pelvis'), 'spine': ['spine05', 'spine04', 'spine03'], 'chest': ['spine02', 'spine01'] + sides('breast', 'clavicle'), 'neck': ['neck01'], 'head': ['head']}
    for q in 'RL': names.update({'armU.' + q: [f'shoulder01.{q}'], 'armL.' + q: [f'lowerarm01.{q}'], 'hand.' + q: [f'wrist.{q}'], 'legU.' + q: [f'upperleg01.{q}'], 'legL.' + q: [f'lowerleg01.{q}'], 'foot.' + q: [f'foot.{q}']})
    return Human(shape, pose, names, 0.56)


BODY = human(); J = {k: a for k, (a, _) in BODY.J.items()}; TIP = {k: b for k, (_, b) in BODY.J.items()}
s = Sculpt(); hip, knee, ank, elb, wri = (J[n + '.R'] for n in ('upperleg01', 'lowerleg01', 'foot', 'lowerarm01', 'wrist'))
s.add(BODY.prim(k=0.1))
s.add(
    blob((0, 5.55, -0.35), (1.35, 0.85, 0.95), bone='chest', k=0.45), blob((0, 3.2, 0.75), (1.35, 1.05, 1.05), bone='spine', k=0.4),           # 駝起的上背、大肚
    # 短粗的腿（底模的腿縮短後會擠出皺摺，用連續的柱體蓋過去）
    limb(hip + (0.1, -0.25, 0.1), knee + (0.05, 0, 0.1), 0.92, 0.74, bone='legU', k=0.25, **S), limb(knee + (0.03, 0, 0.05), ank + (0.03, -0.1, 0.0), 0.72, 0.6, bone='legL', k=0.2, **S), blob(knee + (0.02, -0.02, 0.62), (0.4, 0.34, 0.24), (-0.2, 0, 0.1), bone='legL', k=0.16, **S),
    blob(ank + (0.05, -0.45, 0.3), (0.62, 0.36, 0.8), bone='foot', k=0.16, **S),
    # 岩石護臂：從手肘突然變粗的一整塊
    limb(elb + (0.12, 0.05, 0.05), wri + (0.05, 0.1, -0.05), 0.82, 0.74, bone='armL', k=0.12, **S), blob(elb + (0.38, 0.2, -0.05), (0.5, 0.6, 0.72), (0, 0, 0.45), bone='armL', k=0.08, **S),
)
def nail(p, d, r, L, bone): s.add(blade([v3(p), v3(p) + v3(d) * L * 0.6, v3(p) + v3(d) * L], [r, r * 0.85, r * 0.3], [r * 0.55, r * 0.45, 0.02], np.cross(d, (1, 0, 0)), 5, 2.2, bone=bone, mat='nail', k=0.012, **S))
for i in (1, 2, 3, 4): a, b = J[f'finger{i}-3.R'], TIP[f'finger{i}-3.R']; d = (b - a) / np.linalg.norm(b - a); nail(b - d * 0.16 + (0, 0, 0.07), d + (0, -0.25, 0.05), 0.17 if i > 1 else 0.15, 0.55, 'hand')
FT = ank + (0.05, 0, 0)
for x, z in ((-0.44, 0.1), (0.0, 0.25), (0.44, 0.08)): s.add(limb((FT[0] + x, 0.3, FT[2] + 0.75 + z), (FT[0] + x * 1.35, 0.18, FT[2] + 1.15 + z), 0.27, 0.2, bone='foot', k=0.06, **S)); nail((FT[0] + x * 1.35, 0.22, FT[2] + 1.22 + z), (x * 0.3, -0.35, 0.9), 0.15, 0.32, 'foot')
# 貼著肚皮的高度取表面
def front(y, x=0.0): z = np.linspace(0.4, 3.2, 281); d = s.dist(np.column_stack([z * 0 + x, z * 0 + y, z]).astype(np.float32)); return float(z[np.argmax(d > 0)])
# 胸口嵌著的暗金紋章：四片叉形浮雕，貼著胸骨的弧度
EY = 4.62; pt = lambda x, y: np.array([x, EY + y, front(EY + y, x) + 0.005])
def leaf(a, b, c, w, t): s.add(blade([pt(*a), pt(*b), pt(*c)], [w * 0.7, w, 0.01], [t, t, 0.012], (0, 0, 1), 6, 1.1, bone='chest', mat='gold', k=0.03, **S))
for a, b, c, w in (((0.02, 0.04), (0.16, 0.2), (0.3, 0.46), 0.1), ((0.1, 0.12), (0.28, 0.24), (0.52, 0.26), 0.075), ((0.02, -0.04), (0.15, -0.2), (0.26, -0.46), 0.1), ((0.1, -0.1), (0.27, -0.2), (0.48, -0.22), 0.075), ((0.0, 0.05), (0.03, 0.22), (0.05, 0.4), 0.06), ((0.0, -0.05), (0.03, -0.26), (0.03, -0.52), 0.06), ((0.05, 0.0), (0.16, 0.02), (0.3, 0.0), 0.06)): leaf(a, b, c, w, 0.055)
# 腰間一圈獸牙、紅黃珠串
WB = catmull([(0, 2.52, 1.62), (0.5, 2.55, 1.54), (0.98, 2.65, 1.2), (1.36, 2.78, 0.65), (1.5, 2.85, 0.0), (1.3, 2.88, -0.7), (0, 2.9, -1.1)], 40); s.add(tube(WB[::4], [0.055] * 2, 14, bone='hips', mat='cord', k=0.01, **S))
for i in range(6): p = WB[1 + i * 2 + (i > 0)]; x = p[0]; L = 0.5 - 0.03 * i; o = np.array([x * 0.08, -0.02, 0.09]); s.add(blade([p + o, p + o + (x * 0.05, -L * 0.55, 0.06), p + o + (x * 0.02, -L, -0.03)], [0.085, 0.075, 0.004], [0.065, 0.055, 0.004], (0, 0, 1), 6, 1.9, bone='hips', mat='tooth', k=0.01, **S))
for i in range(5):
    p = WB[i * 2] + (0.0, -0.36, 0.1); s.add(limb(p + (0, 0.36, 0), p + (0, -0.55, 0), 0.028, 0.028, bone='hips', mat='cord', k=0.01, side=i > 0), blob(p + (0, -0.12, 0.02), (0.075, 0.1, 0.075), bone='hips', mat='bead', k=0.005, side=i > 0), blob(p + (0, -0.33, 0.02), (0.075, 0.075, 0.05), bone='hips', mat='gold', k=0.005, side=i > 0), blade([p + (0, -0.42, 0), p + (0, -0.72, 0)], [0.06, 0.004], [0.02, 0.01], (0, 0, 1), 3, 2, bone='hips', mat='cord', k=0.005, side=i > 0))
for x, y, z, r_ in ((1.85, 2.75, 0.55, 0.15), (2.0, 2.45, 0.2, 0.11), (1.8, 2.3, -0.2, 0.13), (1.98, 2.95, -0.1, 0.09)): s.add(box((x, y, z), (r_, r_ * 1.4, r_ * 0.9), (x * 3, y * 5, z * 4), r=0.03, taper=0.4, bone='hips', mat='rock', k=0.01, **S))   # 浮在腰側的碎石

# ---------------------------------------------------------------- 頭與頭髮（另外一件，格子細一倍）
P0 = np.array([0, 5.78, 1.42]); K = 1.12; HR = euler(0.12, 0, 0); g = Sculpt(); at = lambda *q: P0 + HR @ (np.array(q, float) * K); dr = lambda *q: HR @ np.array(q, float); HS = dict(bone='head', **S)
hb = lambda c, r, rot=(0, 0, 0), **kw: blob(at(*c), np.array(r) * K, HR @ euler(*rot), **kw); hl = lambda a, b, r1, r2, **kw: limb(at(*a), at(*b), r1 * K, r2 * K, **kw)
hs = lambda pts, w, th, u, n=8, p=1.6, **kw: blade([at(*q) for q in pts], np.array(w) * K, np.array(th) * K, dr(*u), n, p, **kw)
g.add(
    hb((0, 0.1, -0.08), (0.42, 0.46, 0.46), bone='head', k=0.1), hb((0, -0.2, 0.12), (0.36, 0.28, 0.36), bone='head', k=0.12), hl((0, -0.15, -0.6), (0, -0.05, -0.1), 0.5, 0.42, bone='neck', k=0.12),
    # 眉骨壓低成倒八字、額頭兩道皺稜
    hs([(0.02, 0.085, 0.46), (0.13, 0.125, 0.465), (0.27, 0.22, 0.35), (0.4, 0.28, 0.12)], [0.065, 0.085, 0.085, 0.03], [0.085, 0.105, 0.08, 0.03], (0, 0.5, 1), 9, bone='head', k=0.035, **S), hs([(0.03, 0.24, 0.41), (0.15, 0.29, 0.38), (0.28, 0.36, 0.24)], [0.035, 0.045, 0.02], [0.04, 0.05, 0.02], (0, 0.3, 1), 6, bone='head', k=0.05, **S),
    hb((0.175, 0.03, 0.405), (0.115, 0.036, 0.1), (0, 0.35, 0.38), op='sub', k=0.03, **S), hb((0.17, 0.04, 0.355), (0.082, 0.021, 0.05), (0, 0.35, 0.4), bone='head', mat='eye', k=0.003, **S),
    # 寬扁鼻、顴骨、法令稜
    hl((0, 0.08, 0.42), (0, -0.08, 0.53), 0.06, 0.085, bone='head', k=0.05), hb((0.09, -0.105, 0.475), (0.072, 0.055, 0.075), bone='head', k=0.03, **S), hb((0.055, -0.14, 0.53), (0.026, 0.02, 0.04), op='sub', k=0.012, **S), hb((0.29, -0.05, 0.28), (0.14, 0.09, 0.15), (0, 0.5, 0.35), bone='head', k=0.05, **S),
    hs([(0.11, -0.1, 0.48), (0.22, -0.18, 0.43), (0.29, -0.33, 0.33)], [0.035, 0.05, 0.02], [0.04, 0.045, 0.02], (0.4, 0, 1), 6, bone='head', k=0.035, **S),
    # 咧開的嘴、上唇、下顎與下巴
    hb((0, -0.29, 0.44), (0.225, 0.095, 0.16), op='sub', k=0.025), hb((0, -0.29, 0.3), (0.22, 0.12, 0.12), bone='head', mat='gum', k=0.01), hs([(0, -0.19, 0.515), (0.13, -0.195, 0.47), (0.235, -0.25, 0.37)], [0.035, 0.035, 0.02], [0.045, 0.045, 0.03], (0, 0, 1), 7, bone='head', k=0.03, **S),
    hl((0, -0.47, 0.34), (0.2, -0.43, 0.2), 0.135, 0.13, bone='jaw', k=0.06, **S), hs([(0, -0.395, 0.475), (0.13, -0.385, 0.44), (0.24, -0.32, 0.33)], [0.04, 0.04, 0.02], [0.05, 0.05, 0.03], (0, 0, 1), 7, bone='jaw', k=0.03, **S), hb((0.33, -0.3, 0.08), (0.12, 0.2, 0.18), (0, 0, -0.2), bone='jaw', k=0.06, **S), hb((0, -0.54, 0.41), (0.1, 0.075, 0.08), bone='jaw', k=0.05),
    # 尖耳＋金環
    hs([(0.38, 0.0, 0.02), (0.55, 0.08, -0.1), (0.76, 0.26, -0.24)], [0.11, 0.1, 0.004], [0.05, 0.03, 0.004], (0.2, 0, 1), 7, bone='head', k=0.03, **S), hb((0.5, -0.1, -0.03), (0.055, 0.07, 0.02), bone='head', mat='gold', k=0.004, **S),
)
for i, x in enumerate((0.03, 0.085, 0.14, 0.192)):   # 上排平牙、下排牙，下面兩顆獠牙特別長
    z = 0.475 - x * x * 2.0; g.add(hb((x, -0.243, z), (0.024, 0.036, 0.02), bone='head', mat='tooth', k=0.004, **S)); L = 0.125 if i == 2 else 0.04; g.add(hs([(x, -0.36, z - 0.012), (x, -0.345 + L * 0.6, z + 0.004), (x * 1.02, -0.34 + L, z + 0.006)], [0.03, 0.026, 0.008], [0.024, 0.02, 0.006], (0, 0, 1), 4, 2.2, bone='jaw', mat='tooth', k=0.004, **S))
LOCKS = []


def hair(pts, w, bone, n=12, thin=0.42, up_=(0, 0, 1), side=False, sym=True, k=0.012):
    g.add(blade(pts, w, np.array(w) * thin, up_, n, 1.7, bone=bone, mat='hair', k=k, side=side, sym=sym)); LOCKS.append((np.array(pts), up_))
    if side: LOCKS.append((np.array(pts) * (-1, 1, 1), np.array(up_) * (-1, 1, 1)))



for i in range(7):   # 從髮際線往後梳到束髮處
    a = i / 6 * 1.5; x = np.sin(a) * 0.4; hair([at(x * 0.82, 0.41 + np.cos(a) * 0.1 - (0.1 if i > 3 else 0), 0.24 - 0.3 * a / 1.5), at(x * 1.08, 0.5 + np.cos(a) * 0.09 - 0.05 * a, 0.14 - 0.2 * a), at(x * 0.72, 0.62 - 0.02 * a, -0.1 - 0.1 * a), at(x * 0.2, 0.67, -0.24)], [0.03, 0.1, 0.1, 0.05], 'head', 9, 0.5, (np.sin(a), np.cos(a), 0.3), side=i > 0, k=0.09)
TIE = at(0, 0.66, -0.24); g.add(cyl(TIE + (0, -0.07, 0.03), TIE + (0, 0.13, -0.05), 0.17, 0.15, r=0.03, bone='mane', mat='gold', k=0.01))
# 馬尾：先高高揚起，再往後甩成長長的 S
TAIL = catmull([TIE + (0, 0.05, 0), TIE + (0, 0.62, -0.1), TIE + (0, 1.2, -0.5), TIE + (0, 1.35, -1.25), TIE + (0, 0.95, -2.05), TIE + (0, 0.6, -2.85), TIE + (0, 0.85, -3.6)], 48); q = np.linspace(0, 1, 49); WD = np.interp(q, [0, 0.08, 0.25, 0.45, 0.7, 0.9, 1], [0.12, 0.2, 0.36, 0.38, 0.26, 0.12, 0.02]); TT = np.gradient(TAIL, axis=0); TT /= np.linalg.norm(TT, axis=1, keepdims=True); TN = np.cross(TT, (1, 0, 0))
mb = lambda u: 'mane' if u < 0.22 else 'mane2' if u < 0.55 else 'mane3'
for i in range(30):
    a = i * 2.399; rr = np.sqrt((i + 0.5) / 30); e = 1.0 if i < 8 else R.uniform(0.62, 0.98); js = np.linspace(0, 48 * e, 13).astype(int); wob = R.uniform(0, 6.3); f = lambda j: TAIL[j] + (np.cos(a + 0.5 * q[j]) * rr * WD[j] * (1 + 0.25 * np.sin(wob + 7 * q[j]))) * np.array([1.0, 0, 0]) + np.sin(a + 0.5 * q[j]) * rr * WD[j] * 0.8 * TN[j]
    P = np.array([f(j) for j in js]); P[-1] += (R.uniform(-0.1, 0.1), R.uniform(-0.05, 0.12), 0); w = np.interp(np.linspace(0, 1, 13), [0, 0.2, 0.6, 1], [0.05, 0.105, 0.1, 0.004]) * R.uniform(0.85, 1.2)
    for k0, k1 in ((0, 3), (3, 7), (7, 12)): hair(P[max(k0 - 0, 0):k1 + 1], w[k0:k1 + 1], mb(q[js[(k0 + k1) // 2]]), (k1 - k0) * 2, 0.55, np.cos(a) * np.array([1.0, 0, 0]) + np.sin(a) * TN[js[k0]], sym=False)
PR = ('armU', 'armL', 'legU', 'legL'); at3 = lambda p: tuple(float(x) for x in p)
BONES = [('root', None, (0, 0, 0)), ('hips', 'root', (0, 2.5, 0)), ('spine', 'hips', (0, 3.0, 0)), ('chest', 'spine', (0, 4.1, 0)), ('neck', 'chest', (0, 5.5, 0.6)), ('head', 'neck', (0, 5.7, 1.1)), ('jaw', 'head', tuple(at(0, -0.22, 0.05))), ('mane', 'head', tuple(TIE)), ('mane2', 'mane', tuple(TAIL[14])), ('mane3', 'mane2', tuple(TAIL[27]))]
BONES += pair('armU', 'chest', at3(J['upperarm01.R'])) + pair('armL', 'armU', at3(elb), PR) + pair('hand', 'armL', at3(wri), PR)
BONES += pair('legU', 'hips', at3(hip)) + pair('legL', 'legU', at3(knee), PR) + pair('foot', 'legL', at3(ank), PR)
NAMES = [b[0] for b in BONES]


def extra():
    """髮絲：雕刻的髮束外面再披一層鏤空的髮絲卡片（馬尾、往後梳的頭頂、鬢髮、鬍鬚），邊緣才會細。"""
    from plume import Plume
    p = Plume(BONES, {f'tress{i}': (i * 170, 0, 170, 1024) for i in range(3)}, (512, 1024), (0x6a6470, 0xaaa4b0, 0xd6d2d4, 0xe6e2e0, 0xb8b2ba)); r = np.random.RandomState(12); kind = lambda: f'tress{r.randint(3)}'; X = np.array([1.0, 0, 0]); lerp = lambda a, b, t: a + (b - a) * t
    def wt(u): a = smooth(0.12, 0.32, u); b = smooth(0.45, 0.66, u); return {'mane': 1 - a, 'mane2': a * (1 - b), 'mane3': a * b}
    # 馬尾：一段段往後疊的長髮片，外圈蓋住內圈；尾端散開
    for u0, L, n, sc in ((0.0, 0.42, 13, 1.02), (0.1, 0.46, 15, 1.1), (0.24, 0.5, 16, 1.12), (0.4, 0.48, 15, 1.14), (0.54, 0.46, 14, 1.18), (0.66, 0.42, 12, 1.3)):
        for i in range(n):
            a = (i + r.uniform(0.1, 0.9)) / n * 2 * np.pi; us = u0 + r.uniform(-0.03, 0.03) + np.linspace(0, L * r.uniform(0.85, 1.12), 6); us = np.clip(us, 0, 1.0 + 0 * us); fl = np.linspace(0, 1, 6) ** 2 * r.uniform(-0.05, 0.16); pts = []
            for k, u in enumerate(us): j = int(u * 48); rad = max(WD[j], 0.05) * sc + fl[k]; pts.append(TAIL[j] + (np.cos(a) * X + np.sin(a) * TN[j] * 0.85) * rad)
            pts = np.array(pts); over = np.maximum(u0 + np.linspace(0, L, 6) - 1, 0); pts = pts + over[:, None] * TT[-1] * 2.5 + np.linspace(0, 1, 6)[:, None] ** 2 * r.uniform(-0.09, 0.09, 3); j = int(np.clip(u0 + L / 2, 0, 1) * 48); p.add(kind(), pts, 0.15 * lerp(1.0, 0.8, u0), np.cos(a) * X + np.sin(a) * TN[j], wt(u0 + L * 0.5), side=False, rows=9, cup=0.35)
    h = {'head': 1.0}
    for i in range(9):   # 頭頂：從髮際線往後梳到束髮的金環
        a = i / 8 * 1.62; x = np.sin(a) * 0.43; p.add(kind(), [at(x * 0.86, 0.42 + np.cos(a) * 0.115 - (0.1 if i > 4 else 0), 0.27 - 0.32 * a / 1.5), at(x * 1.0, 0.54 + np.cos(a) * 0.08 - 0.05 * a, 0.1 - 0.17 * a), at(x * 0.76, 0.67 - 0.02 * a, -0.1 - 0.1 * a), at(x * 0.24, 0.7, -0.26)], 0.13, dr(np.sin(a), np.cos(a), 0.3), h, side=i > 0, rows=7, cup=0.4)
    # 臉旁的長鬢、飛起的短髮、額前幾絲
    for pts, w, n in (([(0.27, 0.45, 0.24), (0.42, 0.42, 0.42), (0.44, 0.1, 0.55), (0.38, -0.32, 0.6), (0.46, -0.75, 0.62), (0.4, -1.15, 0.6)], 0.075, 2), ([(0.34, 0.42, 0.1), (0.62, 0.5, 0.24), (0.86, 0.26, 0.34), (1.05, 0.08, 0.3), (1.32, 0.12, 0.26)], 0.07, 2), ([(0.34, 0.4, -0.02), (0.66, 0.56, 0.02), (0.98, 0.5, 0.04), (1.22, 0.62, 0.02)], 0.06, 2)):
        for i in range(n): o = r.uniform(-0.055, 0.055, 3); q = np.array(pts); f = np.linspace(0, 1, len(q))[:, None]; q = q + o * (0.35 + 1.5 * f) + f ** 2 * r.uniform(-0.1, 0.1, 3); p.add(kind(), [at(*c) for c in q], w * K * r.uniform(0.75, 1.1), dr(0.75 if i % 2 else 0.35, 0.25, 1), h, rows=11, cup=0.45)
    return [p.prim('titan_hair')]


def where(V):
    """手臂（含手）、前臂、腿的位置遮罩：岩層要順著各自的走向。"""
    x, y = np.abs(V[:, 0]), V[:, 1]; arm = smooth(-0.12, 0.22, (x - 1.75) + 0.28 * (y - 4.4)) * smooth(0.0, 0.3, x - 1.2); d = wri - elb; fore = arm * smooth(-0.15, 0.4, (np.column_stack([x, y, V[:, 2]]) - elb) @ (d / np.linalg.norm(d))); leg = smooth(2.75, 2.35, y) * (1 - arm); return arm, fore, leg


def rockskin(V, q=1.0):
    """岩石皮膚的共用圖樣：順著走向拉長、大小不一的岩板（兩層）＋橫向岩褶。回傳 (大板縫, 大板亂數, 小板縫, 小板亂數, 岩褶)，縫 1＝正在縫上。"""
    arm, _, leg = where(V) if q == 1.0 else (0 * V[:, 0],) * 3; f = np.maximum(arm, leg)[:, None]; w = warp(warp(V, 0.16 / q, 1.1 * q), 0.05 / q, 3.6 * q)
    s1 = w * ((1 - f) * (0.72, 1.7, 0.72) + f * (1.25, 0.8, 1.25)); s2 = w * ((1 - f) * (0.8, 2.1, 0.8) + f * (1.5, 0.85, 1.5))
    _, e1, r1 = cells(s1, 0.62 / q, 12); _, e2, r2 = cells(s2, 0.23 / q, 5); gate = smooth(-0.35, 0.2, noise(V * 1.3 * q + 31)); g1 = smooth(0.1, 0.0, e1) * (0.35 + 0.65 * gate); g2 = smooth(0.16, 0.0, e2) * smooth(-0.3, 0.3, noise(V * 2.1 * q + 7))
    fold = np.maximum(crease(w * ((1 - f) * (0.8, 3.0, 0.8) + f * (2.2, 0.8, 2.2)) * q, 0.12), 0.7 * crease(w * ((1 - f) * (1.8, 6.5, 1.8) + f * (4.6, 1.5, 4.6)) * q + 9, 0.14)); return g1, r1, g2, r2, fold


def torso(V, N):
    """腹肌與側腹：正中一道深溝、兩側外緣溝，橫向一層層的岩褶。回傳溝的深度 0～1 與鼓起。"""
    x, y = np.abs(V[:, 0]), V[:, 1]; arm, _, _ = where(V); m = (1 - arm) * smooth(2.55, 2.85, y) * smooth(4.75, 4.35, y); fr = smooth(0.1, 0.6, N[:, 2]) * smooth(1.25, 0.95, x)
    mid = smooth(0.13, 0.0, x + 0.03 * noise(V * 2.0)) * smooth(0.2, 0.6, N[:, 2]); side = smooth(0.1, 0.0, np.abs(x - 0.86 + 0.12 * (y - 3.6) + 0.05 * noise(V * 1.7 + 3))) * fr
    u = (y + 0.16 * x * x * (1 - fr) + 0.05 * noise(V * (0.9, 1.4, 0.9) + 5) + 0.06 * np.sign(V[:, 0]) * fr * 0.4) / 0.6; t = u - np.floor(u); row = np.maximum(smooth(0.13, 0.0, t), smooth(0.87, 1.0, t)); return m * np.maximum.reduce([0.9 * mid, 0.7 * side, row * (0.75 + 0.25 * (1 - fr))]), m * (1 - (2 * t - 1) ** 4)


def push(head):
    if head:
        def go(k):
            V, skin = k.V, k.g('skin'); g1, _, g2, _, fold = rockskin(V, 2.4); k.push(skin * (0.006 * noise(V * 5) + 0.008 * fbm(V * 8, 3) - 0.014 * g1 * 0.5 - 0.012 * fold))
        return go
    def go(k):
        skin, stone = k.g('skin'), k.g('rock'); body = skin + stone; _, fore, _ = where(k.V)
        groove, bulge = torso(k.V, k.N); k.push(skin * (0.12 * bulge - 0.15 * groove))
        w = warp(k.V, 0.14, 1.2); arm = where(k.V)[0][:, None]; ids = cells(w * ((1 - arm) * (0.75, 1.5, 0.75) + arm * (1.2, 0.85, 1.2)), 0.5, 12, ids=True)[3]; k.V = facet(k.V, k.N, ids, body * (0.1 + 0.32 * fore)); k.N = normals(k.V, k.F)       # 每塊岩板壓出切面
        g1, r1, g2, r2, fold = rockskin(k.V); k.push(body * ((0.012 + 0.05 * fore) * (r1 - 0.5) - (0.034 + 0.05 * fore) * g1 - 0.007 * g2 - 0.008 * fold + 0.007 * fbm(k.V * 3.2, 4)))
    return go


def look(head):
    q = 2.4 if head else 1.0
    def go(V, N, f):
        m = lambda k: f.get(k, 0 * f['T']); T, cv = f['T'], np.clip(f['cv'], -1, 1); skin, stone, hr = m('skin'), m('rock'), m('hair'); body = skin + stone; zero = 0 * T
        big, mid, fine, pore = fbm(V * 0.8 * q, 3), fbm(V * 3.0 * q, 4), fbm(V * 13 * q, 3), noise(V * 58 * q); w = warp(V, 0.1 / q, 1.7 * q); lay = noise(w * (3, 16, 3) * q)
        g1, r1, g2, r2, fold = rockskin(V, q); w2 = warp(V, 0.025 / q, 8 * q); _, e3, r3 = cells(w2 * (1, 1.5, 1), 0.085 / q, 5, 0.85); g3 = smooth(0.14, 0.0, e3); arm, fore, leg = where(V) if not head else (zero,) * 3; groove = torso(V, N)[0] * skin if not head else zero
        strand = zero
        if head and (hr > 0.02).any(): i = np.flatnonzero(hr > 0.02); ac, lf, al, aq, ii = grain(V[i], LOCKS); strand = zero.copy(); strand[i] = 0.5 * noise(np.column_stack([ac * 60, al * 1.4 + ii * 3.7, lf * 40])) + 0.42 * noise(np.column_stack([ac * 150 + 5, al * 2.2 + ii * 1.3, lf * 90])) + 0.3 * noise(np.column_stack([ac * 320 + 9, al * 3 + ii * 2.1, lf * 160]))
        # 熔光只在岩縫最深處：細細一條，兩側烤紅；集中在前臂，側腹與大腿零星幾道
        x = np.abs(V[:, 0]); flank = smooth(0.75, 1.3, x) * smooth(4.0, 3.5, V[:, 1]) * smooth(2.6, 3.0, V[:, 1]) * (1 - arm); _, e4, _ = cells(warp(V, 0.16, 1.6) * (1.15, 0.8, 1.15), 0.7, 11); on = smooth(0.1, 0.42, noise(V * 1.1 + 3) + 0.36 * fore + 0.1 * flank - 0.12) * np.clip(fore + 0.75 * flank + 0.5 * leg * smooth(0.7, 1.2, V[:, 1]), 0, 1) * body
        net = smooth(0.022, 0.005, e4 + 0.014 * fine) * on; halo = smooth(0.1, 0.0, e4) * on
        t = 0.36 + 0.3 * mid + 0.24 * (r1 - 0.5) + 0.2 * (r2 - 0.5) + 0.12 * (r3 - 0.5) + 0.2 * fine + 0.12 * pore + 0.08 * lay + 0.4 * np.clip(cv, -0.8, 1)
        dark = ((1 - 0.7 * g1) * (1 - 0.42 * g2) * (1 - 0.3 * g3) * (1 - 0.36 * fold) * (1 - 0.7 * groove))[:, None]
        col = ramp(t, 0x110b07, 0x35261a, 0x6e5238, 0xb8976c) * body[:, None] * dark; col = mix(col, col * (0.86, 0.8, 1.12), (smooth(2.6, 0.6, V[:, 1]) * 0.7 * body)[:, None] if not head else 0); col = mix(col, ramp(halo, 0x1e0c06, 0x7a2c0c, 0xff8a20), (halo * 0.75)[:, None])
        dust = smooth(0.1, 0.4, noise(V * 1.1 + 21) + 0.3 * fine) * smooth(0.35, 0.85, N[:, 1]) * body * (not head); col = mix(col, rgb(0x6f6450) * (1 + 0.5 * fine)[:, None] * dark, (dust * 0.4)[:, None])
        col += ramp(0.6 + 0.62 * strand + 0.3 * cv, 0x35313a, 0x7a7580, 0xb6b2b6, 0xe6e2e0) * (hr * (1 - 0.5 * smooth(TIE[1] + 0.12, TIE[1] - 0.08, V[:, 1])))[:, None] + ramp(0.42 + 0.5 * mid + 0.4 * fine + 0.5 * cv, 0x1c1208, 0x55391a, 0xa87c3a, 0xe8c078) * m('gold')[:, None] + ramp(1 - T + 0.1 * mid + 0.1 * lay, 0xf4e8c4, 0xd9c08a, 0x7a5a30) * m('tooth')[:, None] + ramp(0.5 + 0.7 * noise(V * (40, 90, 40)), 0x1c130b, 0x5a4128) * m('cord')[:, None] + rgb(0xa82418) * m('bead')[:, None] + ramp(T + 0.16 * lay + 0.1 * fine, 0x1a1512, 0x4a3f36, 0x9c8a72) * m('nail')[:, None] + rgb(0x3a0f0a) * m('gum')[:, None] + rgb(0xffb020) * m('eye')[:, None]
        col = np.clip(col * (1 + 0.6 * np.clip(cv, 0, 1) - 0.6 * np.clip(-cv, 0, 1))[:, None], 0, 1)
        emi = mix(rgb(0xff6a08), rgb(0xffc840), net[:, None]) * (net * 0.85 + halo * 0.04)[:, None] + mix(rgb(0xff8a10), rgb(0xffe070), smooth(0.3, 0.95, m('eye'))[:, None]) * (m('eye') * 0.6)[:, None] + rgb(0xcfc8d0) * (hr * 0.008)[:, None]
        h = body * (0.012 * fine + 0.004 * pore + 0.006 * lay - 0.026 * g1 - 0.013 * g2 - 0.009 * g3 - 0.01 * fold + 0.005 * r2) / q - 0.02 * net + hr * 0.0065 * strand + m('cord') * 0.006 * noise(V * (40, 90, 40)) + m('tooth') * 0.002 * lay + m('nail') * 0.004 * lay + m('gold') * 0.006 * fine
        rough = 0.6 * body + 0.48 * hr + 0.42 * m('gold') + 0.4 * m('tooth') + 0.42 * m('nail') + 0.25 * m('bead') + 0.8 * m('cord') + 0.4 * m('eye') + 0.5 * m('gum') + (0.16 * fine + 0.1 * pore - 0.16 * np.clip(cv, 0, 1) + 0.25 * np.maximum(g1, fold) + 0.2 * dust) * body - 0.1 * strand * hr; return col, np.clip(rough, 0.25, 1), 0.9 * m('gold'), np.clip(emi, 0, 1), h
    return go


def surface(h):
    return [part(s, h, NAMES, push(False), look(False), 19000, 0.1, sharp=('skin',), gain=2.0, limit=0.08, soft=0.015), part(g, h * 0.5, NAMES, push(True), look(True), 13000, 0.03, lambda c: np.where(c[:, 2] > 0.95, 1.7, 0.95), sharp=None, soft=0.012, bone_soft=0.08)]
