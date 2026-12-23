"""Frosting kit: procedural cake geometry and lighting for Blender (bpy).

Everything on the "wall" (the web page) lies in the XY plane, +Y is up the
screen and +Z points at the viewer. Light is a soft sun from the upper left and
the camera is orthographic, so every part is lit identically and strips tile.
"""
import bpy, math, os
import numpy as np
from mathutils import Vector
from scipy import ndimage as ndi
from scipy.spatial import cKDTree

OUT = os.environ.get("KITCHEN_OUT", "/tmp/kitchen")
SAMPLES = int(os.environ.get("KITCHEN_SAMPLES", "48"))
os.makedirs(OUT, exist_ok=True)


def lin(h):
    """#rrggbb to linear rgb"""
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)


# ---------- scene ----------
def reset(sun=(-.55, .75, .95), power=2.6, world=.62):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.cycles.samples = SAMPLES
    s.cycles.use_adaptive_sampling = True
    s.cycles.adaptive_threshold = .03
    s.cycles.use_denoising = True
    s.cycles.max_bounces = 6
    s.render.film_transparent = True
    s.view_settings.view_transform = "Standard"
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "RGBA"
    w = bpy.data.worlds.new("w"); s.world = w
    w.use_nodes = True
    n, l = w.node_tree.nodes, w.node_tree.links
    n.clear()
    # studio dome: bright soft window upper left, warm falloff elsewhere
    g = n.new("ShaderNodeTexCoord"); dot = n.new("ShaderNodeVectorMath"); dot.operation = "DOT_PRODUCT"
    dot.inputs[1].default_value = Vector((-.6, .65, .55)).normalized()
    r = n.new("ShaderNodeValToRGB")
    r.color_ramp.elements[0].position = 0.0; r.color_ramp.elements[0].color = (.60, .50, .48, 1)
    r.color_ramp.elements[1].position = .97; r.color_ramp.elements[1].color = (1.9, 1.85, 1.8, 1)
    e = r.color_ramp.elements.new(.80); e.color = (.85, .80, .78, 1)
    bg = n.new("ShaderNodeBackground"); bg.inputs[1].default_value = world
    o = n.new("ShaderNodeOutputWorld")
    l.new(g.outputs["Generated"], dot.inputs[0]); l.new(dot.outputs["Value"], r.inputs[0])
    l.new(r.outputs[0], bg.inputs[0]); l.new(bg.outputs[0], o.inputs[0])
    sd = bpy.data.lights.new("sun", "SUN"); sd.energy = power; sd.angle = math.radians(14)
    sd.color = (1, .965, .92)
    so = bpy.data.objects.new("sun", sd); s.collection.objects.link(so)
    so.rotation_euler = Vector(sun).to_track_quat("Z", "Y").to_euler()


def wall(size=200):
    """invisible page surface that only catches shadows"""
    me = bpy.data.meshes.new("wall")
    a = size
    me.from_pydata([(-a, -a, 0), (a, -a, 0), (a, a, 0), (-a, a, 0)], [], [(0, 1, 2, 3)])
    o = bpy.data.objects.new("wall", me); bpy.context.scene.collection.objects.link(o)
    o.is_shadow_catcher = True
    return o


def shoot(name, w, h, ppu, cx=0, cy=0, samples=None):
    s = bpy.context.scene
    c = bpy.data.cameras.new("cam"); c.type = "ORTHO"; c.ortho_scale = max(w, h)
    c.clip_end = 500
    o = bpy.data.objects.new("cam", c); s.collection.objects.link(o)
    o.location = (cx, cy, 60)
    s.camera = o
    s.render.resolution_x, s.render.resolution_y = round(w * ppu), round(h * ppu)
    if samples: s.cycles.samples = samples
    s.render.filepath = f"{OUT}/{name}.png"
    bpy.ops.render.render(write_still=True)
    return s.render.filepath


# ---------- materials ----------
def mat(color, rough=.42, sss=.35, scale=.12, coat=0, bump=.0, bscale=40, attr=None, spec=.5, sheen=0):
    m = bpy.data.materials.new("m"); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    p = n["Principled BSDF"]
    col = lin(color) if isinstance(color, str) else color
    p.inputs["Base Color"].default_value = (*col, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Subsurface Weight"].default_value = sss
    p.inputs["Subsurface Radius"].default_value = (1.0, .62, .45)
    p.inputs["Subsurface Scale"].default_value = scale
    p.subsurface_method = "BURLEY"   # several times quicker than the random walk
    p.inputs["Coat Weight"].default_value = coat
    p.inputs["Coat Roughness"].default_value = .08
    p.inputs["Specular IOR Level"].default_value = spec
    if sheen: p.inputs["Sheen Weight"].default_value = sheen
    if attr:
        a = n.new("ShaderNodeVertexColor"); a.layer_name = attr
        l.new(a.outputs["Color"], p.inputs["Base Color"])
    if bump:
        t = n.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = bscale; t.inputs["Detail"].default_value = 5
        c = n.new("ShaderNodeTexCoord"); b = n.new("ShaderNodeBump")
        b.inputs["Strength"].default_value = bump; b.inputs["Distance"].default_value = .02
        l.new(c.outputs["Object"], t.inputs["Vector"])
        l.new(t.outputs["Fac"] if "Fac" in t.outputs else t.outputs[0], b.inputs["Height"])
        l.new(b.outputs["Normal"], p.inputs["Normal"])
    return m


def cream(c="#fff4e4"):  return mat(c, rough=.40, sss=.45, scale=.10, bump=.10, bscale=26)
def glaze(c):            return mat(c, rough=.16, sss=.25, scale=.10, coat=.6)
def candy(c):            return mat(c, rough=.12, sss=.35, scale=.15, coat=1)


# ---------- meshes ----------
def mesh(name, v, f, m=None, smooth=True, colors=None):
    me = bpy.data.meshes.new(name)
    v = np.asarray(v, np.float32); f = np.asarray(f, np.int32)
    k = f.shape[1]
    me.vertices.add(len(v)); me.vertices.foreach_set("co", v.ravel())
    me.loops.add(f.size); me.loops.foreach_set("vertex_index", f.ravel())
    me.polygons.add(len(f)); me.polygons.foreach_set("loop_start", np.arange(0, f.size, k, dtype=np.int32))
    me.update(calc_edges=True)
    if smooth: me.polygons.foreach_set("use_smooth", np.ones(len(f), bool))
    if colors is not None:
        a = me.color_attributes.new("col", "FLOAT_COLOR", "POINT")
        a.data.foreach_set("color", np.c_[colors, np.ones(len(colors))].astype(np.float32).ravel())
    me.validate()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if m: me.materials.append(m)
    return o


def inst(o, loc=(0, 0, 0), rot=0, scale=1, m=None):
    c = o.copy()
    if m: c.data = o.data.copy(); c.data.materials.clear(); c.data.materials.append(m)
    c.location = loc
    c.rotation_euler = rot if isinstance(rot, tuple) else (0, 0, rot)
    c.scale = scale if isinstance(scale, tuple) else (scale,) * 3
    bpy.context.scene.collection.objects.link(c)
    return c


def sweep(path, radius, lobes=0, depth=.25, twist=0, seg=None, up=(0, 0, 1), m=None, name="sweep", sharp=1.6, wobble=0, seed=0):
    """Squeeze icing out of a star tip (lobes>0) or round tip along a path."""
    P = np.asarray(path, float); N = len(P)
    r = np.broadcast_to(np.asarray(radius, float), (N,)).copy()
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
    # parallel transport frame
    A = np.zeros_like(P); u = np.asarray(up, float)
    a = u - T[0] * (u @ T[0])
    if np.linalg.norm(a) < 1e-3: a = np.array([1., 0, 0]) - T[0] * T[0][0]
    A[0] = a / np.linalg.norm(a)
    for i in range(1, N):
        a = A[i - 1] - T[i] * (A[i - 1] @ T[i]); A[i] = a / (np.linalg.norm(a) + 1e-9)
    B = np.cross(T, A)
    seg = seg or (lobes * 14 if lobes else 28)
    th = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    tw = np.broadcast_to(np.asarray(twist, float), (N,)) if np.ndim(twist) else np.linspace(0, twist, N)
    ph = th[None] + 0 * tw[:, None]
    R = np.ones((N, seg))
    if lobes:
        c = np.abs(np.cos(lobes * (ph - tw[:, None]) / 2))
        R = 1 - depth * np.clip(1 - np.sqrt(c * c + .004), 0, 1) ** 1.15   # rounded lobes, tight creases
    if wobble:
        rng = np.random.default_rng(seed)
        nz = ndi.gaussian_filter(rng.standard_normal((N, seg)), (3, 2), mode=("nearest", "wrap"))
        R = R * (1 + wobble * nz / (nz.std() + 1e-9))
    V = P[:, None] + (r[:, None] * R)[..., None] * (np.cos(ph)[..., None] * A[:, None] + np.sin(ph)[..., None] * B[:, None])
    v = np.concatenate([V.reshape(-1, 3), P[:1], P[-1:]])
    i = np.arange(N - 1)[:, None] * seg; j = np.arange(seg); k = (j + 1) % seg
    f = np.stack([i + j, i + k, i + seg + k, i + seg + j], -1).reshape(-1, 4)
    c0, c1 = N * seg, N * seg + 1
    cap = [(c0, b, a, a) for a, b in zip(j, k)]
    e = (N - 1) * seg
    cap2 = [(c1, e + a, e + b, e + b) for a, b in zip(j, k)]
    o = mesh(name, v, f, m)
    return o


def spline(pts, n=200, closed=False):
    """Catmull-Rom through pts, resampled evenly"""
    p = np.asarray(pts, float)
    q = np.vstack([p[-1:], p, p[:2]]) if closed else np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for i in range(len(q) - 3):
        t = np.linspace(0, 1, 40, endpoint=False)[:, None]
        a, b, c, d = q[i:i + 4]
        out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    out = np.vstack(out + [q[-2][None]])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(out, axis=0), axis=1))]
    u = np.linspace(0, s[-1], n)
    return np.stack([np.interp(u, s, out[:, k]) for k in range(out.shape[1])], 1)


# ---------- piping nozzles ----------
def shell(m, L=1.0, R=.36, lobes=8, depth=.42, seed=0):
    """shell border unit: the icing wells up, curls over itself, then is pulled to a tail (+X to -X)"""
    p = spline([(.02, 0, .10), (.16, 0, .30), (.30, 0, .52), (.22, 0, .72), (.0, 0, .70), (-.26, 0, .50), (-.52, 0, .26), (-.80, 0, .10)], 130)
    p = p * [L, 1, R / .5]
    t = np.linspace(0, 1, 130)
    r = np.interp(t, [0, .06, .22, .42, .62, .82, 1], [.25, .55, .92, 1, .72, .36, .05]) * R
    r = ndi.gaussian_filter1d(r, 4, mode="nearest"); r[-1] = .008
    return sweep(p, r, lobes, depth, twist=.12, m=m, name="shell", wobble=.007, seed=seed)


def kiss(m, R=.5, H=.75, turns=2.6, lobes=7, depth=.42, tube=.48, seed=0):
    """star-tip swirl standing on the wall, peak toward the viewer"""
    t = np.linspace(0, 1, 420)
    a = t * turns * 2 * np.pi
    k = (1 - t) ** .8
    rr = R * (1 - tube) * k
    z = R * tube * .75 + (H - R * tube) * t ** 1.15
    r = R * tube * (.20 + .80 * k) * np.clip((1 - t) * 10, .02, 1) ** .7 * np.clip(t * 25 + .2, 0, 1) ** .5
    lean = .05 * R * t ** 4
    return sweep(np.c_[rr * np.cos(a) + lean, rr * np.sin(a), z], r, lobes, depth, twist=turns * 2.4, m=m, name="kiss", wobble=.008, seed=seed)


def rosette(m, R=.6, turns=2.1, lobes=7, depth=.42, seed=0):
    """flat rose swirl: starts proud in the middle, winds outward and tucks under"""
    t = np.linspace(0, 1, 460)
    a = -t ** .85 * turns * 2 * np.pi + .4
    rr = R * .66 * t ** .8
    r = R * .36 * (.80 + .20 * t) * np.clip((1 - t) * 8, .03, 1) ** .6 * np.clip(t * 14 + .25, 0, 1) ** .6
    z = R * .30 + .42 * R * (1 - t) ** 1.1
    return sweep(np.c_[rr * np.cos(a), rr * np.sin(a), z], r, lobes, depth, twist=8, m=m, name="rosette", wobble=.008, seed=seed)


def rope(m, length, R=.16, pitch=.42, lobes=6, x0=0, depth=.4):
    """coiled rope along X, periodic with pitch"""
    n = int(length / pitch * 40); x = np.linspace(0, length, n)
    a = 2 * np.pi * x / pitch
    p = np.c_[x + x0, R * .5 * np.cos(a), R * .95 + R * .5 * np.sin(a)]
    return sweep(p, R * .74, lobes, depth, m=m, name="rope")


def lathe(prof, m=None, seg=96, name="lathe", scallop=None):
    """spin (r, z) points round Z; scallop=(count, amount, start index) waves the rim"""
    p = np.asarray(prof, float); N = len(p)
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    k = np.ones((N, seg))
    if scallop:
        c, amt, i0 = scallop
        k[i0:] += amt * np.clip(np.arange(N - i0) / 4, 0, 1)[:, None] * np.abs(np.cos(c * a / 2)) ** .7
    v = np.stack([p[:, :1] * k * np.cos(a), p[:, :1] * k * np.sin(a), np.repeat(p[:, 1:], seg, 1)], -1).reshape(-1, 3)
    i = np.arange(N - 1)[:, None] * seg; j = np.arange(seg); q = (j + 1) % seg
    return mesh(name, v, np.stack([i + j, i + q, i + seg + q, i + seg + j], -1).reshape(-1, 4), m)


def ball(m, r=.1, seg=32):
    t = np.linspace(0, np.pi, seg // 2 + 1)
    return lathe(np.c_[r * np.sin(t) + 1e-5, -r * np.cos(t)], m, seg, "ball")


def cherry(m, stem_m, R=.3, stem=True, seed=0):
    """returns [fruit, stem]; sits on z=0, stem up"""
    t = np.linspace(0, np.pi, 60)
    r = R * np.sin(t) ** .92 * (1 + .05 * np.cos(t)); z = -R * .93 * np.cos(t)
    z = z - R * .34 * np.exp(-(r / (R * .30)) ** 2) * (t > np.pi / 2)
    out = [lathe(np.c_[r + 1e-5, z + R * .93], m, 72, "cherry")]
    if stem:
        rng = np.random.default_rng(seed); b = rng.uniform(.5, .9)
        u = np.linspace(0, 1, 50)[:, None]
        p = np.array([[0, 0, R * 1.42]]) + u * [[0, 0, R * 2.5]] + u ** 2 * [[b * R * 1.5, .3 * R, -.4 * R]]
        rr = R * (.045 + .05 * np.exp(-((1 - u[:, 0]) / .05) ** 2) + .02 * np.exp(-(u[:, 0] / .06) ** 2))
        out.append(sweep(p, rr, m=stem_m, seg=12, name="stem"))
    return out


def ribbon(path, width, side, m, thick=.02, cup=.0, name="ribbon", nq=9):
    """flat strip along a path; side = per-point width direction; solidified"""
    P = np.asarray(path, float); S = np.asarray(side, float); N = len(P)
    S = np.broadcast_to(S, P.shape); S = S / np.linalg.norm(S, axis=1, keepdims=True)
    w = np.broadcast_to(np.asarray(width, float), (N,))
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
    Nn = np.cross(T, S)
    q = np.linspace(-.5, .5, nq)
    V = P[:, None] + (w[:, None] * q)[..., None] * S[:, None] + (w[:, None] * cup * (4 * q * q - 1))[..., None] * Nn[:, None]
    return sheet(V, m, thick, name)


def sheet(V, m, thick=.02, name="sheet", closed=False):
    """grid of points (N, Q, 3) to a soft-edged solid sheet"""
    N, Q = V.shape[:2]
    i = np.arange(N * Q).reshape(N, Q)
    if closed: i = np.vstack([i, i[:1]])
    f = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    o = mesh(name, V.reshape(-1, 3), f, m)
    s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = thick; s.offset = 0
    b = o.modifiers.new("b", "SUBSURF"); b.levels = b.render_levels = 1
    return o


# ---------- heightfields ----------
def field(H, cell, m, x0=None, y0=None, cut=None, colors=None, name="field"):
    """heightmap (row 0 = top) to mesh; vertices with cut=False are dropped"""
    h, w = H.shape
    x0 = -w * cell / 2 if x0 is None else x0
    y0 = h * cell / 2 if y0 is None else y0
    X = x0 + (np.arange(w) + .5) * cell; Y = y0 - (np.arange(h) + .5) * cell
    v = np.stack([np.broadcast_to(X, (h, w)), np.broadcast_to(Y[:, None], (h, w)), H], -1).reshape(-1, 3)
    i = np.arange(h * w).reshape(h, w)
    f = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    c = colors.reshape(-1, 3) if colors is not None else None
    if cut is not None:
        ok = cut.ravel(); f = f[ok[f].all(1)]
        used = np.zeros(len(v), bool); used[f] = True
        re = np.cumsum(used) - 1; v = v[used]; f = re[f]
        if c is not None: c = c[used]
    return mesh(name, v, f, m, colors=c)


def puff(mask, cell, R, H=None, soft=1.5, power=2.0):
    """inflate a 2D mask (float 0..1) into a pillowy solid. returns height, cut"""
    m = ndi.gaussian_filter(mask.astype(float), soft) > .5
    d = ndi.distance_transform_edt(m) * cell
    t = np.clip(d / R, 0, 1)
    h = (H or R) * (1 - (1 - t) ** power) ** (1 / power)
    h = ndi.gaussian_filter(h, soft * .8)
    return np.where(m, h, 0), m


def noise(n, k, seed=0, m=None, aniso=(1, 1)):
    """periodic band-limited noise, unit std, feature size n/k"""
    m = m or n
    rng = np.random.default_rng(seed)
    F = np.fft.fft2(rng.standard_normal((n, m)))
    fy = np.fft.fftfreq(n) * n * aniso[1]; fx = np.fft.fftfreq(m) * n * aniso[0]
    q = np.hypot(fy[:, None], fx[None])
    F *= np.exp(-(q / k) ** 2); F[0, 0] = 0
    z = np.fft.ifft2(F).real
    return z / z.std()


def worley(n, count, seed=0, m=None, k=1):
    m = m or n
    rng = np.random.default_rng(seed)
    p = rng.random((count, 2)) * [n, m]
    t = cKDTree(p, boxsize=[n, m])
    g = np.stack(np.meshgrid(np.arange(n), np.arange(m), indexing="ij"), -1).reshape(-1, 2)
    d, i = t.query(g, k=k)
    return d.reshape((n, m) + ((k,) if k > 1 else ())), (i.reshape((n, m) + ((k,) if k > 1 else ())), rng)
