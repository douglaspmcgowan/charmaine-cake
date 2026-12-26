"""Baked: procedural sponge, dough, jam and icing. Heights in world units, colours linear."""
from kit import *


def rgb(h): return np.array(lin(h))
def mix(a, b, t): return a + (b - a) * np.clip(t, 0, 1)[..., None]
def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def carve(h, w, cell, radii, cover, seed, warp=.35, squash=1.25):
    """periodic field of torn gas bubbles. radii in world units; cover = fraction of area. returns depth >= 0"""
    rng = np.random.default_rng(seed)
    lo, hi = radii; mean = (lo + hi) / 2
    n = max(3, int(cover * h * w * cell * cell / (np.pi * mean ** 2)))
    p = rng.random((n, 2)) * [h, w]
    r = lo + (hi - lo) * rng.random(n) ** 2.2
    k = min(6, n)
    big = max(h, w)
    fr = max(2, big * cell / (mean * 5))
    gy, gx = np.meshgrid(np.arange(h, dtype=float), np.arange(w, dtype=float), indexing="ij")
    wy, wx = noise(h, fr, seed + 1, w), noise(h, fr, seed + 2, w)
    gy = (gy + wy * warp * mean / cell) % h; gx = (gx + wx * warp * mean / cell) % w
    fr2 = big * cell / (lo * 1.1)
    gy = (gy + noise(h, fr2, seed + 3, w) * .2 * lo / cell) % h; gx = (gx + noise(h, fr2, seed + 4, w) * .2 * lo / cell) % w
    # bubbles flatten a little under the weight of the cake
    t = cKDTree(p * [squash, 1], boxsize=[h * squash, w])
    d, i = t.query(np.c_[gy.ravel() * squash % (h * squash), gx.ravel()], k=k, workers=4)
    d = d * cell; q = r[i] ** 2 - d ** 2
    return np.sqrt(np.clip(q, 0, None)).max(1).reshape(h, w)


CRUMB = {  # walls, deep hole, toasted fleck
    "gold": ("#f8d988", "#d2923a", "#fff0c0"),
    "vanilla": ("#fbe3a2", "#d9a240", "#fff1c9"),
    "choc": ("#5b2c18", "#210b05", "#7d4327"),
    "velvet": ("#b01f2e", "#4d0610", "#cf4350"),
    "pistachio": ("#a9b54a", "#5f6a16", "#cdd37c"),
    "lemon": ("#ffd94a", "#d18a0c", "#ffeb94"),
}


def crumb(h, w, cell, mm=.01, seed=0, kind="gold", funfetti=False):
    """a freshly cut sponge face. mm = how many world units one real millimetre takes"""
    soft = lambda x, k: ndi.gaussian_filter(x, k * mm / cell, mode="wrap")
    a = carve(h, w, cell, (.2 * mm, .6 * mm), .75, seed + 10, .5)
    b = soft(carve(h, w, cell, (.45 * mm, 1.0 * mm), .5, seed + 20, .5), .07)
    c = soft(carve(h, w, cell, (.8 * mm, 1.7 * mm), .22, seed + 30, .5), .12)
    e = soft(carve(h, w, cell, (1.5 * mm, 2.9 * mm), .05, seed + 40, .5), .16)
    size = h * cell / mm
    tear = noise(h, size / 7, seed + 3, w) * .26 * mm + noise(h, size / 2.6, seed + 4, w) * .2 * mm
    fuzz = noise(h, size / .55, seed + 5, w) * .05 * mm
    # crumbs dragged up by the knife
    k = np.clip(noise(h, size / 1.3, seed + 6, w) - 1.35, 0, 1.2) * .5 * mm
    H = tear + fuzz + k - (.5 * a + .95 * np.maximum.reduce([b, c, e * .85]))
    wall, hole, fleck = map(rgb, CRUMB[kind])
    dep = -(H - tear)
    col = mix(np.broadcast_to(wall, (h, w, 3)), hole, step(.2 * mm, 1.6 * mm, dep) * .9)
    col = mix(col, fleck, step(-.05 * mm, -.5 * mm, dep) * .6 + step(.5, 2, noise(h, size / 1.8, seed + 8, w)) * .35)
    col = col * (1 + .05 * noise(h, size / 16, seed + 7, w))[..., None]
    if funfetti:
        rng = np.random.default_rng(seed + 50)
        n = int(h * w * cell * cell / (5.2 * mm) ** 2)
        gy, gx = np.mgrid[0:h, 0:w] * cell
        for _ in range(n):
            y, x, t = rng.random() * h * cell, rng.random() * w * cell, rng.random() * np.pi
            c_ = rgb(["#e2184f", "#ff9d00", "#1fa3c4", "#6bb52c", "#8a3fb0", "#ff5f8f"][rng.integers(6)])
            ry, rx = (gy - y + h * cell / 2) % (h * cell) - h * cell / 2, (gx - x + w * cell / 2) % (w * cell) - w * cell / 2
            u = rx * np.cos(t) + ry * np.sin(t); v = -rx * np.sin(t) + ry * np.cos(t)
            L = rng.uniform(.5, 1.5) * mm
            d = np.hypot(np.clip(np.abs(u) - L, 0, None), v)
            m = step(.95 * mm, .55 * mm, d)
            col = mix(col, c_, m * .92); H = H * (1 - m * .8) + m * .1 * mm
    return H, np.clip(col, 0, 1)


def vmat(name="food", bump=0, bscale=60, scale=.03, sss=.5):
    """colour from 'col', roughness/coat/sss from 'prm'"""
    m = mat("#ffffff", rough=.6, sss=sss, scale=scale, attr="col", bump=bump, bscale=bscale)
    n, l = m.node_tree.nodes, m.node_tree.links; p = n["Principled BSDF"]
    a = n.new("ShaderNodeVertexColor"); a.layer_name = "prm"; s = n.new("ShaderNodeSeparateColor")
    l.new(a.outputs["Color"], s.inputs[0])
    l.new(s.outputs[0], p.inputs["Roughness"]); l.new(s.outputs[1], p.inputs["Coat Weight"]); l.new(s.outputs[2], p.inputs["Subsurface Weight"])
    return m


def prm(o, v):
    a = o.data.color_attributes.new("prm", "FLOAT_COLOR", "POINT")
    v = np.asarray(v, np.float32).reshape(-1, 3)
    a.data.foreach_set("color", np.c_[v, np.ones(len(v), np.float32)].ravel())
    return o


def matte(rough=.85, sss=.35, scale=.01, spec=.25, coat=0):
    return mat("#ffffff", rough=rough, sss=sss, scale=scale, attr="col", spec=spec, coat=coat)
