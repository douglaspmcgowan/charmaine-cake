"""words.py: a line of text -> one web picture of it in icing, ready to be piped or pressed on by the browser. The format is in web/assets/words/README.md.

web/bake/words.sh STYLE "Any text" [--ink cream]     one new line, then it is in index.json. brown is small, cream a heading; --cap .25 and --px 3 change its size and sharpness
web/bake/words.sh all            everything in LIST that isn't baked yet; run it again until it says DONE
web/bake/words.sh index          only gather index.json
web/bake/words.sh loose Birthday --kind word       one word in script. Headings and buttons are put together from these, so a new heading needs only the words that are new
STYLE is chunky, cutouts (capitals), loose or ropes (script; the letters are in experiments/c/hands.py and web/bake/script.py). Add --again to bake over one that exists.
"""
import sys, os, json, re, time, hashlib
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); sys.path.insert(0, os.path.join(ROOT, 'experiments', 'c')); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from letters import *; import letters, hands, bmesh
from scipy.ndimage import distance_transform_edt as edt
REC = os.path.join(ROOT, 'web', 'bake', 'records'); DEST = os.path.join(ROOT, 'web', 'assets', 'words'); KIND = dict(chunky='frosting', loose='frosting', cutouts='fondant', ropes='fondant'); INK = dict(cream=CREAM, brown=BROWN); ON = dict(cream=GROUND, brown=GROUND, button=ACCENT)
SPP = int(os.environ.get('SPP', 24)); BENCH = 2.6                                                                         # how high up the page a line lies while it is baked: where the name is, so all take the same light
WIDEST = 3.3                                                                        # a longer line is broken in two
HOME = {"Charmaine's": 'name', 'Cakes': 'name', 'See the cakes': 'button'}          # these three keep the place and width they have on the home page
HEADS = 'Cakes|All cakes|Order a cake|Thank you|Page not found'.split('|')            # cream, .34 high. Everything else (menu, fields, cake names, typed text) is set from the alphabet
def vocabulary():
    """Every word a heading or a button can say, as web/bake/said.mjs reads them from the pages themselves."""
    import subprocess; return json.loads(subprocess.run(['node', os.path.join(ROOT, 'web', 'bake', 'said.mjs')], capture_output=True, check=True, text=True).stdout)
SIZE = dict(brown=(.20, 300), cream=(.34, 200))
def everything():
    for st in KIND:
        for t in HOME: yield st, t, 'brown' if t == 'See the cakes' else 'cream', 'home'
    for st in ('chunky', 'cutouts'): yield st, None, 'brown', 'alphabet'; yield st, None, 'cream', 'alphabet'
    for t in vocabulary():
        for st in ('loose', 'ropes'): yield st, t, 'brown', 'word'
    for t in HEADS:
        for st in ('chunky', 'cutouts'): yield st, t, 'cream', 'line'
def said(t, kind): return ('w-' + ''.join(c if c.islower() or c.isdigit() else '_' + slug(c) for c in t)) if kind == 'word' else slug(t)      # The and the are two words
def slug(t): return re.sub('[^a-z0-9]+', '-', t.lower().replace("'", '')).strip('-')


# ---------------------------------------------------------------- where the strokes go
def ground(x0, x1, y0, y1, d):
    """A plain piece of icing, nearly flat, as the grid everything in letters.py works on."""
    x, y = np.arange(x0, x1, d), np.arange(y0, y1, d); gx, gy = np.meshgrid(x, y)
    for m in (scene, letters): m.X, m.Y, m.GX, m.GY, m.D = x, y, gx, gy, d
    return .006 * np.sin(gx * 3.1 + .7 * gy + 1) + .005 * np.sin(gy * 7.3 - 1.1 * gx) + .0025 * np.sin(gx * 9.7 + gy * 4 + 2)
def halves(t, width):
    """Broken into as few lines as fit, as even in length as they can be."""
    from itertools import combinations; w = t.split()
    for n in range(1, len(w) + 1):
        ways = [[' '.join(w[a:b]) for a, b in zip((0, *c), (*c, len(w)))] for c in combinations(range(1, len(w)), n - 1)]; best = min(ways, key=lambda p: max(map(width, p)))
        if max(map(width, best)) <= WIDEST or n == len(w): return best
def lines(style, text, kind, cap, seed):
    """Every part of the text in the order it is made: strokes, or for cutouts (outlines, text line). Also the height of each baseline."""
    cutter = style == 'cutouts'
    if kind == 'home':
        if cutter: x, y, w, sd = {"Charmaine's": (0, 3.02, 3.52, 0), 'Cakes': (0, 2.33, 1.95, 1), 'See the cakes': (BX, BY - .02, 2.02, 2)}[text]; P = [hands.cut(text, x, y, w, sd)]
        else:
            if text == 'See the cakes': bw = {v[1]: v[2] for v in STYLE.values()}[style]; P = [hands.write(style, text, BX, BY - .03, bw, seed=3)]
            else: P = [hands.name(style)[text == 'Cakes']]
        base = [base_of(P[0], cutter, text)]
    elif kind == 'word': z = cap / 1.6; P = [hands.write(style, text, 0, BENCH - cap / 2 + z / 2, size=z, seed=seed)]; base = [BENCH - cap / 2]
    else:
        make = (lambda t, y, i: hands.cut(t, 0, y, None, seed + i, cap)) if cutter else (lambda t, y, i: hands.write(style, t, 0, y - cap / 12, size=cap / 1.2, seed=seed + i))
        ends = (lambda t: np.ptp(np.vstack([o for p in make(t, 0, 0) for o in p])[:, 0])) if cutter else (lambda t: np.ptp(np.vstack([s['xy'] for s in make(t, 0, 0)])[:, 0])); L = halves(text, ends); n = len(L); cap_ = 1.45; ys = [BENCH + (n - 1) / 2 * cap * cap_ - i * cap * cap_ for i in range(n)]; P = [make(t, y, i) for i, (t, y) in enumerate(zip(L, ys))]; base = [y - cap / 2 for y in ys]
    if cutter: return [(p, i) for i, a in enumerate(P) for p in a], base
    clock, out, k = 0, [], 0; ln = [sum(np.hypot(*np.diff(s['xy'], axis=0).T).sum() + 2 * s['r'].mean() for s in a) for a in P]
    for a, n in zip(P, ln):                                                         # one line after the other, each taking as long as its icing is long
        for s in a: out.append(dict(s, t=(clock + np.clip(s['t'], 0, 1) * n * .97) / sum(ln), letter=s['letter'] + k))
        clock += n; k = out[-1]['letter'] + 1
    return out, base
def base_of(P, cutter, text):
    if not cutter: s = P[0]; z = s['size'] / 100; return float(np.median([q['xy'][:, 1].min() for q in P if np.ptp(q['xy'][:, 1]) > z * 60 ]))
    return float(np.median([min(o[:, 1].min() for o in p) for p, c in zip(P, text.replace(' ', '')) if c not in "',"]))


# ---------------------------------------------------------------- the letters as solids
def pipes(style, strokes, h, c):
    """As `piped` in letters.py, on any piece of icing."""
    R = np.median(np.concatenate([s['r'] for s in strokes])); q = np.random.default_rng(8)
    if KIND[style] == 'frosting': P, top = lay(h, strokes, .24, .30, 1.1); g = foot(h, None, top, R, .10 if style == 'chunky' else .15); solid([skin(b) for p in P for b in bends(p)], icing2('piping', c), melt=R * .12, soft=3); return g
    P, top = lay(h, strokes, .13, .22, 2.2); sk = []
    for p in P: n = len(p); w = blur(q.standard_normal(n + 40), 26)[20:-20]; w = w / (w.std() + 1e-9); sk.append(skin(p, .92, 26, np.clip(.13 + .13 * w, 0, .42) if n > 30 else np.full(n, .15)))
    g = foot(h, None, top, R, .06); solid(sk, icing2('fondant', c)); return g
def sheets(pieces, h, c, cap, one=None):
    """As `cutouts` in letters.py: letters cut from a thin sheet, laid on and patted down. Also gives back which letter covers each spot. one(i, gx, gy, z, thick, z0) may move letter i, for films."""
    T = .040 + .022 * np.clip((cap - .24) / .23, -.4, 1.2); f = T / .062 if cap < .3 else 1; d = .0042 * min(1, f + .1); q = np.random.default_rng(6); A = np.vstack([o for p in pieces for o in p]); x0, y0 = A.min(0) - .06; x1, y1 = A.max(0) + .06
    S, who = hands.cut_mask(pieces, x0, x1, y0, y1, d); n = lambda s: (lambda a: a / a.std())(gaussian_filter(q.standard_normal(S.shape), s / d)); S = gaussian_filter(S, .0045 * f / d); gx, gy = np.meshgrid(x0 + (np.arange(S.shape[1]) + .5) * d, y0 + (np.arange(S.shape[0]) + .5) * d)
    E = T * .62 * (1 + .25 * n(.09 * f)); t = np.clip(S / E, 0, 1); prof = .34 + .66 * np.sqrt(1 - (1 - t) ** 2); thick = T * (1 + q.normal(0, .06, len(pieces)))[who] * (1 + .10 * n(.10 * f)); z0 = at(gaussian_filter(h, .035 / letters.D), gx, gy) - .004; low = np.where(S > 0, 0, -.02 + np.maximum(S, -.03) * 3)
    body = np.where(S > 0, thick * prof, thick * (prof - .34)) + low; near = edt(S < 0, return_indices=True)[1]; who = np.where(S > 0, who, who[tuple(near)]) if (S < 0).any() else who; keep = S > -.02 * f; m = icing2('fondant', c)
    for i in ([None] if one is None else range(len(pieces))):
        k = keep if i is None else keep & (who == i);
        if not k.any(): continue
        r, s = np.where(k); b = np.s_[max(r.min() - 1, 0):r.max() + 2, max(s.min() - 1, 0):s.max() + 2]; P = np.dstack([gx, gy, z0 + body])[b] if i is None else one(i, gx[b], gy[b], z0[b], body[b])
        if P is None: continue
        o = mesh(P, shade(c), m, 'cut'); g = bmesh.new(); g.from_mesh(o.data); g.verts.ensure_lookup_table(); bmesh.ops.delete(g, geom=[g.verts[j] for j in np.where(~k[b].ravel())[0]], context='VERTS'); g.to_mesh(o.data); g.free()
    far = map_coordinates(S, [(letters.GY - y0) / d - .5, (letters.GX - x0) / d - .5], order=1, cval=-9.); return far, who, S, (x0, y0, d)
def dent(h, far, f=1): return h - .010 * f * np.exp(-(np.minimum(far, 0) / (.025 * f)) ** 2)     # patting them down dents the sheet


# ---------------------------------------------------------------- pictures
def plain(kind, c=None):
    m = scene.icing(kind, c); t = m.node_tree; t.links.remove(next(l for l in t.links if l.to_socket.name == 'Normal' and l.to_node.type == 'BSDF_PRINCIPLED')); return m       # no grain on the icing under the letters: that belongs to the page they will lie on
def photo(path, box, u, samples, alpha=False):
    sc = bpy.context.scene
    if not sc.camera: scene.lights(round(W * u), samples)
    rx, ry = round(W * u), round(H * u); r = sc.render; r.resolution_x, r.resolution_y = rx, ry; sc.cycles.samples = samples; r.use_border = r.use_crop_to_border = True; e = 1e-3; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = (box[0] + e) / rx, (box[2] + e) / rx, 1 - (box[3] - e) / ry, 1 - (box[1] - e) / ry
    r.film_transparent = alpha; r.image_settings.color_mode = 'RGBA' if alpha else 'RGB'; r.image_settings.color_depth = '16'; sc.cycles.use_denoising = not alpha; r.filepath = path; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(path); a = np.empty(im.size[0] * im.size[1] * 4, np.float32); im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_get(a); a = a.reshape(im.size[1], im.size[0], 4)[::-1]; bpy.data.images.remove(im); os.remove(path); w, h = box[2] - box[0], box[3] - box[1]
    if a.shape[:2] != (h, w): print('size', a.shape, 'wanted', h, w); a = np.pad(a, ((0, 2), (0, 2), (0, 0)), mode='edge')[:h, :w]
    return a
def bareground(kind, on, box, u):
    """What the icing looks like there with nothing on it. It is smooth, so it is drawn small, once."""
    x0, x1 = -2.3, 2.3; y0, y1 = ((BY - .75, BY + .75) if box[1] > H * u * .6 else (BENCH - 1.2, BENCH + 1.2)); f = f'{WORK}/ground-{kind}-{on}-{y0:.2f}.npy'; B = [0, round((H / 2 - y1 + .1) * 100), 390, round((H / 2 - y0 - .1) * 100)]
    if not os.path.exists(f): kit.reset(37); h = ground(x0, x1, y0, y1, .01); mesh(np.dstack([letters.GX, letters.GY, h]), lin(ON[on]), plain(kind)); np.save(f, photo(f'{WORK}/g{os.getpid()}.png', B, 100, 256)[..., :3])
    a = np.load(f); a = gaussian_filter(a, (2, 2, 0), mode='nearest'); yy, xx = np.mgrid[box[1]:box[3], box[0]:box[2]] + .5; return np.dstack([map_coordinates(a[..., i], [yy / u * 100 - B[1] - .5, xx / u * 100 - .5], order=1, mode='nearest') for i in range(3)])
def stamp(strokes, box, u, k=2):
    """When the nozzle first gets to each spot, 0 to 1. What it never touches takes the time of the nearest icing."""
    w, h = (box[2] - box[0]) // k, (box[3] - box[1]) // k; T = np.full((h, w), 9.); v = u / k
    for s in strokes:
        for (x, y), r, t in zip(s['xy'], s['r'], s['t']):
            cx, cy, R = (x + W / 2) * v - box[0] / k - .5, (H / 2 - y) * v - box[1] / k - .5, r * v * 1.04 + .3; a, b = max(int(cx - R), 0), max(int(cy - R), 0); g = np.s_[b:int(cy + R) + 2, a:int(cx + R) + 2]; yy, xx = np.ogrid[g]; yy, xx = yy[:h], xx[:, :w]
            q = T[b:b + (min(int(cy + R) + 2, h) - b), a:a + (min(int(cx + R) + 2, w) - a)]; yy, xx = np.mgrid[b:b + q.shape[0], a:a + q.shape[1]]; q[(xx - cx) ** 2 + (yy - cy) ** 2 < R * R] = np.minimum(q, t)[(xx - cx) ** 2 + (yy - cy) ** 2 < R * R]
    n = edt(T > 5, return_indices=True)[1]; return T[tuple(n)]
def spread(a, ok):
    """Carry the colour of the letters outwards, so no pink shows at their edges."""
    r, have = np.where(ok[..., None], a, 0), ok.astype(np.float32)
    for s in (1, 2, 4, 9, 24): k = gaussian_filter(ok.astype(np.float32), s); v = np.dstack([gaussian_filter(np.where(ok, a[..., i], 0).astype(np.float32), s) for i in range(3)]) / np.maximum(k, 1e-6)[..., None]; g = np.clip(k / .08, 0, 1) * (1 - have); r = r + v * g[..., None]; have = have + g
    m = np.median(a[ok], 0); return r + (1 - have)[..., None] * m


def shot(style, ink, parts, cap, u, home, seed=0):
    """The four pictures of some letters: colour, cover, shade (full size) and time (half size), and the box they fill on the page in pixels."""
    c = INK[ink]; on = 'button' if home and ink == 'brown' else ink; kind = KIND[style]; cutter = style == 'cutouts'; A = np.vstack([o for p, _ in parts for o in p]) if cutter else np.vstack([np.vstack([s['xy'] - s['r'][:, None], s['xy'] + s['r'][:, None]]) for s in parts]); m = .05 + .22 * cap
    lo, hi = A.min(0) - m, A.max(0) + m; e = 4; box = [int(np.floor((lo[0] + W / 2) * u / e) * e), int(np.floor((H / 2 - hi[1]) * u / e) * e), 0, 0]; box[2] = box[0] + int(np.ceil((hi[0] - lo[0]) * u / e + 1) * e); box[3] = box[1] + int(np.ceil((hi[1] - lo[1]) * u / e + 1) * e); box[0], box[2] = max(box[0], 0), min(box[2], round(W * u) // e * e)
    base = bareground(kind, on, box, u); kit.reset(37); h = ground(lo[0] - .2, hi[0] + .2, lo[1] - .2, hi[1] + .2, .0065 if cap > .35 else .0045)
    if cutter:
        far, who, SS, (x0, y0, d) = sheets([p for p, _ in parts], h, c, cap); g = dent(h, far, 1 if cap > .3 else .7); q = np.random.default_rng(seed + 21); ln = np.array([l for _, l in parts]); gap = q.uniform(.6, 1.4, len(parts)) + .5 * np.r_[0, np.diff(ln) > 0]; t = np.cumsum(gap) - gap[0]; t = t / max(t[-1], 1e-6)
        yy, xx = np.mgrid[box[1] + 1:box[3]:2, box[0] + 1:box[2]:2]; X_, Y_ = xx / u - W / 2, H / 2 - yy / u; k = map_coordinates(np.where(SS > -.004, who, -1), [(Y_ - y0) / d - .5, (X_ - x0) / d - .5], order=0, cval=-1); k = k[tuple(edt(k < 0, return_indices=True)[1])]; when = t[k]
        info = [[round(float(t[i]), 3), *[int(round(v)) for v in ((min(o[:, 0].min() for o in p) + W / 2) * u - box[0], (H / 2 - max(o[:, 1].max() for o in p)) * u - box[1], (max(o[:, 0].max() for o in p) + W / 2) * u - box[0], (H / 2 - min(o[:, 1].min() for o in p)) * u - box[1])]] for i, (p, _) in enumerate(parts)]
    else:
        g = pipes(style, parts, h, c); when = stamp(parts, box, u); info = [[round(float(s['t'][0]), 3), round(float(s['t'][-1]), 3)] for s in parts]
    m = plain(kind); o = mesh(np.dstack([letters.GX, letters.GY, g]), lin(ON[on]), m, 'ground'); full = photo(f'{WORK}/w{os.getpid()}.png', box, u, SPP)[..., :3]
    hold = bpy.data.materials.new('hold'); hold.use_nodes = True; t = hold.node_tree; t.nodes.clear(); a = t.nodes.new('ShaderNodeHoldout'); b = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(a.outputs[0], b.inputs[0]); o.data.materials.clear(); o.data.materials.append(hold); glow = bpy.data.materials.new('glow'); glow.use_nodes = True; t = glow.node_tree; t.nodes.clear(); a = t.nodes.new('ShaderNodeEmission'); b = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(a.outputs[0], b.inputs[0])
    for q in bpy.data.objects:
        if q.type == 'MESH' and q is not o: q.data.materials.clear(); q.data.materials.append(glow)
    cover = photo(f'{WORK}/w{os.getpid()}.png', box, u, 24, True)[..., 3]; cover = np.clip((cover - .02) / .96, 0, 1); ok = edt(cover > .97) > 1.4; colour = spread(full, ok)
    r = full / np.maximum(base, .02); off = cover < .03; k = np.dstack([gaussian_filter(np.where(off, r[..., i], 0), .8) for i in range(3)]) / np.maximum(gaussian_filter(off.astype(np.float32), .8), 1e-3)[..., None]; r = np.where(off[..., None], k, 0); near = edt(~off, return_indices=True)[1]; r = r[tuple(near)]
    edge = np.minimum.reduce([np.arange(cover.shape[1])[None] + .5 + 0 * cover, np.arange(cover.shape[1])[None, ::-1] + .5 + 0 * cover, np.arange(cover.shape[0])[:, None] + .5 + 0 * cover, np.arange(cover.shape[0])[::-1, None] + .5 + 0 * cover]); f = step(0, .10 * u * min(1, cap / .3), edge); level = np.median(r[(edge < .05 * u) & (edge > 2)], 0); r = 1 + (r / level - 1) * f[..., None]
    return dict(colour=colour, cover=cover, shade=r, when=when, box=box, info=info, off=off)
def tint(r, off):
    """The shade as one number (its green) and how red and blue follow it: red = green ** a, blue = green ** b."""
    m = off & (r[..., 1] < .93) & (r[..., 1] > .2); l = np.log(np.clip(r, .05, 2)); return [round(float((l[..., i][m] * l[..., 1][m]).sum() / (l[..., 1][m] ** 2).sum()), 2) for i in (0, 2)]
def pack(s, path, q=88):
    """Colour on top, cover under it, then shade (left) and time (right) at half size."""
    h, w = s['cover'].shape; g = lambda a: np.repeat(a[..., None], 3, 2); half = lambda a: a.reshape(h // 2, 2, w // 2, 2).mean((1, 3)); a = np.vstack([s['colour'], g(s['cover']), np.hstack([g(half(np.clip(s['shade'][..., 1], 0, 1.25)) * .8), g(np.clip(s['when'], 0, 1))])])
    os.makedirs(os.path.dirname(path), exist_ok=True); Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(path, quality=q, method=6)
def record(style, ink, name, d): f = f'{REC}/{style}--{ink}--{name}.json'; os.makedirs(os.path.dirname(f), exist_ok=True); open(f, 'w').write(json.dumps(d))
def bake(style, text, ink='brown', kind='line', cap=None, u=None):
    if kind == 'word': cap, u = cap or .30, u or 240
    cap, u = cap or SIZE[ink][0], u or (None if kind == 'home' else SIZE[ink][1])
    seed = int(hashlib.md5(f'{text}'.encode()).hexdigest()[:4], 16)
    if kind == 'alphabet': return alphabet(style, ink, cap, 250 if ink == 'cream' else u)
    parts, base = lines(style, text, kind, cap, seed); big = kind == 'home' and ink == 'cream'; u = u or (200 if big else 300)
    if kind == 'home': cap = {('cutouts', "Charmaine's"): .47, ('cutouts', 'Cakes'): .53, ('cutouts', 'See the cakes'): .24}.get((style, text)) or (parts[0]['size'] * (1.2 if style == 'chunky' else 1.6))
    s = shot(style, ink, parts, cap, u, kind == 'home', seed); b = s['box']; name = said(text, kind) + ('-big' if big else '') + ('-brown' if ink == 'brown' else ''); f = f'{DEST}/{style}/{name}.webp'; pack(s, f, 90); w, h = b[2] - b[0], b[3] - b[1]
    A = np.vstack([o for p, _ in parts for o in p])[:, 0] if style == 'cutouts' else np.concatenate([np.r_[p['xy'][:, 0] - p['r'], p['xy'][:, 0] + p['r']] for p in parts])
    d = dict(text=text, key='big' if big else ink, file=f'{style}/{name}.webp', px=[w, h], u=u, size=[w / u, h / u], cap=round(cap, 3), baseline=[round((H / 2 - y) - b[1] / u, 4) for y in base], ink=[round(float(v) + W / 2 - b[0] / u, 4) for v in (A.min(), A.max())], tint=tint(s['shade'], s['off']))
    if style == 'cutouts': d['pieces'] = s['info']
    else:
        if kind == 'word': d['word'] = 1
        d['long'] = round(float(sum(np.hypot(*np.diff(p['xy'], axis=0).T).sum() for p in parts)), 2)
    if kind == 'home': d['at'] = [b[0] / u, b[1] / u]
    if kind == 'home' and style != 'cutouts': d['strokes'] = s['info']; d['path'] = [[round(float(v), 3) for v in (t, x + W / 2 - b[0] / u, H / 2 - y - b[1] / u, r)] for p in parts for (x, y), r, t in list(zip(p['xy'], p['r'], p['t']))[::9] + [(p['xy'][-1], p['r'][-1], p['t'][-1])]]
    record(style, ink, name, d); return f
def alphabet(style, ink, cap, u):
    """Every drawing of every letter on one picture, each with its own time from 0 to 1, for setting text nobody foresaw."""
    G, L = (hands.CUT['glyphs'], hands.CUT['lines']) if style == 'cutouts' else (hands.HANDS[style]['glyphs'], hands.HANDS[style]['lines']); names = sorted(n for n in G if '#' not in n and '~' not in n); z = cap / 120; rows, row, wide = [], [], 0; m = .04 + .2 * cap; gap = 2 * m / z
    for n in names:
        w = L.edge(n)[1].max() - L.edge(n)[0].min() + gap
        if (wide + w) * z > 3.3: rows.append(row); row, wide = [], 0
        row.append(n); wide += w
    rows.append(row); P, out, top = [], [], 0
    for i, row in enumerate(rows):
        f = f'{WORK}/abc-{style}-{ink}-{i}.npz'
        if os.path.exists(f): d = np.load(f, allow_pickle=True)['d'][()]
        else:
            if P and time.time() - T0 > 45: raise TimeoutError
            text = f'\x01{i}'; q = []; last = None
            for n in row: ed = L.edge(n); lo, hi = ed[0].min(), ed[1].max(); s = 0 if last is None else last[1] - last[0] + gap - lo - (0 if style == 'cutouts' else 0); q.append((n, s)); last = (G[n][0] + (9 if style == 'cutouts' else 5), hi)
            line = ' '.join(f'{n}:{s:.2f}' for n, s in q); L[text] = line; fake = text + 'x' * len(row)
            if style == 'cutouts': L[fake] = line; parts = [(p, 0) for p in hands.cut(fake, 0, BENCH, None, i, cap)]; each = [np.vstack(p) for p, _ in parts]
            else: L[fake] = line; parts = hands.write(style, fake, 0, BENCH - cap / 12, size=cap / 1.2, seed=i); each = [np.vstack([np.vstack([s['xy'] - s['r'][:, None], s['xy'] + s['r'][:, None]]) for s in parts if s['letter'] == k]) for k in range(len(row))]
            if style != 'cutouts':
                for k in range(len(row)):
                    S = [s for s in parts if s['letter'] == k]; a, b = S[0]['t'][0], S[-1]['t'][-1]
                    for s in S: s['t'] = (s['t'] - a) / max(b - a, 1e-6)
            s = shot(style, ink, parts, cap, u, False, i); b = s['box']; g = []
            if style == 'cutouts': s['when'] = s['when'] * 0
            for n, e in zip(row, each): (x0, y0), (x1, y1) = e.min(0), e.max(0); lo = L.edge(n)[0].min(); bx = [round((x0 - m + W / 2) * u) - b[0], round((H / 2 - y1 - m) * u) - b[1], round((x1 + m + W / 2) * u) - b[0], round((H / 2 - y0 + m) * u) - b[1]]; bx = [max(v, 0) for v in bx]; g.append((n, bx, round(((x0 - lo * z) + W / 2) * u - b[0] - bx[0], 1), round((H / 2 - (BENCH - cap / 2)) * u - b[1] - bx[1], 1), 0 if style == 'cutouts' else round(float(sum(np.hypot(*np.diff(p['xy'], axis=0).T).sum() for p in parts if p['letter'] == row.index(n))), 2)))

            fade = np.zeros(s['cover'].shape)                                       # each letter's shade dies away before its box ends, so no seam shows when it is set next to another
            for _, bx, *_ in g: ny, nx = bx[3] - bx[1], bx[2] - bx[0]; ey, ex = np.minimum(np.arange(ny), np.arange(ny)[::-1])[:, None], np.minimum(np.arange(nx), np.arange(nx)[::-1])[None]; v = step(0, .45 * m * u, np.minimum(ey, ex) + .0); t = fade[bx[1]:bx[3], bx[0]:bx[2]]; t[:] = np.maximum(t, v[:t.shape[0], :t.shape[1]])
            s['shade'] = 1 + (s['shade'] - 1) * fade[..., None]; d = {k: s[k] for k in ('colour', 'cover', 'shade', 'when', 'off')}; d['g'] = g; np.savez(f, d=np.array(d, object))
        P.append(d)
    n = len(P) // 2 + len(P) % 2; w = max(p['cover'].shape[1] for p in P); none = dict(colour=.9 if ink == 'cream' else .2, cover=0, shade=1, when=0, off=1); S = {}; tall = max(sum(p['cover'].shape[0] for p in C) for C in (P[:n], P[n:]))       # two columns
    for k in none:
        q = 2 if k == 'when' else 1; S[k] = np.full((tall // q, 2 * w // q) + P[0][k].shape[2:], none[k], np.float32)
        for c, C in enumerate((P[:n], P[n:])):
            y = 0
            for p in C: a = p[k]; S[k][y:y + a.shape[0], c * w // q:c * w // q + a.shape[1]] = a; y += a.shape[0]
    f = f'{DEST}/{style}/alphabet{"-brown" if ink == "brown" else ""}.webp'; pack(S, f, 90); glyphs = {}
    out = {'|': ':', '^': '+', '$': '#'}; one = {}
    for i, p in enumerate(P):
        if i == n: top = 0
        for a, b, ox, oy, ln in p['g']: glyphs.setdefault(out.get(a[0], a[0]), []).append([b[0] + (i >= n) * w, b[1] + top, b[2] - b[0], b[3] - b[1], ox, oy, ln]); one.setdefault(a[0], a)
        top += p['cover'].shape[0]
    pairs = {out.get(a, a): {out.get(b, b): int(L.fit(one[a], one[b])) for b in one} | {' ': round(G[one[a]][0] + (51 if style == 'chunky' else 61))} for a in one}
    record(style, ink, 'alphabet', dict(alphabet=True, key=ink, file=f'{style}/{os.path.basename(f)}', px=[2 * w, tall], u=u, cap=cap, glyphs=glyphs, pairs=pairs, tint=tint(S['shade'], S['off'] > 0))); return f
def index():
    out, abc = {k: {} for k in KIND}, {}
    for f in sorted(os.listdir(REC)):
        d = json.load(open(f'{REC}/{f}')); st = f.split('--')[0]
        if d.pop('alphabet', 0): p = d.pop('pairs'); k = d.pop('key'); abc.setdefault(st, {})[k] = d; abc[st]['pairs'] = p; continue
        out[st].setdefault(d.pop('text'), {})[d.pop('key')] = d
    json.dump(out, open(f'{DEST}/index.json', 'w'), separators=(',', ':'), ensure_ascii=False); json.dump(abc, open(f'{DEST}/alphabet.json', 'w'), separators=(',', ':'), ensure_ascii=False); print({k: len(v) for k, v in out.items()}, list(abc))


if __name__ == '__main__':
    T0 = time.time(); a = sys.argv[1:]; opt = lambda n, d: (lambda i: (a.pop(i), a.pop(i))[1])(a.index(n)) if n in a else d; again = '--again' in a and not a.remove('--again'); ink, cap, u, kind = opt('--ink', 'brown'), float(opt('--cap', 0)), round(float(opt('--px', 0)) * 100), opt('--kind', 'line'); part = opt('--part', '0/1')
    if a[0] == 'all':
        i, n = map(int, part.split('/')); left = 0
        for j, (st, t, ink, kind) in enumerate(everything()):
            name = 'alphabet' if kind == 'alphabet' else said(t, kind) + ('-big' if kind == 'home' and ink == 'cream' else '') + ('-brown' if ink == 'brown' else '');
            if j % n != i or os.path.exists(f'{REC}/{st}--{ink}--{name}.json'): continue
            if time.time() - T0 > 80: left += 1; continue
            SPP = 24 if kind == 'alphabet' else 16
            try: bake(st, t, ink, kind); print(f'{time.time() - T0:.0f}', st, name, flush=True)
            except TimeoutError: left += 1
        print('LEFT', left) if left else print('DONE')
    elif a[0] != 'index': print(bake(a[0], a[1] if len(a) > 1 else None, ink, kind, cap, u or None), round(time.time() - T0, 1))
    if a[0] != 'all': index()
