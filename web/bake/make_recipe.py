"""make_recipe.py: any of the cakes, made by hand in about thirty pictures, as if someone had photographed the table every few minutes.

The finished cake is built once by its own model. Every object in it is sorted into a kind, and each kind has its own way of arriving:
  board   put down a little askew, then straightened
  body    a rough buttercream block set down off true; the fondant sheet laid over it with its hem in folds; one side smoothed down, then the other; then any quilting pressed in
  lump    a shape modelled from a ball: a different handled shape in every picture
  strip   anything that goes round the cake: held at one end, taken round, its loose end standing off
  line    piping and wire: as long as what has been piped so far
  cut     flat shapes: touching but crooked, then nudged true
  text    one letter at a time
  small   pearls, dots, shells: in runs, the newest ones not quite in line
  flower  outer petals first, then the inside
Gold and painted pictures go on last, brushed over white fondant. Things on top of the cake come after everything below.
"""
from make_film import *
PI, TAU = math.pi, math.tau
CREAM = '#efe2c8'


def painted(m):
    """Give a paint a white fondant underneath it; how much has been brushed on is each object's own number, 'paint'."""
    if m is None or 'over' in m: return
    m['over'] = 1; t = m.node_tree; N, L = t.nodes, t.links; out = next(n for n in N if n.type == 'OUTPUT_MATERIAL'); b = N['Principled BSDF']; w = N.new('ShaderNodeBsdfPrincipled'); w.inputs['Base Color'].default_value = kit.lin('#f4eee0'); w.inputs['Roughness'].default_value = .5; w.inputs['Subsurface Weight'].default_value = .3; w.inputs['Subsurface Radius'].default_value = (1, .55, .35); w.inputs['Subsurface Scale'].default_value = .055
    if b.inputs['Normal'].is_linked: L.new(b.inputs['Normal'].links[0].from_socket, w.inputs['Normal'])
    a = N.new('ShaderNodeAttribute'); a.attribute_type = 'OBJECT'; a.attribute_name = 'paint'; tc = N.new('ShaderNodeTexCoord'); g = N.new('ShaderNodeNewGeometry'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.6, 1.6, 13); mp.inputs['Rotation'].default_value = (.25, .2, 0); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1; n.inputs['Detail'].default_value = 3; L.new(g.outputs['Position'], mp.inputs[0]); L.new(mp.outputs[0], n.inputs['Vector'])
    def do(op, x, y, z=None):
        q = N.new('ShaderNodeMath'); q.operation = op
        for k, v in enumerate((x, y, z)):
            if v is None: continue
            if hasattr(v, 'default_value') or hasattr(v, 'links'): L.new(v, q.inputs[k])
            else: q.inputs[k].default_value = v
        return q.outputs[0]
    dot = N.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'; dot.inputs[1].default_value = (.62, .10, .28); L.new(tc.outputs['Generated'], dot.inputs[0]); edge = do('MULTIPLY_ADD', n.outputs[0], .55, dot.outputs['Value'])                       # left to right and a little upward, the edge broken into strokes
    q = N.new('ShaderNodeMapRange'); q.inputs['From Min'].default_value = -.02; q.inputs['From Max'].default_value = .05; L.new(do('SUBTRACT', do('MULTIPLY_ADD', a.outputs['Fac'], 1.45, .02), edge), q.inputs[0]); x = N.new('ShaderNodeMixShader'); L.new(q.outputs[0], x.inputs[0]); L.new(w.outputs[0], x.inputs[1]); L.new(b.outputs[0], x.inputs[2]); L.new(x.outputs[0], out.inputs[0])
def isgold(m): return m is not None and m.name.startswith('lustre')
def pictured(m): return m is not None and m.use_nodes and any(n.type == 'TEX_IMAGE' for n in m.node_tree.nodes)


def noise3(P, f, s):
    """Slow bumps, different for every s."""
    r = np.random.default_rng(int(s)); o = np.zeros(len(P))
    for _ in range(9): k = r.normal(0, f, 3); o += np.sin(P @ k + r.uniform(0, TAU))
    return o / 3
def relaxed(V, E, n=60):
    """The same surface with its pattern smoothed away. Points lying on one another move together; open edges stay put."""
    from scipy.sparse import coo_matrix, diags
    from scipy.spatial import cKDTree; from scipy.sparse.csgraph import connected_components
    p = cKDTree(V).query_pairs(1.5e-3, output_type='ndarray'); m, i = connected_components(coo_matrix((np.ones(len(p)), (p[:, 0], p[:, 1])), (len(V), len(V)))); e = i[E]; e = e[e[:, 0] != e[:, 1]]; e = np.unique(np.sort(e, 1), axis=0); A = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (m, m)); A = (A + A.T).tocsr(); d = np.asarray(A.sum(1)).ravel(); W = diags(1 / np.maximum(d, 1)) @ A; Q = np.zeros((m, 3)); Q[i] = V; Q0 = Q.copy(); low = Q[:, 2] < Q[:, 2].min() + .02 * np.ptp(Q[:, 2])
    for _ in range(n): Q = .5 * Q + .5 * (W @ Q); Q[low] = Q0[low]
    return Q[i]


class Obj:
    def __init__(s, o, n, group):
        s.o, s.n, s.group = o, n, group; s.m = o.matrix_world.copy(); s.name = o.name.split('.')[0]; s.type = o.type; s.shared = o.type == 'MESH' and o.data.users > 1
        B = np.array([s.m @ Vector(c) for c in o.bound_box]); s.lo, s.hi = B.min(0), B.max(0); s.c, s.ext = (s.lo + s.hi) / 2, s.hi - s.lo; s.size = float(np.linalg.norm(s.ext)); s.mat = o.material_slots[0].material if o.material_slots else None; s.kind = 'cut'; s.t = 0; s.V = s.P = None; s.paint = None
        if o.type == 'CURVE' and o.data.dimensions == '3D' and len(o.data.splines) == 1:
            p = o.data.splines[0].points; a = np.empty(len(p) * 4, np.float32); p.foreach_get('co', a); s.P = a.reshape(-1, 4).astype(float); s.cyc = o.data.splines[0].use_cyclic_u; d = np.linalg.norm(np.diff(s.P[:, :3], axis=0), axis=1); s.D = np.r_[0, np.cumsum(d)]; s.len = float(s.D[-1]) * s.m.to_scale()[0]
    def world(s):
        if s.V is None: s.V = kit.verts(s.o) @ np.array(s.m)[:3, :3].T + np.array(s.m)[:3, 3]; s.inv = np.array(s.m.inverted())
        return s.V
    def setw(s, V): kit.set_verts(s.o, V @ s.inv[:3, :3].T + s.inv[:3, 3]); s.bent = V is not s.V
    def points(s, P): s.o.data.splines[0].points.foreach_set('co', np.c_[P, np.ones(len(P))].astype(np.float32).ravel()); s.o.data.update_tag()
    def dress(s, m): sl = s.o.material_slots[0]; sl.link = 'OBJECT'; sl.material = m


def sort(cake):
    """Flatten the groups, then say what kind of thing each object is."""
    sc = bpy.context.scene; bpy.context.view_layer.update(); L = []
    for o in list(sc.collection.objects):
        thick = o.type == 'CURVE' and (o.data.dimensions == '2D' or o.data.bevel_depth > .25) and min(o.dimensions) > .22 and max(o.dimensions) > 1.2          # a whole cake cut to an outline
        if o.type == 'FONT' or thick or (o.type == 'CURVE' and o.data.dimensions == '3D' and len(o.data.splines) != 1):      # letters become solid so each can be moved
            p = o.parent; mw = o.matrix_world.copy(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); ms = [x.material for x in o.material_slots]; q = bpy.data.objects.new(o.name.split('.')[0], me); o['new'] = q; q['thick'] = 1 if thick else 0; q['old'] = 1; sc.collection.objects.link(q); q.parent = p; bpy.context.view_layer.update(); q.matrix_world = mw
            if not len(me.materials) and ms: me.materials.append(ms[0])
    bpy.context.view_layer.update()
    for o in list(sc.collection.objects):
        if 'old' in o or o.type not in ('MESH', 'CURVE', 'FONT') or getattr(o, 'is_shadow_catcher', False) or o.hide_render: continue
        g = []; p = o.parent
        while p: g.append(p.name); p = p.parent
        q = o['new'] if 'new' in o else o; L.append((q, g))
        if q is not o: o.hide_render = True
    for i in range(len(L) - 1, 0, -1):                                                # the top and the bottom half of a pillow are one lump
        (p, g), (q, h) = L[i - 1], L[i]
        if p.type == q.type == 'MESH' and g == h and p.data.users == q.data.users == 1 and min(len(p.data.vertices), len(q.data.vertices)) > 5000 and min(p.dimensions[:2]) > 1 and max(abs(p.dimensions[k] - q.dimensions[k]) for k in (0, 1)) < .02 and p.material_slots[0].material == q.material_slots[0].material and (p.matrix_world.translation - q.matrix_world.translation).length < 1e-4 and abs(p.bound_box[0][2] - q.bound_box[0][2]) > .05:
            with bpy.context.temp_override(active_object=p, selected_editable_objects=[p, q]): bpy.ops.object.join()
            L.pop(i)
    bpy.context.view_layer.update(); A = [Obj(o, i, g) for i, (o, g) in enumerate(L)]
    for a in A: a.o.parent = None; a.o.matrix_world = a.m
    bpy.context.view_layer.update(); return A


class Cake:
    def __init__(s, id, film, N=31, way='timelapse'):
        s.id, s.film, s.N, s.way = id, film, N, way; r = s.r = np.random.default_rng(int(id)); s.A = sort(s); s.cream = kit.mat('cream', CREAM, bump=1.4); lo, hi = np.min([a.lo for a in s.A], 0), np.max([a.hi for a in s.A], 0); s.big = float(max((hi - lo)[:2])); zall = hi[2]
        # ---- kinds
        for a in s.A:
            flat_ = a.ext[2] < .22 and a.hi[2] < .14; wide = max(a.ext[:2])
            if a.c[2] < .0 or (wide > .85 * s.big and a.ext[2] < .22 * wide and a.lo[2] < .06) or (flat_ and wide > .55 * s.big) or (a.mat and a.mat.name.startswith('china') and wide > .6 * s.big and a.lo[2] < -.1): a.kind = 'board'; continue
            if a.name in ('text',): a.kind = 'text'; continue
            if a.P is not None: a.kind = 'line' if a.len > .30 else 'small'; continue
            if a.name in ('ball', 'shell', 'ros', 'st') or a.shared: a.kind = 'small' if a.size < 1.0 else 'lump'; continue
            if a.o.get('thick'): a.kind = 'body'; continue
            if a.type == 'CURVE' or a.name == 'cut': a.kind = 'cut'; continue
            V = a.world(); r_ = np.hypot(V[:, 0] - (0 if abs(a.c[0]) < .1 else a.c[0]), V[:, 1] - (0 if abs(a.c[1]) < .1 else a.c[1])); round_ = abs(a.ext[0] - a.ext[1]) < .12 * wide and wide > .5
            if a.name in ('tier', 'slab') and min(a.ext) > .22 and a.size > .8: a.kind = 'body' if min(a.ext[:2]) > .35 * a.ext[2] else 'cut'
            elif round_ and np.ptp(r_) < .30 * r_.max() + .05 and a.name != 'tier': a.kind = 'strip'
            elif a.name == 'piped' or a.name == 'tier' or a.name == 'slab': a.kind = 'cut'
            elif min(a.ext) > .20 and a.size > .9 and len(V) > 260 and not any(m.type == 'SOLIDIFY' for m in a.o.modifiers): a.kind = 'lump'
            else: a.kind = 'petal'
        vol = lambda a: float(np.prod(np.maximum(a.ext, .05))); solid_ = [a for a in s.A if a.kind in ('body', 'lump')]; top = max([vol(a) for a in solid_] or [1])
        for a in solid_:
            if vol(a) < .07 * top: a.kind = 'lump' if a.kind == 'lump' and a.size > .55 and not a.shared else 'cut'
        for a in solid_:                                                              # a bottle or a pram beside or on the cake is brought in made, not grown there
            if a.name not in ('tier', 'slab') and .07 * top <= vol(a) < (.6 if a.name == 'tube' else .2) * top: a.kind = 'cut'
        if way == 'pieces':                                                           # nothing is shaped: every part is brought in made, in the order it is built
            for a in solid_: a.kind = 'cut'
        main = [] if way == 'pieces' else [a for a in s.A if a.kind in ('body', 'lump') and vol(a) >= .07 * top] or sorted(s.A, key=vol)[-1:]
        for a in main:
            if way == 'moulded' and a.kind == 'body': a.kind = 'lump'                       # shaped from a ball whatever it is
            if way == 'covered' and a.kind == 'lump' and not a.shared and a.name != 'ball' and not a.group: a.kind = 'body'      # a sheet over it, whatever it is
        main.sort(key=lambda a: (a.kind == 'lump' and bool(a.group), a.name == 'ros', round(a.lo[2] / .12), a.n)); s.main = main; sky = max([a.hi[2] for a in main] or [9])
        # ---- when. Boards; then the bodies one after another; then the rest in the order the model lays them, so whatever a piece rests on is always there first
        B = [a for a in s.A if a.kind == 'board']; [setattr(a, 't', -1 if a.size > .5 * s.big else .6) for a in B]; nb = len(main) or 1; each = float(np.clip(12.5 / nb, .55, 4.4 if nb == 1 else 3.4)); t = 1.
        for a in main: a.t = int(t); a.each = max(1, round(each)); t += each * (.8 + .4 * r.random())
        s.start = t + .3; rest = [a for a in s.A if a.kind != 'board' and a not in main]; units = {}
        for a in rest: units.setdefault(a.group[-1] if a.group else ('o', a.n), []).append(a)
        U = []; big_main = {g for a in main for g in a.group}
        for k, u in units.items():
            petals = sum(a.kind == 'petal' for a in u); whole = not isinstance(k, tuple) and k not in big_main and (petals > .4 * len(u) or np.linalg.norm(np.max([a.hi for a in u], 0) - np.min([a.lo for a in u], 0)) < .34 * s.big); c = np.mean([a.c for a in u], 0); lo_ = min(a.lo[2] for a in u)
            for a in u: a.unit = u if whole else [a]; a.pivot = c if whole else a.c
            rank = 3 if lo_ > sky - .12 else 2 if u[0].kind == 'text' else 1.5 if petals > 3 else 1
            U += [(rank, u[0].n, u)] if whole or k in big_main else [(rank, a.n, [a]) for a in u] if isinstance(k, tuple) else [(rank, u[0].n, u)]
        U.sort(key=lambda q: q[:2]); runs = []
        pe = [k for k, q in enumerate(U) if len(q[2]) == 1 and q[2][0].kind == 'petal']
        if len(pe) > 30:                                                              # a ruffle goes on from the bottom row up, each row round the cake
            o = sorted((U[k] for k in pe), key=lambda q: (q[0], round(q[2][0].c[2] / (.07 * s.big)), math.atan2(q[2][0].c[1], q[2][0].c[0]) % TAU))
            for k, q in zip(pe, o): U[k] = q
        for rank, n, u in U:
            a = u[0]; span = float(np.linalg.norm(np.max([b.hi for b in u], 0) - np.min([b.lo for b in u], 0))); key = (rank, a.kind, a.mat.name if a.mat else '', round(math.log(a.size + .01) * 1.5)) if len(u) == 1 else (rank, 'small', a.mat.name if a.mat else '') if span < .22 * s.big else (n,)       # a row of little flowers is one run, not a run each
            if runs and runs[-1][0] == key: runs[-1][1].append(u)
            else: runs.append((key, [u]))
        w = [min(len(q) * (.12 + .5 * max(np.linalg.norm(np.max([a.hi for a in u], 0) - np.min([a.lo for a in u], 0)) for u in q) / s.big), 2.6) if len(q) > 1 else max(.22 + .9 * min(1, np.linalg.norm(np.max([a.hi for a in q[0]], 0) - np.min([a.lo for a in q[0]], 0)) / s.big), min(.7 + .012 * len(q[0]), 3.6) if len(q[0]) > 12 and np.linalg.norm(np.max([a.hi for a in q[0]], 0) - np.min([a.lo for a in q[0]], 0)) > .45 * s.big else 0) for _, q in runs]      # a whole cake of ruffles is made over many pictures, not in two
        gold = [a for a in s.A if ((a.kind != 'board' and a.size < .95 * s.big) or (a.kind == 'board' and isgold(a.mat) and a.hi[2] - a.lo[2] > .12)) and (isgold(a.mat) or (a.type != 'CURVE' and pictured(a.mat)))]; s.painting = 3.4 if gold else 0; end = N - 3.2 - s.painting * .55; k = (end - s.start) / max(sum(w), .01); t = s.start
        for (key, q), wi in zip(runs, w):
            for j, u in enumerate(q):
                if len(u) > 4 and any(a.kind == 'petal' for a in u): u.sort(key=lambda a: (a.kind != 'petal', a.n) if len(u) < 24 else (a.kind != 'petal', round(a.c[2] / (.07 * s.big)), math.atan2(a.c[1], a.c[0]) % TAU))       # rows from the bottom up, each row round the cake
                jit = r.normal(0, .25)
                for i, a in enumerate(u): a.t = t + wi * k * (j + (i / len(u)) * min(1, (2.4 if len(u) < 24 else 99) / (wi * k + .01)) * (len(u) > 4)) / len(q); a.jit = jit; a.each = 1 if wi * k / len(q) < 1.1 else 2 if wi * k / len(q) < 2.4 else 3
            t += wi * k
        for a in rest: a.t = max(1, math.ceil(a.t + a.jit))
        paints = {a.mat.name for a in gold}; late = [a for a in s.A if a not in gold and a.kind != 'board' and a.mat is not None and a.mat.name in paints]; gold += late                    # whatever shares a paint is brushed too, however big or flat: left out, it stood white until the last picture
        if late: print('also brushed', [(a.kind, a.name, a.mat.name) for a in late][:6], flush=True)
        for a in gold: painted(a.mat); a.paint = a.t + 1.6 if a not in main and pictured(a.mat) else max(a.t + (a.each if a in main else 0) + 1.2, N - 2.6 - s.painting + 2.2 * (1 - (a.c[2] / max(zall, .1))) * .8 + r.uniform(-.2, .2)) if a not in main else a.t + a.each - .2; a.paint = min(a.paint, N - 3.4)
        s.runs = runs
        # ---- each one's own small mistake
        for a in s.A: q = np.random.default_rng(a.unit[0].n + 77 if hasattr(a, 'unit') else a.n + 77); a.off = q.normal(0, 1, 6); a.slow = q.random() < .45
        for a in main:
            V = a.world(); E = np.empty(len(a.o.data.edges) * 2, np.int32); a.o.data.edges.foreach_get('vertices', E); a.flat = relaxed(V, E.reshape(-1, 2)); a.pattern = np.abs(a.flat - V).max(1).mean() > .004 and a.o.data.vertices[0] is not None
        for a in s.A:
            if a.kind == 'text': s.letters(a)
        for a in main: a.strip = s.strip_for(a) if a.kind == 'body' and way in ('covered', 'timelapse') else None
    def strip_for(s, a):
        """The fondant that was left hanging at the foot, cut off with a knife: a ragged band lying flat round the footprint. None if the body has no round foot."""
        V = a.world(); z0, h = a.lo[2], max(a.ext[2], .05); low = V[V[:, 2] < z0 + .06 * h]
        if len(low) < 8 or a.mat is None: return None
        c = low[:, :2].mean(0); d = low[:, :2] - c; th = np.arctan2(d[:, 1], d[:, 0]); r = np.hypot(*d.T); nb = 96; b = ((th + PI) / TAU * nb).astype(int) % nb; R = np.full(nb, np.nan)
        for i in range(nb):
            if (b == i).any(): R[i] = r[b == i].max()
        ok = ~np.isnan(R)
        if ok.sum() < nb // 3: return None
        R = np.interp(np.arange(nb), np.where(ok)[0], R[ok], period=nb); R = (np.roll(R, 1) + 2 * R + np.roll(R, -1)) / 4; g = (np.arange(nb) + .5) / nb * TAU - PI; q = np.random.default_rng(a.n + 5); w1 = (.030 + .018 * np.sin(g * 3 + q.uniform(0, 6)) + .012 * np.sin(g * 7 + q.uniform(0, 6))) * s.big
        P = [np.stack([c[0] + (R + w0) * np.cos(g), c[1] + (R + w0) * np.sin(g), np.full(nb, z0 + .006)], 1) for w0 in (.008 * s.big, .008 * s.big + w1)]; V2 = np.vstack(P); F = [(i, (i + 1) % nb, nb + (i + 1) % nb, nb + i) for i in range(nb)]
        m = s.cream if pictured(a.mat) else a.mat; o = kit.mesh(V2, F, m, smooth=False); mo = o.modifiers.new('thick', 'SOLIDIFY'); mo.thickness = .012 * s.big; mo.offset = 1; o.hide_render = True; o['rest'] = 1; a.sV, a.sth, a.sc = V2, np.r_[g, g], c; return o
    def trim(s, a, age, done, root):
        """After the sheet is smoothed the hem is cut off at the foot; the strip lies a moment, then one end is lifted and it is taken away."""
        o = a.strip
        if o is None: return
        tf = age - a.each - (1 if a.pattern else 0); o.hide_render = done or tf not in (0, 1)
        if o.hide_render: return
        W = a.sV.copy(); p = 0. if tf == 0 else .62; f = ((a.sth + PI) % TAU) / TAU; up = smooth((p * 1.6 - f) / .35) * .05 * s.big; out = W[:, :2] - a.sc; out = out / (np.linalg.norm(out, axis=1, keepdims=True) + 1e-9); W[:, 2] += up + .004 * s.big * (tf == 0); W[:, :2] += out * (up * 1.1)[:, None]; kit.set_verts(o, W); o.matrix_world = root
    def letters(s, a):
        from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
        V = a.world(); E = np.empty(len(a.o.data.edges) * 2, np.int32); a.o.data.edges.foreach_get('vertices', E); E = E.reshape(-1, 2); n, lab = connected_components(coo_matrix((np.ones(len(E)), E.T), (len(V), len(V)))); L = kit.verts(a.o) if not a.group else V; u = np.arctan2(V[:, 0], -V[:, 1]) * 2 + V[:, 0] if a.ext[1] > .3 * a.ext[0] and abs(V[:, 0]).max() < 1.4 and np.hypot(V[:, 0], V[:, 1]).min() > .5 else V @ np.array(a.m)[:3, 0]; C = np.array([u[lab == i].mean() for i in range(n)]); o = np.argsort(np.argsort(C)); a.lab = o[lab]; a.nl = n; a.each = int(np.clip(round(n / 4), 1, 4))

    # ---------------------------------------------------------------- one picture
    def pose(s, i):
        N = s.N; done = i >= N - 2; hand = np.random.default_rng(900 + i); live = 0 if done else min(1, (N - 3 - i) / 6 + .25); root = Matrix.Translation(hand.normal(0, .0022 * s.big, 3) * (1, 1, 0) * live) @ Matrix.Rotation(float(hand.normal(0, .007)) * live, 4, 'Z')
        for a in s.A:
            age = i - a.t; on = age >= 0 or done; a.o.hide_render = not on
            if not on: continue
            if a.paint is None and a.kind == 'board' and isgold(a.mat): a.o['paint'] = 1.       # a gold board was bought gold; only what is made is painted
            if a.paint is not None: a.o['paint'] = 1. if done else float(np.clip((i - a.paint + .5) / 2.1, 0, 1)); a.o.update_tag()
            M = Matrix(); T = lambda d, rot, about: Matrix.Translation(Vector(d)) @ Matrix.Translation(Vector(about)) @ rot @ Matrix.Translation(-Vector(about)); q = a.off
            if a.kind == 'board' and not done:
                if a.size > .5 * s.big and i == 0: M = Matrix.Rotation(.07, 4, 'Z') @ Matrix.Translation((.02 * s.big, -.012 * s.big, 0))
            elif a in s.main: M = s.body(a, i, age, done, hand); s.trim(a, age, done, root)
            elif not done:
                k = 1. if age == 0 else .4 if age == 1 and a.slow else 0.
                if a.kind == 'strip': s.round(a, age, hand)
                elif a.kind == 'line' and len(a.unit) == 1: s.line(a, age)
                elif a.kind == 'text': s.text(a, age)
                if a.kind not in ('strip', 'text') and not (a.kind == 'line' and len(a.unit) == 1) and k:
                    z = float(np.linalg.norm(np.max([b.hi for b in a.unit], 0) - np.min([b.lo for b in a.unit], 0))); c = a.pivot; rad = np.hypot(c[0], c[1]); amp = min(.10 * z + .012, .07 * s.big)
                    if a.kind == 'small': amp = min(.45 * a.size, .03 * s.big)
                    side = rad > .25 * s.big and c[2] > .1; turn = float(np.clip(q[0], -1.6, 1.6)) * (.16 if z < .3 * s.big else .07) * k
                    if side: n = Vector((c[0], c[1], 0)).normalized(); M = Matrix.Rotation(float(q[1]) * amp * .5 * k / rad, 4, 'Z') @ T((0, 0, float(q[2]) * amp * .45 * k) + np.array(n) * .10 * amp * k, Matrix.Rotation(turn, 4, n), c)
                    else: M = T(np.array([q[1] * .5, -.45 - .25 * abs(q[2]), 1.0 + .35 * abs(q[0])]) * amp * k, Matrix.Rotation(turn, 4, 'Z') @ Matrix.Rotation(-.10 * k * abs(float(q[3])) - .05 * k * (z > .15 * s.big and c[2] > .3), 4, 'X'), c)       # brought down from just above and in front, a little tilted, then let go
                    if s.way == 'piped' and a.kind in ('small', 'petal', 'lump') and k:             # squeezed out wide and low, then pulled up into its peak
                        base = Vector((c[0], c[1], min(b.lo[2] for b in a.unit))); M = Matrix.Translation(base) @ Matrix.Diagonal((1.0 + .24 * k, 1.0 + .24 * k, 1 - .45 * k, 1)) @ Matrix.Translation(-base)
            if done and a not in s.main: s.true(a)
            a.o.matrix_world = root @ M @ a.m
    def true(s, a):
        if a.P is not None: a.points(a.P[:, :3]); a.o.data.splines[0].use_cyclic_u = a.cyc
        elif a.V is not None: a.setw(a.V)

    def body(s, a, i, age, done, hand):
        """A covered cake, or a thing modelled from a ball."""
        n = a.each; V = a.V; f = a.flat; c = a.c; own = a.mat
        if done or age > n + (1 if a.pattern else 0): a.dress(own); a.setw(V); return Matrix()
        z0, h = a.lo[2], max(a.ext[2], .05); v = np.clip((f[:, 2] - z0) / h, 0, 1); d = f[:, :2] - c[:2]; r = np.hypot(*d.T) + 1e-6; th = np.arctan2(d[:, 0], -d[:, 1]); off = a.off; ph = off[4] * 3
        lean = lambda k: Matrix.Translation((off[0] * .022 * s.big * k, off[1] * .012 * s.big * k, 0)) @ Matrix.Translation(Vector((c[0], c[1], z0))) @ Matrix.Rotation(float(np.clip(off[2], -1, 1)) * .05 * k, 4, 'Y') @ Matrix.Rotation(float(off[3]) * .07 * k, 4, 'Z') @ Matrix.Translation(-Vector((c[0], c[1], z0)))
        u = age / max(n, 1)
        if a.kind == 'lump':
            if age >= n: a.dress(own); a.setw(V); return Matrix()
            e = (V - c) / (a.ext / 2 + 1e-6); L = np.linalg.norm(e, axis=1, keepdims=True) + 1e-6; m = [0, .45, .8, .95][min(3, int(u * 3 + .01))]; ball = c + e / L * np.minimum(L, 1) ** .6 * a.ext / 2 * (.92, .92, .95); W = f * (1 - .2) + V * .2 if m > .9 else f; W = ball * (1 - m) + W * m; dirn = e / L
            W = W + dirn * (noise3(e, 1.6, a.n * 50 + i)[:, None] * .035 * min(a.ext) * (1 - m * .8))
            for _ in range(3): p = hand.normal(0, 1, 3) * (1, .6, .8) + (0, -.9, .5); p /= np.linalg.norm(p); W = W - dirn * (.07 * min(a.ext) * (1 - m * .85) * np.exp(-((dirn - p) ** 2).sum(1) / .035))[:, None]
            W[:, 2] = np.maximum(W[:, 2], z0); a.dress(own); a.setw(W); return Matrix.Translation((0, -.015 * s.big * (age == 0), .14 * a.ext[2] * (age == 0))) @ lean(1.2 * (1 - m))      # lowered a hand's height, not dropped
        if age == 0 and n > 1:                                                      # the block under its buttercream, roughly level, not yet straight
            k = .955; W = f.copy(); W[:, :2] = c[:2] + d * k; W[:, 2] = z0 + (f[:, 2] - z0) * (1 - .03) + .012 * h * noise3(f, 2.5, a.n) * (v > .9); band = np.sin(v * 19 + 1.3 * np.sin(th * 2 + ph)) * .006 * s.big / 3; W[:, :2] += d / r[:, None] * (band * (v < .97) + .010 * noise3(f, 3, a.n + 5))[:, None]; a.dress(s.cream); a.setw(W); return lean(1.)
        a.dress(own); prog = 0. if n == 1 else (age - 1) / max(1, n - 1); k = {0: 1.} .get(age, 0) if n == 1 else [1., .62, .25, .08][min(3, int((age - 1) / max(1, n - 1) * 3 + .01))]                                                                                                    # the sheet: full skirt, half smoothed, nearly
        if age >= n: k = 0
        done_side = np.clip(np.cos(th + ph - age * 1.2) * 2.2 + .5, 0, 1) if k < 1 else np.zeros(len(f)); nf = 3 + int(abs(off[5]) * 2) % 2; fold = .55 * np.cos(th * nf + .8 * np.sin(th * 2 + ph) + ph); top_down = np.clip(1 - smooth((prog * 1.35 - (1 - v)) / .35), 0, 1) if n > 1 else 1.; skirt = (1 - v) ** 3.2 * k * top_down * (1 - .92 * done_side); amp = min(.17 * h, .06 * s.big)       # thick fondant: a few broad folds, smoothed from the top down
        W = f.copy(); W[:, :2] += d / r[:, None] * (skirt * amp * (.85 + .6 * fold + .2 * np.sin(th + ph)))[:, None]; W[:, 2] += skirt * .10 * amp * (1 + fold)
        for _ in range(2 if k else 0): p = np.array([hand.uniform(-1.1, 1.1), hand.uniform(.35, .85)]); g = np.exp(-((th - p[0]) / .16) ** 2 - ((v - p[1]) * h / (.09 * s.big / 3 * 2)) ** 2) * (v < .97); W[:, :2] -= d / r[:, None] * (g * .012 * s.big / 3)[:, None]
        if a.pattern and age >= n: g = np.clip((np.sin(th * .5 + .35) + .15) * 3, 0, 1)[:, None] if age == n else 1.; W = f * (1 - g) + V * g
        a.setw(W); return lean(.30 * k * (age == 1) if n > 1 else .6 * k)
    def round(s, a, age, hand):
        """Taken round the cake from the back left, its end still in the air."""
        n = max(1, a.each); V = a.V
        if age >= n: a.setw(V); return
        cx, cy = (0 if abs(x) < .1 else x for x in a.c[:2]); x, y = V[:, 0] - cx, V[:, 1] - cy; r = np.hypot(x, y); s0 = -2.3; th = (np.arctan2(x, -y) - s0) % TAU; end = {1: [2.6], 2: [1.9, 3.5], 3: [1.3, 2.7, 4.2]}[min(n, 3)][min(age, 2)] + float(a.off[0]) * .25; t2 = np.minimum(th, end); lift = np.clip((t2 - end + .42) / .42, 0, 1) ** 2; r2 = r + lift * .055 * s.big; z = V[:, 2] - lift * .012 * s.big + .012 * s.big / 3 * np.sin(t2 * 1.7 + a.off[1] * 3) * np.clip(t2 / 1.5, 0, 1); a.setw(np.stack([cx + r2 * np.sin(t2 + s0), cy - r2 * np.cos(t2 + s0), z], 1))
    def line(s, a, age):
        n = max(1, a.each if a.len > .12 * s.big else 1); sp = a.o.data.splines[0]
        if age >= n or a.len < .8: a.points(a.P[:, :3]); sp.use_cyclic_u = a.cyc; return
        u = (age + 1) / (n + 1) + .06 * float(a.off[0]); sp.use_cyclic_u = False; d = np.minimum(a.D, max(.08, u) * a.D[-1]); a.points(np.stack([np.interp(d, a.D, a.P[:, k]) for k in range(3)], 1))
    def text(s, a, age):
        n = a.each; V = a.V; W = V.copy(); have = a.nl if age >= n else int(np.ceil(a.nl * (age + 1) / (n + 1)))
        for l in range(a.nl):
            m = a.lab == l
            if l >= have: W[m] = V[a.lab == 0].mean(0); continue
            fresh = age <= n and l >= have - max(1, a.nl // (n + 1)) and age < n
            if fresh: q = np.random.default_rng(a.n * 31 + l); c = V[m].mean(0); nrm = np.array(a.m)[:3, 2] if a.ext[1] < .3 * a.ext[0] or a.ext[2] < .2 else np.array([c[0], c[1], 0]); nrm = nrm / (np.linalg.norm(nrm) + 1e-9); R = np.array(Matrix.Rotation(float(q.normal(0, .16)), 3, Vector(nrm))); e = float(a.ext.max()) / max(a.nl, 3); sh = q.normal(0, .13 * e, 3); sh -= nrm * (sh @ nrm); W[m] = (V[m] - c) @ R.T + c + sh
        a.setw(W)
