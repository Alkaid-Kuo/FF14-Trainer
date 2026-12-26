"""產生模型：
  python make.py bake ifrit titan …      寫出 assets/<名稱>.glb（多個會並行）
  python make.py preview ifrit out.png [中心高度 距離]   高模快速預覽（角色沒有預覽，直接 bake 後在遊戲裡看）
需要 Python 套件：bpy、numpy、scipy、scikit-image、pillow。"""
import importlib, os, subprocess, sys

# 名稱：(模組, 變體參數, 三角形數（0＝由模組分件指定）, 貼圖邊長)
MODELS = {
    'ifrit': ('ifrit', {}, 16000, 2048), 'titan': ('titan', {}, 15000, 1536), 'garuda': ('garuda', {}, 20000, 2048), 'ultima': ('ultima', {}, 24000, 2048),
}
MODELS.update({'char_' + j.lower(): ('chara', dict(job=j), 0, 1024) for j in ('MT', 'OT', 'H1', 'H2', 'D1', 'D2', 'D3', 'D4')})

MODELS['lahabrea'] = ('chara', dict(job='LA'), 0, 1024)
MODELS.update({n: ('props', dict(prop=n), t, z) for n, t, z in (('nail', 1800, 512), ('bomb', 1300, 512), ('gaol', 2200, 512), ('spiny', 1600, 384), ('plume', 420, 256), ('bit', 1700, 384), ('pine', 1500, 512), ('spire', 1400, 512), ('pylon', 1500, 512))})


def one(cmd, name, out=None, view=None):
    mod, var, tris, size = MODELS[name]; m = importlib.import_module(mod); at = lambda x: x[var['prop']] if isinstance(x, dict) else x
    if mod == 'chara':   # 角色：一件件衣服與盔甲，不是雕刻的
        assert cmd == 'bake', '角色沒有預覽'; import outfit; return outfit.bake_job(name, var['job'], m.LOOK[var['job']], m.BONES, size)
    parts = m.surface(at(m.H) * (1.5 if cmd == 'preview' and not view else 1), **var)
    if isinstance(parts, tuple): parts = [dict(zip(('V', 'F', 'col', 'rough', 'metal', 'emi', 'weights'), parts), tris=tris, cage=at(m.CAGE))]   # 整隻一件
    if cmd == 'preview':
        import numpy as np, preview, sculpt
        for p in parts:
            if 'paint' in p: orm = np.column_stack([p['rough'] * 0 + 1, p['rough'], p['metal']]); p['paint'](p['V'], sculpt.normals(p['V'], p['F']), None, p['col'], orm); p['rough'] = orm[:, 1]
        nrm = np.concatenate([(p['normal'] if 'normal' in p else lambda P, N: N)(p['V'], sculpt.normals(p['V'], p['F'])) for p in parts]); cat = lambda k: np.concatenate([p[k] for p in parts]); off = np.cumsum([0] + [len(p['V']) for p in parts]); c, d = ((0, view[0], 0), view[1]) if view else at(m.VIEW)
        preview.shot(cat('V'), np.concatenate([p['F'] + o for p, o in zip(parts, off)]), cat('col'), cat('rough'), cat('metal'), cat('emi'), out, center=c, dist=d, nrm=nrm)
    else:
        import bake
        bake.finish(name, parts, at(m.BONES), size=size, extra=m.extra(**var) if hasattr(m, 'extra') else (), mirror=getattr(m, 'MIRROR', False))


if __name__ == '__main__':
    cmd, names = sys.argv[1], sys.argv[2:]
    if cmd == 'preview': one(cmd, names[0], names[1], [float(x) for x in names[2:]])
    elif len(names) == 1: one(cmd, names[0])
    else:
        from concurrent.futures import ThreadPoolExecutor
        run = lambda n: (n, subprocess.run([sys.executable, __file__, 'bake', n], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True))
        bad = 0
        with ThreadPoolExecutor(4) as ex:
            for n, p in ex.map(run, names):
                bad += p.returncode != 0; print('\n'.join(l for l in p.stdout.splitlines() if l.startswith((n, '  used', 'Trace', '  File')) or 'Error' in l) or n + '?', flush=True)
        sys.exit(bad)
