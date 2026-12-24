"""make_film.py: how a cake being made is framed, drawn on nothing and packed into a film.

A film is two pictures side by side: colour on the left, cover on the right. The cake covers fully; its shadow is dark colour with partial cover.
Two poses: 'site' is framed exactly like site/assets/cakes/NNN.webp; 'home' is the cake sunk in the icing of the home page (036 only).
"""
import sys, os, json, math, time, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..'); sys.dont_write_bytecode = True
for p in ('kitchen/renders', 'kitchen/scene', 'experiments', 'experiments/d'): sys.path.insert(0, os.path.join(ROOT, p))
import bpy, numpy as np, kit, render
from mathutils import Matrix, Vector
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter
WORK = os.environ['EXP_WORK']; OUT = os.path.join(ROOT, 'web', 'assets', 'make'); os.makedirs(WORK, exist_ok=True)
SHADE = .06 * np.array([1., .5, .5])
smooth = lambda x: (lambda t: t * t * (3 - 2 * t))(np.clip(x, 0, 1))


def flat():                                                                       # a paint that is only there to say "something is here"
    m = bpy.data.materials.get('flat')
    if m: return m
    m = bpy.data.materials.new('flat'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); e = t.nodes.new('ShaderNodeEmission'); w = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(e.outputs[0], w.inputs[0]); return m


class Film:
    """Set up after the finished cake is in the scene. catch: what takes the shadow."""
    def shot(s, path, samples, clear):                                            # clear: only where things are, quickly
        sc, cy = bpy.context.scene, bpy.context.scene.cycles; vl = bpy.context.view_layer
        for c in s.catch: c.hide_render = clear and not s.sunk; c.is_holdout = clear and s.sunk; c.is_shadow_catcher = not (clear and s.sunk)
        vl.material_override = flat() if clear else None; cy.samples = samples; cy.use_denoising = not clear; b, cy.max_bounces = cy.max_bounces, 0 if clear else 4
        sc.render.filepath = path; bpy.ops.render.render(write_still=True); cy.max_bounces = b; vl.material_override = None
        for c in s.catch: c.hide_render = False; c.is_holdout = False; c.is_shadow_catcher = True
        a = np.asarray(Image.open(path).convert('RGBA'), np.float32) / 255; os.remove(path); return a
    def draw(s, samples=12):
        """The picture as straight colour and cover."""
        t = f'{WORK}/_{os.getpid()}.png'; A = s.shot(t, samples, False); B = s.shot(t, 24, True)[..., 3]; on = B > .04
        sh = np.minimum(A[..., 3], s.deep) * s.edge; rgb = np.where(on[..., None], A[..., :3], SHADE)
        if not on.any(): return np.dstack([rgb, sh])
        j = distance_transform_edt(on, return_distances=False, return_indices=True); sh = np.where(on, sh[tuple(j)], sh); al = B + (1 - B) * sh; al = np.where(on, al, sh)                       # at the rim of the cake the shadow behind it still shows through
        if (B > .97).any(): d, j = distance_transform_edt(B <= .97, return_indices=True); rim = on & (B <= .97); near = np.where((d < 2.5)[..., None], rgb[tuple(j)], rgb); rgb = np.where(rim[..., None], (near * B[..., None] + SHADE * ((1 - B) * sh)[..., None]) / np.maximum(al, .01)[..., None], rgb)
        return np.dstack([rgb, al])


class Site(Film):
    sunk, deep = False, .62
    def __init__(s, id, size=480):
        """The camera of render.py, narrowed onto the part of its picture that stand.py keeps."""
        view = render.ALL[id][1]; kit.studio(size=800, samples=12, **view); sc = bpy.context.scene; sc.render.threads = int(os.environ.get('THREADS', 4)); s.catch = [o for o in sc.objects if getattr(o, 'is_shadow_catcher', False)]; s.size = (size, size); f = f'{WORK}/frame-{id}.json'; s.edge = 1.
        if not os.path.exists(f):
            a = s.shot(f'{WORK}/_{os.getpid()}.png', 8, True)[..., 3] > .92; r, c = np.where(a.sum(1) > 3)[0], np.where(a.sum(0) > 3)[0]; x0, x1, y0, y1 = int(c[0]), int(c[-1]) + 1, int(r[0]), int(r[-1]) + 1; k = min(640 * .90 / (x1 - x0), 640 * .95 / (y1 - y0))
            json.dump(dict(k=k, px=round(320 - (x0 + x1) / 2 * k), py=round(640 * .985 - y1 * k)), open(f, 'w'))
        q = json.load(open(f)); k, px, py = q['k'], q['px'], q['py']; z = 800 * k / 640; cam = sc.camera.data; cam.lens *= z; cam.shift_x = ((320 - px) / k / 800 - .5) * z; cam.shift_y = (.5 - (320 - py) / k / 800) * z; sc.render.resolution_x = sc.render.resolution_y = size
        g = (np.arange(size) + .5) / size * 640; u, v = (g - px) / k / 800, (g - py) / k / 800; e = np.minimum(np.minimum(u, 1 - u)[None], np.minimum(v, 1 - v)[:, None]); fx = np.clip(np.minimum(g, 640 - g) / 38.4, 0, 1); fy = np.clip((640 - g) / 57.6, 0, 1); s.edge = smooth(e / .15) * fy[:, None] * fx[None]
        s.lamps = [o for o in sc.objects if o.type == 'LIGHT']; s.power = [o.data.energy for o in s.lamps]
    def flicker(s, r): [setattr(o.data, 'energy', p * (1 + float(r.normal(0, .016)))) for o, p in zip(s.lamps, s.power)]


class Home(Film):
    """The home page: straight down on the icing, through the page's own lamps. box is x0, y0, x1, y1 in page units, y up."""
    sunk, deep = True, .78
    def __init__(s, box, scale=140, page=None):
        import scene; w, h = [int(round((box[i + 2] - box[i]) * scale / 8) * 8) for i in (0, 1)]; sc = scene.lights(w, 12); c = sc.camera; d = c.data; bw, bh = box[2] - box[0], box[3] - box[1]
        d.sensor_fit = 'VERTICAL'; d.lens = 24 * 24 / bh; d.shift_x = (box[0] + box[2]) / 2 / bh; d.shift_y = (box[1] + box[3]) / 2 / bh; sc.render.resolution_x, sc.render.resolution_y = w, h; sc.render.film_transparent = True; sc.render.image_settings.color_mode = 'RGBA'; s.size = (w, h); s.box = box; s.catch = [page]; page.is_shadow_catcher = True
        m = bpy.data.materials.new('under'); m.use_nodes = True; I = m.node_tree.nodes['Principled BSDF'].inputs; I['Base Color'].default_value = kit.lin('#ee9fae'); I['Roughness'].default_value = .6; page.data.materials[0] = m                    # it only has to catch the shadow and throw a little pink back
        gx, gy = (np.arange(w) + .5) / w, (np.arange(h) + .5) / h; s.edge = smooth(np.minimum(gx, 1 - gx) / .08)[None] * smooth(np.minimum(gy, 1 - gy) / .08)[:, None]; s.lamps = [o for o in sc.objects if o.type == 'LIGHT']; s.power = [o.data.energy for o in s.lamps]
    flicker = Site.flicker


def spread(a):
    """Colour carried past the edge of the cake, so squeezing the film cannot bring a dark rim in."""
    al = a[..., 3]; i = distance_transform_edt(al < .5, return_distances=False, return_indices=True) if (al >= .5).any() else None
    if i is None: return np.broadcast_to(SHADE, a[..., :3].shape).copy()
    c = a[..., :3]; near = c[tuple(i)]; w = np.clip((al - .9) / .1, 0, 1)[..., None]; solid = distance_transform_edt(al < .7); k = np.clip((solid - 1.5) / 2., 0, 1)[..., None]; k = np.where((al < .02)[..., None], np.maximum(k, 0), k); own = smooth((al - .12) / .14)[..., None]; return c * own + (near * (1 - k) + SHADE * k) * (1 - own)      # where there is real shadow the pixel keeps its own colour, or a light rim shows


def clean(a, hill, lo=.13, hi=.38):
    """Faint cover goes. On the home page the hill of frosting behind the cake loses a little light (up to 17 percent) and showed as a brown smudge; on a flat page only the last of the noise goes."""
    al = a[..., 3]; far = distance_transform_edt(al < .9) > 1.5 if (al >= .9).any() else np.ones(al.shape, bool); lo, hi = (lo, hi) if hill else (.004, .03)
    a = a.copy(); a[..., 3] = np.where(far & (al < hi), al * smooth((al - lo) / (hi - lo)), al); return a


def make(name, n, film, pose, fps=8, budget=95, only=None, samples=8, last=None, meta={}, seed=3):
    """pose(i) sets the scene for picture i. Picks up where it stopped; exit code 3 means run it again."""
    d = f'{WORK}/{name}'; os.makedirs(d, exist_ok=True); path = lambda i: f'{d}/{i:03d}.png'; t0 = time.time(); took = []
    for i in (only if only else sorted(range(n), key=lambda i: (i % 3 != 0, i))):
        if os.path.exists(path(i)): continue
        if took and time.time() - t0 + max(took) * 1.3 > budget: print(f'{name}: {sum(os.path.exists(path(j)) for j in range(n))} of {n}, {np.mean(took):.1f} s a picture, run again', flush=True); sys.exit(3)
        t = time.time()
        if last is not None and i == n - 1: a = np.asarray(Image.open(last).convert('RGBA').resize(film.size, Image.LANCZOS), np.float32) / 255
        else: r = np.random.default_rng(seed * 1000 + i); film.flicker(r) if i < n - 2 else [setattr(o.data, 'energy', p) for o, p in zip(film.lamps, film.power)]; pose(i); bpy.context.view_layer.update(); a = film.draw(samples)
        Image.fromarray((a * 255 + .5).clip(0, 255).astype(np.uint8), 'RGBA').save(path(i) + '.part.png'); os.replace(path(i) + '.part.png', path(i)); took.append(time.time() - t)
    if not all(os.path.exists(path(i)) for i in range(n)): print(f'{name}: tried {len(took)}, {np.mean(took) if took else 0:.1f} s a picture'); return
    pack(name, n, path, fps, meta)
def pack(name, n, path, fps, meta):
    w, h = Image.open(path(0)).size; os.makedirs(OUT, exist_ok=True); f = f'{OUT}/{name}.mp4'; crf = 20
    while True:
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{2 * w}x{h}', '-framerate', str(fps), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-crf', str(crf), '-preset', 'slow', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-movflags', '+faststart', f], stdin=subprocess.PIPE)
        for i in range(n): a = clean(np.asarray(Image.open(path(i)), np.float32) / 255, 'page' in str(meta)); p.stdin.write((np.concatenate([spread(a), np.repeat(a[..., 3:], 3, 2)], 1) * 255 + .5).clip(0, 255).astype(np.uint8).tobytes())
        p.stdin.close(); assert p.wait() == 0
        if os.path.getsize(f) < 340000 or crf > 32: break
        crf += 2
    q = dict(file=name + '.mp4', w=w, h=h, fps=fps, seconds=round(n / fps, 3), layout='colour left, cover right', shadow='in the cover', premultiplied=False, **meta); json.dump(q, open(f'{WORK}/{name}.json', 'w')); index(q); print(f'{name}: DONE {os.path.getsize(f) // 1000} KB crf {crf}', flush=True)
def index(q):
    import fcntl; f = f'{OUT}/index.json'
    with open(f'{WORK}/_index.lock', 'w') as l: fcntl.flock(l, fcntl.LOCK_EX); a = json.load(open(f)) if os.path.exists(f) else []; a = sorted([x for x in a if x['file'] != q['file']] + [q], key=lambda x: x['file']); json.dump(a, open(f + '.part', 'w'), indent=1); os.replace(f + '.part', f)
