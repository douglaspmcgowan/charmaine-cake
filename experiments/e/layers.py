"""layers.py LOOSE_DIR OUT_DIR CHECK_DIR: pull the finished pictures apart into things that can move on their own.

  low      the light and colour of the bare icing, blurred: the hill and the lamps. It never moves.
  detail   what is left: ridges and knife marks. It is dragged by a finger and scraped away by a blade.
  over     the lettering and the button with the shade they cast on the icing (colour, and how much it covers)
  pressed  the same for the pushed-in button
  shadow   what the cake's shadow does to the icing, as a multiplier
  cake     the cake; bits: the three gold flowers lying on the icing, each with its own small shade
  field    how far each spot is from the cake (red), whether that edge is the cake's foot (green), how close lettering is (blue)
  slope    how the hill leans, so new marks on it catch the light properly
"""
import sys, json, struct, io, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, distance_transform_edt as edt, label, binary_dilation, binary_closing, binary_fill_holes, map_coordinates
loose, out, check = sys.argv[1:]; W, H = 3.9, 8.44; w, h = 780, 1688; U = 200.
load = lambda f, m='RGB': np.asarray(Image.open(f).convert(m), np.float32) / 255
step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def G(a, s): return gaussian_filter(a, (s, s, 0) if a.ndim == 3 else s, mode='nearest')
def spread(a, ok, sizes=(2, 5, 12, 30, 80)):                       # fill the spots that aren't ok from the ones that are, finest first
    r = np.where(ok[..., None], a, 0); have = ok.astype(np.float32)
    for s in sizes: k = G(ok.astype(np.float32), s); v = G(np.where(ok[..., None], a, 0), s) / np.maximum(k, 1e-6)[..., None]; g = step(.02, .25, k) * (1 - have); r = r + v * g[..., None]; have = have + g
    return r / np.maximum(have, 1e-4)[..., None]
def webp(a, q=92, lossless=False): b = io.BytesIO(); Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(b, 'WEBP', quality=q, lossless=lossless, method=5); return b.getvalue()
def cover(top, base, solid, zone):                                 # top = base*(1-a) + colour*a, where a dark place counts as black that covers a little
    a = np.maximum(1 - np.min(top / np.maximum(base, .02), 2), 0); a = np.maximum(a * zone, solid); a = np.where(a < .012, 0, a); o = np.clip((top - base * (1 - a[..., None])) / np.maximum(a, .012)[..., None], 0, 1); return o, a
for kind in ('frosting', 'fondant'):
    f = lambda n, m='RGB': load(f'{loose}/{kind}/{n}.webp', m); full, words, plain, mask = f('home'), f('home-words'), f('home-plain'), f('home-cake', 'L')
    big = lambda a: np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255
    ink = big(f('home-ink0')); form = [np.round(load(f'{loose}/{kind}/home-form{i}.webp') * 255) for i in (0, 1)]; ht = [(q[..., 0] * 256 + q[..., 1]) / 65535 * 2.5 - .3 for q in form]
    rope = big(np.repeat((form[1][..., 2:] > 0).astype(np.float32) * (ht[1] - ht[0] > .012)[..., None], 3, 2))[..., 0]; yellow = step(-.02, .22, ink[..., 1] - ink[..., 2])
    # bare icing, with the button taken off it
    off = binary_dilation(yellow > .02, iterations=34); base = np.where(off[..., None], spread(plain, ~off, (8, 20, 45, 90)), plain); ed = step(0, 26, edt(~binary_dilation(yellow > .02, iterations=10)))[..., None]; base = base * (1 - ed * off[..., None]) + plain * ed * off[..., None]
    low = G(base, 22); small = low[2::4, 2::4]; lowUp = np.dstack([np.asarray(Image.fromarray(small[..., i]).resize((w, h), Image.BILINEAR)) for i in range(3)]); detail = np.clip(base / lowUp - 1 + .5, 0, 1)
    # lettering and button
    # the lettering is judged by its colour, so no rim of pink goes with it
    zone = step(46, 26, edt(rope < .3)) ; zone = np.maximum(zone, step(46, 30, edt(yellow < .5))); cream = step(.22, .72, (words[..., 1] - base[..., 1]) / np.maximum(.93 - base[..., 1], .1)) * step(8, 3, edt(rope < .3)) * (np.mgrid[:h, :w][0] < .5 * h); solid = np.maximum(cream, step(.1, .75, yellow)); over, oa = cover(words, base, solid, zone)
    y0 = round(.79 * h); y1 = y0 + 287; press = f('press3'); po, pa = cover(press, base[y0:y1], solid[y0:y1], step(2, 26, np.minimum(np.arange(287), np.arange(287)[::-1]))[:, None] * zone[y0:y1])
    # cake, bits, shadow
    L, n = label(mask > .3); sizes = np.bincount(L.ravel()); sizes[0] = 0; main = L == sizes.argmax(); bits = [i for i in range(1, n + 1) if i != sizes.argmax() and sizes[i] > 60]; wide = binary_dilation(mask > .02, iterations=3); bitz = np.zeros((h, w), bool)
    for i in bits: bitz |= binary_dilation(L == i, iterations=14)
    ok = ~wide & ~(bitz & (edt(~main) > 5)); ratio = np.clip(full / np.maximum(words, .03), 0, 1.25); far = edt(~main); s = 0; tot = 0
    for sg, lo, hi in ((1.2, -1, 14), (3.5, 14, 50), (9, 50, 1e9)):
        k = np.where(far < hi, step(lo - 8, lo + 8, far), 0) if lo > 0 else (far < hi) * 1.; k = G(k.astype(np.float32), 4); kk = G(ok.astype(np.float32), sg); s = s + k[..., None] * np.where(kk[..., None] > .02, G(ratio * ok[..., None], sg) / np.maximum(kk, .02)[..., None], 0); tot = tot + k * (kk > .02)
    sh = s / np.maximum(tot, 1e-3)[..., None]; good = tot > .3; sh = np.where(good[..., None], sh, spread(sh, good, (2, 5, 12, 30, 70))); dv = 1 - sh; dv = np.sign(dv) * np.maximum(np.abs(dv) - .008, 0) * step(420, 300, far)[..., None]; sh = 1 - np.clip(dv, -.05, 1)
    cy, cx = np.where(main); box = [cx.min() - 6, cy.min() - 6, cx.max() + 7, cy.max() + 7]; ca = np.where(binary_dilation(main, iterations=2), mask, 0); inner = main & (edt(main) > 1.5); near = edt(~inner, return_indices=True)[1]; cake = np.where(inner[..., None], full, full[near[0], near[1]]); cs = np.s_[box[1]:box[3], box[0]:box[2]]
    sheet, bt = [], []
    for i in bits:
        yy, xx = np.where(L == i); mx, my = int((xx.min() + xx.max()) / 2), int((yy.min() + yy.max()) / 2); b = np.s_[my - 32:my + 32, mx - 32:mx + 32]; z = step(31, 24, np.hypot(*np.mgrid[-32:32, -32:32])); o, a = cover(full[b], words[b] * sh[b], np.where(L[b] == i, mask[b], 0), z); a = np.where((edt(~(L == i))[b] > 16), 0, a) * z; sheet.append(np.vstack([o, np.repeat(a[..., None], 3, 2)])); bt.append([mx / U, my / U])
    # distances, in page units
    shut = binary_fill_holes(binary_closing(np.pad(main, 40), iterations=16)[40:-40, 40:-40]); shut = G(shut.astype(np.float32), 5) > .5; sd = (edt(~shut) - edt(shut)) / U; sd = G(sd, 3); yy = np.mgrid[:h, :w][0] / U; foot = step(4.3, 4.75, yy)
    letters = np.maximum(cream, yellow); nl = step(.40, .16, edt(letters < .5) / U); field = np.dstack([np.clip(sd / 2 + .5, 0, 1), foot, nl])[2::4, 2::4]
    hs = G(np.asarray(Image.fromarray(ht[0].astype(np.float32)).resize((w, h), Image.BICUBIC)), 14) * U; slope = np.dstack([np.clip(np.gradient(hs, axis=1) / 4 + .5, 0, 1), np.clip(np.gradient(hs, axis=0) / 4 + .5, 0, 1), hs * 0])[2::4, 2::4]
    files = dict(low=webp(small, lossless=True), detail=webp(detail, 93), over=webp(over, 94), overa=webp(oa, 96), pressed=webp(po, 92), presseda=webp(pa, 95), shadow=webp(sh * .8, 93), cake=webp(cake[cs], 93), cakea=webp(ca[cs], 98), bits=webp(np.hstack(sheet), lossless=True), field=webp(field, lossless=True), slope=webp(slope, lossless=True))
    at, idx = 0, {}
    for k, b in files.items(): idx[k] = [at, len(b)]; at += len(b)
    head = json.dumps(dict(files=idx, box=[round(float(q) / U, 4) for q in box], bits=bt)).encode(); open(f'{out}/{kind}.bin', 'wb').write(struct.pack('<I', len(head)) + head + b''.join(files.values())); print(kind, at // 1024, 'KB', {k: len(b) // 1024 for k, b in files.items()}, bt, len(bits))
    c = lowUp * (detail + .5); c = c * (1 - oa[..., None]) + over * oa[..., None]; c = c * sh; whole = c.copy(); whole = whole * (1 - ca[..., None]) + cake * ca[..., None]; e = np.abs(whole - full); e[bitz] = 0; print('rebuilt picture differs by', e.mean(), np.percentile(e, 99.9))
    Image.fromarray((np.clip(np.hstack([base, over * oa[..., None] + (1 - oa[..., None]) * .5, sh * .8, whole, np.dstack([field[..., 0]] * 3).repeat(4, 0).repeat(4, 1)]), 0, 1) * 255).astype(np.uint8)).resize((1950, 844)).save(f'{check}/layers-{kind}.png')
