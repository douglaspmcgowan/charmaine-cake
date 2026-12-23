"""kit.py: sugar-craft for Blender. Tiers, appliques, ruffles, piping, bows, flowers, and the materials they are made of.
Units: a normal tier is about 1 across the radius. z is up, the front of a cake faces -y. Angles on a tier: 0 is the front, + goes right."""
import bpy, bmesh, math, os, random, sys
import numpy as np
from mathutils import Vector, Matrix
from PIL import Image, ImageDraw, ImageFont, ImageFilter
PI, TAU = math.pi, math.pi * 2
HERE = os.path.dirname(os.path.abspath(__file__)); FONTS = os.environ.get('CAKE_FONTS', HERE)
R = random.Random(7)

# ---------------------------------------------------------------- scene
def reset(seed=7):
    global R
    bpy.ops.wm.read_factory_settings(use_empty=True); R.seed(seed); MATS.clear(); FONT.clear(); MESH.clear()
def lin(c):
    if isinstance(c, str): c = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(((x + .055) / 1.055) ** 2.4 if x > .04045 else x / 12.92 for x in c[:3]) + (1,)
def link(o, m=None, name=None):
    if o.name not in bpy.context.scene.collection.objects: bpy.context.scene.collection.objects.link(o)
    if m is not None and hasattr(o.data, 'materials'):
        if len(o.data.materials) == 0: o.data.materials.append(m)
        elif o.data.materials[0] != m: o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = m
    return o

# ---------------------------------------------------------------- materials
MATS, FONT, MESH = {}, {}, {}
def mat(kind='fondant', c='#ffffff', img=None, bump=1., **k):
    key = (kind, str(c), id(img) if img is not None else 0, bump, tuple(sorted(k.items())))
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new(kind); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; b = N.get('Principled BSDF')
    P = {  # rough, sss, metal, coat, sheen, (fine bump scale, strength), (broad bump scale, strength)
        'fondant': (.46, .30, 0, .06, .12, (95, .035), (5, .05)), 'gloss': (.2, .22, 0, .6, 0, (70, .015), (4, .05)), 'cream': (.42, .42, 0, .08, 0, (28, .10), (7, .16)),
        'lustre': (.33, 0, .92, .15, 0, (80, .06), (9, .10)), 'silver': (.24, 0, 1, 0, 0, (90, .03), (8, .05)), 'glitter': (.25, 0, .85, 0, 0, (150, .9), (60, .5)),
        'board': (.5, .05, 0, .1, 0, (40, .02), (3, .02)), 'china': (.08, .1, 0, .8, 0, (20, 0), (3, 0)), 'cake': (.85, .25, 0, 0, 0, (30, .7), (9, .5)), 'wood': (.35, 0, 0, .45, 0, (60, .05), (5, .1)), 'leather': (.38, 0, 0, .3, 0, (45, .16), (6, .08)), 'glass': (.05, 0, 0, 1, 0, (9, 0), (3, 0)),
    }[kind]
    rough, sss, metal, coat, sheen, fine, broad = P; S = b.inputs
    S['Base Color'].default_value = lin(c); S['Roughness'].default_value = k.get('rough', rough); S['Metallic'].default_value = metal; S['Subsurface Weight'].default_value = sss; S['Subsurface Radius'].default_value = (1, .55, .35); S['Subsurface Scale'].default_value = .055
    S['Coat Weight'].default_value = coat; S['Coat Roughness'].default_value = .18 if kind != 'china' else .04; S['Sheen Weight'].default_value = sheen; S['Sheen Roughness'].default_value = .4
    if k.get('glow'): S['Emission Color'].default_value = lin(c); S['Emission Strength'].default_value = k['glow']
    tc = N.new('ShaderNodeTexCoord'); prev = None
    for sc, st in (fine, broad):
        if st * bump <= 0: continue
        n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = 3; L.new(tc.outputs['Object'], n.inputs['Vector']); u = N.new('ShaderNodeBump'); u.inputs['Strength'].default_value = min(1, st * bump * 2.2); u.inputs['Distance'].default_value = .6 / sc; L.new(n.outputs['Fac'], u.inputs['Height'])
        if prev: L.new(prev.outputs['Normal'], u.inputs['Normal'])
        prev = u
    if img is not None:                                              # painted fondant: a PIL picture laid on by UV; k['emboss'] presses a second picture in
        def tex(p, data=False):
            i = bpy.data.images.new('p', p.width, p.height); a = np.asarray(p.convert('RGBA'), np.float32)[::-1] / 255; i.pixels.foreach_set(a.ravel()); i.pack(); t = N.new('ShaderNodeTexImage'); t.image = i; t.extension = 'EXTEND'
            if data: i.colorspace_settings.name = 'Non-Color'
            uv = N.new('ShaderNodeUVMap'); uv.uv_map = 'UV'; L.new(uv.outputs['UV'], t.inputs['Vector']); return t
        L.new(tex(img).outputs['Color'], S['Base Color'])
    if prev: L.new(prev.outputs['Normal'], S['Normal'])
    MATS[key] = m; return m
fon = lambda c, **k: mat('fondant', c, **k)
GOLD, GOLD2, SILVER = '#d9a02c', '#b98628', '#cfd2d6'
gold = lambda c=GOLD: mat('lustre', c)
silver = lambda: mat('silver', SILVER)

# ---------------------------------------------------------------- meshes from numbers
def mesh(V, F, m=None, uv=None, smooth=True, name='m'):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in V], [], [tuple(map(int, f)) for f in F])
    if uv is not None:
        l = me.uv_layers.new(name='UV'); idx = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', idx); l.data.foreach_set('uv', np.asarray(uv, np.float32)[idx].ravel())
    me.update()
    if smooth: me.shade_smooth()
    return link(bpy.data.objects.new(name, me), m)
def grid(fn, nu, nv, m=None, wrapu=False, uv=True, thick=0, **k):
    """fn(u, v) -> x, y, z arrays, u and v in 0..1"""
    us = np.linspace(0, 1, nu + 1); vs = np.linspace(0, 1, nv + 1); U, W = np.meshgrid(us, vs); X = np.stack([np.broadcast_to(a, U.shape) for a in fn(U, W)], -1).reshape(-1, 3); n = nu + 1; F = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(nv) for i in range(nu)]
    o = mesh(X, F, m, np.stack([U, W], -1).reshape(-1, 2) if uv else None, **k)
    if wrapu: weld(o)
    if thick: solid(o, thick)
    return o
def weld(o, d=1e-4):
    b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=d); b.to_mesh(o.data); b.free(); return o
def solid(o, t, off=0): s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = t; s.offset = off; return o
def soft(o, w=.03, n=3): b = o.modifiers.new('b', 'BEVEL'); b.width = w; b.segments = n; b.limit_method = 'ANGLE'; o.data.shade_smooth(); return o
def sub(o, n=2): s = o.modifiers.new('u', 'SUBSURF'); s.levels = s.render_levels = n; return o
def put(o, loc=(0, 0, 0), rot=(0, 0, 0), s=1): o.location = loc; o.rotation_euler = rot; o.scale = (s, s, s) if np.isscalar(s) else s; return o
def group(obs, loc=(0, 0, 0), rot=(0, 0, 0), s=1):
    e = link(bpy.data.objects.new('g', None))
    for o in obs: o.parent = e
    return put(e, loc, rot, s)
def new(fn, *a, **k):                                                # run fn and collect what it made
    was = set(bpy.data.objects); fn(*a, **k); return [o for o in bpy.data.objects if o not in was and o.parent is None]
def noise(x, y, s=0):
    i, j = np.floor(x), np.floor(y); f, g = x - i, y - j; f, g = f * f * (3 - 2 * f), g * g * (3 - 2 * g); h = lambda a, b: (np.sin(a * 127.1 + b * 311.7 + s * 74.7) * 43758.5453) % 1
    return ((h(i, j) * (1 - f) + h(i + 1, j) * f) * (1 - g) + (h(i, j + 1) * (1 - f) + h(i + 1, j + 1) * f) * g) * 2 - 1

# ---------------------------------------------------------------- tiers
def tier(r, h, z=0, m=None, bev=.09, r2=None, disp=None, nu=192, nv=64, wob=.006, top=True):
    """A covered cake. disp(theta, height 0..1) pushes the side out. UV: u goes round from the back, v goes up the side; the top is v = 1."""
    r2 = r if r2 is None else r2; ns, na, nt = nv, 12, 16; T = []
    for i in range(ns + 1): T.append((r + (r2 - r) * i / ns, (h - bev) * i / ns, i / ns, 1))
    for i in range(1, na + 1): a = i / na * PI / 2; T.append((r2 - bev + bev * math.cos(a), h - bev + bev * math.sin(a), 1, math.cos(a)))
    if top:
        for i in range(1, nt + 1): T.append(((r2 - bev) * (1 - i / nt), h, 1, 0))
    T = np.array(T); u = np.linspace(0, 1, nu + 1); U, k = np.meshgrid(u, np.arange(len(T))); th = (U - .5) * TAU; rr, zz, vv, w = [T[:, i][k] for i in range(4)]; vh = np.where(k <= ns, k / ns, 1)
    out = wob * np.sin(th * 2 + z * 3) * vh + wob * .7 * np.sin(th * 5 + z)
    if disp: out = out + disp(th, zz / h) * w
    rr = np.maximum(rr + out * np.clip(w + .3, 0, 1) * (rr > .001), 0); X = np.stack([rr * np.sin(th), -rr * np.cos(th), z + zz], -1).reshape(-1, 3); n = nu + 1; F = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(len(T) - 1) for i in range(nu)]
    tv = np.where(k <= ns + na, np.minimum(1, zz / h), 1.); return mesh(X, F, m, np.stack([U, tv], -1).reshape(-1, 2), name='tier')
def quilt(n=12, rows=3, d=.03, r=1):
    def f(th, v): a = (th / TAU * n + v * rows / 2) % 1; b = (th / TAU * n - v * rows / 2) % 1; g = lambda x: np.exp(-(np.minimum(x, 1 - x) / .055) ** 2); puff = np.sin(a * PI) * np.sin(b * PI); return d * (.55 * puff - np.maximum(g(a), g(b)))
    return f
def quilt_studs(r, h, z, n, rows, size, m, r2=None):
    for i in range(n * 2 + 1):
        for j in range(rows + 1):
            v = j / rows; th = ((i + (j % 2)) * .5) / n * TAU
            if i % 2 == 0 and 0 < v < 1.01: ball(size, on(r + .005, th, z + h * min(v, .95)), m)
def pleats(n, d): return lambda th, v: d * np.abs(np.sin(th * n / 2)) ** .7
def slab(w, d, h, z=0, m=None, bev=.08, puff=0, n=28, taper=0, disp=None):
    """A square covered cake, w across and d deep. UV of the top runs 0..1 over the face."""
    b = bmesh.new(); bmesh.ops.create_cube(b, size=1); me = bpy.data.meshes.new('slab'); b.to_mesh(me); b.free(); o = link(bpy.data.objects.new('slab', me), m); o.scale = (w, d, h); o.location = (0, 0, z + h / 2); apply(o); soft(o, bev, 5); apply(o); cut_long(o, max(w, d) / n)
    V = verts(o); uv = np.stack([V[:, 0] / w + .5, V[:, 1] / d + .5], -1)
    if puff: k = np.clip(1 - (2 * V[:, 0] / w) ** 2, 0, 1) * np.clip(1 - (2 * V[:, 1] / d) ** 2, 0, 1); V[:, 2] += puff * k ** .7 * np.clip((V[:, 2] - z) / h, 0, 1)
    if taper: k = 1 - taper * (V[:, 2:3] - z) / h; V[:, :2] *= k
    if disp: V = disp(V)
    set_verts(o, V); l = o.data.uv_layers.get('UV') or o.data.uv_layers.new(name='UV'); idx = np.empty(len(o.data.loops), np.int32); o.data.loops.foreach_get('vertex_index', idx); l.data.foreach_set('uv', uv[idx].astype(np.float32).ravel()); o.data.uv_layers.active = l; o.data.shade_smooth(); return o
def verts(o): a = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', a); return a.reshape(-1, 3).astype(float)
def set_verts(o, V): o.data.vertices.foreach_set('co', np.asarray(V, np.float32).ravel()); o.data.update()
def apply(o):                                                        # bake modifiers, curves and transforms into a plain mesh
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world); ms = [s.material for s in o.material_slots]
    if o.type == 'MESH': o.modifiers.clear(); o.data = me; o.matrix_world = Matrix(); return o
    n = link(bpy.data.objects.new(o.name, me)); bpy.data.objects.remove(o)
    if not len(me.materials) and ms: me.materials.append(ms[0])
    return n
def cut_long(o, d):
    b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.triangulate(b, faces=b.faces)
    for _ in range(7):
        e = [e for e in b.edges if e.calc_length() > d]
        if not e: break
        bmesh.ops.subdivide_edges(b, edges=e, cuts=1); bmesh.ops.triangulate(b, faces=[f for f in b.faces if len(f.verts) > 3])
    b.to_mesh(o.data); b.free(); return o

# ---------------------------------------------------------------- shapes cut from a rolled sheet
def on(r, th, z): return (r * math.sin(th), -r * math.cos(th), z)
def cutout(polys, t=.03, m=None, bev=.012, holes=True):
    """Flat cutter shapes in x, y (y is up once wrapped). polys: lists of points; a polygon inside another is a hole."""
    c = bpy.data.curves.new('c', 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = max(0, t / 2 - bev); c.bevel_depth = bev; c.bevel_resolution = 2; c.offset = -bev
    for p in polys: s = c.splines.new('POLY'); s.points.add(len(p) - 1); [setattr(s.points[i], 'co', (q[0], q[1], 0, 1)) for i, q in enumerate(p)]; s.use_cyclic_u = True
    return link(bpy.data.objects.new('cut', c), m)
def wrap(o, r, th=0, z=0, lift=.012, step=.07, slope=0, rot=0):
    """Lay a flat cutout round a tier of radius r. slope: r changes by this much per unit height."""
    o = apply(o); cut_long(o, step); V = verts(o)
    if rot: c, s = math.cos(rot), math.sin(rot); V[:, :2] = V[:, :2] @ np.array([[c, s], [-s, c]])
    a = V[:, 0] / r + th; q = r + slope * V[:, 1] + V[:, 2] + lift; set_verts(o, np.stack([q * np.sin(a), -q * np.cos(a), V[:, 1] + z], -1)); o.data.shade_smooth(); return o
def lay(o, loc=(0, 0, 0), rot=0, lift=.012):                          # lay a flat cutout on a top
    return put(o, (loc[0], loc[1], loc[2] + lift), (0, 0, rot))
def stand(o, loc, rot=0, lean=0): return put(o, loc, (PI / 2 - lean, 0, rot))   # stand a flat cutout upright facing the front
circle = lambda r, n=48, x=0, y=0: [(x + r * math.cos(i / n * TAU), y + r * math.sin(i / n * TAU)) for i in range(n)]
star = lambda r, k=.45, n=5, a=PI / 2: [((r if i % 2 == 0 else r * k) * math.cos(a + i * PI / n), (r if i % 2 == 0 else r * k) * math.sin(a + i * PI / n)) for i in range(n * 2)]
rect = lambda w, h, x=0, y=0: [(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2)]
def rrect(w, h, r, x=0, y=0, n=6): return [(x + sx * (w / 2 - r) + r * math.cos(a0 + i / n * PI / 2), y + sy * (h / 2 - r) + r * math.sin(a0 + i / n * PI / 2)) for sx, sy, a0 in ((1, 1, 0), (-1, 1, PI / 2), (-1, -1, PI), (1, -1, PI * 1.5)) for i in range(n + 1)]
def scallop(r, n=18, d=.09, k=10): return [((r * (1 - d) + r * d * abs(math.sin(a * n / 2)) ** .8) * math.cos(a), (r * (1 - d) + r * d * abs(math.sin(a * n / 2)) ** .8) * math.sin(a)) for a in (i / (n * k) * TAU for i in range(n * k))]
def petals5(r, n=5, k=.42, m=16): return [((r * (k + (1 - k) * abs(math.sin(a * n / 2)) ** .75)) * math.cos(a), (r * (k + (1 - k) * abs(math.sin(a * n / 2)) ** .75)) * math.sin(a)) for a in (i / (n * m) * TAU for i in range(n * m))]
def heart(s, n=48): return [(s * .062 * 16 * math.sin(t) ** 3, s * .062 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in (i / n * TAU for i in range(n))]
def smoothpts(P, n=8, closed=True):
    P = [np.array(p, float) for p in P]; N = len(P); out = []
    for i in range(N if closed else N - 1):
        g = (lambda k: P[k % N]) if closed else (lambda k: P[max(0, min(N - 1, k))]); a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
        for j in range(n): t = j / n; out.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    if not closed: out.append(tuple(P[-1]))
    return out
def font(f):
    if f not in FONT: FONT[f] = bpy.data.fonts.load({'script': f'{FONTS}/pacifico.ttf', 'hand': f'{FONTS}/playpen.ttf', 'bold': '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 'serif': '/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf'}[f])
    return FONT[f]
def text(s, size=.3, m=None, f='hand', t=.03, bev=.008, fat=0, space=1):
    c = bpy.data.curves.new('t', 'FONT'); c.body = s; c.font = font(f); c.size = size; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.extrude = t / 2; c.bevel_depth = bev; c.bevel_resolution = 2; c.offset = fat; c.space_character = space; c.resolution_u = 6; return link(bpy.data.objects.new('text', c), m)
GLYPHS = None
def wire(s, size, w, m, thick=0):                                     # script drawn along the site's own piping paths, in x and y, centred. thick=1 keeps the brush widths
    global GLYPHS
    if GLYPHS is None: import json, re; t = open(os.path.join(HERE, '../../site/js/glyphs.js')).read(); GLYPHS = json.loads(t[t.index('{', t.index('GLYPHS')):t.rindex('}') + 1])
    x, L = 0, []
    for ch in s:
        g = GLYPHS.get(ch)
        if not g: x += 260; continue
        L += [[((p[0] + x) / 1000 * size, p[1] / 1000 * size, p[2] / 1000 * size) for p in q] for q in g['s'] if q]; x += g.get('w', 0) or max(p[0] for q in g['s'] if q for p in q) + 30
    xs = [p[0] for q in L for p in q]; ys = [p[1] for q in L for p in q]; cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2; o = []
    for q in L:
        P = [(p[0] - cx, p[1] - cy, 0) for p in q]; P = P if len(P) > 1 else [P[0], (P[0][0] + .001, P[0][1], 0)]; o.append(tube(P, w, m, radii=[p[2] / w if thick else 1 for p in q], res=3))
    return o, (max(ys) - min(ys)) / 2
def ways(P, w): P = np.array(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 1], T[:, 0]], -1) * w / 2; return [tuple(p) for p in np.vstack([P + N, (P - N)[::-1]])]      # the outline of a wide line
def arc(r, a0, a1, x=0, y=0, n=40): return [(x + r * math.cos(a), y + r * math.sin(a)) for a in np.linspace(a0, a1, n)]
def twoc(r, w): return [ways(arc(r, .85, TAU - .85, -r * .42), w)], [ways(arc(r, PI + .85, PI * 3 - .85, r * .42), w)]
def write(s, size, m, loc, rot=0, w=None, on_=None):               # piped script lying on a top at loc, or wrapped on a wall when on_=(r, th, z)
    o, _ = wire(s, size, w or size * .055, m)
    if on_: return [wrap(q, on_[0], on_[1], on_[2]) for q in o]
    return group(o, loc, (0, 0, rot))
def band(r, z0, z1, m, t=.03, r2=None, disp=None, bev=None): # a strip wrapped round
    b = min(t * .5, (z1 - z0) * .3) if bev is None else bev; P = [(-.02, z0), (t - b, z0), (t - b * .3, z0 + b * .3), (t, z0 + b), (t, z1 - b), (t - b * .3, z1 - b * .3), (t - b, z1), (-.02, z1)]; return ring(r, P, m, r2, z0, z1, disp)
def ring(r, P, m, r2=None, z0=0, z1=1, disp=None, nu=160, a0=0, a1=TAU):
    P = np.array(P, float); k = np.linspace(0, 1, len(P))
    def f(U, W):
        i = np.rint(W * (len(P) - 1)).astype(int); th = (U - .5) * (a1 - a0) + (a0 + a1) / 2 - (PI if a1 - a0 >= TAU - .01 else 0); q = r + P[i, 0] + (0 if r2 is None else (r2 - r) * (P[i, 1] - z0) / (z1 - z0)) + (disp(th, W) if disp else 0); return q * np.sin(th), -q * np.cos(th), P[i, 1]
    return grid(f, nu, len(P) - 1, m)

# ---------------------------------------------------------------- balls, tubes, piping
def ball(r, loc, m, s=(1, 1, 1), n=20):
    if 'ball' not in MESH: b = bmesh.new(); bmesh.ops.create_uvsphere(b, u_segments=28, v_segments=18, radius=1); me = bpy.data.meshes.new('ball'); b.to_mesh(me); b.free(); me.shade_smooth(); me.materials.append(mat('fondant', '#ffffff')); MESH['ball'] = me
    o = bpy.data.objects.new('ball', MESH['ball']); link(o, m); return put(o, loc, s=(r * s[0], r * s[1], r * s[2]))
def pearls(r, z, m, size=.035, n=None, jit=0):
    n = n or int(TAU * r / (size * 2.02)); return [ball(size * (1 + jit * R.uniform(-1, 1)), on(r, i / n * TAU, z), m) for i in range(n)]
def tube(P, r, m, closed=False, radii=None, res=5, kind='POLY'):
    c = bpy.data.curves.new('tube', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = res; c.use_fill_caps = True; s = c.splines.new(kind); s.points.add(len(P) - 1)
    for i, p in enumerate(P): s.points[i].co = (*map(float, p), 1); s.points[i].radius = radii[i] if radii is not None else 1
    s.use_cyclic_u = closed
    if kind == 'NURBS': s.order_u = 4; s.use_endpoint_u = True; s.resolution_u = 8
    s.use_smooth = True; return link(bpy.data.objects.new('tube', c), m)
def frames(P, closed=False):
    P = np.asarray(P, float); T = np.gradient(P, axis=0) if not closed else np.roll(P, -1, 0) - np.roll(P, 1, 0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; u = np.array([0, 0, 1.]); A = np.cross(T, u); bad = np.linalg.norm(A, axis=1) < .05; A[bad] = np.cross(T[bad], [0, 1., 0]); A /= np.linalg.norm(A, axis=1, keepdims=True); return P, T, A, np.cross(A, T)
def dense(P, step, closed=False):
    P = np.asarray(P, float); Q = np.vstack([P, P[:1]]) if closed else P; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; n = max(3, int(d[-1] / step)); t = np.linspace(0, d[-1], n, endpoint=not closed); return np.stack([np.interp(t, d, Q[:, i]) for i in range(3)], -1)
def rope(P, r, m, turns=5., closed=False, strands=2):               # twisted cord; turns per unit length
    P, T, A, B = frames(dense(P, r * .35, closed), closed); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; tot = L[-1] + (np.linalg.norm(P[0] - P[-1]) if closed else 0); w = max(1, round(tot * turns)) / tot if closed else turns
    return [tube(P + (A * np.cos(L * w * TAU + s * TAU / strands)[:, None] + B * np.sin(L * w * TAU + s * TAU / strands)[:, None]) * r * .5, r * .56, m, closed) for s in range(strands)]
def piped(P, r, m, ribs=7, twist=3., radii=None, closed=False, deep=.2): # icing from a star nozzle along a path
    P, T, A, B = frames(dense(P, r * .3, closed), closed); n = len(P); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; na = ribs * 6; a = np.linspace(0, TAU, na, endpoint=False); q = r * (1 - deep + deep * np.abs(np.cos(a * ribs / 2)) ** .8); rr = np.ones(n) if radii is None else np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(radii)), radii); ph = L * twist
    X = P[:, None] + (A[:, None] * np.cos(a[None] + ph[:, None])[..., None] + B[:, None] * np.sin(a[None] + ph[:, None])[..., None]) * (q[None] * rr[:, None])[..., None]; F = [(i * na + j, i * na + (j + 1) % na, ((i + 1) % n) * na + (j + 1) % na, ((i + 1) % n) * na + j) for i in range(n if closed else n - 1) for j in range(na)]; V = X.reshape(-1, 3)
    if not closed: V = np.vstack([V, P[0], P[-1]]); F += [(n * na, (j + 1) % na, j) for j in range(na)] + [(n * na + 1, (n - 1) * na + j, (n - 1) * na + (j + 1) % na) for j in range(na)]
    return mesh(V, F, m, name='piped')
def shells(r, z, m, size=.09, n=None, up=0):                         # a shell border at the foot or rim of a tier
    n = n or int(TAU * r / (size * 1.45)); key = ('shell', size)
    if key not in MESH: o = piped([(-.9 * size, 0, 0), (-.4 * size, 0, .25 * size), (.2 * size, 0, .1 * size), (1.1 * size, 0, -.25 * size)], size * .8, m, 7, 0, [.45, 1.05, .85, .1]); MESH[key] = o.data; bpy.data.objects.remove(o)
    for i in range(n): o = link(bpy.data.objects.new('shell', MESH[key]), m); put(o, on(r, i / n * TAU, z), (0, 0, i / n * TAU))
def swirl(r, h, m, turns=3.2, loc=(0, 0, 0), ribs=6):                 # the swirl on a cupcake
    P = []; n = 120
    for i in range(n): t = i / (n - 1); q = r * (.70 * (1 - t) ** .9); P.append((q * math.cos(t * turns * TAU), q * math.sin(t * turns * TAU), h * t))
    return put(piped(P, r * .42, m, ribs, 1.2 / r * .5, [1, 1, .95, .8, .62, .35, .08]), loc)
def rosette(r, m, loc, rot=(0, 0, 0), turns=2.3):                     # a flat piped rose
    key = ('ros', round(turns, 1))
    if key not in MESH: P = [((.09 + .62 * t) * math.cos(t * turns * TAU), (.09 + .62 * t) * math.sin(t * turns * TAU), .34 * (1 - t) + .1) for t in np.linspace(0, 1, 90)]; o = piped(P, .24, m, 7, 5, [.7, 1, 1, 1, .9, .3]); MESH[key] = o.data; bpy.data.objects.remove(o)
    return put(link(bpy.data.objects.new('ros', MESH[key]), m), loc, rot, r)
def cupcake(loc, s, case, top, extra=None):
    a = tier(.62, .55, 0, case, .01, .8, lambda th, v: .035 * np.sin(th * 22), 176, 8, 0); b = swirl(.98, .72, top, loc=(0, 0, .55)); o = [a, b] + ([extra((0, 0, 1.3))] if extra else []); return group(o, loc, (0, 0, R.uniform(0, 6)), s)

# ---------------------------------------------------------------- petals, flowers, ruffles, bows
def petal(L, w, m, cup=.3, curl=.2, wave=.05, tip=.0, t=.012, seed=0):
    def f(U, W): x = (U - .5) * 2; prof = np.sin(np.clip(W * .93 + .07, 0, 1) ** .75 * PI * (.78 if tip == 0 else .97)) ** (.8 if tip == 0 else 1); X = x * w * prof; Y = W * L * (1 - .12 * x * x * W); Z = cup * (x * x) * w * prof - cup * .4 * L * np.sin(W * PI) + curl * L * W ** 3 + wave * L * noise(x * 2.4 + seed, W * 2.5, seed) * W ** 1.5; return X, Y, Z
    o = grid(f, 14, 12, m, thick=t); return sub(o, 1)
def flower(m, r=.3, layers=((8, 1, .25), (6, .72, .7), (5, .45, 1.15)), centre=None, wave=.16, cup=.35, w=.42, tip=0):
    o = []                                                           # layers: how many petals, length, how far they close up
    for li, (n, L, up) in enumerate(layers):
        for i in range(n): p = petal(r * L, r * L * w, m, cup, .25, wave, tip, .012 * min(1, r * 3), R.random() * 40); put(p, (0, 0, .02 * li * r), (up + R.uniform(-.1, .1), 0, (i + li * .5) / n * TAU + R.uniform(-.08, .08))); o.append(p)
    if centre: o += centre
    return group(o)
def stamens(r, m, n=16, size=.12): return [ball(r * size, (r * .3 * math.sqrt(i / n) * math.cos(i * 2.4), r * .3 * math.sqrt(i / n) * math.sin(i * 2.4), r * (.16 - .1 * i / n)), m) for i in range(n)]
def daisy(r, m, eye, n=13): return flower(m, r, ((n, 1, .12), (n, .86, .3)), [ball(r * .27, (0, 0, r * .1), eye, (1, 1, .55))] + [ball(r * .035, (r * .22 * math.sqrt(i / 30) * math.cos(i * 2.4), r * .22 * math.sqrt(i / 30) * math.sin(i * 2.4), r * (.25 - .07 * i / 30)), eye) for i in range(30)], .02, .12, .15)
def rose(r, m):                                                      # a strip rolled up
    def f(U, W): a = U * TAU * 3.1; q = r * (.06 + .29 * a / TAU) * (.78 + .32 * W ** 1.5); return q * np.cos(a), q * np.sin(a), r * W * (.95 - .13 * a / TAU) + r * .06 * np.sin(a * 3.7) * W
    return grid(f, 110, 8, m, thick=.02 * r / .2)
def place(o, r, th, z, tilt=PI / 2, spin=0, lift=.02):                # face outward from the side of a tier; tilt 0 looks up
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (Matrix.Rotation(th, 3, 'Z') @ Matrix.Rotation(tilt, 3, 'X') @ Matrix.Rotation(spin, 3, 'Z')).to_quaternion(); o.location = on(r + lift, th, z); return o
def ruffle(r, z, m, w=.16, out=.12, n=34, amp=.05, r2=None, a0=0, a1=TAU, t=.01, seed=0, drop=False):
    """A frilled strip fixed at its lower edge (or its upper edge when drop), opening outward."""
    s = R.random() * 99 + seed; n = n * R.uniform(.88, 1.12) if a1 - a0 < TAU - .01 else round(n * R.uniform(.88, 1.12))
    def f(U, W): th = a0 + U * (a1 - a0); k = W ** 1.3; j = th * n + 1.3 * np.sin(th * n * .31 + s) + s; q = r + out * k + amp * k * np.sin(j) + amp * .4 * k * np.sin(j * 2.3 + s); zz = z + (-1 if drop else 1) * w * W * (1 - .25 * k) + amp * .35 * k * np.cos(j * 1.0 + 1) + .02 * w * np.sin(th * 7 + s); return q * np.sin(th), -q * np.cos(th), zz
    return grid(f, int(n * 13 * (a1 - a0) / TAU), 6, m, thick=t, uv=False)
def ribbon(P, w, m, t=.02, up=(0, 0, 1), widths=None):               # a flat strip along a path; up is across its width
    P = np.asarray(P, float); n = len(P); u = np.array(up, float); W = np.ones(n) if widths is None else np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(widths)), widths); V = np.concatenate([np.stack([P + u * w * W[:, None] * k for k in np.linspace(-.5, .5, 7)], 1)]).reshape(-1, 3); F = [(i * 7 + j, i * 7 + j + 1, (i + 1) * 7 + j + 1, (i + 1) * 7 + j) for i in range(n - 1) for j in range(6)]; o = mesh(V, F, m); solid(o, t); return soft(o, t * .3, 2)
def bow(s, m, tails=True, knot=True, fat=.62):                       # a two-loop bow, lying in x and z, facing -y
    o = []
    for sx in (-1, 1):
        def f(U, W): a = U * TAU; c = (W - .5) * 2; L = s * (.5 + .5 * np.sin((U * 2 - .5) * PI)); X = sx * (L * (1 - .06 * c * c) + .03 * s); hh = s * fat * (.28 + .72 * (L / s) ** .8); fold = .035 * s * np.sin(c * 7 + 1) * (1 - L / s); return X, -s * .23 * np.sin(a) * np.sin(np.clip(U, 0, 1) * PI) ** .5 - fold * 1.2 - .05 * s, c * hh * .5 + s * .02 * np.sin(a)
        o.append(grid(f, 60, 16, m, thick=.03 * s, uv=False))
        if tails:
            def g(U, W): c = (U - .5) * 2; v = np.minimum(W, 1); Lz = -s * (.95 - .13 * (1 - np.abs(c))) * v; return sx * (s * (.06 + .42 * v) + c * s * (.1 + .13 * v)), -.03 * s - .05 * s * np.sin(v * 5) - .02 * s * np.sin(c * 5) * (1 - v), Lz
            o.append(grid(g, 12, 24, m, thick=.03 * s, uv=False))
    if knot: k = ball(1, (0, -.13 * s, 0), m, (.15 * s, .13 * s, .17 * s)); o.append(k)
    return group(o)
def loops(s, m, n=14, w=.16, up=.9):                                  # a florist's bow of many loops
    o = []
    for i in range(n):
        L = s * R.uniform(.75, 1.05); lift = R.uniform(.15, up) if i < n * .7 else R.uniform(up, 1.35); P = [(math.sin(t * PI) ** .8 * L * (.5 + .5 * t) * 1.0, 0, (t - .5) * s * .42 * math.sin(t * PI) + .02) for t in np.linspace(0, 1, 26)]; r = ribbon(P, w * s, m, .012 * s / .5, (0, 1, 0)); r.rotation_mode = 'XYZ'; put(r, (0, 0, 0), (0, -lift, i / n * TAU * 1.62)); o.append(r)
    return group(o)
def drape(r, z, m, th0, th1, sag, folds=4, h=.2):                     # swags
    def f(U, W): a = th0 + (th1 - th0) * U; s = np.sin(U * PI); q = r + .03 + .035 * s * (1 + np.cos(W * folds * TAU)) ; return q * np.sin(a), -q * np.cos(a), z - sag * s * (.35 + .65 * W) - h * W * (.25 + .75 * s) + .03
    return grid(f, 40, 36, m, thick=.015, uv=False)
def scroll(s, turns=1.35, k=1): return [(k * s * (1 - t * .86) * math.cos(t * turns * TAU), s * (1 - t * .86) * math.sin(t * turns * TAU)) for t in np.linspace(0, 1, 34)]
def flourish(P, r, th, z, w, m, taper=True):                          # piped line in x, y laid on a tier
    n = len(P); return tube([on(r + w * .6, th + x / r, z + y) for x, y in P], w, m, radii=[(.45 + .55 * math.sin(max(.03, i / (n - 1)) * PI) ** .5) if taper else 1 for i in range(n)])
def fleur(s): return [[(x * s, y * s) for x, y in smoothpts([(0, 1), (.2, .62), (.12, .3), (.34, .42), (.62, .32), (.6, .0), (.4, .02), (.38, .16), (.14, .0), (.34, -.06), (.12, -.14), (.2, -.5), (0, -.36), (-.2, -.5), (-.12, -.14), (-.34, -.06), (-.14, 0), (-.38, .16), (-.4, .02), (-.6, .0), (-.62, .32), (-.34, .42), (-.12, .3), (-.2, .62)], 5)]]

# ---------------------------------------------------------------- boards and stands
def board(r=1.5, c='#f7f3ea', edge=False, m=None, h=.07): return lay(cutout([scallop(r, 40, .035) if edge else circle(r, 96)], h, m or mat('board', c), .02), (0, 0, -h / 2), 0, 0)
def board_sq(w, d=None, c='#f7f3ea', edge=False, m=None, h=.07):
    d = d or w; P = rrect(w, d, .06)
    if edge: n = 22; P = [(x + .025 * abs(math.sin(i * PI / 4)) * (1 if abs(ny) < .5 else 0) * nx, y + .025 * abs(math.sin(i * PI / 4)) * ny) for (x, y, nx, ny, i) in [((-w / 2 + w * i / (n * 4)), -d / 2, 0, -1, i) for i in range(n * 4)] + [(w / 2, -d / 2 + d * i / (n * 4), 1, 0, i) for i in range(n * 4)] + [(w / 2 - w * i / (n * 4), d / 2, 0, 1, i) for i in range(n * 4)] + [(-w / 2, d / 2 - d * i / (n * 4), -1, 0, i) for i in range(n * 4)]]
    return lay(cutout([P], h, m or mat('board', c), .02), (0, 0, -h / 2), 0, 0)
def stand_china(r=1.5, h=.75, c='#f6f4ef', ribbonc=None, wavy=True):   # her white pedestal stands
    m = mat('china', c); d = (lambda th, W: .045 * np.sin(th * 14) * np.clip(W * 2 - .8, 0, 1)) if wavy else None; P = [(-r, 0), (-.25, 0), (-.06, .015), (.0, .06), (.03, .075), (.05, .05), (.02, 0), (-.05, -.045), (-.3, -.06), (-r * .72, -.09), (-r * .84, -.16), (-r * .86, -h * .55), (-r * .74, -h * .85), (-r * .52, -h * .97), (-r * .5, -h), (-r, -h)]; ring(r, smoothpts([(*p,) for p in P], 4, False), m, disp=(lambda th, W: .03 * np.sin(th * 16) * np.exp(-((W - .33) / .13) ** 2)) if wavy else None)
    if ribbonc: band(r - .02, -.17, -.05, m, .03); [wrap(cutout([rect(.1, .085)], .02, mat('fondant', ribbonc)), r + .01, i / 32 * TAU, -.11, .012) for i in range(32)]

# ---------------------------------------------------------------- paint
def paint(w, h, bg, fn): i = Image.new('RGB', (w, h), bg); fn(ImageDraw.Draw(i), i); return i
def pfont(s, f='hand'): return ImageFont.truetype({'script': f'{FONTS}/pacifico.ttf', 'hand': f'{FONTS}/playpen.ttf', 'bold': '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 'serif': '/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf'}[f], s)
def woodgrain(c1, c2, w=768, h=768, s=0):
    y, x = np.mgrid[0:h, 0:w]; a = noise(x / 90 + s, y / 7., s) * .5 + noise(x / 40., y / 2.6 + s, s + 1) * .3 + noise(x / 200, y / 30., s) * .4; a = np.clip(a * .8 + .5, 0, 1)[..., None]; p = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)]); return Image.fromarray((p(c1) * (1 - a) + p(c2) * a).astype(np.uint8))

# ---------------------------------------------------------------- light, camera, render
def studio(el=20, az=0, size=800, samples=56, fit=None, out='out', lens=70, pad=1.14, aim=None):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'; cy.samples = samples; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.max_bounces = 6; cy.diffuse_bounces = 3; cy.glossy_bounces = 3; cy.transmission_bounces = 4; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .03; sc.render.film_transparent = True; sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ.get('THREADS', 4)); sc.render.resolution_x = sc.render.resolution_y = size; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.use_persistent_data = True
    sc.view_settings.view_transform = 'Khronos PBR Neutral'; sc.view_settings.exposure = .05
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value = (.93, .92, 1, 1); bg.inputs[1].default_value = .42
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); V = []
    for i in dg.object_instances:
        if i.object.type not in ('MESH', 'CURVE', 'FONT'): continue
        me = i.object.to_mesh(); n = len(me.vertices)
        if n: q = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', q); M = np.array(i.matrix_world); V.append(q.reshape(-1, 3)[::max(1, n // 5000)] @ M[:3, :3].T + M[:3, 3])
        i.object.to_mesh_clear()
    V = np.vstack(V); lo, hi = V.min(0), V.max(0); c = (lo + hi) / 2 if aim is None else np.array(aim); R0 = np.linalg.norm(hi - lo) / 2; z0 = lo[2]; cam = bpy.data.cameras.new('c'); cam.lens = lens; cam.clip_end = 1000; co = link(bpy.data.objects.new('cam', cam)); sc.camera = co; e, a = math.radians(el), math.radians(az); d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); t = Vector(c); q = d.to_track_quat('Z', 'Y'); Q = np.array(q.to_matrix()); f = lens / 36; dist = R0 * 5
    if fit is None:
        for _ in range(12):
            W = (V - np.array(t + d * dist)) @ Q; xs, ys = W[:, 0] / -W[:, 2] * f, W[:, 1] / -W[:, 2] * f; t = t + q @ Vector(((xs.max() + xs.min()) / 2 * dist / f, (ys.max() + ys.min()) / 2 * dist / f, 0)); dist *= max(np.ptp(xs), np.ptp(ys)) * pad
    else: t, dist = Vector(fit[0]), fit[1]
    co.location = t + d * dist; co.rotation_euler = q.to_euler(); studio.fit = (tuple(map(float, t)), float(dist))
    def lamp(loc, size, power, col): l = bpy.data.lights.new('l', 'AREA'); l.size = size * R0; l.energy = power * R0 * R0; l.color = col; o = link(bpy.data.objects.new('l', l)); v = Matrix.Rotation(a, 3, 'Z') @ Vector(loc); o.location = Vector(c) + v * R0; o.rotation_euler = v.to_track_quat('Z', 'Y').to_euler()
    lamp((-2.6, -1.5, 3.0), 1.7, 215, (1, .95, .87)); lamp((3.2, -1.8, 1.2), 2.6, 42, (.86, .9, 1)); lamp((.8, 3, 2.4), 1.8, 95, (1, .97, .95))
    fl = mesh([(-40, -40, z0 - .002), (40, -40, z0 - .002), (40, 40, z0 - .002), (-40, 40, z0 - .002)], [(0, 1, 2, 3)], mat('board', '#ffffff')); fl.is_shadow_catcher = True
    def shoot(name):
        fl.hide_render = False; sc.render.filepath = name + '.a.png'; bpy.ops.render.render(write_still=True); fl.hide_render = True; s = cy.samples; cy.samples = 8; cy.use_denoising = False; sc.render.filepath = name + '.b.png'; bpy.ops.render.render(write_still=True); cy.samples = s; cy.use_denoising = True
        A = np.asarray(Image.open(name + '.a.png').convert('RGBA'), np.float32) / 255; B = np.asarray(Image.open(name + '.b.png').convert('RGBA'), np.float32)[..., 3] / 255; al = np.where(B > .04, np.maximum(A[..., 3], B), np.minimum(A[..., 3], .62)); y, x = np.mgrid[0:1:al.shape[0] * 1j, 0:1:al.shape[1] * 1j]; edge = np.clip(np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y)) / .15, 0, 1); edge = edge * edge * (3 - 2 * edge); al = np.where(B > .04, al, al * edge); rgb = np.where((B > .04)[..., None], A[..., :3], .06 * np.array([1., .5, .5])); im = Image.fromarray((np.dstack([rgb, al]) * 255 + .5).clip(0, 255).astype(np.uint8), 'RGBA'); im.save(name + '.webp', quality=86, method=6); os.remove(name + '.a.png'); os.remove(name + '.b.png'); return im
    return shoot
