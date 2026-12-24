"""cut-cakes.py: take the painted shadow off the standing pictures in site/assets/cakes, so the page can cast its own.
Run from the repository root. Writes web/assets/cakes/NNN.webp, same size and place, only the cake."""
import glob, os, numpy as np
from PIL import Image
from scipy.ndimage import binary_dilation, distance_transform_edt as edt, label
for f in sorted(glob.glob('site/assets/cakes/*.webp')):
    a = np.asarray(Image.open(f).convert('RGBA'), np.float32) / 255; c, al = a[..., :3], a[..., 3]
    core = al > .93; L, n = label(core, np.ones((3, 3))); size = np.bincount(L.ravel()); keep = size > 12; keep[0] = False; core = keep[L]
    rim = binary_dilation(core, iterations=2) & ~core                       # the soft edge of the cake itself
    light = c.max(2) > .22                                                  # a shadow is black; thin wires and lace are not
    out = np.where(core, 1, np.where(rim | (light & (al > .25) & binary_dilation(core, iterations=9)), al, 0))
    out = np.where(rim & ~light, np.minimum(al, np.clip((al - .55) / .4, 0, 1)), out)
    near = edt(~core, return_indices=True)[1]; col = np.where((out > .97)[..., None], c, c[near[0], near[1]])
    im = np.dstack([col, out]); os.makedirs('web/assets/cakes', exist_ok=True)
    Image.fromarray((im * 255 + .5).astype(np.uint8)).save('web/assets/cakes/' + os.path.basename(f), 'WEBP', quality=90, method=5, exact=True)
