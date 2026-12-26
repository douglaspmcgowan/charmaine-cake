"""turns.py: put the 16 pictures of each cake from every side on one sheet, with how far back each point is on a second one, and note where the camera stood.
Run from the repository root: python web/tools/turns.py IN_DIR [ID ...]     (IN_DIR/036/00.webp ... from kitchen/renders/turns.py --n 16). Leaves out cakes whose pictures are not all there.
Writes web/assets/turn/NNN.webp and NNN.d.webp, and web/js/sides.js. The page works out every angle between two pictures from the depth."""
import glob, json, math, os, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
from scipy.ndimage import binary_dilation, distance_transform_edt, gaussian_filter, map_coordinates, minimum_filter
from scipy.optimize import minimize
src, only = sys.argv[1], sys.argv[2:]; CELL, N, COLS = 480, 16, 4; out = 'web/assets/turn'; os.makedirs(out, exist_ok=True); SKIP = set(json.load(open('web/tools/no-turn.json')) if os.path.exists('web/tools/no-turn.json') else [])
def clean(f, z):                                                                 # the cake alone: its painted shadow has no depth behind it
    a = np.asarray(Image.open(f).convert('RGBA')).astype(np.float32); d = np.asarray(Image.open(z)); al = a[..., 3] / 255; solid = d > 0
    keep = binary_dilation(solid, iterations=1) | ((a[..., :3].max(2) > 56) & (al > .25) & binary_dilation(solid, iterations=5)); a[..., 3] *= keep; return a, d
def bounds(al): r, c = np.where((al > 128).sum(1) > 1)[0], np.where((al > 128).sum(0) > 1)[0]; return c[0], r[0], c[-1] + 1, r[-1] + 1
def grow(d):                                                                     # the edge carries its depth two points out, so the picture's own soft edge is what shows
    for _ in range(2): n = minimum_filter(np.where(d == 0, 255, d), 3); d = np.where((d == 0) & (n < 255), n, d)
    return d
def past(g):                                                                     # the cake's own colour goes on past its edge: enlarging mixes in what lies just outside, and black there made a dark, ragged rim
    far, (r, c) = distance_transform_edt(g[..., 3] < 200, return_indices=True); f = g.copy(); f[..., :3] = g[r, c, :3]; f[..., :3] += (g[g[..., 3] > 200][:, :3].mean(0) - f[..., :3]) * np.clip((far - 6) / 10, 0, 1)[..., None]; return f
def settle(still, first, fit):                                                   # moves the first picture by parts of a point until it covers the still one: the outlines alone leave the cake a step to one side, which shows as a jump when it begins to turn
    grey = lambda a: (a[..., :3] / 255. * (a[..., 3:] / 255.)) @ [.3, .5, .2] + a[..., 3] / 255. * .6; st, v = grey(still.astype(float)), grey(first.astype(float)); n, c = len(st), len(v); y, x = (np.mgrid[0:n, 0:n] + .5) / n
    far = lambda f: np.abs(map_coordinates(v, [(y - f[1]) / f[2] * c - .5, (x - f[0]) / f[2] * c - .5], order=1) - st).mean(); f0 = np.array(fit)
    return f0 + minimize(lambda q: far(f0 + q / n), np.zeros(3), method='Nelder-Mead', options=dict(xatol=.02, fatol=1e-6, initial_simplex=np.vstack([np.zeros(3), np.eye(3) * 1.5]), maxiter=400)).x / n
def one(p):
    id = os.path.basename(p); fs = sorted(glob.glob(p + '/[0-9][0-9].webp')); ds = sorted(glob.glob(p + '/[0-9][0-9].d.png')); to = f'{out}/{id}.webp'
    if len(fs) != N or len(ds) != N or id in SKIP: return None
    cam = json.load(open(p + '/cam.json')); both = [clean(f, z) for f, z in zip(fs, ds)]; W = both[0][0].shape[1]; mid = W / 2; B = [bounds(a[..., 3]) for a, _ in both]
    x0, y0, x1, y1 = min(b[0] for b in B), min(b[1] for b in B), max(b[2] for b in B), max(b[3] for b in B); half = max(mid - x0, x1 - mid); k = min(CELL * .485 / half, CELL * .97 / (y1 - y0)); oy = CELL * .985 - y1 * k; T = 36 / 70 / W
    box = ((0 - CELL / 2) / k + mid, (0 - oy) / k, (CELL / 2) / k + mid, (CELL - oy) / k); cut = lambda q, how: Image.fromarray(q).transform((CELL, CELL), Image.Transform.EXTENT, box, how)
    page, back = np.zeros((CELL * COLS, CELL * COLS, 4), np.uint8), np.zeros((CELL * COLS, CELL * COLS), np.uint8)
    for i, (f, d) in enumerate(both):
        f = f.copy(); f[..., :3] *= f[..., 3:] / 255; g = np.dstack([np.asarray(cut(f[..., j], Image.Resampling.BICUBIC)) for j in range(4)]); g[..., :3] = np.where(g[..., 3:] > .5, g[..., :3] / np.maximum(g[..., 3:], .5) * 255, 0); y, x = i // COLS * CELL, i % COLS * CELL
        q = past(g.clip(0, 255)); q[..., 3] = ((gaussian_filter(q[..., 3], .8) - 127) * 1.35 + 127).clip(0, 255); page[y:y + CELL, x:x + CELL] = q; back[y:y + CELL, x:x + CELL] = grow(np.asarray(cut(d, Image.Resampling.NEAREST)))
    Image.fromarray(np.where(back > 0, np.maximum(back // 2 * 2, 2), 0).astype(np.uint8)).convert('RGB').save(to[:-5] + '.d.webp', lossless=True, quality=90, method=5); Image.fromarray(page).save(to, quality=78, method=5, alpha_quality=95, exact=True)
    # where a sheet's first picture must lie for the cake to stand exactly where its still picture does (shares of the still's square)
    still = Image.open(f'web/assets/cakes/{id}.webp').convert('RGBA'); s = bounds(np.asarray(still)[..., 3] * 1.0); S = still.width; v = bounds(page[:CELL, :CELL, 3] * 1.0); z = ((s[3] - s[1]) / S) / ((v[3] - v[1]) / CELL); fit = [(s[0] + s[2]) / 2 / S - (v[0] + v[2]) / 2 / CELL * z, s[3] / S - v[3] / CELL * z, z]
    print(id, 'widths', round((s[2] - s[0]) / S / ((v[2] - v[0]) / CELL) / z, 3), os.path.getsize(to) // 1000, os.path.getsize(to[:-5] + '.d.webp') // 1000, 'KB', flush=True)
    fit = settle(np.asarray(Image.open(f'web/assets/cakes/{id}.webp').convert('RGBA').resize((320, 320), Image.LANCZOS)), page[:CELL, :CELL], fit)
    return id, [round(float(q), 4) for q in (CELL / k * T, (mid + oy / k) * T, math.radians(cam['el']), cam['z'], cam['dist'], cam['M'])] + [round(float(q), 5) for q in fit]
js = 'web/js/sides.js'; got = json.loads(open(js).read().split('=', 1)[1]) if os.path.exists(js) else {}
with ThreadPoolExecutor(2) as p: got.update(x for x in p.map(one, [f'{src}/{i}' for i in only] if only else sorted(glob.glob(src + '/0[0-9][0-9]'))) if x)
got = {k: got[k] for k in sorted(got) if k not in SKIP and os.path.exists(f'{out}/{k}.webp')}
open(js, 'w').write('// sides.js: written by tools/turns.py. The cakes that were drawn from every side: how the camera stood (scale, top, tilt, height looked at, distance, depth), and where the first picture lies over the still one.\nexport const SIDES = ' + json.dumps(got, separators=(',', ':')) + '\n'); print(len(got), 'cakes')
