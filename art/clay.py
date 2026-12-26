"""泥模快速對照：不烘焙，幾秒鐘就能看輪廓，參考圖並排在左邊。
python clay.py <模組> <輸出.png> '[[yaw, pitch, 距離, 中心高, 橫移?], …]' [格子大小] [參考圖:x0,y0,x1,y1（比例）…]
模組要有 PIECES（[(Sculpt, 格子倍率), …]）；有 feathers() 就連羽毛卡片一起畫（NOF=1 關掉）。"""
import sys, json, time, importlib, os
import numpy as np
from PIL import Image
import sculpt
mod, out, views = sys.argv[1], sys.argv[2], json.loads(sys.argv[3]); h = float(sys.argv[4]) if len(sys.argv) > 4 else 0.05; refs = sys.argv[5:]
t0 = time.time(); m = importlib.import_module(mod); W, H = 760, 860
COL = dict(skin=(.62, .55, .5), hair=(.9, .9, .92), gold=(.8, .65, .3), tooth=(.95, .9, .75), nail=(.25, .2, .2), claw=(.95, .85, .6), horn=(.8, .5, .25), keel=(.25, .12, .1), spur=(.5, .35, .25), red=(.7, .25, .2), cap=(.75, .35, .2), tail=(.9, .6, .3), eye=(1, .7, .1), steel=(.55, .58, .64), joint=(.3, .3, .34), belly=(.75, .2, .2), core=(1, 1, 1), web=(.8, .15, .2), white=(.92, .94, .92), dark=(.2, .27, .27), olive=(.5, .45, .25), plume=(.3, .33, .2), green=(.35, .6, .25), talon=(.45, .2, .12), wing=(.5, .42, .22), lip=(.4, .2, .2))
P, N, C = [], [], []
def grow(V, F, n, c, step):   # 三角形太大就補點
    a, b, d = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; ar = np.linalg.norm(np.cross(b - a, d - a), axis=1) / 2; k = np.clip((ar / step ** 2).astype(int) + 1, 1, 4000); i = np.repeat(np.arange(len(F)), k); r = np.random.RandomState(0).rand(len(i), 2); s = r.sum(1) > 1; r[s] = 1 - r[s]; u, v = r[:, :1], r[:, 1:]; w = 1 - u - v
    return a[i] * w + b[i] * u + d[i] * v, n[F[i, 0]] * w + n[F[i, 1]] * u + n[F[i, 2]] * v, c[F[i, 0]] * w + c[F[i, 1]] * u + c[F[i, 2]] * v
def posed(V, n, bw):   # 待機時手臂放下
    if not hasattr(m, 'REST') or os.environ.get('RAW'): return V, n
    tot = sum(bw.values()); V, n = V.copy(), n.copy()
    for q, sx in (('.R', 1), ('.L', -1)):
        w = sum(bw.get(b + q, 0 * tot) for b in ('armU', 'armL', 'hand')) / np.maximum(tot, 1e-6); w = np.broadcast_to(w, tot.shape)[:, None]; Rz = sculpt.euler(0, 0, -m.REST * sx); o = m.SHO * (sx, 1, 1); V = V * (1 - w) + (o + (V - o) @ Rz.T) * w; n = n * (1 - w) + n @ Rz.T * w
    return V.astype(np.float32), n
for sc, q in m.PIECES:
    V, F = sc.mesh(h * q); mats, _, bw = sc.attribs(V, m.NAMES, 0.01); c = sum(np.outer(w, COL.get(k, (.6, .6, .6))) for k, w in mats.items()); n = sculpt.normals(V, F); cv = sculpt.curvature(V, F, 5); c = c * (1 + 0.35 * cv)[:, None]; V, n = posed(V, n, bw); P.append(V); N.append(n); C.append(c)
if hasattr(m, 'feathers') and not os.environ.get('NOF'):
    import plume; p = m.feathers(); al, cl = np.zeros((p.size[1], p.size[0])), np.zeros((p.size[1], p.size[0], 3))
    for i, (k, (x, y, w, h_)) in enumerate(p.slot.items()): c, a, *_ = plume.draw(k, w, h_, i + 1, p.stops); al[y:y + h_, x:x + w] = a; cl[y:y + h_, x:x + w] = c
    n0 = np.cumsum([0] + [len(o[0]) for o in p.out]); VV, NN, UV = (np.vstack([o[i] for o in p.out]) for i in (0, 1, 2)); FF = np.vstack([o[3] + k for o, k in zip(p.out, n0)]); a, b, c = grow(VV, FF, NN, np.column_stack([UV, UV[:, 0]]), float(os.environ.get('CS', 0.022 if m.H < 0.02 else 0.05))); ix, iy = np.clip((c[:, 0] * p.size[0]).astype(int), 0, p.size[0] - 1), np.clip(((1 - c[:, 1]) * p.size[1]).astype(int), 0, p.size[1] - 1); k = al[iy, ix] > 0.5; P.append(a[k]); N.append(b[k]); C.append(cl[iy, ix][k] ** (1 / 2.2)); print('cards', len(p.out), 'tris', len(FF))
P, N, C = (np.concatenate(x).astype(np.float32) for x in (P, N, C)); lo, hi = P.min(0), P.max(0); print(mod, 'bbox', lo.round(2), hi.round(2), len(P), f'{time.time() - t0:.0f}s')
def shot(yaw, pit, d, cy, cx=0):
    f = np.array([np.sin(yaw) * np.cos(pit), np.sin(pit), np.cos(yaw) * np.cos(pit)]); r = np.array([np.cos(yaw), 0, -np.sin(yaw)]); u = np.cross(f, r); Q = P - np.array([0, cy, 0]); z = d - Q @ f; s = H / (2 * np.tan(np.radians(15))) / z; x, y = W / 2 + (Q @ r - cx) * s, H / 2 - Q @ u * s
    key, fil = np.array([.5, .75, .45]), np.array([-.8, .2, .3]); key = r * key[0] + u * key[1] + f * key[2]; fil = r * fil[0] + u * fil[1] + f * fil[2]; nn = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-6); fl = np.sign(nn @ f)[:, None]; L = 0.16 + 0.8 * np.clip(nn @ key, 0, 1) + 0.25 * np.clip(nn @ fil, 0, 1) + 0.25 * (1 - np.clip(np.abs(nn @ f), 0, 1)) ** 3; col = (np.clip(C * L[:, None], 0, 1) ** 0.8 * 255).astype(np.uint8)
    im = np.full((H, W, 3), (120, 126, 132), np.uint8); o = np.argsort(-z); x, y, col = x[o].astype(int), y[o].astype(int), col[o]; R = max(1, int(np.ceil(np.median(s) * h * 0.6)))
    zb = np.full((H, W), 1e9, np.float32); zz = z[o].astype(np.float32)
    for dx in range(-R, R + 1):
        for dy in range(-R, R + 1):
            a, b = x + dx, y + dy; k = (a >= 0) & (a < W) & (b >= 0) & (b < H); idx = b[k] * W + a[k]; zi = (zz[k] + np.float32(0.006 * (dx * dx + dy * dy))).astype(np.float32); best = np.full(H * W, 1e9, np.float32); np.minimum.at(best, idx, zi); w = zi <= best[idx]; ii, cc, zi = idx[w], col[k][w], zi[w]; q = zi < zb.ravel()[ii] - 0.0; zb.ravel()[ii[q]] = zi[q]; im.reshape(-1, 3)[ii[q]] = cc[q]
    return Image.fromarray(im)
ims = []
for r in refs:
    f, b = r.rsplit(':', 1); im = Image.open(f); x0, y0, x1, y1 = map(float, b.split(','))
    if im.mode == 'RGBA': g = Image.new('RGB', im.size, (120, 126, 132)); g.paste(im, (0, 0), im); im = g
    im = im.convert('RGB').crop((int(x0 * im.width), int(y0 * im.height), int(x1 * im.width), int(y1 * im.height))); s = min(W / im.width, H / im.height); im = im.resize((int(im.width * s), int(im.height * s)), 3); g = Image.new('RGB', (W, H), (120, 126, 132)); g.paste(im, ((W - im.width) // 2, (H - im.height) // 2)); ims.append(g)
ims += [shot(*v) for v in views]; G = Image.new('RGB', (W * len(ims), H))
for i, a in enumerate(ims): G.paste(a, (i * W, 0))
if G.width > 2300: G = G.resize((2300, int(H * 2300 / G.width)), 3)
G.save(out); print(f'{time.time() - t0:.0f}s')
