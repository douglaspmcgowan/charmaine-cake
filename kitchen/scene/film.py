"""film.py: the pictures of a screen, every one taken of the whole scene, so shadows and icing always come along.

python film.py fondant|frosting OUT_DIR [--w 780] [--frames 36] [--only stills,load,press,turn]      skips what is already there
"""
import argparse, os, bpy, scene
p = argparse.ArgumentParser(); p.add_argument('kind'); p.add_argument('out'); p.add_argument('--w', type=int, default=780); p.add_argument('--frames', type=int, default=36); p.add_argument('--only', default='stills,load,press,turn'); a = p.parse_args(); os.makedirs(a.out, exist_ok=True); do = a.only.split(',')
TURN, PRESS, LOADS = (0, .335, 1, .815), (0, .79, 1, .96), 28
has = lambda n: os.path.exists(os.path.join(a.out, n + '.png'))
def shoot(name, samples, crop=None, w=None, mask=False):
    f = os.path.join(os.path.abspath(a.out), name + '.png'); sc = bpy.context.scene
    if not sc.camera: scene.lights(w or a.w, samples)
    sc.cycles.samples = samples; sc.render.use_border = sc.render.use_crop_to_border = bool(crop); sc.render.film_transparent = mask; sc.render.image_settings.color_mode = 'RGBA' if mask else 'RGB'; bpy.data.objects['page'].is_holdout = mask
    if crop: sc.render.border_min_x, sc.render.border_max_x, sc.render.border_min_y, sc.render.border_max_y = crop[0], crop[2], 1 - crop[3], 1 - crop[1]
    sc.render.filepath = f + '.part.png'; bpy.ops.render.render(write_still=True); os.replace(f + '.part.png', f); print('OK', name, flush=True)
for q in ('home', 'gallery'):
    if 'stills' in do and not (has(q) and has(q + '-cake')): scene.build(a.kind, place=q); shoot(q, 20); shoot(q + '-cake', 8, mask=True)
for q in ('home', 'gallery'):
    if 'stills' in do and not has(q + '-words'): scene.build(a.kind, place=q, with_cake=False); shoot(q + '-words', 20)
    if 'stills' in do and not has(q + '-plain'): scene.build(a.kind, place=q, with_cake=False, words=False); shoot(q + '-plain', 20)
for i, k in enumerate((.35, .7, 1)):
    if 'press' in do and not has(f'press{i + 1}'): scene.build(a.kind, k); shoot(f'press{i + 1}', 14, PRESS)
for q in ('home', 'gallery'):
    for i in range(LOADS):
        if 'load' in do and not has(f'{q}-load{i:02d}'): scene.laying(a.kind, q, (i + .6) / LOADS); shoot(f'{q}-load{i:02d}', 10, w=a.w // 2)
if 'turn' in do:
    face = scene.build(a.kind, place='gallery')
    for i in sorted(range(a.frames), key=lambda i: (i % 2, i)):
        if not has(f'turn{i:02d}'): face(360 * i / a.frames); shoot(f'turn{i:02d}', 10, TURN)
print('DONE')
