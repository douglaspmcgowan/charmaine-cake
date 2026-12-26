"""sheet.py: put the 24 pictures of each turned cake on one sheet, with their depth on a second one, and note where the camera stood.

python sheet.py OUT_DIR OUT_JS IN_DIR     (IN_DIR/036/00.webp ... from turns.py). The site uses the depth to turn every point of the cake between two pictures
"""
import glob, json, math, os, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image, ImageFilter
out, js, src = sys.argv[1:4]; CELL, COLS, ROWS = 480, 6, 4; os.makedirs(out, exist_ok=True)
def fade(a):                                                                     # the shadow runs off the bottom of the picture, so let it die away first
    al = a[..., 3].astype(float); h, w = al.shape; y = np.clip((h - 1 - np.arange(h)) / (h * .09), 0, 1)[:, None]; x = np.clip(np.minimum(np.arange(w), w - 1 - np.arange(w)) / (w * .06), 0, 1)[None]
    solid = np.clip((al - 170) / 60, 0, 1); a[..., 3] = al * (solid + (1 - solid) * y * x); return Image.fromarray(a)
def grow(d):                                                                     # the edge of the cake carries its depth two points out, so the picture's own soft edge is what shows
    for _ in range(2): n = np.asarray(Image.fromarray(np.where(d == 0, 255, d).astype(np.uint8)).filter(ImageFilter.MinFilter(3))); d = np.where((d == 0) & (n < 255), n, d)
    return d
def one(d):
    id = os.path.basename(d); fs = sorted(glob.glob(d + '/[0-9][0-9].webp')); ds = sorted(glob.glob(d + '/[0-9][0-9].d.png')); to = f'{out}/{id}.webp'
    if len(fs) < COLS * ROWS or len(ds) < COLS * ROWS: return None
    cam = json.load(open(d + '/cam.json')); ims = [Image.open(f).convert('RGBA') for f in fs]; solid = np.any([np.asarray(i)[..., 3] > 235 for i in ims], 0); r, c = np.where(solid.sum(1) > 2)[0], np.where(solid.sum(0) > 2)[0]; W = ims[0].width; mid = W / 2
    half = max(mid - c[0], c[-1] + 1 - mid); k = min(CELL * .47 / half, CELL * .95 / (r[-1] + 1 - r[0])); oy = CELL * .985 - (r[-1] + 1) * k; T = 36 / 70 / W; box = lambda C: ((0 - C / 2) / (k * C / CELL) + mid, (0 - oy * C / CELL) / (k * C / CELL), (C / 2) / (k * C / CELL) + mid, (C - oy * C / CELL) / (k * C / CELL))
    if not os.path.exists(to) or not os.path.exists(to[:-5] + '.d.webp') or os.path.getmtime(to) < max(map(os.path.getmtime, fs + ds)):
        page = Image.new('RGBA', (CELL * COLS, CELL * ROWS), (0, 0, 0, 0)); back = Image.new('L', page.size); x0, y0, x1, y1 = box(CELL)
        for i, (im, z) in enumerate(zip(ims, ds)):
            f = np.asarray(im).astype(np.float32); f[..., :3] *= f[..., 3:] / 255; ch = [Image.fromarray(f[..., j]).transform((CELL, CELL), Image.Transform.EXTENT, (x0, y0, x1, y1), Image.Resampling.BICUBIC) for j in range(4)]; f = np.dstack([np.asarray(q) for q in ch]); f[..., :3] = np.where(f[..., 3:] > .5, f[..., :3] / np.maximum(f[..., 3:], .5) * 255, 0); page.paste(fade(f.clip(0, 255).astype(np.uint8)), (i % COLS * CELL, i // COLS * CELL))
            back.paste(Image.fromarray(grow(np.asarray(Image.open(z).transform((CELL, CELL), Image.Transform.EXTENT, (x0, y0, x1, y1), Image.Resampling.NEAREST))).astype(np.uint8)), (i % COLS * CELL, i // COLS * CELL))
        b = np.asarray(back); Image.fromarray(np.where(b > 0, np.maximum(b // 2 * 2, 2), 0).astype(np.uint8)).convert('RGB').save(to[:-5] + '.d.webp', lossless=True, quality=90, method=5)
        page.save(to, quality=74, method=5, alpha_quality=80)
    return id, [round(float(q), 4) for q in (CELL / k * T, (mid + oy / k) * T, math.radians(cam['el']), cam['z'], cam['dist'], cam['M'])]
with ThreadPoolExecutor(3) as p: got = dict(x for x in p.map(one, sorted(glob.glob(src + '/0[0-9][0-9]'))) if x)
open(js, 'w').write('/* made by kitchen/renders/sheet.py: the cakes that turn, and where the camera stood for each */\nwindow.CC = window.CC || {}; CC.SPIN = ' + json.dumps(got, separators=(',', ':')) + ';\n'); print(len(got), 'cakes', sum(os.path.getsize(f) for f in glob.glob(out + '/*.webp')) // 1000, 'KB')
