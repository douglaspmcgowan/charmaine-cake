"""pack.py FILM_DIR FLOW_DIR SITE_DIR: turn whatever has been rendered so far into the files the trial page loads"""
import sys, os, glob, numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt
film, flow, site = sys.argv[1:]
for k in ('fondant', 'frosting'):
    for f in sorted(glob.glob(f'{film}/{k}/*.png')):
        if f.endswith('.part.png'): continue
        n = os.path.basename(f)[:-4]; o = f'{site}/{k}/{n}.webp'
        if os.path.exists(o) and os.path.getmtime(o) > os.path.getmtime(f): continue
        im = Image.open(f)
        if n.endswith('-cake'):
            m = np.array(im.getchannel('A')); m[:int(m.shape[0] * .27)] = 0; m[int(m.shape[0] * .78):] = 0; im = Image.fromarray(m).convert('RGB')   # the cake alone, without the lettering
            im.save(o, quality=85); continue
        im.convert('RGB').save(o, quality=84 if n.startswith('turn') else 80 if 'load' in n else 90, method=5)
N = len(glob.glob(f'{flow}/flow*.npz'))
if N and not os.path.exists(f'{site}/cake/ahead.webp'):
    for key, name in (('f', 'ahead'), ('k', 'behind')):
        sheet = None
        for i in range(N):
            z = np.load(f'{flow}/flow{i:02d}.npz'); on = z['on']; ix = distance_transform_edt(~on, return_indices=True)[1]; d = distance_transform_edt(~on); v = z[key][ix[0], ix[1]] * np.clip(1 - (d - 5) / 8, 0, 1)[..., None]; h, w = on.shape
            if sheet is None: sheet = np.zeros((h * 6, w * 6, 3), np.uint8)
            r, c = divmod(i, 6); sheet[r * h:r * h + h, c * w:c * w + w] = np.dstack([np.clip(v / .6 + .5, 0, 1) * 255 + .5, on * 255])
        Image.fromarray(sheet).save(f'{site}/cake/{name}.webp', lossless=True); print(name, sheet.shape, os.path.getsize(f'{site}/cake/{name}.webp'))
