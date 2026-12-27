"""render.py: make the pictures. python render.py [--size 800] [--samples 56] [--out folder] 025 036 ... (all of them when no number is given)"""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit, cakes_a
ALL = dict(cakes_a.CAKES)
for n in 'bcde':
    try: ALL.update(__import__('cakes_' + n).CAKES)
    except ModuleNotFoundError as e:
        if 'cakes_' not in str(e): raise
if __name__ == '__main__':
    a = sys.argv[1:]; opt = {'size': 800, 'samples': 56, 'out': '.'}
    while a and a[0].startswith('--'): k = a.pop(0)[2:]; opt[k] = type(opt[k])(a.pop(0))
    for id in a or sorted(ALL):
        t = time.time()
        try: kit.reset(int(id) + 1); f, v = ALL[id]; f(); shot = kit.studio(size=opt['size'], samples=opt['samples'], **v); t1 = time.time(); shot(f"{opt['out']}/{id}"); print('OK', id, f'{t1 - t:.0f}s build {time.time() - t1:.0f}s render', flush=True)
        except Exception as e:
            import traceback; traceback.print_exc(); print('FAILED', id, e, flush=True)
