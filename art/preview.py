"""高模快速預覽：四個角度拼一張圖（只給自己看，不進遊戲）。"""
import math, os
import numpy as np, bpy
from mathutils import Vector
from PIL import Image
import bake


def shot(V, F, col, rough, metal, emi, out, center=(0, 2.6, 0), dist=13, size=560, views=((0.6, 0.15), (1.57, 0.08), (2.6, 0.35), (0.0, 0.1)), spp=20, fov=0.6, nrm=None):
    s = bake.reset(); s.cycles.samples = spp; s.cycles.use_denoising = False; s.view_settings.view_transform = 'AgX'
    s.world.use_nodes = True; bg = s.world.node_tree.nodes.get('Background') or s.world.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value = (0.32, 0.37, 0.45, 1); bg.inputs[1].default_value = 0.75
    ob = bake.to_object('m', V, F, dict(col=np.asarray(col), orm=np.column_stack([np.ones(len(V)), rough, metal]), emi=np.asarray(emi)))
    if nrm is not None: ob.data.normals_split_custom_set_from_vertices(np.asarray(nrm, float).tolist())
    m = bpy.data.materials.new('p'); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    def vc(n): a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = n; return a.outputs[0]
    nt.links.new(vc('col'), b.inputs['Base Color']); sp = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(vc('orm'), sp.inputs[0]); nt.links.new(sp.outputs[1], b.inputs['Roughness']); nt.links.new(sp.outputs[2], b.inputs['Metallic'])
    nt.links.new(vc('emi'), b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 5
    ob.data.materials.append(m)
    for loc, e, c, sz in (((5, 9, 7), 900, (1, 0.93, 0.85), 3), ((-7, 5, -6), 1100, (0.55, 0.7, 1), 3)):
        l = bpy.data.lights.new('l', 'AREA'); l.energy = e; l.color = c; l.size = sz; lo = bpy.data.objects.new('l', l); lo.location = loc; lo.rotation_mode = 'QUATERNION'; lo.rotation_quaternion = (Vector(center) - Vector(loc)).to_track_quat('-Z', 'Y'); s.collection.objects.link(lo)
    cam = bpy.data.cameras.new('c'); cam.angle = fov; co = bpy.data.objects.new('c', cam); s.collection.objects.link(co); s.camera = co; co.rotation_mode = 'QUATERNION'
    s.render.resolution_x = s.render.resolution_y = size; s.render.image_settings.file_format = 'PNG'; ims = []
    for i, (yaw, pit) in enumerate(views):
        c = Vector(center); co.location = c + Vector((math.sin(yaw) * math.cos(pit), math.sin(pit), math.cos(yaw) * math.cos(pit))) * dist
        f = (c - co.location).normalized(); r = f.cross(Vector((0, 1, 0))).normalized(); u = r.cross(f)
        from mathutils import Matrix
        co.rotation_quaternion = Matrix((r, u, -f)).transposed().to_quaternion()
        s.render.filepath = f'{bake.TMP}/pv{os.getpid()}_{i}.png'; bpy.ops.render.render(write_still=True); ims.append(Image.open(s.render.filepath).convert('RGB')); os.remove(s.render.filepath)
    n = len(ims); W = Image.new('RGB', (size * min(2, n), size * ((n + 1) // 2)))
    for i, im in enumerate(ims): W.paste(im, ((i % 2) * size, (i // 2) * size))
    W.save(out)
