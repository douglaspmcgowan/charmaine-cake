"""pack.py FILM_DIR FLOW_DIR LOOSE_DIR TRIAL_DIR: turn whatever has been rendered so far into the files the trial page loads.

LOOSE_DIR/<kind> also holds what maps.py wrote. The pictures go to the page in four bundles for each kind: a length, a list of names and places, then the pictures end to end."""
import sys, os, glob, json, struct, numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt
film, flow, loose, site = sys.argv[1:]
for k in ('fondant', 'frosting'):
    for f in sorted(glob.glob(f'{film}/{k}/*.png')):
        if f.endswith('.part.png'): continue
        n = os.path.basename(f)[:-4]; o = f'{loose}/{k}/{n}.webp'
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
for k in ('fondant', 'frosting'):
    groups = {}
    for f in sorted(glob.glob(f'{loose}/{k}/*.webp')):
        n = os.path.basename(f)[:-5]; groups.setdefault('load' if '-load' in n else 'turn' if n.startswith('turn') else 'gallery' if n.startswith('gallery') else 'home', []).append((n, open(f, 'rb').read()))
    for g, files in groups.items():
        at, index = 0, {}
        for n, b in files: index[n] = [at, len(b)]; at += len(b)
        head = json.dumps(index).encode(); open(f'{site}/{k}-{g}.bin', 'wb').write(struct.pack('<I', len(head)) + head + b''.join(b for _, b in files)); print(k, g, len(files), at // 1024, 'KB')
