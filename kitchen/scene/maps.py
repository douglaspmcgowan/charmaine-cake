"""maps.py: the icing itself, for the page that draws it live. python maps.py KIND OUT_DIR
<place>-form0 (icing only) and form1 (with the piping) are lossless: red and green hold the height, blue when each bit of piping was laid; -when holds the same for the icing, more finely. <place>-ink0 and ink1 are the colours."""
import sys, os, numpy as np, scene
from PIL import Image
from scipy.ndimage import map_coordinates
kind, out = sys.argv[1:]; os.makedirs(out, exist_ok=True); w = 600; hh = round(w * scene.H / scene.W); LO, HI = -.3, 2.2
gx, gy = np.meshgrid((np.arange(w) + .5) / w * scene.W - scene.W / 2, scene.H / 2 - (np.arange(hh) + .5) / hh * scene.H); at = [(gy - scene.Y[0]) / scene.D, (gx - scene.X[0]) / scene.D]
take = lambda a, o=1: map_coordinates(a, at, order=o, mode='nearest')
for place in ('home', 'gallery'):
    A, B = scene.bare(kind, 0, place), scene.page(kind, 0, place); B = (B[0], B[1], scene.piped(A[0], B[0], B[2]))
    q = np.clip(take(A[2]) * 65535, 0, 65535).astype(int); Image.fromarray(np.dstack([q >> 8, q & 255, q * 0]).astype(np.uint8)).save(f'{out}/{place}-when.webp', lossless=True, quality=60)
    for n, (h, c, t) in ((0, A), (1, B)):
        v = np.clip((take(h) - LO) / (HI - LO) * 65535, 0, 65535).astype(int); Image.fromarray(np.dstack([v >> 8, v & 255, np.clip((take(t, 0) - .7) / .3 * 255, 0, 255)]).astype(np.uint8)).save(f'{out}/{place}-form{n}.webp', lossless=True, quality=60)
        s = np.dstack([take(c[..., k]) for k in range(3)]).clip(0, 1); s = np.where(s < .0031308, s * 12.92, 1.055 * s ** (1 / 2.4) - .055); Image.fromarray((s * 255 + .5).astype(np.uint8)).save(f'{out}/{place}-ink{n}.webp', quality=90)
