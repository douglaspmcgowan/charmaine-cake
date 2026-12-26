"""d2-rises: the cake is pushed up from underneath. The icing stretches over it, thins at the top, parts there, and slides down to become the lip round the foot. python d2.py sim | [frames]"""
from stage import *
from mathutils import Vector
from mathutils.bvhtree import BVHTree
NF, FPS = 36, 10; SUB = 4; DD = 2 * D
def shape():
    """The finished cake seen from the reader: how near its surface is at each spot, and how far up the cake that surface is."""
    S = Stage(); dg = bpy.context.evaluated_depsgraph_get(); near = np.full(S.gx.shape, -9.); tall = np.full(S.gx.shape, -9.); rad = np.zeros(S.gx.shape); V, F, n = [], [], 0; inv = S.hang.matrix_world.inverted()
    for p in S.all:
        e = p.o.evaluated_get(dg); me = e.to_mesh(); me.transform(p.o.matrix_world); V += [v.co[:] for v in me.vertices]; F += [[n + i for i in f.vertices] for f in me.polygons]; n += len(me.vertices); e.to_mesh_clear()
    T = BVHTree.FromPolygons(V, F); d = Vector((0, 0, -1))
    for j, i in zip(*np.where((np.abs(S.gx) < 1.6) & (S.gy > -1.7) & (S.gy < 2.1))):
        q = T.ray_cast(Vector((S.gx[j, i], S.gy[j, i], 9)), d)[0]
        if q: near[j, i] = q.z; l = inv @ q; tall[j, i] = l.z; rad[j, i] = math.hypot(l.x, l.y)
    return [near, tall, rad]
def loose(tall):
    """The four little lilies lying on the icing are not part of what is pushed up: small patches on their own."""
    from scipy.ndimage import label
    a, n = label(tall > -8); size = np.bincount(a.ravel()); return (size < 2000)[a]
def sim():
    from scipy.ndimage import maximum_filter, label
    near, tall, rad = cached('cake-near', shape); h0, _, _ = bare('frosting', 'gallery'); h1, _, _ = bare('frosting'); h0, h1 = h0[::2, ::2].astype(float), h1[::2, ::2].astype(float); gx, gy = GX[::2, ::2], GY[::2, ::2]; hit = (near > -8) & ~((tall < .08) & (rad > 1.3) & (gy < -.3) & maximum_filter(tall < .08, 1) & loose(tall)); near = np.where(hit, near, -9.); rough = lambda s, k: (lambda a: a / a.std())(gaussian_filter(np.random.default_rng(k).standard_normal(gx.shape), [q / DD for q in s]))
    # the order in which it is uncovered: from the crown's tip down, then out and down over the cushion, in slow uneven tongues
    from scipy.ndimage import distance_transform_edt, maximum_filter
    past = distance_transform_edt(~hit) * DD; foot = np.exp(-((past - .07) / .09) ** 2) * step(-.25, -.75, gy + .25 * np.abs(gx)) * (1 + .5 * rough((.22, .22), 8))
    o = np.where(hit, 1.0 * (3.5 - tall) + .55 * np.maximum(rad - .5, 0), 0); near_i = distance_transform_edt(~hit, return_indices=True)[1]; o = o[tuple(near_i)]; o = gaussian_filter(o, .07 / DD) + .20 * rough((.42, .13), 3) + .10 * rough((.16, .07), 4); o = (o - o[hit].min()) / (o[hit].max() - o[hit].min()); q = np.sort(o[hit]); o = np.where((o >= 0) & (o <= 1), .45 * o + .55 * np.interp(o, q, np.linspace(0, 1, len(q))), o)   # partly evened out, so it never clears a big piece at once
    r = np.hypot(gx / 1.36, (gy + .62) / .75); h = h0.copy(); quiet = h0.copy(); H = [h0]; out = hit.astype(float)
    for n in range(1, NF * SUB):
        t = n / SUB / FPS; up = after(t, .08, 1.65); up = up * up * (3 - 2 * up); up = .55 * up + .45 * ease(after(t, .08, 1.1)); dz = -1.45 * (1 - up) + .03 * ring_down(t, 1.7, 2.4, 6); base = h0 + (h1 - h0) * ease((up - .25) / .75)
        f = -.12 + 1.30 * (.55 * after(t, 1.05, 1.85) ** 1.6 + .45 * ease(after(t, 1.05, 1.95))); d = (o - f) / .16                          # d: how far inside the icing's edge, 1 = well under it
        thick = .045 + .10 * (1 - up) + .03 * after(t, 1.5, 1); edge = np.where(d > 0, np.sqrt(np.clip(1 - (1 - np.minimum(d, 1)) ** 2, 0, 1)), 0); rim = (.016 * edge + thick * (.30 * edge * np.exp(-np.maximum(d - 1, 0) / .8) + (1.15 + .35 * np.sin(5 * t + 9 * gx)) * np.exp(-((d - .75) / .48) ** 2) * after(t, 1.0, .5))) * ease((near + dz - base) / .12); peel, _n = label(hit & (d <= 0)); tip = np.argmin(np.where(hit, o, 9)); d = np.where(hit & (d <= 0) & (peel != peel.flat[tip]), .3, d); wet = hit & (d > 0)     # it opens from the tip only
        base = base + .13 * foot * ease((t - 2.2) / .5) * (1 - ease((t - 2.85) / .5))             # what slid off heaps up at the foot, then sinks into the lip
        fat = (.30 * (1 - up) ** .8 + .048) / DD; under = np.maximum(base, np.where(hit, near + dz, -9)); w = 2 * int(fat) + 1; env = gaussian_filter(maximum_filter(under, w), fat * .8) if w > 1 else under; env = env - (gaussian_filter(maximum_filter(base, w), fat * .8) - base) * (1 - ease((env - base) / .3)); tight = np.maximum(env, np.where(hit, near + dz, -9))      # thick icing bridges the gaps and hides the detail; as it is stretched it shows more
        wet = d > 0 if up < 1 and t < 1.0 else wet
        obst = np.where(wet & (tight > base + .015), tight + np.where(hit, rim, 0), -9.)
        # the sheet pulls itself flat over what holds it up; where nothing does, it sinks back under its own weight
        for _ in range(46): quiet = (np.roll(quiet, 1, 0) + np.roll(quiet, -1, 0) + np.roll(quiet, 1, 1) + np.roll(quiet, -1, 1)) / 4 * .97 + base * .03; m = (np.roll(h, 1, 0) + np.roll(h, -1, 0) + np.roll(h, 1, 1) + np.roll(h, -1, 1)) / 4; h = np.maximum(m * .97 + base * .03, obst)
        open_ = hit & (d <= 0); h = np.where(open_, np.minimum(h, near + dz - .02 - .5 * s01(-d * 1.5)), h); h = np.maximum(h, base * (1 - .0) - 9 * open_) if t < 3 else h
        if t > 2.55: g = ease((t - 2.55) / .7); h = h * (1 - g * .35) + h1 * g * .35
        if n % SUB == 0: q = h + (base - quiet) * (1 - ease(np.abs(h - quiet) / .30)) * (1 - ease((t - 2.55) / .7) * .8); H.append(gaussian_filter(h, .010 / DD) if t < 3.3 else h1)
    return [np.stack(H)]
def lift(t): up = after(t, .08, 1.65); up = up * up * (3 - 2 * up); up = .55 * up + .45 * ease(after(t, .08, 1.1)); return -1.45 * (1 - up) + .03 * float(ring_down(t, 1.7, 2.4, 6))
STATE = {}
def draw(i, _=0):
    if not STATE: STATE['H'] = cached('rise', sim)[0]; STATE['S'] = Stage()
    S = STATE['S']; t = i / FPS; S.icing(S.h1 if i >= 34 else STATE['H'][i]); S.hang.location.z = scene.BASE[2] + (lift(t) if t < 3 else 0); [p.show(t > .5) for p in S.all]; [p.move((0, 0, -.32 * (1 - ease((t - 2.35 - .09 * j) / .4)))) for j, p in enumerate(S.loose)]; bpy.context.view_layer.update()
if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'sim': [os.remove(f'{WORK}/{n}.npz') for n in ('rise',) if os.path.exists(f'{WORK}/{n}.npz')]; t = time.time(); cached('rise', sim); print('sim', time.time() - t)
    else: clip('d2-rises', NF, draw, FPS, only=[int(q) for q in a[0].split(',')] if a else None)
