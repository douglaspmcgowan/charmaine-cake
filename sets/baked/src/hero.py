"""The signature cut: 36 frames. usage: hero.py W H SAMPLES frames(comma) [cell]"""
import sys
from designs import *
W, H, N = map(int, sys.argv[1:4]); fr = [int(x) for x in sys.argv[4].split(",")]; CELL = float(sys.argv[5]) if len(sys.argv) > 5 else .0024
NF = 36
room(); a0, a1 = rad(-100), rad(-42)
T, deco = hero(a0, a1); ro = build(T, a0, a1, cell=CELL); deco(ro); K = knife(); K.rotation_mode = "XYZ"
strips = []
ease = lambda t: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, t)))
TOP = 2.95


def knife_at(z, a, out=0): K.location = (out * math.cos(a), out * math.sin(a), z); K.rotation_euler = (0, 0, a)


def seal(a, z):
    """uncut icing below the blade"""
    for t in T:
        zz = min(z - t["z"], t["H"])
        if zz > .02: strips.append(skin(t, a - .02, a + .02, ro["mat"], z1=zz, grow=.0012, nt=26, top=True))


def pose(i):
    global strips
    for s in strips: bpy.data.objects.remove(s)
    strips = []
    S = ro["slice"]; S.location = (0, 0, 0); S.rotation_euler = (0, 0, 0)
    whole = i == 0; show(ro["whole"], whole); show(ro["rest"], not whole); show(S, not whole); show(K, True)
    if i <= 10:
        z = TOP + .0 - TOP * ((i / 10) ** 1.05); knife_at(max(z, .01), a1)
        if not whole: seal(a1, z); seal(a0, 9)
    elif i <= 13:
        t = (i - 10) / 4; e = ease(t); knife_at(.01 + (TOP + .35) * math.sin(min(1, t * 1.25) * math.pi / 2) , a1 + (a0 - a1) * ease((t - .3) / .7)); seal(a0, 9)
    elif i <= 19:
        z = TOP * (1 - (i - 13) / 6); knife_at(max(z, .01), a0); seal(a0, z)
    else:
        t = (i - 19) / 16
        if i <= 23: knife_at(.01 + .30 * (i - 19), a0 - .10 * (i - 19), .9 * (i - 19))
        else: show(K, False)
        d = rad(-71); e = ease(t / .62) ; q = ease((t - .30) / .70)
        x, y = 1.72 * e * math.cos(d), 1.72 * e * math.sin(d)
        S.location = (x + (1.42 - x) * q, y + (-1.52 - y) * q, 0); S.rotation_euler = (0, 0, rad(88) * q)
    g = ease((i - 17) / 18)
    camera(-80 + 6 * g, 15 + 3 * g, 9.0 + .35 * g, (.12 + .56 * g, -.35 * g, 1.36 - .28 * g))


if __name__ == "__main__":
    for i in fr:
        if os.path.exists(f"{OUT}/cut_{i:02d}.png"): continue
        pose(i); snap(f"cut_{i:02d}", W, H, N)
    release()
