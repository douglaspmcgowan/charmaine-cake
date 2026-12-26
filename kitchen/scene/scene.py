"""scene.py: one screen of the site as one modelled thing: icing, letters, button and cake under the same lamps, seen by the same camera.

python scene.py fondant|frosting OUT [--w 390] [--samples 32] [--turn DEGREES] [--press 0..1] [--no-cake] [--crop x0,y0,x1,y1]
One unit is 100 css pixels. The page lies in x and y, and z comes towards the reader.
"""
import sys, os, math, argparse
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'renders'))
import bpy, numpy as np, kit
from mathutils import Matrix, Vector
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.spatial import cKDTree
W, H = 3.9, 8.44; BLEED = .5; D = .0065
GROUND, ACCENT, CREAM = '#ee9fae', '#f6c445', '#fff7e8'
BUTTON = (0, -3.15, 1.28, .36)                                                   # centre, half width, half height
X = np.arange(-W / 2 - BLEED, W / 2 + BLEED, D); Y = np.arange(-H / 2 - BLEED, H / 2 + BLEED, D); GX, GY = np.meshgrid(X, Y)
rng = np.random.default_rng(4)
lin = lambda c: np.array([((int(c[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 for i in (1, 3, 5)])
step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def soft(s, seed=0): a = np.random.default_rng(seed).standard_normal(GX.shape); a = gaussian_filter(a, s / D if np.isscalar(s) else [q / D for q in s], mode='wrap'); return a / a.std()
def pill(cx, cy, hw, hh, r=None): r = r or hh; qx, qy = np.abs(GX - cx) - hw + r, np.abs(GY - cy) - hh + r; return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r


FOLDS = False
def fondant(press=0):
    """A sheet lies on the board and is smoothed down by hand. Where something is under it, it stretches over; the rest is held down."""
    base = .030 * soft(.75, 1) + .012 * soft(.30, 2) + .0022 * soft((.05, .16), 3)
    # What rolled fondant looks like close up: thick and thin from the pin, broad flats left by the smoother with a faint edge where each pass stopped, a few fingertip dimples, pinholes where air was caught.
    q = np.random.default_rng(77)
    for i in range(9):
        cx, cy, t, L, w = q.uniform(-2, 2), -4.2 + i * 1.05 + q.uniform(-.3, .3), q.uniform(-.5, .5) + (.9 if i % 3 == 0 else 0), q.uniform(1.0, 1.9), q.uniform(.40, .62)
        u, v = (GX - cx) * np.cos(t) + (GY - cy) * np.sin(t), -(GX - cx) * np.sin(t) + (GY - cy) * np.cos(t); v = v + .10 * u * u * q.choice([-1, 1]) + .03 * soft(.5, 80 + i); e = np.maximum(np.abs(u) / L, np.abs(v) / w)
        base += -.011 * step(1.04, .86, e) + .007 * np.exp(-((e - 1.05) / .07) ** 2) * step(.0, .5, soft(.6, 90 + i) + .6)
    for i in range(16): cx, cy, r, a = q.uniform(-1.9, 1.9), q.uniform(-4.2, 4.2), q.uniform(.10, .17), q.uniform(.006, .014); base -= a * np.exp(-(((GX - cx) / r) ** 2 + ((GY - cy) / (r * q.uniform(.8, 1.3))) ** 2))
    # No folds at the corners: Douglas found them weird and unreal. What is left is what palms leave, long and shallow, all going roughly the way she would smooth it, outward from the middle.
    a = np.arctan2(GY - .4, GX) ; r = np.hypot(GX, GY - .4); base += .016 * np.sin(a * 5 + .9 * soft(1.1, 41) + r * .35) * step(.8, 2.6, r) * (.6 + .4 * soft(1.3, 42))
    for (cx, cy), a0, a1, n, amp, r0, r1, sd in [((2.9, 4.9), -2.95, -1.75, 5, .15, .5, 3.6, 5), ((-3.0, -5.0), .15, 1.35, 4, .12, .4, 2.7, 9)] if FOLDS else []:
        dx, dy = GX - cx, GY - cy; r = np.hypot(dx, dy); a = np.arctan2(dy, dx) + .10 * soft(.9, sd) * step(.2, 2, r); q = np.random.default_rng(sd)
        for i in range(n):
            t = a0 + (a1 - a0) * (i + .5 + q.uniform(-.22, .22)) / n; w = q.uniform(.045, .075); d = (a - t) * np.maximum(r, .3); s = w * (1.1 + .9 * r / r1); L = r1 * q.uniform(.7, 1.1); fade = step(0, r0, r) * (1 - step(L * .45, L, r)); u = d / s; base += amp * q.uniform(.6, 1.1) * fade * np.where(u > 0, np.exp(-(u / .62) ** 2), np.exp(-(u / 1.7) ** 2))
    d = pill(*BUTTON) + .008 * soft(.35, 6); top = .21 - .11 * press; pad = base * .35 + top * np.sqrt(np.clip(1 - np.clip(1 + d / .20, 0, 1) ** 2, 0, 1)); pad = np.where(d < 0, pad, -9.)
    if press: pad -= .05 * press * np.exp(-((GX - .1) / .55) ** 2 - ((GY - BUTTON[1]) / .28) ** 2) * (d < 0)
    h = np.maximum(base, pad); k = .02
    for _ in range(420): m = (np.roll(h, 1, 0) + np.roll(h, -1, 0) + np.roll(h, 1, 1) + np.roll(h, -1, 1)) / 4; h = np.maximum(m * (1 - k) + base * k, pad)  # the sheet pulls itself flat, but can't pass through what is under it
    h = gaussian_filter(h, .018 / D); q = np.random.default_rng(78); pits = np.zeros(h.shape)
    for _ in range(150): iy, ix = q.integers(0, h.shape[0]), q.integers(0, h.shape[1]); pits[iy, ix] += q.uniform(.3, 1.)
    r = .011 / D; h = h - .010 * np.minimum(gaussian_filter(pits, r) * 2 * np.pi * r * r, 1.2); g = lin(GROUND); y = step(.012, -.012, d - .05 + .006 * soft(.25, 8))[..., None]                         # colour is sprayed on, so its edge is soft
    tone = 1 + .035 * soft(.8, 10)[..., None]; return h, (g * (1 - y) + lin(ACCENT) * y) * tone, np.clip((H / 2 + BLEED - GY + .12 * soft(.9, 14)) / (H + 2 * BLEED), 0, 1) * .7


def frosting(press=0):
    """Buttercream spread with a palette knife, one stroke after another. The blade scrapes what stands above it, fills what lies below while its load lasts, and squeezes a rim out at each side."""
    h = .05 * soft(.5, 1); laid = np.zeros(GX.shape, np.float32); clock = 0; g = lin(GROUND); col = np.ones(GX.shape + (3,)) * g; q = np.random.default_rng(11)
    def stroke(P, w, lift, load, c, k=1., drag=.35, tilt=0., seed=0, rim=.045, flat=None):
        nonlocal h, col, clock
        P = np.array(P, float); t = np.linspace(0, 1, 260)[:, None]; C = (1 - t) ** 2 * P[0] + 2 * t * (1 - t) * P[1] + t ** 2 * P[2]; T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; Ln = s[-1]
        m = w * 1.5; ix = np.where((X > C[:, 0].min() - m) & (X < C[:, 0].max() + m))[0]; iy = np.where((Y > C[:, 1].min() - m) & (Y < C[:, 1].max() + m))[0]
        if len(ix) < 4 or len(iy) < 4: return
        S = np.s_[iy[0]:iy[-1] + 1, ix[0]:ix[-1] + 1]; gx, gy = GX[S], GY[S]; _, i = cKDTree(C).query(np.c_[gx.ravel(), gy.ravel()]); i = i.reshape(gx.shape); dx, dy = gx - C[i, 0], gy - C[i, 1]; u = (-dx * T[i, 1] + dy * T[i, 0]); along = s[i] + dx * T[i, 0] + dy * T[i, 1]
        r = np.random.default_rng(seed); line = lambda n, sm: (lambda a: a / a.std())(gaussian_filter(r.standard_normal(n), sm, mode='nearest')); uu = u / w
        wob = np.interp(along, np.linspace(-m, Ln + m, 300), line(300, 14)); uu = uu / (1 + .07 * wob); fine = np.interp(uu, np.linspace(-1.3, 1.3, 220), line(220, 2.6)); broad = np.interp(uu, np.linspace(-1.3, 1.3, 220), line(220, 12)); shift = np.interp(along, np.linspace(-m, Ln + m, 300), line(300, 26))
        old = h[S]; lay = old[(np.abs(uu) < .8) & (along > 0) & (along < Ln)]; z0 = np.percentile(lay, 62) if len(lay) else 0; v = np.clip(along / Ln, 0, 1)
        z = z0 + lift * (1 - .30 * v) + .0028 * fine * (.6 + .4 * shift) + .012 * broad + tilt * uu * w + .010 * shift - .030 * (1 - uu ** 2) * (1 if flat is None else flat)
        z += rim * np.exp(-((np.abs(uu) - .93) / .10) ** 2) * (1 + .45 * np.interp(along, np.linspace(-m, Ln + m, 300), line(300, 5)))                      # the rims
        end = Ln - .05 - .07 * w * 3 * np.abs(broad) * .5 - .010 * fine; z += rim * .8 * np.exp(-((along - end + .07) / .06) ** 2); start = .012 * fine
        inside = step(1.06, .97, np.abs(uu)) * step(start - .05, start + .06, along) * step(end + .05, end - .02, along); left = load * (1 - drag * v ** 1.5) + .004 * fine; hold = step(-.012, .012, left - (z - old)); a = inside * np.where(z < old, 1, hold)
        h[S] = old + (z - old) * a; laid[S] = np.where(a > .5, clock + v, laid[S]); clock += 1; cc = lin(c) * (1 + .05 * broad + .03 * fine)[..., None]; pick = .16 * step(.1, 1, v) * step(-.3, 1.4, broad); cc = cc * (1 - pick[..., None]) + col[S] * pick[..., None]; col[S] = col[S] + (cc - col[S]) * (a * k)[..., None]
    tones = ['#f0a5b3', '#ec98a9', '#f3b2bd', '#ea93a5', '#f1abb8']; cake = np.array([0, .15])
    for n in range(40):                                                          # a coat laid on in every direction, going round the place where the cake hangs
        if n < 14: c = np.array([q.uniform(-2.4, 2.4), q.uniform(-4.7, 4.7)]); 
        else: c = np.array([q.uniform(-2.3, 2.3), 4.6 - 9.2 * ((n - 14) / 26) + q.uniform(-.3, .3)])
        v = c - cake; a = math.atan2(v[1] * .6, v[0]) + math.pi / 2 + q.uniform(-.45, .45); L = q.uniform(2.2, 3.8); d = np.array([math.cos(a), math.sin(a)]); b = np.array([-d[1], d[0]]) * q.uniform(-.1, .45) * (1 if v @ [-d[1], d[0]] > 0 else -1)
        stroke([c - d * L / 2, c + b, c + d * L / 2], q.uniform(.48, .78), q.uniform(.012, .035), q.uniform(.07, .16), tones[q.integers(5)], seed=n + 1, tilt=q.uniform(-.05, .05), rim=q.uniform(.012, .030))
    for i, y in enumerate((3.05, 2.30)): stroke([(-1.95, y - .04), (0, y + .05), (1.95, y)], .50, .012, .3, tones[i], seed=90 + i, rim=.012, flat=.2)   # calmer icing for the name to sit on
    bx, by, hw, hh = BUTTON; p = press; stroke([(bx - hw, by - .05), (bx, by + .10), (bx + hw + .08, by + .02)], hh * 1.02, .15 - .07 * p, .5, ACCENT, 1, .1, seed=301, rim=.055, flat=.45)
    return gaussian_filter(h, .012 / D), np.clip(col, 0, 1), laid / clock * .7


def surface(h, col, kind):
    ny, nx = h.shape; V = np.c_[GX.ravel(), GY.ravel(), h.ravel()].astype(np.float32); i = np.arange(ny * nx).reshape(ny, nx); F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4).astype(np.int32)
    me = bpy.data.meshes.new('page'); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 4, dtype=np.int32)); me.update(calc_edges=True); me.shade_smooth()
    a = me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[col.reshape(-1, 3), np.ones(len(V))].astype(np.float32).ravel()); o = kit.link(bpy.data.objects.new('page', me)); me.materials.append(icing(kind)); return o
def icing(kind, c=None):
    m = bpy.data.materials.new(kind); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; I = b.inputs
    if c: I['Base Color'].default_value = (*lin(c), 1)
    else: n = t.nodes.new('ShaderNodeVertexColor'); n.layer_name = 'col'; t.links.new(n.outputs[0], I['Base Color'])
    f = kind == 'fondant'; I['Roughness'].default_value = .47 if f else .36; I['Subsurface Weight'].default_value = .32 if f else .5; I['Subsurface Radius'].default_value = (1, .55, .40); I['Subsurface Scale'].default_value = .055 if f else .085; I['Specular IOR Level'].default_value = .38 if f else .5
    x = t.nodes.new('ShaderNodeTexNoise'); x.inputs['Scale'].default_value = 38 if f else 26; x.inputs['Detail'].default_value = 5; g = t.nodes.new('ShaderNodeTexCoord'); t.links.new(g.outputs['Object'], x.inputs['Vector']); u = t.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value = .16 if f else .05; u.inputs['Distance'].default_value = .02; t.links.new(x.outputs[0], u.inputs['Height']); t.links.new(u.outputs[0], I['Normal']); return m


def pen(text, size, x, y):
    """The path the nozzle takes: every stroke of every letter in writing order, as (x, y, radius)."""
    import json; t = open(os.path.join(kit.HERE, '../../site/js/glyphs.js')).read(); G = json.loads(t[t.index('{', t.index('GLYPHS')):t.rindex('}') + 1]); at, out = 0, []
    for ch in text:
        g = G.get(ch)
        if not g: at += 260; continue
        out += [np.array([((p[0] + at) / 1000, p[1] / 1000, p[2] / 1000) for p in q]) * size for q in g['s'] if q]; at += g.get('w', 0) or max(p[0] for q in g['s'] if q for p in q) + 30
    P = np.vstack(out); c = (P[:, :2].min(0) + P[:, :2].max(0)) / 2; return [np.c_[q[:, :2] - c + (x, y), q[:, 2]] for q in out]
def pipe(h, col, laid, text, size, x, y, c, fat=1., paths=None, t0=.7, t1=.95, sink=.52, seed=0):
    """Icing leaves the nozzle as a soft rope and falls on whatever is there: the page's ridges, or a stroke laid a moment ago. It bends only so sharply, sinks in under its weight, and wets the icing it touches."""
    q = np.random.default_rng(seed + 77); rope = np.full(h.shape, -9., np.float32); when = laid.copy(); S = pen(text, size, x, y); total = sum(len(s) for s in S); done = 0; hs = gaussian_filter(h, .018 / D)
    for s in S:
        if len(s) < 2: s = np.vstack([s, s + (1e-3, 0, 0)])
        L = np.r_[0, np.cumsum(np.hypot(*np.diff(s[:, :2], axis=0).T))]; n = max(2, int(L[-1] / (D * .7))); u = np.linspace(0, L[-1], n); px, py, r = (np.interp(u, L, s[:, k]) for k in range(3)); w = gaussian_filter(q.standard_normal(n), 22, mode='nearest'); r = r * fat * (1 + (.035 * w / w.std() if n > 60 else 0)); lag = []; z = None; way = []
        for i in range(n):
            R = max(r[i], 2.2 * D); k = int(R / D) + 2; cx, cy = (px[i] - X[0]) / D, (py[i] - Y[0]) / D; ix, iy = int(round(cx)), int(round(cy))
            if not (k < ix < len(X) - k and k < iy < len(Y) - k): continue
            b = np.s_[iy - k:iy + k + 1, ix - k:ix + k + 1]; gx, gy = np.meshgrid(np.arange(ix - k, ix + k + 1) - cx, np.arange(iy - k, iy + k + 1) - cy); rho = np.hypot(gx, gy) * D / R; dome = np.sqrt(np.clip(1 - rho ** 2, 0, 1))
            while lag and lag[0][0] < i - 2.6 * R / (D * .7): _, bb, v = lag.pop(0); rope[bb] = np.maximum(rope[bb], v)
            under = np.maximum(hs[b], rope[b])[rho < .55]; rest = .5 * under.mean() + .5 * under.max(); bend = min(1, D / (R * 1.6)); z = rest if z is None else z + (rest - z) * bend * (1.6 if rest > z else 1)
            way.append((px[i], py[i], z + R * (.62 - sink), R)); v = np.where(rho < 1, z + R * (.62 - sink) + R * dome, -9); lag.append((i, b, v)); tt = t0 + (t1 - t0) * (done + i / n * len(s)) / total; when[b] = np.where((rho < 1) & (v > h[b]), tt, when[b])
        for _, bb, v in lag: rope[bb] = np.maximum(rope[bb], v)
        done += len(s)
        if paths is not None and way: paths.append((np.array(way), c, size))
    from scipy.ndimage import distance_transform_edt; on = rope > h; d = distance_transform_edt(~on) * D; R = size * .055; h = np.where(on, rope, h + .5 * R * np.exp(-(d / (.5 * R)) ** 2)); m = np.clip(gaussian_filter(on.astype(float), .7), 0, 1); f = gaussian_filter(h, .010 / D); h = f; return h, col * (1 - m[..., None]) + lin(c) * m[..., None], when


def ropes(paths, kind):
    """The piped lines as solid icing, melted together where they touch."""
    for key in dict.fromkeys((c, z) for _, c, z in paths):
        L = []; m = icing('piping' if kind == 'frosting' else 'fondant', key[0])
        for P, c, z in paths:
            if (c, z) != key: continue
            W = gaussian_filter(P, (min(4, len(P) / 8), 0), mode='nearest')[::3] if len(P) > 12 else P[[0, -1]] + ((0, 0, 0, 0), (1e-3, 0, 0, 0)); L.append(kit.tube([tuple(p[:3]) for p in W], 1, m, radii=list(W[:, 3]), res=6)); L += [kit.ball(p[3], tuple(p[:3]), m) for p in (W[0], W[-1])]
        bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in L]; bpy.context.view_layer.objects.active = L[0]; bpy.ops.object.convert(target='MESH'); bpy.ops.object.join(); o = bpy.context.view_layer.objects.active
        r = o.modifiers.new('melt', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = key[1] * .012; r.use_smooth_shade = True; f = o.modifiers.new('soft', 'SMOOTH'); f.iterations = 5; bpy.ops.object.convert(target='MESH')


def cake(turn=0, id='036', width=2.65, at=(0, .10, 1.25), tip=24, board=True, foot=None):
    had = set(bpy.context.scene.objects); import render; render.ALL[id][0](); new = [o for o in bpy.context.scene.objects if o not in had]
    if not board: [bpy.data.objects.remove(o) for o in new if o.type in ('MESH', 'CURVE') and o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith('board')]; new = [o for o in bpy.context.scene.objects if o not in had]
    bpy.context.view_layer.update(); P = np.vstack([np.array([o.matrix_world @ Vector(c) for c in o.bound_box]) for o in new if o.type in ('MESH', 'CURVE', 'FONT')]); lo, hi = P.min(0), P.max(0); s = width / np.hypot(*(hi - lo)[:2]) * 1.12; mid = (lo + hi) / 2
    if foot: at, mid = foot, mid * 0                                                 # stand it on its foot instead of hanging it by its middle
    e = kit.link(bpy.data.objects.new('hang', None)); az = math.radians(render.ALL[id][1].get('az', 0))
    def face(turn): e.matrix_world = Matrix.Translation(at) @ Matrix.Rotation(math.radians(-90 + tip), 4, 'X') @ Matrix.Rotation(math.radians(turn) - az, 4, 'Z') @ Matrix.Scale(s, 4) @ Matrix.Translation(-Vector((0, 0, mid[2])))
    for o in new:
        if not o.parent: o.parent = e
    face(turn); return face


def lights(w, samples, crop=None):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'; cy.samples = samples; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.max_bounces = 6; cy.diffuse_bounces = 3; cy.glossy_bounces = 3; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .03; sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ.get('THREADS', 4)); sc.render.use_persistent_data = True
    sc.render.resolution_x = w; sc.render.resolution_y = round(w * H / W); sc.render.film_transparent = False; sc.render.image_settings.file_format = 'PNG'; sc.view_settings.view_transform = 'Khronos PBR Neutral'; sc.view_settings.exposure = 0
    wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; bg = wd.node_tree.nodes.get('Background') or wd.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value = (1, .95, .93, 1); bg.inputs[1].default_value = .55
    c = bpy.data.cameras.new('c'); c.sensor_fit = 'VERTICAL'; c.sensor_height = 24; dist = 24; c.lens = 24 * dist / H; o = kit.link(bpy.data.objects.new('cam', c)); o.location = (0, 0, dist); c.clip_end = 100; sc.camera = o
    def lamp(loc, size, power, col): l = bpy.data.lights.new('l', 'AREA'); l.size = size; l.energy = power; l.color = col; q = kit.link(bpy.data.objects.new('l', l)); q.location = loc; q.rotation_euler = Vector(loc).to_track_quat('Z', 'Y').to_euler()
    lamp((-6, 8, 6.6), 3.4, 1500, (1, .94, .86)); lamp((7, -3, 8), 8, 420, (.88, .92, 1)); lamp((0, 9, 9), 5, 260, (1, .98, .96))
    if crop: x0, y0, x1, y1 = crop; sc.render.use_border = sc.render.use_crop_to_border = True; sc.render.border_min_x, sc.render.border_max_x, sc.render.border_min_y, sc.render.border_max_y = x0, x1, 1 - y1, 1 - y0
    return sc


TIP, BASE = 33, (0, -.62, .30)                                                    # how far the home page's cake leans back, and the middle of its foot
def nest(h, col, kind):
    """The home page's cake is pushed into the icing, which is heaved up into a hill under it and squeezed into a lip where they meet."""
    fr = kind == 'frosting'; t = math.radians(TIP); x, y = GX, GY - BASE[1]; e = np.hypot(x / 1.36, y / (1.36 * math.sin(t))) + 1e-6; d = (e - 1) * np.hypot(x, y) / e; d = d + .07 * soft(.45, 21) * step(0, .4, d); a = np.arctan2(y, x)
    plane = BASE[2] - y / math.tan(t); hold = 1 - step(-.05, 1.45, d); up = .16 * np.logaddexp(0, plane / .16)                      # eases off the page, no crease
    if fr: rough = .055 * np.sin(d * 15 + a * 2.2 + 1.1 * soft(.7, 23)) * step(.02, .25, d) * step(1.2, .5, d); lip = .11 * np.exp(-((d - .05) / .10) ** 2) * (1 + .35 * soft(.25, 25))
    else: rough = .022 * np.sin(a * 7 + 1.2 * soft(.9, 24)) * step(.03, .4, d) * step(1.3, .6, d); lip = .07 * np.exp(-((d - .05) / .12) ** 2) * (1 + .3 * soft(.3, 26))
    hill = np.maximum(up, 0) * hold; w = step(0, .5, hill); g = h * (1 - .45 * w) + hill + rough * step(0, .5, hill + .25 * hold) + lip * step(1.4, -.2, y); return gaussian_filter(g, .02 / D) * w + g * (1 - w)


def page(kind, press=0, place='home', paths=None):
    """Everything made of icing, as one surface: height, colour, and when each part of it was laid."""
    h, col, t = (fondant if kind == 'fondant' else frosting)(press)
    if place == 'home': h = nest(h, col, kind); rows = [("Charmaine's", .69, 3.02), ('Cakes', .69, 2.30)]; b = 'See the cakes'
    else: rows = [('Crown on a pillow', .47, 2.75)]; b = 'Back home'
    for i, (s, z, y) in enumerate(rows): h, col, t = pipe(h, col, t, s, z, 0, y, CREAM, 1.12, paths, .7 + .11 * i, .81 + .09 * i, seed=i)
    return pipe(h, col, t, b, .40, BUTTON[0], BUTTON[1] - .02, '#5a2413', .9, paths, .92, 1, .45, 9)
def bare(kind, press, place): h, col, t = (fondant if kind == 'fondant' else frosting)(press); return (nest(h, col, kind) if place == 'home' else h), col, when(kind, col, t)
def when(kind, col, t):
    if kind == 'fondant': return t
    a, b = sweeps(); return np.where(np.abs(col[..., 2] - lin(ACCENT)[2]) < .07, b, a)
def sweeps(n=6):
    """When the knife gets to each spot as the page is iced: broad sweeps to and fro, working down the board, then one short stroke for the button."""
    best = np.full(GX.shape, 9.); top = H / 2 + BLEED; tall = (H + 2 * BLEED) / n; wide = W + 2 * BLEED
    for k in range(n - 1, -1, -1):
        way = 1 if k % 2 == 0 else -1; q = np.random.default_rng(40 + k); mid = top - tall * (k + .5) + way * .10 * GX + .10 * np.sin(GX * 1.3 + k); v = (GY - mid) / (tall * .74); fine = gaussian_filter(q.standard_normal(GX.shape), (.012 / D, .5 / D), mode='wrap'); fine /= fine.std(); edge = .05 * soft(.25, 60 + k) + .015 * fine
        along = (GX * way + wide / 2) / wide - .10 * v ** 2 + .012 * fine; t = (k + np.clip(along, 0, 1)) / n; best = np.where((np.abs(v) + edge < 1), np.minimum(best, t), best)
    best = np.where(best > 1, 0, best) * .62; d = pill(*BUTTON, r=.12); u = np.clip((GX - BUTTON[0] + BUTTON[2] + .1) / (2 * BUTTON[2] + .2), 0, 1); return best, .63 + .06 * u


def build(kind, press=0, turn=0, with_cake=True, place='home', words=True):
    """The scene for the renderer. The ropes are drawn as solids; under them the page keeps its own colour, so no edge shows."""
    kit.reset(37); P = []; h, col, t = bare(kind, press, place)
    if words: h = np.clip(page(kind, press, place, P)[0], h, h + .022)
    surface(h, col, kind); ropes(P, kind) if words else None; return put(place, turn) if with_cake else None
def put(place, turn=0, lift=0): return cake(turn, at=(0, .10, 1.25 + lift)) if place != 'home' else cake(0, width=2.75, tip=TIP, board=False, foot=(BASE[0], BASE[1] + lift * .5, BASE[2] + lift))
def piped(h0, h1, t1):
    """When the piping reached each spot. The soft foot of a letter takes the time of the rope it belongs to."""
    from scipy.ndimage import distance_transform_edt
    d, near = distance_transform_edt(t1 < .7, return_indices=True); return np.where((h1 > h0 + .004) & (d * D < .12), t1[tuple(near)], 0)


def laying(kind, place, t, held={}):
    """One moment while the page is being made: icing behind the knife, bare board ahead of it."""
    if (kind, place) not in held: held[kind, place] = bare(kind, 0, place) + page(kind, 0, place)
    h0, c0, t0, h1, c1, t1 = held[kind, place]; t1 = piped(h0, h1, t1); rope = t1 > 0; a = step(0, .012, t - t0); b = step(0, .004, t - t1) * rope; front = np.exp(-(np.clip(t - t0, 0, 9) / .012) ** 2) * (t > t0) * (t < .75)
    h = h0 * a - .06 * (1 - a) + .07 * front; h = h + np.maximum(h1 - h0, 0) * b; col = lin('#fbf1e2') * (1 - a[..., None]) + c0 * a[..., None]; col = col * (1 - b[..., None]) + c1 * b[..., None]; kit.reset(37); surface(gaussian_filter(h, .008 / D), col, kind)
    if t > .86: put(place, 0, 2.6 * (1 - step(.86, 1, t)) ** 2)


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('kind'); p.add_argument('out'); p.add_argument('--w', type=int, default=390); p.add_argument('--samples', type=int, default=32); p.add_argument('--turn', type=float, default=0); p.add_argument('--press', type=float, default=0); p.add_argument('--place', default='home'); p.add_argument('--no-cake', action='store_true'); p.add_argument('--crop'); a = p.parse_args()
    build(a.kind, a.press, a.turn, not a.no_cake, a.place); sc = lights(a.w, a.samples, a.crop and [float(q) for q in a.crop.split(',')]); sc.render.filepath = os.path.abspath(a.out); bpy.ops.render.render(write_still=True)
