"""Renders to web files. usage: post.py RENDER_ROOT CROPS OUT   (RENDER_ROOT holds hero/, ct/, parts/)"""
import sys, glob, os, json
import numpy as np
from PIL import Image
R, CR, O = sys.argv[1:4]
os.makedirs(f"{O}/cut", exist_ok=True); os.makedirs(f"{O}/hers", exist_ok=True)
BG = np.array([0x17, 0x03, 0x0a], float)
OPAQUE = {"frost-rasp", "frost-milk", "frost-yolk", "frost-choc", "crumb-gold", "crumb-choc", "dough"}
fr = sorted(glob.glob(f"{R}/hero/cut_*.png")); names = []
for p in fr:
    im = np.asarray(Image.open(p).convert("RGB"), float); h, w = im.shape[:2]
    y, x = np.mgrid[0:h, 0:w]; x = x / w * 2 - 1; y = y / h * 2 - 1
    im = 255 * (im / 255) ** .93
    s = lambda a, b, t: (lambda q: q * q * (3 - 2 * q))(np.clip((t - a) / (b - a), 0, 1))
    # melt the far edge of the table into the room
    k = np.maximum(s(-.55, -.98, y) * 1.0, 0) * np.clip(1 - im.max(-1) / 90, 0, 1)
    im = im + (BG - im) * k[..., None]
    n = os.path.basename(p)[4:6]; names.append(int(n))
    Image.fromarray(np.clip(im, 0, 255).astype("uint8")).save(f"{O}/cut/{n}.webp", quality=84, method=5)
for n in ("ruby", "silk", "quilt", "petal"):
    f = [f"{R}/ct/{n}_{i}.png" for i in range(6)]; have = [p for p in f if os.path.exists(p)]
    if not have: continue
    f = [p if os.path.exists(p) else min(have, key=lambda q: abs(int(q[-5]) - i)) for i, p in enumerate(f)]
    ims = [Image.open(p).convert("RGB") for p in f]; s = max(i.size[0] for i in ims); st = Image.new("RGB", (s * 6, s))
    for i, m in enumerate(ims): st.paste(m.resize((s, s), Image.LANCZOS), (i * s, 0))
    st.save(f"{O}/cake-{n}.webp", quality=82, method=5)
for p in glob.glob(f"{R}/parts/*.png"):
    n = os.path.basename(p)[:-4]; im = Image.open(p)
    if n in OPAQUE: im.convert("RGB").save(f"{O}/{n}.webp", quality=80, method=5)
    else: im.save(f"{O}/{n}.webp", quality=86, method=5, alpha_quality=92)
for n in ("005", "036", "003", "004", "031", "025"):
    im = Image.open(f"{CR}/{n}.png").convert("RGB"); a = np.asarray(im, float)
    ok = np.where(a.std(0).mean(-1) > 9)[0]; x0, x1 = ok[0], ok[-1] + 1; s = min(x1 - x0, 214); c = (x0 + x1) / 2
    im.crop((int(c - s / 2) + 1, int(110 - s / 2) + 1, int(c + s / 2) - 1, int(110 + s / 2) - 1)).resize((300, 300), Image.LANCZOS).save(f"{O}/hers/{n}.webp", quality=88)
json.dump(names, open(f"{O}/cut/frames.json", "w"))
print("frames", names, "MB", round(sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(O) for f in fs) / 1e6, 2))
