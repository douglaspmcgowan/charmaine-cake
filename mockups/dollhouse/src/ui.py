"""Interface parts as food, flat view, lit from the upper left. usage: ui.py MODE samples   MODE: ui | slab"""
from pieces import *
import time
O = "/tmp/claude-0/s/586347289971/scratchpad/mock-dollhouse"; MODE, SPP = sys.argv[1], int(sys.argv[2]); t0 = time.time()
import kit; kit.OUT = O; kit.SAMPLES = SPP
reset(); S = bpy.context.scene; S.cycles.samples = SPP
UP, RT = (0, 0, 1), (1, 0, 0)
def variants(f, m, n=6):
    v = [f(m, 10+i) for i in range(n)]; [setattr(o, "location", (400, 0, 0)) for o in v]; return v
def rr(X, Y, w, h, r): a, b = np.abs(X)-w/2+r, np.abs(Y)-h/2+r; return -(np.hypot(np.maximum(a, 0), np.maximum(b, 0))+np.minimum(np.maximum(a, b), 0)-r)      # distance inside
def pad(cx, cy, w, h, r, H, soft, m, z=0, wob=0, seed=1, c=.012, holes=()):
    X, Y = np.meshgrid(np.arange(-w/2-.03, w/2+.03, c), np.arange(-h/2-.03, h/2+.03, c)); d = rr(X, Y, w, h, r)+wob*nz(7, seed, X+cx, Y+cy, 3.)
    t = np.clip(d/soft, 0, 1); Z = H*np.sqrt(1-(1-t)**2)+.0007*nz(30, 2, X, Y, 2.)+.0045*nz(4, 3, X, Y, 2.)
    for hx, hy in holes: Z -= .07*np.exp(-((X-hx)**2+(Y-hy)**2)/.0016)
    return sheet((cx, cy, z), RT, (0, 1, 0), UP, X, Y, Z, m, keep=d > 0)
if MODE == "ui":
    wall(); bis = mat("#dba45c", rough=.75, sss=.3, scale=.03, bump=.5, bscale=30); ic = {"ivory": mat("#fff3df", rough=.28, sss=.4, scale=.05, coat=.3), "rasp": mat("#a81238", rough=.14, sss=.4, scale=.06, coat=.8), "duck": mat("#a7d8ca", rough=.25, sss=.4, scale=.05, coat=.3)}; ch = mat("#4a1c10", rough=.18, sss=.1, coat=.6); cr = cream("#fff0da"); ro_ = cream("#f3a0b2")
    shots = []; go = lambda n, x, y, w, h, p: shots.append((n, w, h, p, x, y))
    for i, k in enumerate(ic):                              # biscuit buttons
        y = -i*1.6; hs = [(s*(1.52), q*.0) for s in (-1, 1) for q in (0,)]; pad(0, y, 3.4, 1.06, .40, .17, .14, bis, wob=.010, seed=i, holes=[(s*a, b) for s in (-1, 1) for a, b in ((1.62, .12), (1.62, -.12))]); pad(0, y, 3.02, .80, .33, .10, .11, ic[k], z=.15, wob=.008, seed=5+i); go("btn-"+k, 0, y, 3.6, 1.26, 100)
    ico = {"back": [[(.18, .24), (-.14, 0), (.18, -.24)]], "next": [[(-.18, .24), (.14, 0), (-.18, -.24)]], "close": [[(-.2, .2), (.2, -.2)], [(-.2, -.2), (.2, .2)]], "list": [[(-.24, q), (.24, q)] for q in (.19, 0, -.19)], "house": [[(-.29, .02), (0, .30), (.29, .02)], [(-.2, .02), (-.2, -.24), (.2, -.24), (.2, .02)]]}
    for i, (k, L) in enumerate(ico.items()):                # round iced biscuits with a piped sign
        x = 4+i*1.7; hs = [(.50*math.cos(a), .50*math.sin(a)) for a in np.linspace(0, 2*np.pi, 12, endpoint=False)]; pad(x, 0, 1.2, 1.2, .6, .17, .14, bis, wob=.012, seed=20+i, holes=hs); pad(x, 0, .88, .88, .44, .09, .10, ic["ivory"], z=.14, wob=.012, seed=30+i)
        for pl in L:
            p = np.array(pl); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; u = np.linspace(0, d[-1], 70); q = np.c_[np.interp(u, d, p[:, 0])+x, np.interp(u, d, p[:, 1]), 0*u+.262]; q[:, :2] = ndi.gaussian_filter1d(q[:, :2], 2, axis=0, mode="nearest"); e = np.minimum(u, d[-1]-u); sweep(q, .052*np.sqrt(np.clip(e/.05, .02, 1)), m=ch, wobble=.02, seed=i)
        go("ck-"+k, x, 0, 1.36, 1.36, 120)
    # plaque: rolled fondant with a shell border, cut in nine for stretching. pitch .4
    v = [shell(cr, L=.46, R=.21, seed=s) for s in range(3)]; [setattr(o, "location", (400, 0, 0)) for o in v]; X0, Y0, W, H = 6, -4.4, 5.6, 4.0; pad(X0, Y0, W, H, .3, .16, .16, mat("#fdf0dc", rough=.45, sss=.5, scale=.05, bump=.05, bscale=20)); k = 0
    for i in range(12): [inst(v[(i+j) % 3], (X0-2.2+i*.4, Y0+s*(H/2-.20), .12), 0) for j, s in enumerate((-1, 1))]
    for i in range(8): [inst(v[(i+j) % 3], (X0+s*(W/2-.20), Y0-1.4+i*.4, .12), math.pi/2) for j, s in enumerate((-1, 1))]
    for sx in (-1, 1):
        for sy in (-1, 1): o = rosette(ro_, R=.34, seed=3); o.location = (X0+sx*(W/2-.24), Y0+sy*(H/2-.24), .13); o.rotation_euler = (0, 0, sx+sy*2); b = p_ball(mat("#8a0417", rough=.1, sss=.4, coat=1)); b.scale = (.075,)*3; b.location = (X0+sx*(W/2-.24), Y0+sy*(H/2-.24), .42)
    go("plaque", X0, Y0, 6.0, 4.4, 80)
    pad(11.5, -3, 2.6, .66, .16, .10, .09, mat("#fff3e0", rough=.42, sss=.5, scale=.05), wob=.006); go("tag", 11.5, -3, 2.76, .82, 100)
    X, Y = np.meshgrid(np.arange(-3, 3, .014), np.arange(-.55, .55, .014)); g = np.minimum(np.abs((X/.25) % 1-.5), np.abs((Y/.25) % 1-.5)); pp = np.clip((.5-np.maximum(np.abs((X/.25) % 1-.5), np.abs((Y/.25) % 1-.5)))/.16, 0, 1); d = np.clip((.55-np.abs(Y))/.05, 0, 1)
    sheet((13, -5, 0), RT, (0, 1, 0), UP, X, Y, .16*np.sqrt(1-(1-d)**2)-.06*(1-pp)*(np.abs(Y) < .5)+.003*nz(40, 9, X, Y, 1.), mat("#e3ad66", rough=.7, sss=.3, scale=.03, bump=.4, bscale=30)); go("wafer", 13, -5, 1.0, 1.3, 128)
    for i in range(14): inst(v[i % 3], (11.4+i*.4-.4, -7, 0), 0)
    go("rope", 13, -7, 1.2, .62, 90)
    # palette knife: the picture is cut with it
    st = metal("#c9c4bd", .22); X, Y = np.meshgrid(np.arange(-.3, .3, .012), np.arange(0, 3.0, .012)); d = np.minimum(.24-np.abs(X), np.where(Y < .24, .24-np.hypot(X, Y-.24), 3.-Y)); sheet((17.5, -7, .22), RT, (0, 1, 0), UP, X, Y, .025*np.clip(d/.05, 0, 1), st, keep=d > 0)
    box((17.5, -3.85, .24), (.15, .34, .10), metal("#d99a3a", .25), .03); t = np.linspace(0, 1, 60); sweep(np.c_[17.5+0*t, -3.75+1.5*t, .25+0*t], .12+.05*np.sin(t*np.pi)**1.5+.02*t, m=ch, seg=24); go("knife", 17.5, -4.6, .9, 5.2, 100)
    S.cycles.time_limit = 12; turns([(a[0], 8, lambda a=a: shoot(*a)) for a in shots])
    # tileable frosting ground and a tileable cut edge
    for o in list(S.collection.objects):
        if o.type != "LIGHT": bpy.data.objects.remove(o)
    c = np.arange(-6, 6, .02); X, Y = np.meshgrid(c, c); w = nz(3, 61, X, Y, 8.)*.5; Z = .10*nz(4, 62, X, Y, 8.)+.05*np.sin((X+Y*2)*math.pi/4*2+2.2*nz(3, 64, X, Y, 8.))+.030*nz(40, 63, X, Y, 8., (.10, 1))
    sheet((0, 0, 0), RT, (0, 1, 0), UP, X, Y, Z, cream("#e79aac"))
    X, Y = np.meshgrid(np.arange(-3, 3, .006), np.arange(-.1, 1.1, .006)); H, col, wet = crumb(X/2, Y/2+.05, [(.30, .055, .022)], 1); sheet((0, -8, 1), RT, (0, 1, 0), UP, X, Y, H*2, crumbmat(), col=col, wet=wet); turns([("ground", 14, lambda: shoot("ground", 8, 8, 80)), ("edge", 14, lambda: shoot("edge", 4, .9, 256, 0, -7.5))])
else:
    # the picture tile: front (with depth), frosted side, cut side. 1 unit = the tile's width
    duck = butter(DUCK, .10); iv, rs = butter(IVORY, scatter=.010), butter("#ee8fa4", scatter=.010); sh, ro, shr = variants(p_shell, iv), variants(p_rose, iv, 4), variants(p_shell, rs, 4); bg, bc = variants(p_ball, metal(), 1), variants(p_ball, mat("#8a0417", rough=.1, sss=.4, scale=.02, coat=1), 1)
    X, Y = np.meshgrid(np.arange(-.5, .5001, .004), np.arange(-.5, .5001, .004)); d = rr(X, Y, 1., 1., .05); sheet((0, 0, 0), RT, (0, 1, 0), UP, X, Y, -.05*(1-np.sqrt(1-(1-np.clip(d/.05, 0, 1))**2))+.002*nz(5, 5, X, Y), duck, keep=d > .001)
    box((0, 0, .004), (.76, .76, .012), mat("#fffdf8", rough=.5, sss=.2, scale=.005), .004); a = .408; q = [(-a, -a, .0), (a, -a, 0), (a, a, 0), (-a, a, 0)]; run(sh, q, UP, .088, .78, closed=True); b = .470; run(shr, [(-b, -b, -.02), (b, -b, -.02), (b, b, -.02), (-b, b, -.02)], (0, 0, 1), .046, .82, closed=True)
    for sx in (-1, 1):
        for sy in (-1, 1): place(ro, (sx*a, sy*a, .01), UP, RT, .17, J(1)); place(bc, (sx*a, sy*a, .095), UP, RT, .030)
    X, Y = np.meshgrid(np.arange(-.5, .5001, .004), np.arange(-.23, .2301, .004)); sheet((0, 3, 0), RT, (0, 1, 0), UP, X, Y, .004*nz(5, 6, X, Y)+.003*nz(40, 7, X, Y, 1., (1, .12)), duck); run(sh, [(-.52, 2.81, .0), (.52, 2.81, .0)], UP, .10, .78); run(shr, [(-.52, 2.885, 0), (.52, 2.885, 0)], UP, .05, .8)
    X, Y = np.meshgrid(np.arange(0, 1.0001, .0024), np.arange(0, .4601, .0024)); H, col, wet = crumb(X*1.25, Y*1.25, [(.19, .05, .02), (.38, .05, .02)], 2, coat=np.minimum(np.minimum(X, 1-X), np.minimum(Y, .46-Y))*1.25); sheet((-.5, -3.23, 0), RT, (0, 1, 0), UP, X, Y, H/1.25, crumbmat(), col=col, wet=wet)
    cycles(SPP, exposure=.22); S.cycles.time_limit = 25; turns([("tile", 25, lambda: shoot("tile", 1.12, 1.12, 600)), ("side", 12, lambda: shoot("side", 1, .46, 600, 0, 3)), ("cut", 14, lambda: shoot("cut", 1, .46, 800, 0, -3)), ("tiled", 6, lambda: (shoot("tiled", 1.12, 1.12, 100), depth_pass(O+"/tiled", 291, 291)))])
print("DONE", MODE, round(time.time()-t0), "s")
