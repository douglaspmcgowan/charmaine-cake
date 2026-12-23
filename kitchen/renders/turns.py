"""turns.py: a cake from every side, with its depth. The cake is built once; the camera and the lamps go round it together, so it reads as a cake turning on its stand.

python turns.py [--n 24] [--size 480] [--samples 6] [--out folder] 025 036 ...
Writes 00.webp ... (the picture), 00.d.png ... (how far back each point is, 1 to 255 across the width of the cake, 0 for nothing there) and cam.json
"""
import sys, os, math, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np, kit, render
from PIL import Image
from mathutils import Matrix
a = sys.argv[1:]; o = {'n': 24, 'size': 480, 'samples': 6, 'out': '.'}
while a and a[0].startswith('--'): k = a.pop(0)[2:]; o[k] = type(o[k])(a.pop(0))


def depth_paint(M):                                                              # a paint that shows nothing but how far back a point is
    m = bpy.data.materials.new('depth'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); g = t.nodes.new('ShaderNodeNewGeometry'); d = t.nodes.new('ShaderNodeVectorMath'); d.operation = 'DOT_PRODUCT'; s = t.nodes.new('ShaderNodeMath'); s.operation = 'MULTIPLY_ADD'; s.inputs[1].default_value = .5 / M; s.inputs[2].default_value = .5
    e = t.nodes.new('ShaderNodeEmission'); w = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(g.outputs['Position'], d.inputs[0]); t.links.new(d.outputs['Value'], s.inputs[0]); t.links.new(s.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], w.inputs[0]); return m, d.inputs[1]


for id in a:
    d = f"{o['out']}/{id}"; os.makedirs(d, exist_ok=True); t0 = time.time(); need = lambda i, x: not (os.path.exists(f'{d}/{i:02d}.{x}') and os.path.getsize(f'{d}/{i:02d}.{x}'))
    if not any(need(i, x) for i in range(o['n']) for x in ('webp', 'd.png')) and os.path.exists(d + '/cam.json'): continue
    try:
        f, v = render.ALL[id]; v = {**v, 'pad': 1.2}
        kit.reset(int(id) + 1); f(); kit.studio(size=64, samples=1, **v); (x, y, z), dist = kit.studio.fit         # how far back the camera stands
        kit.reset(int(id) + 1); f(); shoot = kit.studio(**v, size=o['size'], samples=o['samples'], fit=((0, 0, z), dist * 1.06)); sc = bpy.context.scene; sc.render.use_persistent_data = True; sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2
        bpy.context.view_layer.update(); rig = [(b, b.matrix_world.copy()) for b in sc.objects if b.type in ('CAMERA', 'LIGHT')]; floor = next(b for b in sc.objects if b.is_shadow_catcher)
        M = dist * 1.06 * .3; az0 = math.radians(v.get('az', 0)); json.dump({'z': z, 'dist': dist * 1.06, 'el': v.get('el', 20), 'M': M, 'size': o['size']}, open(d + '/cam.json', 'w'))
        go = lambda i: [setattr(b, 'matrix_world', Matrix.Rotation(2 * math.pi * i / o['n'], 4, 'Z') @ m) for b, m in rig]
        for i in range(o['n']):
            if need(i, 'webp'): go(i); shoot(f'{d}/{i:02d}.part'); os.replace(f'{d}/{i:02d}.part.webp', f'{d}/{i:02d}.webp')
        m, axis = depth_paint(M); bpy.context.view_layer.material_override = m; floor.hide_render = True; cy = sc.cycles; cy.samples = 1; cy.use_denoising = False; cy.use_adaptive_sampling = False; cy.pixel_filter_type = 'BOX'; cy.filter_width = .01; sc.view_settings.view_transform = 'Raw'; sc.view_settings.exposure = 0; sc.world.node_tree.nodes['Background'].inputs[1].default_value = 0; sc.render.image_settings.color_depth = '16'; sc.render.resolution_x = sc.render.resolution_y = o['size']
        for i in range(o['n']):
            go(i); an = az0 + 2 * math.pi * i / o['n']; axis.default_value = (-math.sin(an), math.cos(an), 0); p = f'{d}/{i:02d}.d.png'; sc.render.filepath = p; bpy.ops.render.render(write_still=True)
            im = bpy.data.images.load(os.path.abspath(p)); im.colorspace_settings.name = 'Non-Color'; q = np.empty(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(q); q = q.reshape(im.size[1], im.size[0], 4)[::-1]; bpy.data.images.remove(im); Image.fromarray(np.where(q[..., 3] > .5, (1 + q[..., 0] * 254).clip(1, 255), 0).astype(np.uint8)).save(p)
        print('OK', id, f'{time.time() - t0:.0f}s', flush=True)
    except Exception as e: print('FAILED', id, repr(e)[:200], flush=True)
