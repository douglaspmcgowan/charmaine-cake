"""first.py NAME...: the first picture of an opening (assets/load/NAME-first.webp), with bare board added where a window shows more than the film holds.
Tall ones get 1.8 units on the left and right, wide ones 1.4 above and below. index.html counts on these numbers. Run it once on a newly drawn picture."""
import sys, numpy as np
from PIL import Image, ImageFilter
def beside(a, n):                                        # n pixels of board that go on from the left edge of a: its light carries on, evened out further away, with the grain of the board itself
    a = a[:, :20].copy(); h = len(a); icing = (a[..., 0] - a[..., 1] > 32).any(1); icing = np.convolve(icing, np.ones(25), 'same') > 0; good = np.flatnonzero(~icing)      # where icing touches the edge the board beside it is taken
    for r in np.flatnonzero(icing): a[r] = a[good[np.abs(good - r).argmin()]]
    edge = np.repeat(a[:, :10].mean(1)[:, None], 4, 1); rows = lambda s: np.asarray([np.convolve(np.pad(edge[:, 0, c], 3 * s, 'edge'), (lambda g: g / g.sum())(np.exp(-.5 * (np.arange(-3 * s, 3 * s + 1) / s) ** 2)), 'valid') for c in range(3)]).T
    near, far = rows(6), rows(90); t = np.clip(np.arange(n) / (n * .7), 0, 1); t = (t * t * (3 - 2 * t))[None, :, None]; base = near[:, None] * (1 - t) + far[:, None] * t
    strip = a[:, :20]; grain = strip - np.asarray([np.convolve(np.pad(strip.mean(1)[:, c], 24, 'edge'), np.ones(49) / 49, 'valid') for c in range(3)]).T[:, None]; r = np.random.default_rng(4); g = np.zeros((h, n, 3))
    for x in range(0, n, 10):                            # patches of the grain, in another order each time, so nothing is repeated or mirrored
        w = min(10, n - x); g[:, x:x + w] = np.roll(grain, int(r.integers(h)), 0)[:, 5:5 + w]
    return np.clip(base + g * .6, 0, 255)[:, ::-1]
for name in sys.argv[1:]:
    f = f'web/assets/load/{name}-first.webp'; im = Image.open(f).convert('RGB'); a = np.asarray(im).astype(float); wide = name.endswith('-wide')
    if abs(im.width / im.height - (13.4 / 5.6 if wide else 3.9 / 8.44)) > .02: print(name, 'has its board already'); continue
    if wide: a = a.transpose(1, 0, 2)
    n = round((1.4 * im.height / 5.6) if wide else 1.8 * im.width / 3.9); a = np.concatenate([beside(a, n), a, beside(a[:, ::-1], n)[:, ::-1]], 1)
    if wide: a = a.transpose(1, 0, 2)
    Image.fromarray(a.round().astype('uint8')).save(f, quality=62, method=6); print(name, a.shape[1], a.shape[0])
