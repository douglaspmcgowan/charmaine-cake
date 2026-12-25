"""bins.py: the ground files. JSON, with each picture inside as text: some hosts refuse to serve files of a kind they do not know."""
import base64, io, json, numpy as np
from PIL import Image
def webp(a, q=92, lossless=False): b = io.BytesIO(); Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(b, 'WEBP', quality=q, lossless=lossless, method=5); return b.getvalue()
def write(path, files, **more):
    json.dump(dict(files={k: base64.b64encode(b).decode() for k, b in files.items()}, **more), open(path, 'w')); return sum(map(len, files.values())) // 1024, 'KB', {k: len(b) // 1024 for k, b in files.items()}
def read(path):
    head = json.load(open(path)); return head, {k: np.asarray(Image.open(io.BytesIO(base64.b64decode(b))).convert('RGB'), np.float32) / 255 for k, b in head['files'].items()}
def grow(a, k, wrap=True):
    """Bigger by k, the way the graphics card does it: straight lines between the middles of the points."""
    p = np.pad(a, ((1, 1), (1, 1)) + ((0, 0),) * (a.ndim - 2), mode='wrap' if wrap else 'edge'); y, x = ((np.arange(a.shape[i] * k) + .5) / k + .5 for i in (0, 1)); i, j = y.astype(int), x.astype(int); f, g = (y - i)[:, None, None], (x - j)[None, :, None]
    r = p[i] * (1 - f) + p[i + 1] * f; return r[:, j] * (1 - g) + r[:, j + 1] * g
def heal(a, keep=None):
    """In a deep crease the light bounces from pink to pink and comes out red, like a hole. Real icing lets light through there, so a crease may get darker but not much redder. Yellow and everything under `keep` stay as they are."""
    a = np.asarray(a, np.float32); r = np.maximum(a[..., 0], .02); pink = np.clip((a[..., 2] - a[..., 1]) / r / .05, 0, 1); o = a.copy()
    if keep is not None: pink = pink * (1 - keep)
    for c, least in ((1, .50), (2, .575)): q = a[..., c] / r; soft = least + .04 * np.log1p(np.exp(np.clip((q - least) / .04, -30, 30))); o[..., c] = a[..., c] + (np.maximum(soft, q) - q) * r * pink
    return o
