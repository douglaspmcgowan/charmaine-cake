"""cakemesh.py: the cake as plain triangles for the page that draws it live, and how far each point moves between two pictures of it turning.
python cakemesh.py mesh OUT_DIR | python cakemesh.py flow OUT_DIR [--frames 36]"""
import sys, os, json, math, bpy, numpy as np, scene, kit
from mathutils import Matrix, Vector
what, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True)
if what == 'mesh':
    kit.reset(37); scene.put('gallery', 0); bpy.context.view_layer.update(); e = bpy.data.objects['hang']; inv = Matrix.Translation(scene.Vector((0, .10, 1.25))) @ Matrix.Rotation(math.radians(-90 + 24), 4, 'X'); inv = inv.inverted(); dg = bpy.context.evaluated_depsgraph_get(); G = {}
    for i in dg.object_instances:
        o = i.object
        if o.type not in ('MESH', 'CURVE', 'FONT'): continue
        me = o.to_mesh(); me.calc_loop_triangles(); n = len(me.loop_triangles)
        if not n: continue
        M = np.array(inv @ i.matrix_world); V = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; T = np.empty(n * 3, np.int32); me.loop_triangles.foreach_get('vertices', T); m = o.material_slots[0].material if o.material_slots else None; G.setdefault(m.name if m else 'x', [m, [], [], 0]); g = G[m.name if m else 'x']; g[1].append(V); g[2].append(T + g[3]); g[3] += len(V); o.to_mesh_clear()
    info, vb, nb, ib, nv, ni = [], [], [], [], 0, 0
    for k, (m, V, T, _) in G.items():
        me = bpy.data.meshes.new(k); V, T = np.vstack(V), np.concatenate(T).reshape(-1, 3); me.from_pydata(V.tolist(), [], T.tolist()); o = kit.link(bpy.data.objects.new(k, me)); want = 26000 if not k.startswith('lustre') else 60000
        if len(T) > want: d = o.modifiers.new('d', 'DECIMATE'); d.ratio = want / len(T); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        me.shade_smooth(); me.calc_loop_triangles(); V = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', V); N = np.empty(len(V), np.float32); me.vertices.foreach_get('normal', N); T = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', T)
        b = m.node_tree.nodes['Principled BSDF'].inputs; info.append(dict(name=k, start=ni, count=len(T), color=[round(x, 4) for x in b['Base Color'].default_value[:3]], rough=round(b['Roughness'].default_value, 2), metal=round(b['Metallic'].default_value, 2))); vb.append(V); nb.append(N); ib.append(T + nv); nv += len(V) // 3; ni += len(T)
    V, N, T = (np.concatenate(x) for x in (vb, nb, ib)); s = float(np.abs(V).max()); open(f'{out}/cake.bin', 'wb').write((V / s * 32767).astype('<i2').tobytes() + (N * 127).astype('i1').tobytes() + b'\0' * (-(len(N) * 3) % 4 + 0) + T.astype('<u4').tobytes())
    json.dump(dict(verts=nv, index=ni, scale=s, foot=float(V.reshape(-1, 3)[:, 2].min()), parts=info), open(f'{out}/cake.json', 'w')); print(nv, ni, os.path.getsize(f'{out}/cake.bin'), [(i['name'], i['count']) for i in info])
else:
    from PIL import Image
    n = int(sys.argv[4]) if len(sys.argv) > 4 else 36; kit.reset(37); face = scene.put('gallery', 0); w = 234; sc = scene.lights(w, 1, (0, .335, 1, .815)); sc.cycles.use_denoising = False; sc.cycles.max_bounces = 0; vl = bpy.context.view_layer; vl.use_pass_position = True; sc.render.film_transparent = True; sc.render.image_settings.file_format = 'OPEN_EXR_MULTILAYER' if False else 'PNG'
    ov = bpy.data.materials.new('pos'); ov.use_nodes = True; t = ov.node_tree; t.nodes.clear(); g = t.nodes.new('ShaderNodeNewGeometry'); em = t.nodes.new('ShaderNodeEmission'); mp = t.nodes.new('ShaderNodeVectorMath'); mp.operation = 'MULTIPLY_ADD'; mp.inputs[1].default_value = (.2, .2, .2); mp.inputs[2].default_value = (.5, .5, .3); ou = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(g.outputs['Position'], mp.inputs[0]); t.links.new(mp.outputs[0], em.inputs[0]); t.links.new(em.outputs[0], ou.inputs[0]); vl.material_override = ov
    sc.view_settings.view_transform = 'Raw'; sc.render.image_settings.color_depth = '16'; sc.render.image_settings.color_mode = 'RGBA'; at = np.array((0, .10, 1.25)); R = np.array(Matrix.Rotation(math.radians(-90 + 24), 3, 'X')); Z = lambda d: np.array(Matrix.Rotation(math.radians(d), 3, 'Z')); step = R @ Z(360 / n) @ R.T; dist = 24
    import subprocess
    for i in range(n):
        face(360 * i / n); f = os.path.abspath(f'{out}/pos{i:02d}.png'); sc.render.filepath = f; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(f); im.colorspace_settings.name = 'Non-Color'; a = np.array(im.pixels[:], np.float32).reshape(im.size[1], im.size[0], 4)[::-1]; bpy.data.images.remove(im); P = (a[..., :3] - (.5, .5, .3)) / .2; on = a[..., 3] > .5; Q = (P - at) @ step.T + at; B = (P - at) @ step + at; pr = lambda p: p[..., :2] * dist / (dist - p[..., 2:3]); F, K = (pr(Q) - pr(P)) * on[..., None], (pr(B) - pr(P)) * on[..., None]; np.savez_compressed(f'{out}/flow{i:02d}.npz', f=F.astype(np.float32), k=K.astype(np.float32), on=on); os.remove(f)
    print('flow', on.mean(), np.abs(F).max(), np.abs(K).max())
