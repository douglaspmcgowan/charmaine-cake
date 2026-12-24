"""bins.py: the ground files. A length, a JSON list of names and places, then the pictures end to end."""
import io, json, struct, numpy as np
from PIL import Image
def webp(a, q=92, lossless=False): b = io.BytesIO(); Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(b, 'WEBP', quality=q, lossless=lossless, method=5); return b.getvalue()
def write(path, files, **more):
    at, idx = 0, {}
    for k, b in files.items(): idx[k] = [at, len(b)]; at += len(b)
    head = json.dumps(dict(files=idx, **more)).encode(); open(path, 'wb').write(struct.pack('<I', len(head)) + head + b''.join(files.values())); return at // 1024, 'KB', {k: len(b) // 1024 for k, b in files.items()}
def read(path):
    a = open(path, 'rb').read(); n = struct.unpack('<I', a[:4])[0]; head = json.loads(a[4:4 + n]); return head, {k: np.asarray(Image.open(io.BytesIO(a[4 + n + at:4 + n + at + size])).convert('RGB'), np.float32) / 255 for k, (at, size) in head['files'].items()}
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
