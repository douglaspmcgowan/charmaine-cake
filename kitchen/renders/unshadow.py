"""unshadow.py: take the baked shadow off pictures of cakes, leaving the cake alone. The site draws its own shadow on the icing.
python unshadow.py folder [folder ...]"""
import glob, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
def one(f):
    a = np.asarray(Image.open(f).convert('RGBA')).astype(np.float32); al = a[..., 3] / 255; t = ((al - .55) / .37).clip(0, 1); a[..., 3] = al * t * t * (3 - 2 * t) * 255
    if (al > .02).mean() - (a[..., 3] > 5).mean() > .003: Image.fromarray(a.astype(np.uint8)).save(f, quality=86, method=5, alpha_quality=90)
with ThreadPoolExecutor(3) as p: list(p.map(one, [f for d in sys.argv[1:] for f in sorted(glob.glob(d + '/*.webp'))]))
