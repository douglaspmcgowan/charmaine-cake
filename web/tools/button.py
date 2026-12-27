"""button.py: gives the yellow button a small file of its own, web/assets/ground/KIND-button.json, cut from the home picture, and takes those layers out of the home pictures. Run after kitchen/ground writes a KIND-home.json: python web/tools/button.py; bash web/tools/have.sh"""
import base64, io, json, os
from PIL import Image
G = 'web/assets/ground/'; img = lambda b: Image.open(io.BytesIO(base64.b64decode(b)))
def pack(i, q): b = io.BytesIO(); i.save(b, 'WEBP', quality=q, method=6); return base64.b64encode(b.getvalue()).decode()
for kind in ('fondant', 'frosting'):
    f = f'{G}{kind}-home.json'; d = json.load(open(f)); n = d['files']
    if 'over' in n:
        y0, y1 = d['press']; W = d['size'][0]; b = d['button']; o, a = img(n['over']).convert('RGB'), img(n['overa']).convert('L'); px = o.width / W; box = (0, round(y0 * px), o.width, round(y0 * px) + round((y1 - y0) * px)); ka = a.width / W; abox = (0, round(y0 * ka), a.width, round(y0 * ka) + round((y1 - y0) * ka))
        out = {'files': {'strip': pack(o.crop(box), 88), 'stripa': pack(a.crop(abox), 92), 'pressed': pack(img(n['pressed']).convert('RGB'), 82), 'presseda': n['presseda']}, 'src': [b[0] / W, (b[1] - y0) / (y1 - y0), (b[2] - b[0]) / W, (b[3] - b[1]) / (y1 - y0)], 'cut': [W, y1 - y0, .55 if kind == 'fondant' else .62, 0]}; json.dump(out, open(f'{G}{kind}-button.json', 'w'))
    for h in (f, f'{G}{kind}-home-wide.json'):
        d = json.load(open(h))
        for k in ('over', 'overa', 'pressed', 'presseda'): d['files'].pop(k, None)
        json.dump(d, open(h, 'w'))
    print(kind, *(f'{x}={os.path.getsize(G + kind + "-" + x + ".json") // 1000}KB' for x in ('button', 'home', 'home-wide', 'page')))
