"""common.py: what every experiment shares, so the pieces still belong to one cake: the same page, colours, lamps, camera and crown.

One unit is 100 css pixels; the page lies in x and y, z comes towards the reader. See kitchen/scene/scene.py (as `scene`) and kitchen/renders/kit.py (as `kit`).
"""
import sys, os, subprocess, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'kitchen', 'scene'))
sys.dont_write_bytecode = True
import bpy, numpy as np, scene, kit
from scene import W, H, D, X, Y, GX, GY, lin, step, soft, pill, BUTTON, GROUND, ACCENT, CREAM
OUT = os.path.join(HERE, 'out'); WORK = os.environ['EXP_WORK']; os.makedirs(WORK, exist_ok=True)


def cached(name, make):
    """Work out arrays once and keep them. make() returns a list of arrays."""
    f = f'{WORK}/{name}.npz'
    if not os.path.exists(f): v = make(); np.savez(f + '.part.npz', *[np.asarray(a, np.float32) for a in v]); os.replace(f + '.part.npz', f)
    z = np.load(f); return [z[k] for k in z.files]
def bare(kind, place='home'):
    """The icing with no lettering: height, colour, when laid."""
    return cached(f'bare-{kind}-{place}', lambda: scene.bare(kind, 0, place))
def full(kind, place='home'):
    """The icing with its lettering pressed in as a height field."""
    return cached(f'page-{kind}-{place}', lambda: scene.page(kind, 0, place))


def sheet(h, col, kind, k=2):
    """The page as a mesh from a height and a linear colour on scene's grid, or on that grid thinned out by k (2 is plenty for clips)."""
    h, col, gx, gy = h[::k, ::k], col[::k, ::k], GX[::k, ::k], GY[::k, ::k]; return mesh(np.dstack([gx, gy, h]), col, scene.icing(kind))
def mesh(P, col, material, name='sheet'):
    """Any grid of points (rows, columns, 3) with a colour each (or one colour), smooth shaded."""
    ny, nx = P.shape[:2]; V = P.reshape(-1, 3).astype(np.float32); i = np.arange(ny * nx).reshape(ny, nx); F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4).astype(np.int32); me = bpy.data.meshes.new(name)
    me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 4, dtype=np.int32)); me.update(calc_edges=True); me.shade_smooth()
    c = np.broadcast_to(np.asarray(col, float), P.shape).reshape(-1, 3); a = me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[c, np.ones(len(V))].astype(np.float32).ravel()); me.materials.append(material); return kit.link(bpy.data.objects.new(name, me))


def gpu(sc):
    """Draw on the graphics card (only when run through ./far)."""
    p = bpy.context.preferences.addons['cycles'].preferences; k = os.environ.get('EXP_DEVICE', 'CUDA'); p.compute_device_type = k; p.get_devices()
    for v in p.devices: v.use = v.type == k
    sc.cycles.device = 'GPU'; sc.cycles.denoising_use_gpu = False      # its denoiser takes 45 s to load, for every picture
def shoot(path, w=312, samples=8, crop=None):
    """One picture. crop is x0, y0, x1, y1 from the top left, 0 to 1."""
    sc = bpy.context.scene
    if not sc.camera: scene.lights(w, samples)
    sc.render.resolution_x, sc.render.resolution_y = w, round(w * H / W); sc.cycles.samples = samples; sc.render.use_border = sc.render.use_crop_to_border = bool(crop)
    if crop: sc.render.border_min_x, sc.render.border_max_x, sc.render.border_min_y, sc.render.border_max_y = crop[0], crop[2], 1 - crop[3], 1 - crop[1]
    if os.environ.get('EXP_GPU'): gpu(sc); sc.cycles.samples = max(samples * 4, 48)
    sc.render.filepath = path + '.part.png'; bpy.ops.render.render(write_still=True); os.replace(path + '.part.png', path)
def clip(name, n, draw, fps=12, w=312, samples=8, crop=None, budget=70, only=None):
    """A short film, made a bit at a time. draw(i, i / (n - 1)) builds the whole scene for a frame, starting with kit.reset(37).
    Skips frames that exist and stops after `budget` seconds: run it again to carry on. Every third frame comes first, so the motion can be judged early. When all are there it writes out/NAME.mp4 and out/NAME.webp (the last frame)."""
    d = f'{WORK}/{name}'; os.makedirs(d, exist_ok=True); t0 = time.time(); path = lambda i: f'{d}/{i:03d}.png'
    for i in (only if only is not None else sorted(range(n), key=lambda i: (i % 3 != 0, i))):
        if os.path.exists(path(i)): continue
        if time.time() - t0 > budget: print(f'{name}: {sum(os.path.exists(path(j)) for j in range(n))} of {n}, run again', flush=True); return False
        draw(i, i / max(1, n - 1)); shoot(path(i), w, samples, crop)
    if not all(os.path.exists(path(i)) for i in range(n)): return False
    if os.environ.get('EXP_GPU'): print(f'{name}: all {n} drawn, run it here once to encode', flush=True); return True
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(fps), '-i', f'{d}/%03d.png', '-vf', 'pad=ceil(iw/2)*2:ceil(ih/2)*2,format=yuv420p', '-c:v', 'libx264', '-crf', '19', '-preset', 'slow', '-movflags', '+faststart', f'{OUT}/{name}.mp4'], check=True)
    from PIL import Image; Image.open(path(n - 1)).convert('RGB').save(f'{OUT}/{name}.webp', quality=88); print(f'{name}: DONE', flush=True); return True
def contact(name, frames, out):
    """A strip of chosen frames, side by side, to look at the motion."""
    from PIL import Image; a = [Image.open(f'{WORK}/{name}/{i:03d}.png').convert('RGB') for i in frames]; o = Image.new('RGB', (sum(i.width + 6 for i in a), a[0].height), 'white'); x = 0
    for i in a: o.paste(i, (x, 0)); x += i.width + 6
    o.save(out)
