"""場上小物件與場外景物。surface(h, prop=名稱)；骨頭、取樣間距也依物件不同（SPEC）。"""
import numpy as np
from sculpt import *

R0 = [('root', None, (0, 0, 0))]
FL = lambda y: R0 + [('float', 'root', (0, y, 0))]
# 名稱：(取樣間距, 烘焙外框, (預覽中心, 距離), 骨頭)
SPEC = {
    'nail': (0.028, 0.07, ((0, 1.9, 0), 10), R0 + [('crystal', 'root', (0, 0.25, 0))]), 'bomb': (0.02, 0.05, ((0, 0.95, 0), 6), FL(0.95)), 'gaol': (0.028, 0.07, ((0, 1.5, 0), 9), R0),
    'spiny': (0.016, 0.05, ((0, 0, 0), 5), R0 + [('float', 'root', (0, 0, 0))]), 'plume': (0.012, 0.03, ((0, 0, 0), 5), R0 + [('float', 'root', (0, 0, 0))]), 'bit': (0.014, 0.04, ((0, 0, 0), 5), R0 + [('float', 'root', (0, 0, 0))]),
    'pine': (0.06, 0.12, ((0, 5, 0), 26), R0), 'spire': (0.06, 0.14, ((0, 4, 0), 24), R0), 'pylon': (0.05, 0.12, ((0, 4, 0), 24), R0),
}
H = {k: v[0] for k, v in SPEC.items()}; CAGE = {k: v[1] for k, v in SPEC.items()}; VIEW = {k: v[2] for k, v in SPEC.items()}; BONES = {k: v[3] for k, v in SPEC.items()}


def crystal(a, b, r, sides=6, tip=0.35, rot=0.0, **kw):
    """多面晶柱：a 底、b 尖端，tip＝尖端收束的比例。"""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); d = (b - a) / L; u = np.cross(d, (0.3, 0.1, 1.0)); u /= np.linalg.norm(u); v = np.cross(d, u)
    def f(X, Y, Z):
        x, y, z = X - a[0], Y - a[1], Z - a[2]; t = (x * d[0] + y * d[1] + z * d[2]) / L; p = x * u[0] + y * u[1] + z * u[2]; q = x * v[0] + y * v[1] + z * v[2]
        w = r * np.minimum(np.minimum(1.0, (1 - t) / tip), 0.72 + 0.28 * np.clip(t / 0.3, 0, 1)); m = np.maximum.reduce([p * np.cos(k * 6.2832 / sides + rot) + q * np.sin(k * 6.2832 / sides + rot) - w * (1 + 0.12 * np.sin(k * 2.7 + rot * 5)) for k in range(sides)])
        return np.maximum(m * 0.85, np.maximum(-t, t - 1) * L), np.clip(t, 0, 1)
    m = r * 1.3; return custom(f, np.minimum(a, b) - m, np.maximum(a, b) + m, **kw)


def rocky(k, ids_size, seed, facets=0.7, crack=0.05, mask=1.0):
    """岩石的切面、裂縫與雜訊；回傳 (裂縫, 中頻, 細節)。"""
    ids = cells(k.V * (1, 1.3, 1) + 0.15 * ids_size * noise(k.V * 2 / ids_size)[:, None], ids_size, seed, ids=True)[3]; k.V = facet(k.V, k.N, ids, facets * mask * np.ones(len(k.V))); k.N = normals(k.V, k.F)
    _, e, _ = cells(k.V * (1, 1.2, 1) + 0.12 * ids_size * noise(k.V * 3 / ids_size)[:, None], ids_size * 1.7, seed + 1); mid, fine = fbm(k.V * 1.6 / ids_size, 3), fbm(k.V * 6 / ids_size, 3); gap = np.clip(1 - e / 0.1, 0, 1)
    k.push(mask * ids_size * (0.05 * mid + 0.03 * fine) - mask * crack * gap ** 1.5); return gap, mid, fine, e


def build(prop):
    s = Sculpt(); R = np.random.RandomState(sum(map(ord, prop))); A = dict(sym=False)
    if prop == 'nail':
        c = dict(bone='crystal', **A); s.add(crystal((0, 0, 0), (0, 4.0, 0), 0.52, 6, 0.42, 0.2, mat='core', k=0.02, **c))
        for i in range(6): a = i / 6 * 6.283 + 0.3; d = np.array([np.cos(a), 0, np.sin(a)]); s.add(crystal(d * 0.42 + (0, 0.1, 0), d * (0.62 + 0.12 * (i % 2)) + (0, 3.35 - 0.75 * (i % 3), 0), 0.24 + 0.05 * (i % 2), 5, 0.5, i, mat='rock', k=0.03, **c))
        for i in range(8): a = i / 8 * 6.283; d = np.array([np.cos(a), 0, np.sin(a)]); s.add(crystal(d * 0.55 + (0, -0.05, 0), d * (1.35 + 0.25 * (i % 2)) + (0, 0.75 - 0.25 * (i % 3), 0), 0.28, 5, 0.6, i * 2, bone='root', mat='rock', k=0.05, **A))
        s.add(blob((0, 0.05, 0), (1.15, 0.32, 1.15), bone='root', mat='rock', k=0.1, **A))
    if prop == 'bomb':
        s.add(blob((0, 0.95, 0), (0.95, 0.92, 0.95), bone='float', mat='rock', k=0.1, **A))
        for i in range(9): y = 1 - (i + 0.5) / 9 * 2; r = np.sqrt(1 - y * y); a = i * 2.4; s.add(blob((np.cos(a) * r * 0.72, 0.95 + y * 0.7, np.sin(a) * r * 0.72), R.uniform(0.26, 0.42, 3), R.uniform(-1, 1, 3), bone='float', mat='rock', k=0.03, **A))
    if prop == 'gaol':
        for i in range(8):
            a = i / 8 * 6.283; d = np.array([np.cos(a), 0, np.sin(a)]); h = 2.9 + 0.5 * (i % 2); s.add(crystal(d * 1.18 + (0, -0.1, 0), d * 0.5 + (0, h, 0), 0.27 + 0.05 * (i % 3), 5, 0.4, i, bone='root', mat='rock', k=0.05, **A), crystal(d * 1.25 + (0, -0.05, 0), d * 1.75 + (0, 0.8 + 0.3 * (i % 3), 0), 0.24, 5, 0.6, i * 3, bone='root', mat='rock', k=0.05, **A))
        s.add(blob((0, 2.8, 0), (0.62, 0.3, 0.62), bone='root', mat='rock', k=0.12, **A))
    if prop == 'spiny':
        s.add(blob((0, 0, 0), (0.55, 0.55, 0.55), bone='float', mat='body', k=0.05, **A))
        for i in range(26):
            y = 1 - (i + 0.5) / 26 * 2; r = np.sqrt(1 - y * y); a = i * 2.39996; d = np.array([np.cos(a) * r, y, np.sin(a) * r]); w = np.cross(d, (0, 1, 0.2)); w /= np.linalg.norm(w); L = 1.0 + 0.18 * (i % 3)
            s.add(tube([d * 0.4, d * 0.75 + w * 0.05, d * L + w * 0.16], [0.13, 0.085, 0.006], 8, (w, 0.55), bone='float', mat='spike', k=0.03, **A))
        for q in (-1, 1): s.add(limb((q * 0.12, 0.1, 0.52), (q * 0.27, 0.19, 0.47), 0.045, 0.02, bone='float', mat='eye', k=0.003, **A))
    if prop == 'plume':
        def f(X, Y, Z): u = np.clip((Y + 0.9) / 1.9, 0, 1); xc = 0.22 * np.sin(u * 2.4 - 0.5); w = 0.33 * np.sin(np.pi * np.clip((u - 0.12) / 0.88, 0, 1) ** 0.7).clip(0) ** 0.8 + 0.004; a = X - xc; sp = 0.035 * np.maximum(0, np.sin(Y * 34 + np.abs(a) * 30)) * smooth(0.4, 1, np.abs(a) / w); return np.maximum((np.abs(a) - w + sp) * 0.6, np.maximum(np.abs(Z - 0.25 * a * a / 0.3 - 0.12 * u * u) - 0.014 * np.clip(1.2 - np.abs(a) / w, 0.3, 1), np.abs(Y - 0.05) - 0.95)), np.clip(np.abs(a) / w, 0, 1)
        s.add(custom(f, (-0.5, -0.95, -0.1), (0.6, 1.05, 0.35), bone='float', mat='vane', k=0.004, **A), tube([(0.22 * np.sin(u * 2.4 - 0.5), -1.05 + 2.0 * u, 0.12 * u * u) for u in np.linspace(0, 0.95, 8)], [0.03, 0.026, 0.018, 0.006], 18, bone='float', mat='quill', k=0.008, **A))
    if prop == 'bit':
        s.add(blob((0, 0, 0), (0.42, 0.5, 0.42), bone='float', mat='steel', k=0.03, **A), crystal((0, 0.3, 0), (0, 0.95, 0), 0.2, 6, 0.8, 0, bone='float', mat='steel', k=0.02, **A), crystal((0, -0.25, 0), (0, -1.05, 0), 0.24, 6, 0.85, 0, bone='float', mat='steel', k=0.02, **A), cyl((0, -0.07, 0), (0, 0.07, 0), 0.47, r=0.02, bone='float', mat='trim', k=0.008, **A), blob((0, 0.05, 0.36), (0.17, 0.17, 0.12), bone='float', mat='eye', k=0.004, **A), cyl((0, 0.05, 0.28), (0, 0.05, 0.43), 0.22, 0.2, bone='float', mat='steel', k=0.01, **A))
        for i in range(3): a = i * 2.0944 + 0.52; d = np.array([np.sin(a), 0, np.cos(a)]); s.add(tube([d * 0.36, d * 0.72 + (0, 0.12, 0), d * 1.0 + (0, 0.42, 0), d * 1.05 + (0, 0.8, 0)], [0.13, 0.15, 0.1, 0.008], 12, (np.cross(d, (0, 1, 0)), 0.4), bone='float', mat='red', k=0.015, **A), tube([d * 0.4, d * 0.78 + (0, 0.04, 0), d * 1.1 + (0, 0.4, 0)], [0.05, 0.04, 0.02], 10, bone='float', mat='steel', k=0.01, **A))
    if prop == 'pine':
        s.add(limb((0, -0.5, 0), (0, 9.4, 0), 0.34, 0.06, bone='root', mat='wood', k=0.1, **A))
        for i in range(11):
            y = 1.7 + i * 0.78; r = 2.5 * (1 - i / 12.5) ** 0.85; n = 9 if i < 7 else 6
            for j in range(n): a = (j + 0.5 * (i % 2)) / n * 6.283 + R.uniform(-0.2, 0.2); q = r * R.uniform(0.82, 1.12); d = np.array([np.cos(a), 0, np.sin(a)]); s.add(tube([d * 0.05 + (0, y + 0.3, 0), d * q * 0.5 + (0, y + 0.12, 0), d * q + (0, y - 0.32 * q / 2 - 0.1, 0)], [0.2, 0.3 * (0.5 + r / 5), 0.03], 7, ((0, 1, 0), 0.4), bone='root', mat='leaf', k=0.08, **A))
        s.add(tube([(0, 9.0, 0), (0, 9.7, 0), (0, 10.6, 0)], [0.28, 0.16, 0.01], 6, bone='root', mat='leaf', k=0.1, **A))
    if prop == 'spire':
        for i in range(9): a = i * 2.4; q = 0.35 * np.sqrt(i) * 1.6; h = 8.5 * np.exp(-0.16 * i) * R.uniform(0.85, 1.1); d = np.array([np.cos(a) * q, 0, np.sin(a) * q]); s.add(crystal(d + (0, -1, 0), d * 1.35 + (0.3 * np.sin(i), h, 0.3 * np.cos(i)), 1.0 - 0.05 * i, 6, 0.7, i, bone='root', mat='rock', k=0.25, **A))
    if prop == 'pylon':
        s.add(box((0, 0.4, 0), (1.3, 0.5, 1.3), r=0.08, taper=0.15, bone='root', mat='steel', k=0.03, **A), box((0, 1.25, 0), (0.9, 0.45, 0.9), r=0.06, taper=0.2, bone='root', mat='steel', k=0.03, **A), box((0, 4.2, 0), (0.5, 3.0, 0.5), (0, 0.785, 0), r=0.05, taper=0.35, bone='root', mat='steel', k=0.02, **A), cyl((0, 6.9, 0), (0, 7.2, 0), 0.85, 0.7, r=0.04, bone='root', mat='trim', k=0.02, **A), blob((0, 7.7, 0), (0.42, 0.6, 0.42), bone='root', mat='lamp', k=0.01, **A))
        for i in range(4):
            a = i * 1.5708; d = np.array([np.cos(a), 0, np.sin(a)]); s.add(tube([d * 1.05 + (0, 0.8, 0), d * 0.95 + (0, 2.6, 0), d * 0.55 + (0, 4.4, 0)], [0.24, 0.2, 0.08], 14, (np.cross(d, (0, 1, 0)), 0.5), bone='root', mat='steel', k=0.03, **A), tube([d * 0.7 + (0, 7.0, 0), d * 0.95 + (0, 7.6, 0), d * 0.6 + (0, 8.4, 0), d * 0.15 + (0, 8.9, 0)], [0.09, 0.1, 0.07, 0.015], 16, bone='root', mat='trim', k=0.01, **A))
            for y in (2.6, 3.6, 4.6, 5.6): s.add(box(d * 0.42 + (0, y, 0), (0.09, 0.32, 0.09), (0, -a, 0), r=0.01, bone='root', mat='lamp', k=0.004, **A))
    return s


def surface(h, prop):
    s = build(prop); k = Skin(s, h, [b[0] for b in BONES[prop]], it=4, sharp=None, soft=0.6 * h, bone_soft=0.05); g, Z = k.g, np.zeros(len(k.V)); metal = Z; emi = np.zeros((len(k.V), 3))
    if prop in ('nail', 'gaol', 'bomb', 'spire'):
        sz = dict(nail=0.32, gaol=0.34, bomb=0.36, spire=1.0)[prop]; gap, mid, fine, e = rocky(k, sz, 5, dict(nail=0.35, gaol=0.55, bomb=0.8, spire=0.8)[prop], dict(nail=0.02, gaol=0.04, bomb=0.07, spire=0.16)[prop], 1 - 0.9 * g('core')); V, N = k.V, k.N
        if prop == 'nail':
            col = mix(ramp(0.45 + 0.5 * mid + 0.2 * fine, 0x1a0d0c, 0x43201a, 0x7a4030), rgb(0x3a0d04), g('core')[:, None]); veins = np.clip(1 - e / 0.035, 0, 1) * smooth(2.6, 0.3, V[:, 1]); core = g('core') * (0.35 + 0.65 * smooth(-0.2, 0.7, fbm(V * 1.8, 3))) * smooth(4.2, 2.6, V[:, 1] * 0.98)
            emi = rgb(0xff4a10) * (0.55 * core + 0.8 * veins * (1 - g('core')))[:, None] + rgb(0xffb040) * (0.35 * core ** 3)[:, None]; rough = 0.5 + 0.15 * fine - 0.2 * g('core')
        elif prop == 'bomb': heat = np.clip(1 - e / 0.05, 0, 1); col = mix(ramp(0.5 + 0.5 * mid + 0.2 * fine, 0x2a1c14, 0x5f4433, 0x967258), rgb(0x2a0c02), (gap * 0.8)[:, None]); emi = rgb(0xff6a14) * heat[:, None] + rgb(0xffc050) * (heat ** 3 * 0.5)[:, None]; rough = 0.85 + 0.1 * fine
        else:
            c = (0x3a2c22, 0x7a6048, 0xb39470) if prop == 'gaol' else (0x2e2a28, 0x5c534c, 0x8c8076); strata = np.sin(V[:, 1] * 6 / sz + 3 * mid); col = ramp(0.45 + 0.45 * mid + 0.2 * fine + 0.1 * strata, *c); col = mix(col, rgb(c[2]), (smooth(0.4, 0.9, N[:, 1]) * 0.5)[:, None]) * (1 - 0.6 * gap)[:, None]; rough = 0.88 + 0.08 * fine
    elif prop in ('spiny', 'plume'):
        V = k.V; T = k.T
        if prop == 'spiny': rib = noise(V * 26); k.push(0.012 * rib * g('body') + 0.004 * noise(V * 60)); col = ramp(0.4 + 0.5 * rib, 0x2c4a16, 0x6f9a30) * g('body')[:, None] + ramp(T + 0.1 * rib, 0x4a6a1c, 0x9cbc48, 0xf4f0c0) * g('spike')[:, None]; emi = rgb(0xff5a20) * g('eye')[:, None]; rough = 0.55 + 0.1 * rib
        else: barb = np.sin(V[:, 1] * 95 + np.abs(V[:, 0] - 0.1) * 70); k.push(0.0025 * barb * g('vane')); col = ramp(0.55 + 0.25 * barb - 0.3 * T, 0xb8b0c8, 0xf6f4fc) * g('vane')[:, None] + rgb(0xe8dcc0) * g('quill')[:, None]; emi = 0.16 * col * g('vane')[:, None]; rough = 0.45 + 0 * T
    elif prop == 'pine':
        V = k.V; nd = noise(V * (7, 5, 7)); nf = noise(V * (16, 12, 16)); k.push(g('leaf') * (0.07 * nd + 0.035 * nf) + g('wood') * 0.03 * noise(V * (14, 3, 14))); top = smooth(-0.3, 0.9, k.N[:, 1]); col = ramp(0.2 + 0.45 * top + 0.25 * nd + 0.15 * nf, 0x0c1f1a, 0x1f4a38, 0x4a7f58) * g('leaf')[:, None] + ramp(0.5 + 0.5 * nf, 0x2a1c14, 0x5a4030) * g('wood')[:, None]; rough = 0.85 + 0.05 * nf
    else:   # 金屬：浮游炮、塔柱
        V = k.V; me = g('steel') + g('red') + g('trim'); fine, big = fbm(V * (3 if prop == 'pylon' else 9), 3), fbm(V * (0.7 if prop == 'pylon' else 2.5), 3); sc = 0.9 if prop == 'pylon' else 0.26; _, e, r = cells(V, sc, 8); seam = np.clip(1 - e / 0.05, 0, 1) * g('steel'); k.push(-0.02 * sc * seam + 0.0015 * fine)
        col = ramp(0.45 + 0.4 * big + 0.25 * fine + 0.25 * (r - 0.5), 0x3a404c, 0x6d7686, 0xa4aec0) * g('steel')[:, None] + ramp(0.5 + 0.5 * fine, 0x5c1018, 0xa82430) * g('red')[:, None] + ramp(0.5 + 0.5 * fine, 0x8a6a34, 0xd8b060) * g('trim')[:, None] + 0.05 * (g('eye') + g('lamp'))[:, None]; col = col * (1 - 0.6 * seam)[:, None]
        emi = rgb(0xff3020) * g('eye')[:, None] + rgb(0x5ad0ff) * g('lamp')[:, None]; metal = 0.9 * me; rough = 0.38 + 0.15 * fine + 0.2 * (1 - me)
    return k.V, k.F, k.wear(col, 0.7, 0.7), np.clip(rough + Z, 0.12, 1), np.clip(metal, 0, 1), np.clip(emi, 0, 1), k.bones
