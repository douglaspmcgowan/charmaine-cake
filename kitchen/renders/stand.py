"""Trim the finished renders so every cake stands on the bottom edge of its picture, at one size, and save them for the site.

python stand.py OUT IN [IN ...]     later folders are used only for cakes the earlier ones lack
"""
import glob, os, sys
import numpy as np
from PIL import Image

out, dirs = sys.argv[1], sys.argv[2:]
S, FOOT = 640, .985
os.makedirs(out, exist_ok=True)
for i in sorted({os.path.basename(p) for d in dirs for p in glob.glob(d + '/[0-9][0-9][0-9].webp')}):
    im = Image.open(next(p for d in dirs if os.path.exists(p := os.path.join(d, i)))).convert('RGBA')
    a = np.asarray(im)[..., 3] > 235                                             # the cake itself; its shadow is lighter
    rows, cols = np.where(a.sum(1) > 3)[0], np.where(a.sum(0) > 3)[0]
    x0, x1, y0, y1 = cols[0], cols[-1] + 1, rows[0], rows[-1] + 1
    k = min(S * .90 / (x1 - x0), S * .95 / (y1 - y0))
    big = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    page = Image.new('RGBA', (S, S))
    page.paste(big, (round(S / 2 - (x0 + x1) / 2 * k), round(S * FOOT - y1 * k)))
    q = 86
    while page.save(os.path.join(out, i), quality=q, method=6) or os.path.getsize(os.path.join(out, i)) > 62000 and q > 60:
        q -= 6
print(len(glob.glob(out + '/*.webp')))
