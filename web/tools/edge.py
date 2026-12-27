# edge.py: python3 web/tools/edge.py 025   Doubles a cake's picture and smooths its cut edge, for a cake shown large. It stays in the same place, so its film and its turning still fit. Run once, on the 640 picture.
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
f = f'web/assets/cakes/{sys.argv[1]}.webp'; i = Image.open(f).convert('RGBA')
if i.width != 640: sys.exit(f'{f} is {i.width} wide: already done')
a = np.array(i).astype(float); al = a[..., 3] / 255; rgb = a[..., :3]
inside = al > .97; near = nd.distance_transform_edt(~inside, return_distances=False, return_indices=True)
fill = rgb[near[0], near[1]]; far = al < .97; w = nd.gaussian_filter(inside.astype(float), .9)[..., None]; rgb = np.where(far[..., None], np.stack([nd.gaussian_filter(rgb[..., k] * inside, .9) for k in range(3)], -1) / np.maximum(w, 1e-6) * (w > .02) + fill * (w <= .02), rgb)          # colour under the edge comes from the cake, so no dark or pale line is left
big = np.stack([np.array(Image.fromarray(rgb[..., k].astype('float32')).resize((1280, 1280), Image.LANCZOS)) for k in range(3)], -1)
soft = nd.gaussian_filter(np.array(Image.fromarray(al.astype('float32')).resize((1280, 1280), Image.BICUBIC)), 1.7)
t = np.clip((soft - .28) / .44, 0, 1); t = t * t * (3 - 2 * t)
Image.fromarray(np.dstack([np.clip(big, 0, 255), t * 255]).round().astype('uint8')).save(f, quality=86, method=6)
