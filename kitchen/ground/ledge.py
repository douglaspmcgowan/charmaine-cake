"""ledge.py: the home page's icing drawn bare, and once more with the shadow of the cake that stands on its ledge. Writes low, detail, slope and shadow into web/assets/ground/KIND-home[-wide].json and leaves the button of that file as it was.

  ledge.py tall|wide KIND draw [SHARE] [SAMPLES]     the two pictures (SHARE: size, 1 is full)
  ledge.py tall|wide KIND pack
The cake itself is a picture (web/assets/cakes/025.webp). Here plain rounds of the same sizes stand in for it, unseen, so that its shadow falls where a real one's would."""
import sys, os, math, json, base64, io; ROOT = os.environ['CAKE_ROOT']; sys.path[:0] = [ROOT + '/kitchen/scene', ROOT + '/experiments', ROOT + '/kitchen/ground']
import numpy as np, knife, roll, bins
from scipy.ndimage import gaussian_filter
from scipy.ndimage import map_coordinates
name, kind, what = sys.argv[1:4]; WORK = os.environ['EXP_WORK']; at = lambda n: f'{WORK}/ledge-{name}-{kind}-{n}.png'; U = 200
WIDE_AS = dict(tall=3.2, wide=3.9)[name]                                       # how wide the cake's square picture is shown, in units
ROUNDS = [(.120, 0, .065), (.270, .065, .130), (.198, .130, .395), (.166, .395, .625), (.128, .625, .815)]      # radius, foot and top of: the stand's foot, its plate, three tiers. Shares of the picture's width
def draw(share=1., samples=24):
    import bpy, scene; from mathutils import Matrix; s, bh, bc, h, c = (knife if kind == 'frosting' else roll).finished(name); w = round(s.W * U * share / 2) * 2
    for n in ('bare', 'cake'):
        if n == 'bare': sc = knife.scenery(s, bh, bc, 1, w, samples, kind)
        else:
            E = knife.TIP; foot = (s.cake[0], s.cake[1], s.ledge[2] + bh[abs(s.Y - 2.2).argmin(), abs(s.X - s.cake[0]).argmin()]); stand = Matrix.Translation(foot) @ Matrix.Rotation(E - math.pi / 2, 4, 'X')         # up, for the cake, is mostly up the page and a little towards us
            for r, lo, hi in ROUNDS: bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=r * WIDE_AS, depth=(hi - lo) * WIDE_AS / math.cos(E)); o = bpy.context.object; o.matrix_world = stand @ Matrix.Translation((0, 0, (lo + hi) / 2 * WIDE_AS / math.cos(E))); o.visible_camera = False; o.visible_diffuse = o.visible_glossy = o.visible_transmission = True
        sc.render.filepath = at(n); bpy.ops.render.render(write_still=True)
def pack():
    from PIL import Image
    s, bh, *_ = (knife if kind == 'frosting' else roll).finished(name); a, b = (np.asarray(Image.open(at(n)).convert('RGB'), np.float32) / 255 for n in ('bare', 'cake')); base = bins.heal(a); h, w = base.shape[:2]; G = lambda a, k: gaussian_filter(a, (k, k, 0) if a.ndim == 3 else k, mode='nearest')
    low = G(base, 22); small = np.round(np.clip(low[2::4, 2::4], 0, 1) * 255) / 255; detail = np.clip(base / bins.grow(small, 4, False) - 1 + .5, 0, 1)
    dark = 1 - np.clip(G(b, 1.6) / np.maximum(G(a, 1.6), .03), 0, 1.02); dark = np.minimum(np.where(np.abs(dark) < .008, 0, dark), .52 + .10 * np.clip(dark - .52, 0, 1)); x = (np.arange(w) + .5) / U; side = np.clip(np.minimum(x, w / U - x) / .55, 0, 1); sh = 1 - G(dark, 1.5) * (side * side * (3 - 2 * side))[None, :, None]            # gone before the edge of the picture, since a short phone shows some icing beyond it
    yy, xx = np.mgrid[:h, :w]; hs = map_coordinates(gaussian_filter(bh, 14), [((h - yy - .5) / U - s.H / 2 - s.Y[0]) / s.D, ((xx + .5) / U - s.W / 2 - s.X[0]) / s.D], order=1, mode='nearest') * U
    slope = np.dstack([np.clip(np.gradient(hs, axis=1) / 4 + .5, 0, 1), np.clip(np.gradient(hs, axis=0) / 4 + .5, 0, 1), hs * 0])[2::4, 2::4]
    f = f'{ROOT}/web/assets/ground/{kind}-home{"-wide" if name == "wide" else ""}.json'; d = json.load(open(f)); new = dict(low=bins.webp(small, lossless=True), detail=bins.webp(detail, 93), slope=bins.webp(slope, lossless=True), shadow=bins.webp(sh * .8, 93))
    for k, v in new.items(): d['files'][k] = v if isinstance(v, str) else base64.b64encode(v).decode()
    json.dump(d, open(f, 'w'), separators=(',', ':')); print(f, os.path.getsize(f) // 1024, 'KB'); Image.fromarray((np.clip(base, 0, 1) * 255 + .5).astype(np.uint8)).save(at('ground'))
if __name__ == '__main__': draw(*[t(v) for t, v in zip((float, int), sys.argv[4:])]) if what == 'draw' else pack()
