"""四種地面的可拼接貼圖：python ground.py [grass dirt amber hex …]  → assets/g_<名稱>.webp（顏色）、g_<名稱>_n.webp（法線 xy＋粗糙度）。
草地是真的撒草葉用 Blender 從正上方拍下來；其他是算高度場再轉成顏色與法線。所有雜訊都是週期性的，所以拼起來沒有接縫。"""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
from sculpt import rgb, mix, smooth
from sculpt import ramp as ramp1

ramp = lambda t, *c: ramp1(np.ravel(t), *c).reshape(*np.shape(t), 3)

S = 1024; OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets')
f = np.fft.fftfreq(S) * S; FR = np.hypot(*np.meshgrid(f, f)); YY, XX = np.mgrid[0:S, 0:S] / S


def nz(seed, lo, hi, p=1.0):
    """週期雜訊：頻率在 lo～hi（每格貼圖幾個週期）之間，1/f^p。輸出大約 -1～1。"""
    R = np.random.RandomState(seed); w = np.where((FR >= lo) & (FR <= hi), 1 / np.maximum(FR, 1) ** p, 0); a = np.fft.ifft2(np.fft.fft2(R.randn(S, S)) * w).real; return a / (a.std() * 2.2)


def cells(n, seed, warp=0.0, jitter=1.0, k=3):
    """週期細胞：回傳 (到邊界的距離（以格寬為單位）, 每格亂數, 到中心的距離, 編號)。"""
    R = np.random.RandomState(seed); g = np.stack(np.meshgrid(np.arange(n), np.arange(n)), -1).reshape(-1, 2); pt = ((g + 0.5 + (R.rand(n * n, 2) - 0.5) * jitter) / n) % 1
    q = np.stack([XX + warp * nz(seed + 1, 2, 14, 1.2), YY + warp * nz(seed + 2, 2, 14, 1.2)], -1).reshape(-1, 2) % 1; d, i = cKDTree(pt, boxsize=1).query(q, k=2, workers=-1)
    a, b = pt[i[:, 0]], pt[i[:, 1]]; wrap = lambda v: v - np.round(v); ab = wrap(b - a); m = wrap(q - a) - ab / 2; e = -(m * ab).sum(1) / np.maximum(np.linalg.norm(ab, axis=1), 1e-9)
    return (e * n).reshape(S, S), R.rand(n * n)[i[:, 0]].reshape(S, S), (d[:, 0] * n).reshape(S, S), i[:, 0].reshape(S, S)


blur = lambda a, s: ndimage.gaussian_filter(a, s, mode='wrap')
def normal(h, k):
    """高度（公尺）→ 法線 xy；k：每公尺幾像素。"""
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k / 2; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k / 2; L = 1 / np.sqrt(gx * gx + gy * gy + 1); return np.stack([-gx * L, -gy * L], -1)
def cavity(h, s=(3, 9, 27)): return sum(np.clip((h - blur(h, x)) / (np.std(h - blur(h, x)) * 2.5 + 1e-9), -1, 1) for x in s) / len(s)
def save(name, col, n, rough):
    c = np.clip(col, 0, 1); c = np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055); q = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8))
    q(c).save(f'{OUT}/g_{name}.webp', quality=80, method=6); q(np.dstack([n * 0.5 + 0.5, rough])).save(f'{OUT}/g_{name}_n.webp', quality=80, method=6)
    if os.environ.get('ART_DEBUG'): q(c).save(os.path.join(os.environ['ART_TMP'], f'g_{name}.png')); L = np.clip((n @ np.array([-0.55, -0.45])) + 0.7, 0, 1.4); q(c * L[..., None]).save(os.path.join(os.environ['ART_TMP'], f'g_{name}_lit.png'))
    print(name, [os.path.getsize(f'{OUT}/g_{name}{x}.webp') // 1024 for x in ('', '_n')], 'KB', flush=True)


def dirt():      # 8 公尺：乾裂泥地、小石子、灰燼
    K = S / 8; big, mid, fine = nz(1, 1, 6, 1.2), nz(2, 5, 40, 1.0), nz(3, 40, 300, 0.6); e1, r1, _, _ = cells(5, 11, 0.02); e2, r2, _, _ = cells(17, 12, 0.012); on = smooth(-0.2, 0.5, nz(4, 1, 5, 1)); h = 0.05 * mid + 0.006 * fine + 0.03 * (r1 - 0.5)
    g1, g2 = smooth(0.05, 0.0, e1), smooth(0.07, 0.0, e2) * on; h = h - 0.05 * g1 - 0.028 * g2 + 0.012 * smooth(0, 0.25, e2) * on; st = np.zeros((S, S)); sid = np.zeros((S, S))
    for n, sd, r0, keep in ((22, 21, 0.3, 0.22), (52, 22, 0.32, 0.3), (110, 23, 0.36, 0.3)):   # 石子
        _, r, d, _ = cells(n, sd, 0.004); R = r0 * (0.5 + r); b = np.sqrt(np.clip(1 - (d / R) ** 2, 0, 1)) * ((r * 7.3) % 1 < keep); h = h + b * 0.55 * R / n * 8 * 0.5; st = np.maximum(st, smooth(0.05, 0.3, b)); sid = np.where(b > 0.05, (r * 91.7) % 1, sid)
    cv = cavity(h); col = ramp(0.5 + 0.3 * big + 0.25 * mid + 0.12 * fine, 0x3a2c20, 0x6e5a45, 0x9c8468); col = mix(col, ramp(0.3 + 0.7 * sid + 0.1 * fine, 0x4a4440, 0x7c7268, 0xaaa092), st[..., None] * 0.85)
    ash = smooth(0.1, 0.9, nz(6, 2, 9, 1.1)); col = mix(col, rgb(0x2a221c), (0.55 * ash * (1 - st))[..., None]); col = col * (1 + 0.45 * np.clip(cv, -1, 1))[..., None] * (1 - 0.72 * np.maximum(g1, g2 * 0.8))[..., None]
    save('dirt', col, normal(h, K), 0.86 + 0.08 * fine - 0.12 * st)


def amber():     # 9 公尺：熔岩凝固的琥珀色岩面，亮黃斑與深褐殼
    K = S / 9; big, mid, fine = nz(31, 1, 5, 1.3), nz(32, 4, 36, 1.1), nz(33, 40, 280, 0.6); e1, r1, _, _ = cells(6, 41, 0.035); e2, r2, _, _ = cells(19, 42, 0.02); R = np.random.RandomState(5)
    _, _, _, i1 = cells(6, 41, 0.035); tilt = R.uniform(-1, 1, (36, 2)); h = 0.09 * (r1 - 0.5) + 0.05 * (tilt[i1, 0] * nz(35, 1, 3, 1) + tilt[i1, 1] * nz(36, 1, 3, 1)) + 0.045 * mid + 0.02 * (r2 - 0.5) + 0.005 * fine; g1, g2 = smooth(0.09, 0.0, e1), smooth(0.08, 0.0, e2); flow = np.abs(np.sin(9 * nz(37, 1, 6, 1.4) + 3 * mid)); h = h - 0.07 * g1 - 0.02 * g2 + 0.018 * flow
    cv = cavity(h); t = 0.42 + 0.42 * nz(38, 1, 7, 1.2) + 0.2 * mid + 0.08 * fine + 0.12 * (r1 - 0.5); col = ramp(t, 0x2c1208, 0x6a2c0c, 0xb8641a, 0xeaa23a); col = mix(col, rgb(0xf6c860), (0.55 * smooth(0.55, 1.0, t) * smooth(0.0, 0.7, cv))[..., None]); col = col * (1 + 0.5 * np.clip(cv, -1, 1))[..., None] * (1 - 0.6 * g1)[..., None] * (1 - 0.3 * g2)[..., None]
    save('amber', col, normal(h, K), 0.55 + 0.2 * smooth(0.6, 0.1, t) + 0.1 * fine)


def hexa():      # 六角石板：橫向 6 塊、直向 8 排（邊長 0.7 公尺）；比例接近正六角
    nx, ny = 6, 8; side = 0.72; W = nx * side * np.sqrt(3); X, Y = XX * nx, YY * ny * 1.5; best = np.full((S, S), 9.0); idx = np.zeros((S, S), int); ed = np.zeros((S, S)); R = np.random.RandomState(3); s3 = np.sqrt(3)
    px, py = X * s3, Y * 1.0; cand = []
    for row in range(-1, ny + 1):
        for c in range(-1, nx + 1):
            cx, cy = (c + 0.5 * (row % 2)) * s3 + s3 / 2, row * 1.5 + 0.75; dx, dy = np.abs(px - cx), np.abs(py - cy); d = np.maximum(dx, dx * 0.5 + dy * s3 / 2); m = d < best; best = np.where(m, d, best); idx = np.where(m, (row % ny) * nx + c % nx, idx)
    e = s3 / 2 - best; rr = R.rand(nx * ny, 4); big, mid, fine = nz(51, 1, 6, 1.2), nz(52, 5, 50, 1.0), nz(53, 60, 330, 0.5); K = S / W; bev = smooth(0.02, 0.11, e); groove = smooth(0.035, 0.0, e); inner = smooth(0.012, 0.0, np.abs(e - 0.2)) * (rr[idx, 1] > 0.55)
    scr = np.zeros((S, S))
    for q in range(46):   # 刮痕
        a = R.uniform(0, 3.14); L = R.uniform(0.03, 0.14); x0, y0 = R.rand(2); u = (XX - x0 + 0.5) % 1 - 0.5; v = (YY - y0 + 0.5) % 1 - 0.5; p = u * np.cos(a) + v * np.sin(a); w = np.abs(-u * np.sin(a) + v * np.cos(a) + 0.8 * p * p); scr = np.maximum(scr, smooth(0.0016, 0.0004, w) * smooth(L, L * 0.6, np.abs(p)) * R.uniform(0.3, 1))
    h = 0.045 * bev + 0.012 * (rr[idx, 0] - 0.5) + 0.006 * mid + 0.0022 * fine - 0.01 * inner - 0.004 * scr + 0.01 * (rr[idx, 2] - 0.5) * (px - np.round(px)) ; chip = smooth(0.35, 0.8, nz(55, 8, 60, 0.8)) * smooth(0.2, 0.02, e); h = h - 0.02 * chip; cv = cavity(h)
    col = ramp(0.42 + 0.28 * big + 0.2 * mid + 0.12 * fine + 0.3 * (rr[idx, 3] - 0.5), 0x23252c, 0x43464f, 0x6d717c); col = mix(col, rgb(0x5a4636), (0.35 * smooth(0.2, 1, nz(56, 2, 12, 1.1)))[..., None]); col = col * (1 + 0.42 * np.clip(cv, -1, 1))[..., None] * (1 - 0.8 * groove)[..., None] * (1 - 0.35 * inner)[..., None] + (0.12 * scr + 0.07 * smooth(0.07, 0.1, e) * smooth(0.15, 0.1, e))[..., None]
    save('hex', col, normal(h, K), np.clip(0.52 + 0.16 * mid + 0.1 * fine + 0.3 * groove + 0.15 * chip, 0, 1))


def grass():     # 5 公尺：三萬多根草葉＋雜草＋小白花，Blender 正上方拍
    import bpy
    from bake import reset, to_object
    s = reset(); R = np.random.RandomState(9); L0 = 5.0; n = 42000; dens = nz(61, 2, 9, 1.1); hue = nz(62, 1, 7, 1.2)
    x, y = R.rand(2, n) * L0; at = lambda a: a[(y / L0 * S).astype(int) % S, (x / L0 * S).astype(int) % S]; k = 0.75 + 0.35 * at(dens); H_ = np.clip(R.uniform(0.09, 0.24, n) * k, 0.05, 1); an = R.uniform(0, 6.283, n) + 0.9 * at(hue); w = R.uniform(0.0045, 0.0105, n); bend = R.uniform(0.35, 1.25, n)
    t = np.array([0, 0.35, 0.7, 1.0]); d = np.stack([np.cos(an), np.sin(an)], 1); sd = np.stack([-np.sin(an), np.cos(an)], 1); V, C = [], []
    c = ramp(np.clip(0.45 + 0.35 * at(hue) + R.uniform(-0.3, 0.3, n), 0, 1), 0x14402e, 0x24644a, 0x4c9468); dry = R.rand(n) < 0.05; c[dry] = rgb(0x8a8a5a)
    for q in t:
        z = H_ * np.sin(q * np.minimum(bend, 1.45)) / bend; r = H_ * (1 - np.cos(q * bend)) / bend + 0.25 * H_ * q; P = np.stack([x, y], 1) + d * r[:, None]
        for sg in (-1, 1): V.append(np.column_stack([P + sd * (sg * w * (1 - q ** 1.8) + 1e-4)[:, None], z])); C.append(c * (0.22 + 0.95 * q))
    V = np.stack(V, 1); C = np.stack(C, 1); fq = [[0, 1, 3], [0, 3, 2], [2, 3, 5], [2, 5, 4], [4, 5, 7], [4, 7, 6]]; Fc = (np.array(fq)[None] + 8 * np.arange(n)[:, None, None]).reshape(-1, 3); V, C = V.reshape(-1, 3), C.reshape(-1, 3)
    m = 150; fx = R.rand(m, 2) * L0; a = np.arange(6) * 1.047; pv = []; pc = []     # 小花：六角小片
    for i in range(m): r = R.uniform(0.012, 0.022); z = R.uniform(0.1, 0.17); pv.append(np.column_stack([fx[i, 0] + np.cos(a) * r, fx[i, 1] + np.sin(a) * r, np.full(6, z)])); pc.append(np.tile(rgb(0xd8e8f4 if R.rand() < 0.7 else 0x9ab8ff), (6, 1)))
    pf = (np.array([[0, 1, 2], [0, 2, 3], [0, 3, 4], [0, 4, 5]])[None] + 6 * np.arange(m)[:, None, None]).reshape(-1, 3) + len(V); V = np.r_[V, *pv]; C = np.r_[C, *pc]; Fc = np.r_[Fc, pf]; N0 = len(V)
    base = np.array([[-L0, -L0, 0], [2 * L0, -L0, 0], [2 * L0, 2 * L0, 0], [-L0, 2 * L0, 0]]); blades = to_object('g', V, Fc, dict(col=C)); soil = to_object('s', base, np.array([[0, 1, 2], [0, 2, 3]]), dict(col=np.tile(rgb(0x0c1c16), (4, 1))))
    mt = bpy.data.materials.new('m'); mt.use_nodes = True; nt = mt.node_tree; vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'col'; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = 0.9; b.inputs['Specular IOR Level'].default_value = 0.1; nt.links.new(vc.outputs[0], b.inputs['Base Color']); blades.data.materials.append(mt); soil.data.materials.append(mt)
    for ox in (-1, 0, 1):
        for oy in (-1, 0, 1):
            if ox or oy: o = bpy.data.objects.new('c', blades.data); o.location = (ox * L0, oy * L0, 0); s.collection.objects.link(o)
    cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = L0; co = bpy.data.objects.new('cam', cam); co.location = (L0 / 2, L0 / 2, 3); s.collection.objects.link(co); s.camera = co
    s.world.use_nodes = True; s.world.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); s.world.node_tree.nodes['Background'].inputs[1].default_value = 1.0; s.render.resolution_x = s.render.resolution_y = S; s.render.resolution_percentage = 100; s.cycles.max_bounces = 2; s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_depth = '32'; tmp = os.environ.get('ART_TMP', '/tmp/ff14-art')
    def shot(p, spp): s.cycles.samples = spp; s.render.filepath = p; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(p); im.colorspace_settings.name = 'Non-Color'; a = np.empty(S * S * 4, np.float32); im.pixels.foreach_get(a); return a.reshape(S, S, 4)[..., :3]
    col = shot(tmp + '/grass_c.exr', 48)
    nt.nodes.clear(); ge = nt.nodes.new('ShaderNodeNewGeometry'); mp = nt.nodes.new('ShaderNodeVectorMath'); mp.operation = 'MULTIPLY_ADD'; mp.inputs[1].default_value = (0.5,) * 3; mp.inputs[2].default_value = (0.5,) * 3; em = nt.nodes.new('ShaderNodeEmission'); ou = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(ge.outputs['Normal'], mp.inputs[0]); nt.links.new(mp.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], ou.inputs[0]); nr = shot(tmp + '/grass_n.exr', 24) * 2 - 1
    # Blender 圖片第一列在下面：+y 往上；貼圖的 v 也往上，存檔時上下翻
    col = col[::-1]; nxy = nr[::-1, :, :2] * (1, -1) * 0.7; save('grass', col * 1.25, nxy, 0.72 + 0.12 * nz(64, 4, 60, 0.8))


if __name__ == '__main__':
    for k in sys.argv[1:] or ('grass', 'dirt', 'amber', 'hex'): dict(grass=grass, dirt=dirt, amber=amber, hex=hexa)[k]()
