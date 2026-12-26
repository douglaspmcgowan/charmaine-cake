"""Hero frames: a full-size still, 24 round, then 8 of the slice coming out (steps 1 to 6, 9 and 12 of 12; the page fades between them). Skips finished frames, coarse steps first."""
from cakes import *
SC, SP, N, K = .60, 6, 24, 12          # size, samples, frames round, steps out
order = []
for step in (6, 3, 2, 1): order += [i for i in range(0, N, step) if i not in order]
have = lambda n: os.path.exists(f"{OUT}/{n}.png")
which = sys.argv[1]; few = lambda: setattr(bpy.context.scene.cycles, "max_bounces", 3)
if which == "spin":
    bake("hero"); few()
    for i in order:
        if not have(f"spin_{i:02d}"): turn(i * 360 / N); save(f"spin_{i:02d}", .52, 5)
    if not have("still"): turn(0); save("still", 1, 20)      # the picture at rest, at full size
else:
    h = bake("hero", True); few()
    for i in (12, 6, 3, 9, 1, 4, 2, 5):
        if not have(f"cut_{i:02d}"): pull(h, i / K); save(f"cut_{i:02d}", SC, SP)
