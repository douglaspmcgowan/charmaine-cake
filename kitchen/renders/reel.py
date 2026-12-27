"""Trim a run of pictures of one cake with a single crop, so the cake keeps still and its stand sits on the bottom edge.

python reel.py OUT IN [--size 560] [--limit 30000]
"""
import argparse, glob, os
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image

p = argparse.ArgumentParser(); p.add_argument('out'); p.add_argument('src'); p.add_argument('--size', type=int, default=560); p.add_argument('--limit', type=int, default=30000); o = p.parse_args()
files = sorted(glob.glob(o.src + '/[0-9][0-9].webp')); os.makedirs(o.out, exist_ok=True); box = [9999, 9999, 0, 0]
for f in files:                                                                  # what the whole run covers; shadows are lighter than 235
    im = Image.open(f).convert('RGBA'); a = np.asarray(im)[..., 3] > 235; r, c = np.where(a.sum(1) > 3)[0], np.where(a.sum(0) > 3)[0]
    box = [min(box[0], c[0]), min(box[1], r[0]), max(box[2], c[-1] + 1), max(box[3], r[-1] + 1)]
S = o.size; k = min(S * .92 / (box[2] - box[0]), S * .96 / (box[3] - box[1])); mid = im.width / 2                                # the stand is in the middle of the picture


def fade(page):                                                                   # the shadow runs off the bottom of the picture, so let it die away first
    a = np.array(page); al = a[..., 3].astype(float); h, w = al.shape; y = np.clip((h - 1 - np.arange(h)) / (h * .09), 0, 1)[:, None]; x = np.clip(np.minimum(np.arange(w), w - 1 - np.arange(w)) / (w * .06), 0, 1)[None]
    solid = np.clip((al - 170) / 60, 0, 1); a[..., 3] = al * (solid + (1 - solid) * y * x); return Image.fromarray(a)


def one(f):
    im = Image.open(f).convert('RGBA'); big = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS); page = Image.new('RGBA', (S, S)); page.paste(big, (round(S / 2 - mid * k), round(S * .985 - box[3] * k)))
    page = fade(page)
    to, q = os.path.join(o.out, os.path.basename(f)), 82
    while page.save(to, quality=q, method=5) or os.path.getsize(to) > o.limit and q > 50: q -= 8
    return os.path.getsize(to)


with ThreadPoolExecutor(4) as pool: sizes = list(pool.map(one, files))
print(len(sizes), 'pictures', sum(sizes) // 1000, 'KB; box', box, 'scale', round(k, 2))
