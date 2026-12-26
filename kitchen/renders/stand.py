"""Trim the finished renders so every cake stands on the bottom edge of its picture, at one size, and save them for the site.

python stand.py OUT IN [IN ...]     PART=0/3 does a third of them; later folders are used only for cakes the earlier ones lack
"""
import glob, os, sys
import numpy as np
from PIL import Image

out, dirs = sys.argv[1], sys.argv[2:]
S, FOOT = 640, .985
def fade(page):                                                                   # the shadow runs off the bottom of the picture, so let it die away first
    a = np.array(page); al = a[..., 3].astype(float); h, w = al.shape; y = np.clip((h - 1 - np.arange(h)) / (h * .09), 0, 1)[:, None]; x = np.clip(np.minimum(np.arange(w), w - 1 - np.arange(w)) / (w * .06), 0, 1)[None]
    solid = np.clip((al - 170) / 60, 0, 1); a[..., 3] = al * (solid + (1 - solid) * y * x); return Image.fromarray(a)


os.makedirs(out, exist_ok=True)
part, parts = map(int, os.environ.get('PART', '0/1').split('/'))
for i in sorted({os.path.basename(p) for d in dirs for p in glob.glob(d + '/0[0-9][0-9].webp')})[part::parts]:
    im = Image.open(next(p for d in dirs if os.path.exists(p := os.path.join(d, i)))).convert('RGBA')
    a = np.asarray(im)[..., 3] > 235                                             # the cake itself; its shadow is lighter
    rows, cols = np.where(a.sum(1) > 3)[0], np.where(a.sum(0) > 3)[0]
    x0, x1, y0, y1 = cols[0], cols[-1] + 1, rows[0], rows[-1] + 1
    k = min(S * .90 / (x1 - x0), S * .95 / (y1 - y0))
    big = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    page = Image.new('RGBA', (S, S))
    page.paste(big, (round(S / 2 - (x0 + x1) / 2 * k), round(S * FOOT - y1 * k)))
    page = fade(page)
    q = 86
    while page.save(os.path.join(out, i), quality=q, method=4) or os.path.getsize(os.path.join(out, i)) > 62000 and q > 60:
        q -= 6
print(len(glob.glob(out + '/*.webp')))
