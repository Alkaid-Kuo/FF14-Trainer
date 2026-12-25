"""產生模型：
  python make.py bake ifrit titan …      寫出 assets/<名稱>.glb（多個會並行）
  python make.py preview ifrit out.png   高模快速預覽
需要 Python 套件：bpy、numpy、scipy、scikit-image、pillow。"""
import importlib, os, subprocess, sys

# 名稱：(模組, 變體參數, 三角形數, 貼圖邊長)
MODELS = {
    'ifrit': ('ifrit', {}, 15000, 1536), 'titan': ('titan', {}, 15000, 1536), 'garuda': ('garuda', {}, 20000, 1536), 'ultima': ('ultima', {}, 22000, 1536),
}
MODELS.update({'char_' + j.lower(): ('chara', dict(job=j), 6500, 768) for j in ('MT', 'OT', 'H1', 'H2', 'D1', 'D2', 'D3', 'D4')})

MODELS['lahabrea'] = ('chara', dict(job='LA'), 8000, 1024)
MODELS.update({n: ('props', dict(prop=n), t, z) for n, t, z in (('nail', 1800, 512), ('bomb', 1300, 512), ('gaol', 2200, 512), ('spiny', 1600, 384), ('plume', 420, 256), ('bit', 1700, 384), ('pine', 1500, 512), ('spire', 1400, 512), ('pylon', 1500, 512))})


def one(cmd, name, out=None):
    mod, var, tris, size = MODELS[name]; m = importlib.import_module(mod); at = lambda x: x[var['prop']] if isinstance(x, dict) else x
    if cmd == 'preview':
        import preview
        V, F, col, ro, me, em, _ = m.surface(at(m.H) * 1.5, **var); preview.shot(V, F, col, ro, me, em, out, center=at(m.VIEW)[0], dist=at(m.VIEW)[1])
    else:
        import bake
        V, F, col, ro, me, em, w = m.surface(at(m.H), **var); bake.finish(name, V, F, col, ro, me, em, at(m.BONES), w, tris=tris, size=size, cage=at(m.CAGE), focus=getattr(m, 'FOCUS', None), paint=getattr(m, 'PAINT', None))


if __name__ == '__main__':
    cmd, names = sys.argv[1], sys.argv[2:]
    if cmd == 'preview': one(cmd, names[0], names[1])
    elif len(names) == 1: one(cmd, names[0])
    else:
        from concurrent.futures import ThreadPoolExecutor
        run = lambda n: (n, subprocess.run([sys.executable, __file__, 'bake', n], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True))
        bad = 0
        with ThreadPoolExecutor(4) as ex:
            for n, p in ex.map(run, names):
                bad += p.returncode != 0; print('\n'.join(l for l in p.stdout.splitlines() if l.startswith((n, '  used', 'Trace', '  File')) or 'Error' in l) or n + '?', flush=True)
        sys.exit(bad)
