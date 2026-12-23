"""Light a heightfield without Blender: window light upper left, sky occlusion, cast shadow, bleed, gloss."""
import numpy as np
from scipy import ndimage as ndi
from PIL import Image
L = np.array([-.52, .60, .72]); L /= np.linalg.norm(L); V = np.array([0, 0, 1.])


def shade(H, col, pr, cut, cell, path, ss=1, wrap=False, light=1.0):
    """H world units, col linear rgb, pr = (roughness, coat, sss), cut mask or None"""
    m = "wrap" if wrap else "nearest"; H = H.astype(float); F = H if cut is None else np.where(cut, H, 0)
    g = lambda a, s: ndi.gaussian_filter(a, s, mode=m)
    gy, gx = np.gradient(np.pad(F, 1, mode="wrap" if wrap else "edge")); gy, gx = gy[1:-1, 1:-1] / cell, gx[1:-1, 1:-1] / cell
    N = np.stack([-gx, gy, np.ones_like(F)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True)
    nl = N @ L
    # cast shadow: march toward the light
    hor = np.zeros_like(F); k = L[2] / np.hypot(L[0], L[1]); ux, uy = L[0] / np.hypot(L[0], L[1]), L[1] / np.hypot(L[0], L[1])
    sh = np.zeros_like(F)
    for d in np.unique(np.round(np.geomspace(1.5, max(4, .42 / cell), 16), 1)):
        s = ndi.shift(F, (uy * d, -ux * d), order=1, mode="grid-wrap" if wrap else "constant", cval=0)
        sh = np.maximum(sh, np.clip((s - F - d * cell * k) / (.012 + d * cell * .28), 0, 1))
    # occlusion at three scales
    ao = np.ones_like(F)
    for s, w in ((.02, .55), (.06, .7), (.18, .55)): ao *= np.clip(1 - w * np.clip((g(F, s / cell) - F) / s, 0, 1.2), .25, 1)
    dif = np.clip(nl, 0, 1) * (1 - .74 * sh); q = pr[..., 2:3]
    bl = lambda s: g(np.clip(nl * .75 + .25, 0, 1) * (1 - .7 * sh), s / cell)
    D = np.stack([dif * (1 - .75 * q[..., 0]) + .75 * q[..., 0] * bl(s) for s in (.045, .022, .012)], -1)
    sky = (.5 + .5 * N[..., 2]) * ao
    lit = light * (D * np.array([1.0, .965, .91]) * .92 + sky[..., None] * np.array([.40, .345, .325]))
    lit = lit + .10 * (1 - ao)[..., None] * col   # colour bouncing about in the hollows
    out = col * lit
    # gloss: key highlight plus the reflection of a tall window
    h = L + V; h /= np.linalg.norm(h); nh = np.clip(N @ h, 0, 1); r = pr[..., 0]; e = 2 / np.clip(r, .08, 1) ** 3
    sp = nh ** e * (.012 + .62 * np.clip(1 - r, 0, 1) ** 2) * (1 - sh)
    R = 2 * N[..., 2:3] * N - V; wx, wy = R[..., 0] / (R[..., 2] + .35), R[..., 1] / (R[..., 2] + .35); st = lambda a, b, t: np.clip((t - a) / (b - a), 0, 1)
    win = st(-1.35, -1.1, wx) * st(-.28, -.45, wx) * st(.30, .5, wy) * st(1.7, 1.4, wy) * (1 - .7 * (np.abs(wx + .8) < .035)) * (1 - .7 * (np.abs(wy - .95) < .035))
    soft = st(-.6, .9, -wx * .6 + wy * .7) * .016
    fr = .05 + .5 * (1 - N[..., 2]) ** 3
    out = out + (sp + pr[..., 1] * (1 - sh) * (win * .42 + soft) + pr[..., 1] * fr * .03)[..., None]
    out = np.where(out > .8, .8 + .2 * np.tanh((out - .8) / .2), out)
    s = np.where(out <= .0031308, out * 12.92, 1.055 * np.clip(out, 1e-6, None) ** (1 / 2.4) - .055)
    im = Image.fromarray((np.clip(s, 0, 1) * 255).astype("uint8")); W, Hh = round(F.shape[1] * cell * 100), round(F.shape[0] * cell * 100)
    if cut is not None:
        a = np.clip(ndi.gaussian_filter(cut.astype(float), .7) * 1.6 - .5, 0, 1) if not wrap else cut
        rgb = np.asarray(im).astype(float); idx = ndi.distance_transform_edt(~cut, return_distances=False, return_indices=True); rgb = rgb[tuple(idx)]
        im = Image.fromarray(np.dstack([rgb, a * 255]).astype("uint8"), "RGBA")
    return im
