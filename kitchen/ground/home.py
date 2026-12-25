"""home.py: the home screen's icing with nothing written on it, taken apart into things that can move on their own.

  run.sh home.py KIND draw    draw the five pictures, in pieces; run again until it says ALL DRAWN
  run.sh home.py KIND pack    web/assets/ground/KIND-home.json
  Add `wide` at the end for the landscape home page: KIND-home-wide.json.

bare: no button, no cake. plain: with the button. press: with the button pushed in. cake: with the crown. mask: the crown alone. What the layers are: see experiments/e/layers.py. Here nothing has to be guessed, because the icing under the button and under the cake was drawn too.
"""
import sys, os, time; ROOT = os.environ['CAKE_ROOT']; sys.path[:0] = [ROOT + '/kitchen/scene', ROOT + '/experiments', ROOT + '/kitchen/ground']
from common import *
from scipy.ndimage import gaussian_filter, distance_transform_edt as edt, label, binary_dilation, binary_closing, binary_fill_holes, map_coordinates
import bins; from bins import webp
w, h = 780, 1688; U = 200.; OV = 16; CUTS = [0, 430, 830, 1240, 1688]; PRESS = (1333, 1621); WIDE = sys.argv[-1] == 'wide'; SIZE = (W, H); HOLD = (.27, .78); FOOT = (4.3, 4.75); PX = (0, 780); TAG = ''; TILES = [(0, max(0, CUTS[i] - OV), w, min(h, CUTS[i + 1] + OV)) for i in range(4)]; WHICH = dict(bare=range(4), plain=range(4), cake=range(4), mask=range(4), press=[3])      # the strip the pushed-in button is drawn in, as in the first trial
if WIDE:
    w, h = 2680, 1120; SIZE = (13.4, 5.6); TAG = 'wide-'; PRESS = (740, 1010); PX = (640, 1260); HOLD = (.05, .93); FOOT = (2.92, 3.37)
    TILES = [(max(0, c * 536 - OV), max(0, r * 560 - OV), min(w, c * 536 + 536 + OV), min(h, r * 560 + 560 + OV)) for r in (0, 1) for c in range(5)] + [(620, 720, 1280, 1030)] + [(1290 + 480 * c - OV, 110 + 505 * r - OV * (r > 0), 1770 + 480 * c + OV, min(h, 615 + 505 * r + OV)) for r in (0, 1) for c in (0, 1)]; WHICH = dict(bare=range(10), plain=[10], cake=[11, 12, 13, 14], mask=[11, 12, 13, 14], press=[10])
def ice(kind, name):
    """bare, plain or press: height and colour."""
    import knife, roll; s, bh, bc, h, c = (knife if kind == 'frosting' else roll).finished('wide' if WIDE else 'tall')      # what the last stroke of the film leaves
    return (bh, bc) if name == 'bare' else (h, c) if name == 'plain' else (knife.pushed(s, h, c, bh), c)
def draw(kind, only=None):
    t = time.time(); longest = 25; held = None; at = lambda n, i: f'{WORK}/home-{TAG}{kind}-{n}-{i}.png'
    jobs = [(n, i) for n in ('bare', 'plain', 'cake', 'mask', 'press') for i in WHICH[n]]
    for n, i in jobs:
        f = at(n, i)
        if os.path.exists(f) or os.path.exists(f + '.busy') and time.time() - os.path.getmtime(f + '.busy') < 130: continue
        if time.time() - t + longest * 1.15 > 108: print('run again', round(longest)); return
        open(f + '.busy', 'w').close(); t1 = time.time(); need = 'plain' if n in ('cake', 'mask') else n; cakes = n in ('cake', 'mask')
        if held != (need, cakes):
            a, c = ice(kind, need); held = (need, cakes)
            if WIDE:
                import knife; s = knife.Shape('wide', D); knife.scenery(s, a, c, 1, w, 20, kind); bpy.data.objects['sheet'].name = 'page'
                if cakes: b = scene.BASE; scene.cake(0, width=2.75, tip=scene.TIP, board=False, foot=(s.cake[0], s.cake[1], b[2]))
            else:
                kit.reset(37); scene.surface(a, c, kind)
                if cakes: scene.put('home')
                scene.lights(w, 20)
        sc = bpy.context.scene; m = n == 'mask'; sc.render.film_transparent = m; sc.render.image_settings.color_mode = 'RGBA' if m else 'RGB'; bpy.data.objects['page'].is_holdout = m
        x0, y0, x1, y1 = TILES[i]; sc.render.resolution_x, sc.render.resolution_y = w, h; sc.cycles.samples = 6 if m else 20; sc.render.use_border = sc.render.use_crop_to_border = True; sc.render.border_min_x, sc.render.border_max_x, sc.render.border_min_y, sc.render.border_max_y = x0 / w, x1 / w, 1 - y1 / h, 1 - y0 / h; sc.render.filepath = f + '.part.png'; bpy.ops.render.render(write_still=True); os.replace(f + '.part.png', f); os.remove(f + '.busy'); longest = max(longest, time.time() - t1)
    print('ALL DRAWN' if all(os.path.exists(at(*j)) for j in jobs) else 'others at work')
def whole(kind, n):
    """The pieces put together, each fading into the next. Where a picture has no piece, it is the one it was made from."""
    from PIL import Image
    s = np.zeros((h, w, 3), np.float32); k = np.zeros((h, w, 1), np.float32)
    for i in WHICH[n]:
        x0, y0, x1, y1 = TILES[i]; a = Image.open(f'{WORK}/home-{TAG}{kind}-{n}-{i}.png'); a = np.asarray(a, np.float32)[..., [3, 3, 3] if n == 'mask' else [0, 1, 2]] / 255; a = a[:y1 - y0, :x1 - x0]
        f = lambda m, lo, hi: np.clip(np.minimum(np.arange(m) + (1e3 if lo else .5), np.arange(m)[::-1] + (1e3 if hi else .5)) / (2 * OV), 0, 1); q = (f(a.shape[0], y0 == 0, y1 == h)[:, None] * f(a.shape[1], x0 == 0, x1 == w)[None])[..., None]; S = np.s_[y0:y0 + a.shape[0], x0:x0 + a.shape[1]]; s[S] += a * q; k[S] += q
    s = s / np.maximum(k, 1e-6); a = np.clip(k, 0, 1)
    if a.min() < .999: s = s * a + (whole(kind, 'plain' if n == 'cake' else 'bare') if n != 'mask' else 0) * (1 - a)
    return s


def G(a, s): return gaussian_filter(a, (s, s, 0) if a.ndim == 3 else s, mode='nearest')
def spread(a, ok, sizes=(2, 5, 12, 30, 80)):
    r = np.where(ok[..., None], a, 0); have = ok.astype(np.float32)
    for s in sizes: k = G(ok.astype(np.float32), s); v = G(np.where(ok[..., None], a, 0), s) / np.maximum(k, 1e-6)[..., None]; g = step(.02, .25, k) * (1 - have); r = r + v * g[..., None]; have = have + g
    return r / np.maximum(have, 1e-4)[..., None]
def cover(top, base, solid, zone):
    """top = base * (1 - a) + colour * a, where a dark place counts as black that covers a little."""
    a = np.maximum(1 - np.min(top / np.maximum(base, .02), 2), 0); a = np.maximum(a * zone, solid); a = np.where(a < .012, 0, a); return np.clip((top - base * (1 - a[..., None])) / np.maximum(a, .012)[..., None], 0, 1), a
def onscreen(a): yy, xx = np.mgrid[:h, :w]; return map_coordinates(a, [(SIZE[1] / 2 - (yy + .5) / U + SIZE[1] / 2 + scene.BLEED) / D, ((xx + .5) / U + scene.BLEED) / D], order=1, mode='nearest')
def pack(kind):
    from PIL import Image
    base, plain, press, full, mask = (whole(kind, n) for n in ('bare', 'plain', 'press', 'cake', 'mask')); mask = mask[..., 0]; base, plain = bins.heal(base), bins.heal(plain); press = bins.heal(press); full = bins.heal(full, np.clip(G(binary_dilation(mask > .02, iterations=3).astype(np.float32), 1.5), 0, 1)); mask[:int(h * HOLD[0])] = 0; mask[int(h * HOLD[1]):] = 0
    low = G(base, 22); small = np.round(np.clip(low[2::4, 2::4], 0, 1) * 255) / 255; up = bins.grow(small, 4, False); detail = np.clip(base / up - 1 + .5, 0, 1)
    # the button
    def yellow(n): c = ice(kind, n)[1]; c = c[..., 1] - c[..., 2]; return step(.08, .42, onscreen(gaussian_filter(c, .7)))
    y = yellow('plain'); near = edt(y < .5); zone = step(46, 24, near); over, oa = cover(plain, base, y, zone); y0, y1 = PRESS; edge = np.minimum(np.arange(y1 - y0), np.arange(y1 - y0)[::-1]); po, pa = cover(press[y0:y1], base[y0:y1], yellow('press')[y0:y1], step(2, 26, edge)[:, None] * zone[y0:y1]); by, bx = np.where(y > .5); button = [bx.min() / U, by.min() / U, (bx.max() + 1) / U, (by.max() + 1) / U]
    # cake, bits, shadow
    L, n = label(mask > .3); sizes = np.bincount(L.ravel()); sizes[0] = 0; main = L == sizes.argmax(); bits = [i for i in range(1, n + 1) if i != sizes.argmax() and sizes[i] > 60]; wide = binary_dilation(mask > .02, iterations=3); bitz = np.zeros((h, w), bool)
    for i in bits: bitz |= binary_dilation(L == i, iterations=14)
    ok = ~wide & ~(bitz & (edt(~main) > 5)); ratio = np.clip(full / np.maximum(plain, .03), 0, 1.25); far = edt(~main); s = 0; tot = 0
    for sg, lo, hi in ((1.2, -1, 14), (3.5, 14, 50), (9, 50, 1e9)):
        k = np.where(far < hi, step(lo - 8, lo + 8, far), 0) if lo > 0 else (far < hi) * 1.; k = G(k.astype(np.float32), 4); kk = G(ok.astype(np.float32), sg); s = s + k[..., None] * np.where(kk[..., None] > .02, G(ratio * ok[..., None], sg) / np.maximum(kk, .02)[..., None], 0); tot = tot + k * (kk > .02)
    sh = s / np.maximum(tot, 1e-3)[..., None]; good = tot > .3; sh = np.where(good[..., None], sh, spread(sh, good, (2, 5, 12, 30, 70))); dv = 1 - sh; dv = np.sign(dv) * np.maximum(np.abs(dv) - .008, 0) * step(420, 300, far)[..., None]; sh = 1 - np.clip(dv, -.05, 1)
    cy, cx = np.where(main); box = [cx.min() - 6, cy.min() - 6, cx.max() + 7, cy.max() + 7]; ca = np.where(binary_dilation(main, iterations=2), mask, 0); inner = main & (edt(main) > 1.5); ix = edt(~inner, return_indices=True)[1]; cake = np.where(inner[..., None], full, full[ix[0], ix[1]]); cs = np.s_[box[1]:box[3], box[0]:box[2]]; tiles, bt = [], []
    for i in bits:
        yy, xx = np.where(L == i); mx, my = int((xx.min() + xx.max()) / 2), int((yy.min() + yy.max()) / 2); b = np.s_[my - 32:my + 32, mx - 32:mx + 32]; z = step(31, 24, np.hypot(*np.mgrid[-32:32, -32:32])); o, a = cover(full[b], plain[b] * sh[b], np.where(L[b] == i, mask[b], 0), z); a = np.where((edt(~(L == i))[b] > 16), 0, a) * z; tiles.append(np.vstack([o, np.repeat(a[..., None], 3, 2)])); bt.append([mx / U, my / U])
    shut = binary_fill_holes(binary_closing(np.pad(main, 40), iterations=16)[40:-40, 40:-40]); shut = G(shut.astype(np.float32), 5) > .5; sd = G((edt(~shut) - edt(shut)) / U, 3); foot = step(*FOOT, np.mgrid[:h, :w][0] / U); field = np.dstack([np.clip(sd / 2 + .5, 0, 1), foot, step(.40, .16, near / U)])[2::4, 2::4]
    hs = G(onscreen(ice(kind, 'bare')[0]), 14) * U; slope = np.dstack([np.clip(np.gradient(hs, axis=1) / 4 + .5, 0, 1), np.clip(np.gradient(hs, axis=0) / 4 + .5, 0, 1), hs * 0])[2::4, 2::4]
    files = dict(low=webp(small, lossless=True), detail=webp(detail, 93), over=webp(over, 94), overa=webp(oa, 96), pressed=webp(po, 92), presseda=webp(pa, 95), shadow=webp(sh * .8, 93), cake=webp(cake[cs], 93), cakea=webp(ca[cs], 98), **(dict(bits=webp(np.hstack(tiles), lossless=True)) if tiles else {}), field=webp(field, lossless=True), slope=webp(slope, lossless=True))
    f_ = lambda q: [round(float(v), 4) for v in q]; out = f'{ROOT}/web/assets/ground/{kind}-home{"-wide" if WIDE else ""}.json'; print(kind, bins.write(out, files, size=[*SIZE], button=f_(button), press=f_([y0 / U, y1 / U]), box=f_(np.array(box) / U), bits=bt), len(bits), 'bits')
    f = bins.read(out)[1]; c = bins.grow(f['low'], 4, False) * (f['detail'] + .5); ground = c * (1 - f['overa']) + f['over'] * f['overa']; Image.fromarray((np.clip(ground, 0, 1) * 255 + .5).astype(np.uint8)).save(f'{WORK}/home-{TAG}{kind}-ground.png')
    c = ground * f['shadow'] / .8; c[cs] = c[cs] * (1 - f['cakea']) + f['cake'] * f['cakea']; e = np.abs(c - full); e[bitz] = 0; print('ground differs by', float(np.abs(ground - plain).mean()), 'whole by', float(e.mean()), float(np.percentile(e, 99.9)))
    p = ground.copy(); p[y0:y1] = (bins.grow(f['low'], 4, False) * (f['detail'] + .5))[y0:y1] * (1 - f['presseda']) + f['pressed'] * f['presseda']; Image.fromarray((np.clip(np.hstack([ground, c, full, p]), 0, 1) * 255).astype(np.uint8)).save(f'{WORK}/home-{TAG}{kind}-check.png')
if __name__ == '__main__': globals()[sys.argv[2]](sys.argv[1])
