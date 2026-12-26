# seat.py: python3 web/tools/seat.py 036   Takes the white board away from under a cake, in its picture, its turning and its film, so it can sit straight on the icing of the front page. Writes the same three as 036s. Then run web/tools/edge.py 036s and web/tools/have.sh.
# The board is found as what is white or grey and joins the outer edge of the picture's lower half; loose bits on it go with it.
import sys, os, glob, json, tempfile, subprocess
import numpy as np
from PIL import Image
from scipy import ndimage as nd
n = sys.argv[1]; A = 'web/assets/'
def cake(rgb, cover, low=.50):                                     # where the cake is, without its board: 0 to 1
    f = rgb.astype(float); hi, lo = f.max(-1), f.min(-1); grey = (hi - lo) < .22 * hi + 6; on = cover > .5; h, w = on.shape; y = np.arange(h)[:, None] > h * low
    out = nd.binary_dilation(~on, iterations=3); seen = nd.binary_propagation(out & y & (grey | ~on), mask=(grey | ~on) & y); body = on & ~nd.binary_dilation(seen, iterations=max(1, round(w / 480)))
    lab, k = nd.label(body); size = nd.sum(body, lab, range(1, k + 1)) if k else []; keep = np.zeros_like(on)
    for i, s in enumerate(size, 1):
        ys = np.where(lab == i)[0]
        if s > .02 * w * h or ys.max() < h * low: keep |= lab == i
    keep = nd.binary_opening(keep, iterations=1) | (keep & (np.arange(h)[:, None] < h * low)); r = round(w / 60); ball = np.hypot(*np.mgrid[-r:r + 1, -r:r + 1]) <= r; whole = keep | (nd.binary_closing(np.pad(keep, r), ball)[r:-r, r:-r] & on & (np.arange(h)[:, None] > h * low)); return whole, keep          # whole: also the dark line under the cord, which is as grey as the board
def soft(keep, cover, s=.8): return np.minimum(cover, np.clip((nd.gaussian_filter(keep.astype(float), s) - .25) / .5, 0, 1))
def spread(rgb, keep):                                            # the colour of the cake carried on a little past its edge, so no white line is left
    core = nd.binary_erosion(keep, iterations=1); i = nd.distance_transform_edt(~core, return_distances=False, return_indices=True); return rgb[i[0], i[1]]
i = np.array(Image.open(f'{A}cakes/{n}.webp').convert('RGBA')); assert i.shape[1] == 640, 'use the 640 picture'
k, own = cake(i[..., :3], i[..., 3] / 255); a = soft(k, i[..., 3] / 255); Image.fromarray(np.dstack([spread(i[..., :3], own), (a * 255).round().astype('uint8')])).save(f'{A}cakes/{n}s.webp', quality=92, method=6)
t = np.array(Image.open(f'{A}turn/{n}.webp').convert('RGBA')); d = np.array(Image.open(f'{A}turn/{n}.d.webp').convert('RGB')); c = t.shape[0] // 4
for q in range(16):
    s = np.s_[q // 4 * c:q // 4 * c + c, q % 4 * c:q % 4 * c + c]; k, own = cake(t[s][..., :3], t[s][..., 3] / 255, .43); a = soft(k, t[s][..., 3] / 255); t[s] = np.dstack([spread(t[s][..., :3], own), (a * 255).round().astype('uint8')]); z = d[s].copy(); z[~nd.binary_dilation(k)] = 0; d[s] = z
Image.fromarray(t).save(f'{A}turn/{n}s.webp', quality=88, method=6); Image.fromarray(d).save(f'{A}turn/{n}s.d.webp', lossless=True)
l = json.load(open(A + 'make/index.json')); m = next(x for x in l if x['file'].startswith(n + '-')); f = f"{A}make/{m['file']}"
with tempfile.TemporaryDirectory() as T:
    subprocess.run(['ffmpeg', '-v', 'error', '-i', f, T + '/a%03d.png'], check=True)
    for p in sorted(glob.glob(T + '/a*.png')):
        v = np.array(Image.open(p).convert('RGB')); w = v.shape[1] // 2; rgb, cov = v[:, :w], v[:, w:, 0] / 255; k, own = cake(rgb, cov, .36); a = soft(k, cov); near = spread(rgb, own) if own.any() else rgb * 0; near = np.where((nd.distance_transform_edt(~k) < 6)[..., None], near, 0) if k.any() else near
        Image.fromarray(np.hstack([near.astype('uint8'), np.repeat((a * 255).astype('uint8')[..., None], 3, 2)])).save(p.replace('/a', '/b'))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(m['fps']), '-i', T + '/b%03d.png', '-c:v', 'libx264', '-profile:v', 'high', '-crf', '20', '-preset', 'veryslow', '-pix_fmt', 'yuv420p', '-color_range', 'tv', '-colorspace', 'bt709', '-color_trc', 'bt709', '-color_primaries', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-movflags', '+faststart', f.replace(n + '-', n + 's-')], check=True)
l = [x for x in l if x['id'] != n + 's']; l.insert(l.index(m) + 1, {**m, 'file': m['file'].replace(n + '-', n + 's-'), 'id': n + 's', 'box': m['box'].replace(n, n + 's'), 'seated': True}); json.dump(l, open(A + 'make/index.json', 'w'))
