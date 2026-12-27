"""究極神兵的共用部分：骨頭位置、材質與上色。各部位在 ultima_*.py，每個模組有 build(K, S, G)：
K＝硬甲片（shell.Kit，座標就是成品座標）、S＝身體的雕刻（sculpt.Sculpt，粗格）、G＝頭頸的雕刻（細格）。
比例是從多張參考圖反推相機量出來的：全高 7.8（額角頂）、腳距 7、胸口面具比前腳更往前。"""
import numpy as np
from sculpt import *
import shell

V = v3
# ---------------------------------------------------------------- 關節（+x 側）
SHO, ELB, WRI, PALM = V((1.42, 5.72, 0.95)), V((2.5, 5.12, 0.85)), V((3.02, 4.6, 1.3)), V((3.4, 4.23, 1.64))
HIPF, KNEF, ANKF = V((0.95, 3.0, 0.75)), V((1.85, 1.95, 0.95)), V((2.6, 0.62, 0.22))
HIPB, KNEB, HOCK, ANKB = V((0.95, 3.0, -1.95)), V((2.3, 1.7, -2.5)), V((3.0, 1.15, -3.0)), V((3.35, 0.62, -3.95))
WNG0, WNG1, WNG2 = V((0.95, 5.35, -0.1)), V((2.5, 8.05, -1.2)), V((6.2, 4.7, -6.4))      # 翼根、翼肘、翼尖
TAIL = [V(p) for p in ((0, 3.05, -2.5), (0, 3.15, -3.6), (0, 2.95, -4.7), (0, 2.35, -5.8), (0, 1.5, -6.8), (0, 0.75, -7.7))]
PR = ('armU', 'armL', 'legFU', 'legFL', 'legBU', 'legBL', 'wing')
_tc = catmull(TAIL, 16)
BONES = [('root', None, (0, 0, 0)), ('hips', 'root', (0, 2.9, 0.7)), ('rear', 'hips', (0, 2.9, -1.3)), ('apron', 'hips', (0, 3.2, 2.2)), ('spine', 'hips', (0, 3.2, 1.6)), ('chest', 'spine', (0, 4.7, 1.5)),
         ('neck', 'chest', (0, 6.05, 1.1)), ('head', 'neck', (0, 6.95, 1.25)), ('jaw', 'head', (0, 6.75, 1.4))]
BONES += pair('armU', 'chest', SHO) + pair('armL', 'armU', ELB, PR) + pair('hand', 'armL', WRI, PR)
BONES += pair('legFU', 'hips', HIPF) + pair('legFL', 'legFU', KNEF, PR) + pair('footF', 'legFL', ANKF, PR) + pair('legBU', 'rear', HIPB) + pair('legBL', 'legBU', KNEB, PR) + pair('footB', 'legBL', ANKB, PR)
BONES += pair('wing', 'chest', WNG0) + pair('wing2', 'wing', WNG1, PR) + [(f'tail{i + 1}', f'tail{i}' if i else 'rear', tuple(_tc[i * 4])) for i in range(4)]
BONES = [(a, b, tuple(float(x) for x in q)) for a, b, q in BONES]; NAMES = [b[0] for b in BONES]

# 肌肉纖維的走向（中線、扁面朝向）；只寫 +x 側
FLOW = [([SHO + (-0.5, -0.1, 0), SHO + (0.5, -0.25, 0.02), ELB], (0, 0, 1)), ([ELB, (ELB + WRI) / 2, WRI], (0, 1, 1)), ([(0.1, 5.2, 1.6), (0.7, 5.5, 1.4), SHO], (0, 1, 0)),
        ([(0, 2.6, 2.2), (0, 2.7, 0.5), (0, 2.75, -1.2), (0, 2.9, -2.6)], (0, 1, 0)), ([(0, 3.0, 1.9), (0, 3.8, 1.95), (0, 4.8, 1.75)], (0, 0, 1)), ([(0, 5.7, 1.1), (0, 6.3, 1.2), (0, 6.9, 1.3)], (0, 0, 1)),
        ([HIPF, (HIPF + KNEF) / 2 + (0.1, 0.15, 0.1), KNEF], (0, 0, 1)), ([KNEF, ANKF], (0, 0, 1)), ([HIPB, (HIPB + KNEB) / 2, KNEB], (0, 0, 1)), ([KNEB, HOCK], (0, 0, 1)), ([HOCK, ANKB], (0, 0, 1)), (TAIL, (0, 1, 0)), ([WNG0, (WNG0 + WNG1) / 2, WNG1], (0, 0, 1))]
FLOW = [([tuple(p) for p in P], u) for P, u in FLOW]


def strand(V):
    """順著 FLOW 的長纖維，肌束約 0.17 寬、拉得很長。回傳 (粗稜 -1～1, 細紋 -1～1, 深溝 0～1)。"""
    P = V * (np.where(V[:, :1] < 0, -1, 1) * (1, 0, 0) + (0, 1, 1)); ac, lf, al, _, ii = grain(warp(P, 0.02, 0.9), FLOW, 24); r = np.hypot(ac, lf) + 1e-4; u, v = ac / r, lf / r; k = np.clip(r / 0.6, 0.35, 2.2); sd = ii * 7.31
    c = lambda f, g, o: noise(np.column_stack([u * f * k + sd + o, v * f * k, al * g])); return c(3.8, 0.5, 0), 0.6 * c(10, 0.9, 3) + 0.4 * c(22, 1.6, 5), np.maximum(smooth(0.1, 0.0, np.abs(c(3.0, 0.4, 9))), 0.6 * smooth(0.1, 0.0, np.abs(c(7.0, 0.7, 12))))


# ---------------------------------------------------------------- 上色
def metal(V, N, f, q=1.0, lift=0.0):
    """深色鋼：底色近黑、面上有細拉絲與淡刮痕、稜邊磨亮。f 要有 T（離邊距離）與 cv。回傳 (col, rough, h)。"""
    cv = np.clip(f['cv'], -1, 1); w = warp(V, 0.012 / q, 9 * q); mid, fine = fbm(V * 1.7 * q, 3), fbm(V * 26 * q, 3); brush = noise(w * (46, 7, 46) * q); scr = smooth(0.02, 0.0, np.abs(noise(w * (3, 8, 5) * q + 50))) * smooth(0.2, 0.45, noise(V * 1.6 * q + 8))
    edge = smooth(0.16, 0.02, f['T']) * (f['T'] >= 0); inside = f['T'] < 0
    fold = np.abs(noise(warp(V, 0.06 / q, 2.2 * q) * (3.0, 0.8, 3.0) * q + 20)); on = smooth(0.0, 0.3, noise(V * 1.1 * q + 31)); cut = smooth(0.06, 0.0, fold) * on; lip = smooth(0.05, 0.1, fold) * smooth(0.24, 0.1, fold) * on      # 刻出來的長摺：一道暗溝、旁邊一道亮
    rim = smooth(0.1, 0.02, np.abs(f['T'] - 0.52)) * (f['T'] < 0.98) * ~inside * (1 - np.clip(f.get('gold', 0) + f.get('emb', 0) + f.get('inlay', 0) + f.get('trim', 0), 0, 1)); ridge = smooth(0.1, 0.04, np.abs(f['T'] - 0.34)) * ~inside      # 離邊一小段的刻線，外側留一道亮框
    t = 0.38 + 0.07 * ridge - 0.15 * rim + lift + 0.1 * N[:, 1] + 0.26 * mid + 0.08 * brush + 0.5 * cv + 0.2 * edge + 0.07 * fine + 0.12 * lip - 0.16 * cut; col = ramp(t, 0x0b0d10, 0x2a2e34, 0x5a616b, 0x98a0ab, 0xe0e6ec); col = mix(col, rgb(0x9aa1ab), (0.35 * scr + 0.3 * edge * smooth(-0.2, 0.3, mid))[:, None]); col = np.where(inside[:, None], col * 0.35, col)
    return col, np.clip(0.43 + 0.13 * mid - 0.12 * edge - 0.08 * cv + 0.05 * fine + 0.25 * inside, 0.2, 0.8), 0.0014 * brush - 0.002 * scr - 0.01 * cut + 0.004 * lip - 0.005 * rim + 0.003 * mid


def flesh(V, N, f, q=1.0):
    """黑色肌肉：順著 FLOW 的纖維束。"""
    big, fib, gr = strand(V); cv = np.clip(f['cv'], -1, 1); mid = fbm(V * 2 * q, 3)
    col = ramp(0.34 + 0.24 * big + 0.16 * fib + 0.1 * mid + 0.45 * cv, 0x050506, 0x131317, 0x282a30, 0x4c4e57, 0x868894) * (1 - 0.5 * gr)[:, None]
    return col, np.clip(0.46 - 0.12 * big - 0.1 * cv + 0.1 * gr, 0.25, 0.8), 0.006 * fib - 0.01 * gr


def belly_wave(V):
    """腹囊的橫節（V 字往下尖）：沿著肚皮往後的位置。回傳 (這一節裡的位置 0～1, 往後的程度 0～1)。"""
    a = np.arctan2(1.95 - V[:, 2], np.maximum(3.7 - V[:, 1], 0.05)); s = np.where(V[:, 2] > 1.2, 3.4 - V[:, 1], 2.4 + (1.2 - V[:, 2])); p = s * 3.1 - 1.1 * np.abs(V[:, 0]) + 0.16 * noise(V * 2.2); return p % 1.0, smooth(1.4, -0.6, V[:, 2])


HARD = ('plate', 'pale', 'mask', 'claw', 'red', 'web', 'fin', 'core', 'eye', 'horn')          # K 用的材質
SOFT = ('joint', 'pipe', 'trunk', 'belly', 'tail', 'gum', 'sac')                              # S、G 用的材質


def look(q=1.0):
    def go(V, N, f):
        z = 0 * f['T']; m = lambda k: f.get(k, z); T, cv = f['T'], np.clip(f['cv'], -1, 1); Te = np.clip(T, 0, 1); g = dict(f)
        if 'soft' in f: g['T'] = z + 1.0      # 雕刻件的 T 是沿長度，不是離邊距離
        cm, rm, hm = metal(V, N, g, q); cj, rj, hj = flesh(V, N, f, q); mid, fine = fbm(V * 2.4 * q, 3), fbm(V * 24 * q, 3); vein = smooth(0.06, 0.0, np.abs(noise(warp(V, 0.05 / q, 2 * q) * 2.4 * q + 3)))
        steel = m('plate') + m('mask') + m('fin') + m('horn'); pipe, trunk, joint, belly, tail, gum, sac = (m(k) for k in SOFT[1:3] + ('joint', 'belly', 'tail', 'gum', 'sac')); pale, claw, red, web = m('pale'), m('claw'), m('red'), m('web')
        # 銘刻的發光線（離邊一小段）：gold＝離邊一小段的整條線；emb、inlay（鑲紅線）由零件自己給每個頂點的值
        ln = smooth(0.06, 0.02, np.abs(Te - 0.36)) * (T >= 0); gold = np.clip(ln * m('gold') + m('emb'), 0, 1); inlay = np.clip(m('inlay'), 0, 1); dark = np.clip(m('dark'), 0, 1)
        # 圓盤的漩渦紋
        c_pale = ramp(0.45 + 0.3 * cv + 0.18 * mid + 0.1 * noise(V * (40, 8, 40)), 0x26272b, 0x57585d, 0x8c8d92, 0xc9cace) * (1 - 0.35 * np.clip(m('swirl'), 0, 1))[:, None]
        tend = noise(warp(V, 0.03, 2) * (9, 2.2, 9)); c_red = ramp(0.42 + 0.42 * cv + 0.18 * mid + 0.2 * tend + 0.08 * fine - 0.14 * vein, 0x0e0205, 0x2e060a, 0x5a0c10, 0x8c1a1c, 0xb8564c)
        l, back = belly_wave(V); cut = smooth(0.8, 0.96, l) + smooth(0.1, 0.0, l); c_bel = mix(ramp(0.36 + 0.34 * l + 0.16 * mid + 0.3 * cv, 0x22040b, 0x5e0914, 0x9c1322, 0xc92b34), rgb(0x0a0405), np.clip(cut * 0.55 + back * smooth(0.62, 0.5, l) * 0.95, 0, 0.93)[:, None])
        w = np.clip(m('wash'), 0, 1); c_web = mix(ramp(w + 0.08 * mid + 0.1 * cv, 0x0a0709, 0x1d0a10, 0x4a0c17, 0x9a1524, 0xd32a38, 0xee4a50), cm, (np.clip(m('rib'), 0, 1) * 0.55)[:, None])
        under = smooth(0.1, -0.45, N[:, 1]); c_tail = mix(cj * 1.25, ramp(0.45 + 0.3 * mid + 0.3 * cv, 0x24050a, 0x7c1020, 0xb8303a), under[:, None])
        c_pipe = ramp(0.42 + 0.4 * cv + 0.16 * mid + 0.12 * N[:, 1], 0x111317, 0x34373e, 0x6a6f79, 0xb4bac4); c_trunk = c_pipe * 0.9; c_gum = ramp(0.45 + 0.3 * cv + 0.2 * mid, 0x160a0c, 0x361d20, 0x623c3e, 0x9a7a7a); c_sac = ramp(0.4 + 0.35 * cv + 0.2 * mid, 0x1a0609, 0x441418, 0x6e2a2e, 0x9c5a5a)
        c_claw = ramp(np.clip(T, 0, 1) * 0.9 + 0.14 * noise(V * (30, 6, 30)) + 0.2 * cv, 0x2b2b2e, 0x77736c, 0xbdb6a6, 0xece6d6)
        steel_c = cm * (1 - 0.55 * dark)[:, None]; steel_c = mix(steel_c, rgb(0x8a6a34), (np.clip(m('trim'), 0, 1) * smooth(0.28, 0.14, Te) * (T >= 0) * 0.85)[:, None]); steel_c = mix(steel_c, rgb(0x4a080c), inlay[:, None]); steel_c = mix(steel_c, rgb(0xffb488), (gold * 0.85)[:, None])
        col = sum(c * k[:, None] for c, k in ((steel_c, steel), (c_pale, pale), (c_red, red), (c_web, web), (c_claw, claw), (cj, joint), (c_pipe, pipe), (c_trunk, trunk), (c_bel, belly), (c_tail, tail), (c_gum, gum), (c_sac, sac))) + rgb(0xff4a14) * m('eye')[:, None] + rgb(0xe8fbff) * m('core')[:, None]
        cg = smooth(0.03, 0.012, np.abs(np.clip(T, 0, 1) - 0.2)) * claw; col = mix(col, rgb(0xffa060), (cg * 0.4)[:, None])
        col = np.clip(col * (1 + 0.35 * np.clip(cv, 0, 1) - 0.75 * np.clip(-cv, 0, 1))[:, None], 0, 1)
        emi = rgb(0xff4a10) * (m('eye') + 0.3 * gold * steel + 0.08 * cg)[:, None] + rgb(0x9af4ff) * (m('core') * 0.55)[:, None] + rgb(0xff1626) * (inlay * steel * 0.05 + web * smooth(0.55, 1.0, w) * 0.05 + (red + belly * (1 - np.clip(cut + back, 0, 1))) * 0.02)[:, None]
        met = np.clip(0.8 * steel * (1 - 0.6 * inlay) + 0.8 * pale + 0.55 * claw + 0.7 * (pipe + trunk) + 0.35 * joint + 0.35 * tail * (1 - under) + 0.25 * red + 0.2 * web, 0, 1)
        rough = steel * rm + 0.42 * pale + 0.5 * red + 0.42 * web + 0.3 * claw + rj * joint + (0.34 + 0.08 * mid) * (pipe + trunk) + 0.4 * belly + 0.48 * tail + 0.4 * (gum + sac) + 0.3 * (m('eye') + m('core')) + 0.05 * fine
        h = (steel + pale) * hm + joint * hj + tail * hj + (red + sac + web) * (0.004 * vein + 0.002 * fine) + red * 0.006 * tend + belly * (0.003 * fine - 0.01 * cut) - 0.006 * gold * steel
        return col, np.clip(rough, 0.18, 1), met, np.clip(emi, 0, 1), h / q
    return go


def push(q=1.0):
    """雕刻件的大起伏：肌肉束、腹囊的橫節、氣管的環、尾巴的鱗節。"""
    def go(k):
        P, T, m = k.V, k.T, k.g; big, fine, gr = strand(P); l, back = belly_wave(P); step = l * smooth(1.0, 0.86, l)
        k.push((m('joint') * (0.05 * big + 0.004 * fine - 0.035 * gr) + m('belly') * (0.07 * step - 0.02) + m('trunk') * 0.028 * np.sin(T * 2 * np.pi * 15) + m('tail') * (0.02 * np.sin(P[:, 2] * 22 + 2.5 * np.abs(P[:, 0])) - 0.012 * gr) + m('sac') * 0.02 * big) / q)
    return go
