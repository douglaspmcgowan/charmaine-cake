"""paint every cake photograph as buttercream. usage: portraits.py cropsdir outdir part parts   (skips finished ones, never 050)"""
import sys, os, glob, numpy as np
from PIL import Image
import drawn
src, out, part, parts = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
for i, f in enumerate(sorted(glob.glob(src + "/*.png"))):
    n = os.path.basename(f)[:3]; o = f"{out}/{n}.webp"
    if i % parts != part or n == "050" or os.path.exists(o): continue
    im = Image.open(f).convert("RGB"); im = im.crop((0, 0, im.width - 5, im.height)); a = np.asarray(im, float)
    blank = lambda s: s.min() > 236 and s.std() < 6                                  # white bars the feed put beside tall photographs
    x0, x1, y0, y1 = 0, a.shape[1], 0, a.shape[0]
    while x0 < 80 and blank(a[:, x0]): x0 += 1
    while x1 > 140 and blank(a[:, x1 - 1]): x1 -= 1
    while y0 < 80 and blank(a[y0]): y0 += 1
    while y1 > 140 and blank(a[y1 - 1]): y1 -= 1
    if x0: x0 += 2
    if x1 < a.shape[1]: x1 -= 2
    t = f"/tmp/portrait{part}.png"; c = im.crop((x0, y0, x1, y1)); k = 760 / max(c.size); w, h = round(c.width * k), round(c.height * k)
    p = np.asarray(c.resize((w, h), Image.BICUBIC), np.float32) / 255; p = np.clip(p + (p - drawn.G(p, 3)) * .8, 0, 1)
    drawn.oil(None, t, p, ((30, 14, 0, 4.0), (16, 8, .03, 3.8), (8, 5, .035, 3.2), (4.2, 3, .045, 3.0), (2.4, 2, .06, 2.8)), 1.18, .34)
    Image.open(t).save(o + ".part", "WEBP", quality=80); os.rename(o + ".part", o); print(n, w, h, flush=True)
