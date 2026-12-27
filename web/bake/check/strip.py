# strip.py DIR OUT [FRAME...] [--cols N] [--s 0.5]: pictures from a film's folder side by side, numbered, to look at a movement
import sys, os; from PIL import Image, ImageDraw
a = sys.argv[1:]; d, out = a[0], a[1]; cols = 8; sc = 1.0; fr = []; i = 2
while i < len(a):
    if a[i] == '--cols': cols = int(a[i + 1]); i += 2
    elif a[i] == '--s': sc = float(a[i + 1]); i += 2
    else: fr.append(int(a[i])); i += 1
fr = fr or sorted(int(f[:3]) for f in os.listdir(d) if f.endswith('.png') and f[:3].isdigit())
ims = [Image.open(f'{d}/{k:03d}.png').convert('RGB') for k in fr]; ims = [im.resize((round(im.width * sc), round(im.height * sc)), Image.LANCZOS) for im in ims]; w, h = ims[0].size; rows = -(-len(ims) // cols)
o = Image.new('RGB', (cols * (w + 4), rows * (h + 4)), 'white'); g = ImageDraw.Draw(o)
for n, (k, im) in enumerate(zip(fr, ims)): x, y = n % cols * (w + 4), n // cols * (h + 4); o.paste(im, (x, y)); g.text((x + 4, y + 3), str(k), fill=(0, 0, 0))
o.save(out)
