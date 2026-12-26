"""reel.py: what the loading films share: how a frame is drawn, how a film is put together, and the ground it ends on.

Frames are 468 x 1012 and twelve a second. The last ones are the ground itself, taken from KIND-home.json, so the film hands over without a jump."""
import sys, os, time, subprocess; ROOT = os.environ['CAKE_ROOT']; sys.path[:0] = [ROOT + '/kitchen/scene', ROOT + '/experiments', ROOT + '/kitchen/ground']
from common import *
FW, FH, FPS = 468, 1012, 12; LOAD = ROOT + '/web/assets/load'
def shot(path, w=FW, samples=10):
    sc = bpy.context.scene
    if not sc.camera: scene.lights(w, samples)
    sc.render.resolution_x, sc.render.resolution_y = w, round(w * FH / FW); sc.cycles.samples = samples; sc.render.filepath = path + '.part.png'; bpy.ops.render.render(write_still=True)
    from PIL import Image; import bins
    a = bins.heal(np.asarray(Image.open(path + '.part.png').convert('RGB'), np.float32) / 255); Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(path + '.part.png'); os.replace(path + '.part.png', path)
def frames(name, n, build, only=None, w=FW, samples=10, budget=106, first=None):
    """Draw the frames that are missing, every third first. Two of these can run side by side. build(i) makes the whole scene, or returns False when frame i is the finished ground."""
    d = f'{WORK}/{name}' + ('' if w == FW else f'-{w}'); os.makedirs(d, exist_ok=True); t0 = time.time(); most = 20 if w == FW else 8; at = lambda i: f'{d}/{i:03d}.png'; todo = only or sorted(range(n), key=lambda i: (i % 3 != 0, i))
    for i in todo:
        b = at(i) + '.busy'
        if os.path.exists(at(i)) or os.path.exists(b) and time.time() - os.path.getmtime(b) < 125: continue
        if time.time() - t0 + most * 1.2 > budget: print(name, sum(os.path.exists(at(j)) for j in todo), 'of', len(todo), 'run again', round(most)); return False
        open(b, 'w').close(); t = time.time(); kit.reset(37)
        if build(i) is False: ground(name).resize((w, round(w * FH / FW))).save(at(i))
        else: shot(at(i), w, samples)
        os.remove(b); most = max(most, time.time() - t)
    done = all(os.path.exists(at(j)) for j in todo); print(name, 'ALL DRAWN' if done else 'others at work'); return done
KIND = dict(dollop='frosting', strokes='frosting', ball='fondant', drape='fondant')
def ground(name):
    from PIL import Image; return Image.open(f'{WORK}/home-{KIND[name]}-ground.png').convert('RGB').resize((FW, FH), Image.LANCZOS)
def encode(name, n, crf=18):
    """h264, bt709, limited range, and marked so."""
    ground(name).save(f'{WORK}/{name}/{n - 1:03d}.png'); f = f'{LOAD}/{name}.mp4'; os.makedirs(LOAD, exist_ok=True)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', f'{WORK}/{name}/%03d.png', '-frames:v', str(n), '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-c:v', 'libx264', '-crf', str(crf), '-preset', 'slow', '-movflags', '+faststart', f], check=True)
    ground(name).save(f'{LOAD}/{name}.webp', quality=90); print(name, os.path.getsize(f) // 1024, 'KB')
def strip(name, which, out, w=FW, across=6, wide=260):
    from PIL import Image; a = [Image.open(f'{WORK}/{name}' + ('' if w == FW else f'-{w}') + f'/{i:03d}.png').convert('RGB') for i in which]; a = [i.resize((wide, round(wide * i.height / i.width)), Image.LANCZOS) for i in a]; hh = a[0].height + 6; o = Image.new('RGB', ((wide + 6) * across, hh * -(-len(a) // across)), 'white'); [o.paste(i, ((wide + 6) * (n % across), hh * (n // across))) for n, i in enumerate(a)]; o.save(out)
