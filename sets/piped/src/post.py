"""Raw renders to web assets: soften shadows, tint cream to each flavour, crop, WebP."""
import sys, os, json, glob
import numpy as np
from PIL import Image
RAW = os.environ["KITCHEN_OUT"]; A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets"); os.makedirs(A, exist_ok=True)
lin = lambda x: np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4)
srgb = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.clip(x, 0, 1) ** (1 / 2.4) - .055)
FL = dict(pink="#ef93a6", butter="#f7d684", pist="#b7cb92")
hexc = lambda h: lin(np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]))


def raw(n):
    a = np.asarray(Image.open(f"{RAW}/{n}.png").convert("RGBA")).astype(float) / 255; return a[..., :3], a[..., 3]


def load(n, shade=.62, warm=(.36, .05, .12)):
    a = np.asarray(Image.open(f"{RAW}/{n}.png").convert("RGBA")).astype(float) / 255; c, al = a[..., :3].copy(), a[..., 3].copy()
    lum = c.max(-1); sh = np.clip((.16 - lum) / .10, 0, 1) * (al < .985)          # pure shadow pixels
    c = c * (1 - sh[..., None]) + np.array(warm) * sh[..., None]; al = al * (1 - sh * (1 - shade))
    h, w = al.shape; ed = np.minimum(np.minimum(np.arange(w), np.arange(w)[::-1])[None] / (.09 * w), np.minimum(np.arange(h), np.arange(h)[::-1])[:, None] / (.05 * h)).clip(0, 1)
    ed = ed * ed * (3 - 2 * ed); al = al * (1 - np.clip((.975 - al) / .1, 0, 1) * (1 - ed)); q = sh * (al < .7); al = al * (1 - q) + np.clip(al - .10, 0, 1) / .9 * q; al[al < .012] = 0      # shadows fade out before the picture ends
    return c, al


WRAP = ("shells", "row", "side", "rope", "swag", "curtain", "drip", "cut", "board")
DEEP = dict(letters=(3, 4, 4, .42), frame=(6, 9, 8, .40), side=(8, 8, 9, .40), shells=(5, 12, 9, .42), swag=(7, 12, 9, .42), drip=(3, 8, 6, .38))


def ground(n, c, al):
    """paint a soft warm shadow under the piping, down and to the right"""
    from scipy import ndimage as ndi
    dx, dy, bl, k = DEEP.get(n, (5, 7, 6, .36)); m = ("wrap" if n == "side" else "constant", "wrap" if n.split("-")[0] in WRAP and n != "side" else "constant")
    sh = ndi.gaussian_filter(np.roll(al, (dy, dx), (0, 1)), bl, mode=m) * k + ndi.gaussian_filter(np.roll(al, (2, 2), (0, 1)), 2, mode=m) * .22
    sh = np.clip(sh, 0, .6) * (1 - al); H, W = al.shape; ey, ex = (np.minimum(np.arange(q), np.arange(q)[::-1]) / 12 for q in (H, W))
    if m[1] != 'wrap': sh = sh * ex.clip(0, 1)[None]          # fade before the picture ends, unless it repeats that way
    if m[0] != 'wrap': sh = sh * ey.clip(0, 1)[:, None]
    a = al + sh; w = np.array((.40, .05, .13))
    return (c * al[..., None] + w * sh[..., None]) / np.maximum(a, 1e-6)[..., None], a


def save(n, c, al, q=84, size=None):
    im = Image.fromarray((np.dstack([c, al]).clip(0, 1) * 255 + .5).astype(np.uint8), "RGBA")
    if size: im = im.resize(size, Image.LANCZOS)
    im.save(f"{A}/{n}.webp", quality=q, method=6, alpha_quality=88); return os.path.getsize(f"{A}/{n}.webp")


def tint(c, h):
    l = lin(c)
    t = hexc(h); y = (l @ [.2126, .7152, .0722])[..., None];
    y = np.clip(y * 1.22, 0, 1); l = np.repeat(y, 3, -1); return srgb(l * t ** (1 + (1 - y).clip(0, 1) * .35))


def ivory(c):
    """cool the cream a little so it matches the piping on the cakes; reds, greens and sponge stay as they are"""
    mx, mn = c.max(-1), c.min(-1); hue = (c[..., 0] >= c[..., 1]) & (c[..., 1] >= c[..., 2]); w = (np.clip((.46 - (mx - mn) / (mx + 1e-6)) / .2, 0, 1) * hue)[..., None]
    return np.clip(c * (1 + w * np.array((.012, .032, .070))), 0, 1)


def parts():
    for f in sorted(glob.glob(f"{RAW}/p_*.png")):
        n = os.path.basename(f)[2:-4]
        if n == "letters": continue
        c, al = raw(f"p_{n}"); c = c if n.startswith("cut-") else ivory(c)
        if n.startswith("cut"): c, al = c[:-6], np.ones_like(al[:-6])
        c0, a0 = c, al; c, al = ground(n, c, al); print(n, c.shape[:2], save(n, c, al))
        if n in ("shells", "side", "row", "rope", "kiss"):
            for k, h in FL.items(): save(f"{n}-{k}", *ground(n, tint(c0, h), a0))
    if os.path.exists(f"{RAW}/p_letters.png"):
        c, al = ground("letters", *raw("p_letters")); print("letters", save("letters", c, al, 82))
        m = json.load(open(f"{RAW}/letters.json")); e = m["em"]; r = lambda v: round(v / e, 4)
        g = {k: [r(q["x"]), r(q["y"]), r(q["w"]), r(q["l"]), r(q["a"])] for k, q in m["g"].items()}
        open(f"{A}/letters.js", "w").write("window.CK_LETTERS=" + json.dumps(dict(w=r(m["w"]), h=r(m["h"]), row=r(m["row"]), base=r(m["base"]), g=g), separators=(",", ":")) + ";\n")


def satin(n=640):
    """smoothed buttercream wall in neutral grey; the page multiplies it by the flavour"""
    def nz(kx, ky, s):
        F = np.fft.fft2(np.random.default_rng(s).standard_normal((n, n))); fy, fx = np.fft.fftfreq(n)[:, None] * n, np.fft.fftfreq(n)[None] * n
        z = np.fft.ifft2(F * np.exp(-(fx / kx) ** 2 - (fy / ky) ** 2)).real; return z / z.std()
    h = 7.5 * nz(2, 5, 1) + .55 * nz(4, 22, 2) + .22 * nz(70, 90, 3); gy, gx = (np.roll(h, -1, 0) - np.roll(h, 1, 0)), (np.roll(h, -1, 1) - np.roll(h, 1, 1))
    L = .975 + .020 * np.tanh((gx * .6 + gy) * 1.1) ; rng = np.random.default_rng(4)
    for _ in range(16):   # the odd tiny air bubble
        x, y, r = rng.integers(0, n), rng.integers(0, n), rng.uniform(1.0, 2.0); Y, X = np.ogrid[:n, :n]; dx, dy = (X - x + n / 2) % n - n / 2, (Y - y + n / 2) % n - n / 2
        g = np.exp(-(dx * dx + dy * dy) / r ** 2 / 2); L = L + .05 * g * (dx + dy) / r
    a = np.clip(L, 0, 1); Image.fromarray((np.dstack([a, a ** 1.03, a ** 1.05]) * 255).astype(np.uint8)).save(f"{A}/satin.webp", quality=80, method=6)


def frames():
    t = 0
    for k in ("spin", "cut"):
        for f in sorted(glob.glob(f"{RAW}/{k}_*.png")): n = os.path.basename(f)[:-4]; c, al = load(n, .55); t += save(n, np.clip(ivory(c) * 1.03, 0, 1), al, 80)
    if os.path.exists(f"{RAW}/still.png"): c, al = load("still", .55); t += save("hero", np.clip(ivory(c) * 1.03, 0, 1), al, 86)
    print("frames", t)


def cakes():
    if os.path.exists(f"{RAW}/still.png"):       # the hero again, on a backdrop like the other cakes
        c, al = load("still", .55); W, H = 880, 1120; Y, X = np.mgrid[:H, :W]; g = np.exp(-(((X - .40 * W) / (.75 * W)) ** 2 + ((Y - .38 * H) / (.6 * H)) ** 2))[..., None]
        bg = np.array((.90, .56, .64)) * (1 - g) + np.array((.99, .80, .83)) * g; im = Image.fromarray((bg * 255).astype(np.uint8)).convert("RGBA")
        k = Image.fromarray((np.dstack([np.clip(ivory(c) * 1.03, 0, 1), al]) * 255).astype(np.uint8), "RGBA").resize((910, 1085), Image.LANCZOS); im.alpha_composite(k.crop((15, 0, 895, 1085)), (0, 20)); im.convert("RGB").save(f"{A}/lambeth.webp", quality=84, method=6)
    for n in ("heart", "gown", "garden"):
        if os.path.exists(f"{RAW}/{n}.png"): Image.open(f"{RAW}/{n}.png").convert("RGB").save(f"{A}/cake-{n}.webp", quality=84, method=6)


if __name__ == "__main__":
    for n in sys.argv[1:] or ("parts", "satin", "frames", "cakes"): globals()[n]()
