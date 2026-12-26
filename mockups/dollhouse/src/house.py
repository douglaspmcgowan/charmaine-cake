"""The dollhouse cake. usage: house.py outdir samples shot:w:h:passes:seconds ...
shots: master | room0..room6 | front (closed facade, flat view with depth) | back (inside of the front). Passes differ in seed and are averaged."""
from pieces import *
import json, time
OUT_, SPP = sys.argv[1], int(sys.argv[2]); SHOTS = [(a.split(":")[0], *map(int, a.split(":")[1:])) for a in sys.argv[3:]]; NAMES = {a[0] for a in SHOTS}; MODE = "back" if NAMES == {"back"} else "all"; T0 = time.time()
FONT = os.environ.get("FONT", "/tmp/claude-0/s/586347289971/scratchpad/mock-dollhouse/fonts/Sacramento-Regular.ttf")
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
HW, EAVE, APEX, DEEP = 1.35, 3.49, 4.75, .75; SL = (APEX-EAVE)/HW
FL = [.16, 1.27, 2.38, 3.49]; RH, RW, RX = .94, 1.145, .6375            # floors, room height, width, centre
ROOMS = [(0, 3.49)] + [(sx*RX, FL[k]) for k in (2, 1, 0) for sx in (-1, 1)]
WALLP = ["#cf98a8", "#8d2f43", "#f0b93f", "#86c0cd", "#c9d79c", "#c9596a", "#e9d2a6"]
LAY = [(z-.085, .036, .015) for z in FL] + [(z+.47, .030, .012) for z in FL[:3]]
ivory, rose, duck = butter(IVORY, scatter=.010), butter("#ee8fa4", scatter=.010), butter(DUCK, .10); gold = metal(); pearl = mat("#fbf0dc", rough=.18, sss=.3, scale=.01, coat=1)
choc = mat(CHOC, rough=.22, sss=.15, scale=.01, coat=.5, bump=.12, bscale=14); cherry = mat("#8a0417", rough=.10, sss=.5, scale=.02, coat=1); leaf = butter("#7c9a52", scatter=.01); wafer = mat("#e2ac62", rough=.7, sss=.3, scale=.01, bump=.5, bscale=60)
fond = lambda c: mat(c, rough=.5, sss=.6, scale=.02, bump=.10, bscale=22); cm = crumbmat()
sh, ki, ro = variants(p_shell, ivory), variants(p_kiss, ivory, 5), variants(p_rose, ivory, 4); shr, ror = variants(p_shell, rose, 4), variants(p_rose, rose, 4); ba, bg, bc = variants(p_ball, pearl, 1), variants(p_ball, gold, 1), variants(p_ball, cherry, 1); pt = variants(p_petal, leaf, 3); shd = variants(p_shell, duck, 5)
FR, UP, RT = (0, -1, 0), (0, 0, 1), (1, 0, 0)
grid = lambda x0, x1, z0, z1, c: np.meshgrid(np.arange(x0, x1+c/2, c), np.arange(z0, z1+c/2, c))
roofz = lambda x, d=0: APEX - np.abs(x)*SL - d*math.sqrt(1+SL*SL)
def outer(X, Z): return np.minimum(HW-np.abs(X), np.minimum((APEX-np.abs(X)*SL-Z)/math.sqrt(1+SL*SL), Z+.05))

# ------------------------------------------------ rooms
def slab_frame(x, y, z, s, m=None):
    """picture of sugar paper on a small tile of cake, piped all round. s: picture side"""
    box((x, y-.030, z), (s+.050, .060, s+.050), fond("#f7ead6"), .012); box((x, y-.0625, z), (s, .006, s), mat("#fffdf8", rough=.55, sss=.2, scale=.005), .002)
    a = s/2+.016; run(m or sh, [(x-a, y-.060, z-a), (x+a, y-.060, z-a), (x+a, y-.060, z+a), (x-a, y-.060, z+a)], FR, .036, .80, closed=True)
    for i in (-1, 1):
        for j in (-1, 1): place(ro, (x+i*a, y-.062, z+j*a), FR, RT, .062, J(1)); place(bg, (x+i*a, y-.088, z+j*a), FR, RT, .009)
def tinycake(x, y, z, r, tiers, col, trim=None, top=True):
    m = butter(col, scatter=.008); trim = trim or sh; zz = z
    lathe([(.001, 0), (r*.5, 0), (r*.18, .012), (r*.14, .045), (r*.5, .058), (r*1.32, .062), (r*1.36, .070), (.001, .070)], pearl, at=(x, y, z)); zz += .068
    for k in range(tiers):
        rr = r*(1-.3*k); h = r*(.75 if tiers > 1 else .85); lathe([(rr, 0), (rr, h*.5), (rr, h*.85), (rr*.96, h*.98), (rr*.8, h), (.001, h)], m, at=(x, y, zz))
        n = max(9, round(rr*2*math.pi/(r*.24)))
        for q in range(n):
            a = q/n*2*math.pi; o = (math.sin(a), -math.cos(a), 0); tn = (math.cos(a), math.sin(a), 0); place(trim, (x+o[0]*rr, y+o[1]*rr, zz+r*.08), o, tn, r*.27); place(trim, (x+o[0]*rr*.94, y+o[1]*rr*.94, zz+h), (o[0]*.6, o[1]*.6, .8), tn, r*.2)
        zz += h
    if top: place(ki, (x, y, zz-.004), UP, RT, r*.6); place(bc, (x, y, zz+r*.62), UP, RT, r*.18)
    return zz
def table(x, y, z, r, h, m=None):
    m = m or choc; lathe([(.001, 0), (r*.62, 0), (r*.6, .012), (r*.14, .03), (r*.10, h*.5), (r*.16, h*.85), (r*.95, h-.018), (r, h-.008), (r*.98, h), (.001, h)], m, at=(x, y, z))
def sofa(x, y, z, w, m, cush):
    box((x, y, z+.075), (w, .20, .07), m, .03); box((x, y+.085, z+.165), (w, .06, .17), m, .028)
    for s in (-1, 1): box((x+s*(w/2-.02), y-.005, z+.11), (.055, .20, .13), m, .026); place(ror, (x+s*(w/2-.02), y-.105, z+.15), FR, RT, .05)
    for s in (-1, 1): box((x+s*w*.215, y-.015, z+.122), (w*.40, .165, .045), cush, .02)
    for i in range(5): place(bg, (x+(i-2)*w*.17, y+.052, z+.20), FR, RT, .006)
    for s in (-1, 1):
        for t in (-1, 1): place(bc, (x+s*(w/2-.03), y+t*.07, z+.022), UP, RT, .022)
def stool(x, y, z, c):
    m = fond(c); lathe([(.001, 0), (.05, 0), (.062, .008), (.066, .02), (.058, .034), (.001, .034)], m, at=(x, y, z)); lathe([(.001, 0), (.055, 0), (.060, .007), (.055, .014), (.001, .014)], ivory, at=(x, y, z+.034)); lathe([(.001, 0), (.058, 0), (.066, .012), (.060, .028), (.04, .038), (.001, .042)], m, at=(x, y, z+.048))
def gift(x, y, z, s, c, r=0):
    o = box((x, y, z+s*.4), (s, s, s*.8), fond(c), .01, (0, 0, r)); 
    for a in (0, math.pi/2): box((x, y, z+s*.4), (s*1.015, s*.16, s*.815), ivory, .004, (0, 0, r+a))
    place(ror, (x, y, z+s*.8), UP, RT, s*.55)
def balloon(x, y, z, r, c, zf):
    m = mat(c, rough=.09, sss=.4, scale=.02, coat=1); b = p_ball(m); b.scale = (r, r, r*1.16); b.location = (x, y, z); t = np.linspace(0, 1, 40); sweep(np.c_[x+.012*np.sin(t*7)*t, y+0*t, z-r*1.15-(z-r*1.15-zf)*t], .0022, seg=6, m=ivory); place(ki, (x, y, z-r*1.12), (0, 0, -1), RT, .02)
def rug(x, y, z, a, b, vs):
    for k in (1, .72, .44, .16):
        t = np.linspace(0, 2*np.pi, 60); run(vs[int(k*10) % 2], np.c_[x+a*k*np.cos(t), y+b*k*np.sin(t), z+0*t], UP, .055, .8)
def lamp(x, y, z, h, c):
    lathe([(.001, 0), (.045, 0), (.04, .01), (.007, .02), (.006, h), (.001, h)], gold, at=(x, y, z)); o = p_ball(glow(c, 1.6)); o.scale = (.05,)*3; o.location = (x, y, z+h+.04)
def slice_(x, y, z, sp, cr, ja, co, s=.15):
    X, Z = grid(0, s*1.35, 0, s, .0022); K = 3.2; H, col, wet = crumb(X*K+x*3, Z*K, [(s*K*.34, .05, .02), (s*K*.67, .05, .02)], 3, coat=(np.minimum(s*1.35-X, s-Z))*K*.8, sponge=sp, dark="#"+"".join("%02x" % int(int(sp[i:i+2], 16)*.55) for i in (1, 3, 5)), pale=sp, cream=cr, jam=ja, coatc=co)
    a = .42; d1 = np.array([math.cos(a), -math.sin(a), 0]); nn = np.array([-math.sin(a), -math.cos(a), 0]); p = np.array([x-s*.62, y, z+.068]); sheet(p, d1, UP, nn, X, Z, H/K, cm, col=col, wet=wet)
    d2 = np.array([math.cos(-.35), -math.sin(-.35), 0]); m = butter(co, scatter=.008); e, f = p+d1*s*1.35, p+d2*s*1.35; t = UP; v = [p, e, f]; up = np.array([0, 0, s]); mesh("sl", [*v, *(q+up for q in v)], [(3, 4, 5, 5), (1, 2, 5, 4), (0, 3, 5, 2)], m, smooth=False)
    lathe([(.001, 0), (s*.5, 0), (s*.18, .012), (s*.14, .045), (s*.5, .058), (s*.92, .062), (s*.96, .072), (.001, .068)], pearl, at=(x, y, z)); run(sh, [e+up*.99, p+up*.99+(e-p)*.7], UP, .036); place(ki, p+up+(e+f-2*p)*.36, UP, RT, .07); place(bc, p+up+(e+f-2*p)*.36+np.array([0, 0, .07]), UP, RT, .019)

def room(k):
    x, z = ROOMS[k]; y0, y1 = .0, DEEP; att = k == 0; hw = .93 if att else RW/2; wallc = WALLP[k]
    # floor of pressed wafer
    X, Y = grid(-hw-.02, hw+.02, 0, DEEP, .0045); p = .062; u, v = (X+Y)/p, (X-Y)/p; g = np.minimum(np.abs(u % 1-.5), np.abs(v % 1-.5)); h = .006*np.clip((.5-g-.36)/.08, 0, 1)
    g2 = np.clip((.5-np.maximum(np.abs(u % 1-.5), np.abs(v % 1-.5)))/.10, 0, 1); base, dk = np.array(lin("#e6b169")), np.array(lin("#a9672a")); n_ = .5+.16*nz(9, 71, X, Y)+.08*nz(70, 72, X, Y); c = dk+(base-dk)*np.clip(.35+.75*(1-g2)+.4*(n_-.5), 0, 1)[..., None]
    sheet((x, 0, z+.010), RT, (0, 1, 0), UP, X, Y, .008*(1-g2)+.001*nz(70, 73, X, Y), mat("#ffffff", rough=.72, sss=.3, scale=.008, attr="col"), col=c); box((x, .004, z+.004), (hw*2+.01, .014, .018), wafer, .003)
    # lined back wall with piped pattern
    if att: mesh("gable", [(-1.02, y1, 3.45), (1.02, y1, 3.45), (1.02, y1, 3.74), (0, y1, 4.66), (-1.02, y1, 3.74)], [(0, 1, 2, 3), (0, 3, 4, 4)], fond(wallc), smooth=False)
    else: box((x, y1+.02, z+.49), (hw*2+.1, .04, 1.08), fond(wallc), .002)
    wl = butter("#"+"".join("%02x" % min(255, int(int(wallc[i:i+2], 16)*.86+36)) for i in (1, 3, 5)), scatter=.008)
    if k in (1, 3, 5):
        for i in range(-5, 6):
            t = np.linspace(0, 1, 30); sweep(np.c_[x+i*.104+0*t, y1-.002+0*t, z+.22+t*.74], .0055, seg=8, m=wl)
            if k != 5:
                for j in range(9): place(bg if k == 1 else ba, (x+(i+.5)*.104, y1-.003, z+.26+j*.08+(i % 2)*.04), FR, RT, .0055)
    else:
        w1 = variants(p_petal, wl, 2)
        for i in range(-9, 10):
            for j in range(11):
                px, pz = i*.105+(j % 2)*.052, .24+j*.082
                if att and pz > 4.5-3.49-abs(px)*SL: continue
                if abs(px) < hw:
                    for a in (0, 2.1, 4.2): place(w1, (x+px, y1-.004, z+pz), FR, RT, .030, a)
    # white chocolate wainscot
    wh = mat("#f5e7cc", rough=.3, sss=.5, scale=.02, coat=.15); n = 8 if att else 6; pw = 2*hw/n
    box((x, y1-.006, z+.105), (2*hw, .014, .19), wh, .003); box((x, y1-.014, z+.205), (2*hw, .030, .016), wh, .005)
    for i in range(n): box((x-hw+(i+.5)*pw, y1-.015, z+.105), (pw*.74, .010, .125), wh, .005)
    run(sh, [(x-hw, y1-.02, z+.222), (x+hw, y1-.02, z+.222)], FR, .026, .85)
    # side walls: bare cut sponge with its layers running through
    if not att:
        for s in (-1, 1):
            Y, Z = grid(-.004, DEEP, -.01, RH+.02, .0045); H, col, wet = crumb(Y+s*.3+k*.37, Z+z, LAY, 2)
            sheet((x+s*hw, 0, z), (0, 1, 0), UP, (-s, 0, 0), Y, Z, H*.8, cm, col=col, wet=wet); run(sh, [(x+s*(hw-.004), .03, z+.022), (x+s*(hw-.004), DEEP-.02, z+.022)], (-s, 0, .3), .036, .85)
        X, Y = grid(-hw-.01, hw+.01, -.002, DEEP, .008); sheet((x, 0, z+RH), RT, (0, 1, 0), (0, 0, -1), X, Y, .004+.0035*nz(7, 80+k, X*.3, Y)+.0015*nz(60, 81, X*.2, Y), butter(IVORY), flip=True)
        c0 = z+RH-.012
        for yy, s, vs in ((y1-.03, .062, sh), (y1-.055, .035, shr)): run(vs, [(x-hw+.03, yy, c0-(.0 if vs is sh else .038)), (x+hw-.03, yy, c0-(.0 if vs is sh else .038))], (0, -1, -.5), s, .85)
        for s in (-1, 1): run(sh, [(x+s*(hw-.02), .02, c0), (x+s*(hw-.02), DEEP-.03, c0)], (-s, 0, -.6), .055, .85)
        place(ro, (x, .36, z+RH-.002), (0, 0, -1), RT, .13); o = p_ball(glow("#ffd9a0", 3.)); o.scale = (.036,)*3; o.location = (x, .36, z+RH-.075)
    else:
        for s in (-1, 1):
            Y, Z = grid(-.004, DEEP, -.01, .22, .0045); H, col, wet = crumb(Y+s*.3, Z+z, LAY, 2); sheet((x+s*hw, 0, z), (0, 1, 0), UP, (-s, 0, 0), Y, Z, H*.8, cm, col=col, wet=wet)
            L = hw*math.sqrt(1+SL*SL)+.03; T, Y = grid(0, L, -.004, DEEP, .0055); d = np.array([-s, 0, SL])/math.sqrt(1+SL*SL); nn = np.array([-s*SL, 0, -1])/math.sqrt(1+SL*SL); H, col, wet = crumb(Y+s, T+.2, [(L*.55, .04, .016)], 2)
            sheet((s*hw, 0, 4.56-hw*SL), d, (0, 1, 0), nn, T, Y, H*.8, cm, col=col, wet=wet)
            e = np.array([s*hw, 0, 4.56-hw*SL]); run(sh, [e+d*.03+[0, y1-.03, 0], e+d*(L-.05)+[0, y1-.03, 0]], (0, -1, -.2), .05, .85)
    # pictures
    if k in (0, 1, 2, 3):
        for i in (-1, 0, 1): slab_frame(x+i*(.40 if att else .365), y1-.01, z+(.66 if att and i == 0 else .46 if att else .565), .25, shr if k in (0, 3) else sh)
    tab = lambda h: z+.018+h
    F = z+.018
    if k == 0:
        rug(x, .36, F, .34, .20, [sh, shr]); table(x, .38, F, .17, .14, wh); tinycake(x, .38, tab(.14), .075, 3, "#fbf3e6")
        for s in (-1, 1): tinycake(x+s*.62, .42, F, .06, 1, "#efb3bd"); [place(ror if j % 2 else ro, (x+s*(.36+.05*j), .60, F), UP, RT, .055+.01*(j % 2)) for j in range(4)]; lamp(x+s*.80, .30, F, .13, "#ffd49a")
    if k == 1:
        sofa(x-.24, .52, F, .46, fond("#4d8d86"), fond("#e6b9a4")); rug(x+.02, .28, F, .30, .15, [shd, sh]); table(x+.27, .46, F, .13, .15); 
        P = F+.15; b = box((x+.27, .46, P+.035), (.17, .17, .06), fond("#5fb4c4"), .028)                 # crown on its pillow
        for q in range(10):
            a = q/10*2*math.pi; o = (math.sin(a), -math.cos(a), 0); place(bg, (x+.27+.052*o[0], .46+.052*o[1], P+.078), UP, RT, .0115); t = np.linspace(0, 1, 20); sweep(np.c_[x+.27+(.05+.02*np.sin(t*3.1))*o[0]*(1-t*.92), .46+(.05+.02*np.sin(t*3.1))*o[1]*(1-t*.92), P+.08+.085*np.sin(t*1.57)], .0045, seg=8, m=gold)
        place(bg, (x+.27, .46, P+.178), UP, RT, .013); lamp(x+.48, .30, F, .20, "#ffc98a"); lathe([(.001, 0), (.10, 0), (.105, .006), (.06, .012), (.055, .05), (.03, .07), (.001, .072)], choc, at=(x-.10, .28, F+.004))
    if k == 2:
        table(x, .44, F, .21, .13, wh); tinycake(x, .44, tab(.13), .085, 2, "#e2566d")
        for i, (dx, dy, r, c, h) in enumerate(((-.46, .52, .062, "#d8324c", .36), (-.36, .60, .056, "#3f9fb0", .44), (-.50, .40, .05, "#f7ead0", .25), (.46, .55, .062, "#3f9fb0", .38), (.36, .60, .05, "#f7ead0", .30))): balloon(x+dx, dy, F+h, r, c, F)
        for dx, dy, s, c, r in ((-.30, .26, .10, "#3f9fb0", .3), (-.42, .20, .07, "#d8324c", -.4), (.32, .26, .11, "#d8324c", -.25), (.43, .18, .06, "#f0c95a", .5)): gift(x+dx, dy, F, s, c, r)
        for i in range(60): place([ba, bg, bc][i % 3], (x+rng.uniform(-.5, .5), rng.uniform(.04, .6), F+.004), UP, RT, .005)
    if k == 3:
        wd = mat("#e9c48f", rough=.6, sss=.3, scale=.01, bump=.3); cx = x-.27                                                   # crib of wafer sticks
        box((cx, .46, F+.09), (.32, .20, .02), wd, .005); box((cx, .46, F+.12), (.29, .18, .05), ivory, .022); box((cx+.05, .45, F+.143), (.19, .19, .025), fond("#e9a3b1"), .012); box((cx-.10, .46, F+.155), (.07, .11, .03), pearl, .014)
        for s in (-1, 1):
            box((cx+s*.165, .46, F+.13), (.016, .21, .26), wd, .006)
            for yy in (.355, .565): box((cx, yy, F+.075), (.32, .012, .014), wd, .004); box((cx, yy, F+.215), (.32, .012, .014), wd, .004)
        for i in range(8): box((cx-.13+i*.037, .355, F+.145), (.010, .010, .14), wd, .003); box((cx-.13+i*.037, .565, F+.145), (.010, .010, .14), wd, .003)
        rug(x+.18, .32, F, .26, .15, [shr, sh]); stool(x+.10, .36, F, "#f0a9b8"); stool(x+.44, .24, F, "#a7d3c6"); table(x+.36, .48, F, .12, .13, wh); tinycake(x+.36, .48, tab(.13), .06, 2, "#a9d5dc")
        for i, c in enumerate(("#e9a3b1", "#a9d5dc", "#f0cf7a")): box((x-.10+i*.062, .16+.02*(i % 2), F+.026), (.05, .05, .05), fond(c), .007, (0, 0, .3*i))
    if k == 4:
        box((x, .56, z+.40), (.96, .24, .022), wafer, .004); run(sh, [(x-.48, .437, z+.392), (x+.48, .437, z+.392)], FR, .030)
        for i, a in enumerate((("#f4cf7a", IVORY, JAM, "#f6e4c6"), ("#5a2a18", "#d9a36a", "#1d0904", CHOC), ("#b3202f", "#fbf2e2", "#fbf2e2", "#fbf2e2"))): slice_(x+(i-1)*.33, .54, z+.411, *a)
        box((x, .50, F+.10), (.82, .20, .20), choc, .012); box((x, .50, F+.207), (.88, .25, .02), wh, .008); run(shr, [(x-.42, .374, F+.195), (x+.42, .374, F+.195)], FR, .034)
        for i, c in enumerate(("#c21f3f", "#f0b84a", "#7a4a2a", "#e88ca0", "#efe0bf")): jx = x-.32+i*.16; lathe([(.001, 0), (.045, 0), (.056, .03), (.054, .05), (.047, .046), (.03, .044), (.001, .043)], pearl, at=(jx, .47, F+.217)); o = p_ball(mat(c, rough=.2, sss=.5, scale=.01, coat=.4)); o.scale = (.045, .045, .022); o.location = (jx, .47, F+.262)
        for s in (-1, 1): stool(x+s*.30, .20, F, "#c9596a")
    if k == 5:
        for i in range(7): box((x-.50+i*.062, .60, F+.026+i*.052*.5), (.062, .22, .052*(i+1)), wafer, .004)                      # wafer stair
        for i in range(7): place(bc, (x-.50+i*.062, .485, F+.30+i*.052), UP, RT, .011); box((x-.50+i*.062, .485, F+.17+i*.052), (.008, .008, .24), ivory, .002)
        a = np.array([x-.52, .485, F+.285]); sweep(np.linspace(a, a+[.42, 0, .35], 12), .010, seg=10, m=choc)
        slab_frame(x+.28, y1-.01, z+.60, .25); table(x+.28, .52, F, .13, .16); tinycake(x+.28, .52, tab(.16), .055, 1, DUCK); rug(x+.18, .24, F, .30, .13, [shd, shr]); lamp(x+.49, .36, F, .22, "#ffd49a"); lathe([(.001, 0), (.035, 0), (.045, .05), (.04, .06), (.001, .055)], choc, at=(x-.02, .20, F)); [place(pt, (x-.02, .20, F+.05), (math.sin(i), math.cos(i), .5), UP, .10, i) for i in range(9)]
    if k == 6:
        t = np.linspace(0, 1, 8); lm = wafer                                                                                    # an unfinished room
        for s in (-1, 1): sweep(np.linspace([x+.30+s*.07, .50, F], [x+.36+s*.07, .73, F+.66], 20), .009, seg=10, m=lm)
        for i in range(8): u = (i+.7)/8.4; sweep(np.linspace([x+.23+.06*u, .50+.23*u, F+.66*u], [x+.37+.06*u, .50+.23*u, F+.66*u], 8), .007, seg=8, m=lm)
        lathe([(.001, 0), (.15, 0), (.155, .02), (.12, .035), (.11, .15), (.15, .165), (.155, .18), (.001, .18)], wh, at=(x-.16, .42, F)); lathe([(.001, 0), (.11, 0), (.115, .004), (.11, .008), (.001, .008)], gold, at=(x-.16, .42, F+.18))
        for i, (dx, dy, c) in enumerate(((.12, .24, "#e88ca0"), (.24, .20, DUCK), (.36, .27, "#f0b84a"))): lathe([(.05, 0), (.052, .06), (.048, .07), (.044, .06), (.043, .02), (.001, .015)], gold, at=(x+dx, dy, F)); lathe([(.045, .05), (.03, .054), (.001, .058)], glaze(c), at=(x+dx, dy, F))
        pf = p_kiss(butter("#e88ca0", scatter=.01), 3); pf.location = (x+.02, .15, F); pf.scale = (.07,)*3
        for i in range(90): place(ba, (x+rng.normal(-.05, .22), rng.uniform(.05, .6), F+.002), UP, RT, .002+.005*rng.random()**3)
    e = 5.5 if k == 1 else 4.2 if k != 5 else 5; area((x, .22, z+(.86 if att else RH-.10)), (x, .5, z), (.5, .22), e*(1.2 if att else 1), (1, .84, .64))

# ------------------------------------------------ cut face, roof, board
def cutface():
    X, Z = grid(-HW, HW, -.04, APEX, .0042); q = lambda s: nz(18, 90+s, X, Z)*.006+nz(60, 95+s, X, Z)*.002; keep = outer(X, Z) > .002
    for k, (x, z) in enumerate(ROOMS):
        if k == 0: d = np.maximum.reduce([np.abs(X)-.93, 3.49-Z, (Z-4.56+np.abs(X)*SL)/math.sqrt(1+SL*SL)])
        else: a, b = np.abs(X-x)-RW/2+.03, np.abs(Z-z-RH/2)-RH/2+.03; d = np.hypot(np.maximum(a, 0), np.maximum(b, 0))+np.minimum(np.maximum(a, b), 0)-.03
        keep &= d+q(k)*(Z > z+.03) > 0
    H, col, wet = crumb(X, Z, LAY, 1, coat=outer(X, Z)); sheet((0, 0, 0), RT, UP, FR, X, Z, H, cm, keep=keep, col=col, wet=wet)
def outside():
    n = 24; y = DEEP/2
    for s in (-1, 1):
        box((s*(HW+.004), y+.02, EAVE/2), (.02, DEEP+.06, EAVE), duck, .008)
        d = np.array([-s, 0, SL])/math.sqrt(1+SL*SL); a = np.array([s*(HW+.12), 0, EAVE-.12*SL]); L = np.linalg.norm([HW+.12, (HW+.12)*SL]); c = a+d*L/2+np.array([s*SL, 0, 1])/math.sqrt(1+SL*SL)*.035
        box((c[0], y-.0, c[2]), (L+.03, DEEP+.08, .075), choc, .02, (0, s*math.atan(SL), 0)); o = np.array([s*SL, 0, 1])/math.sqrt(1+SL*SL)
        run(ki, [a+o*.075+d*.05+[0, .04, 0], a+o*.075+d*(L-.08)+[0, .04, 0]], o, .15, 1.0); run(ba, [a+o*.03+[0, -.045, 0], a+o*.03+d*L+[0, -.045, 0]], FR, .016, 2.1)
        for i in range(13):                                          # icing icicles under the eave
            p = a+d*(L*(i+.6)/13.5)-o*.005+np.array([0, -.03, 0]); l = .05+.05*rng.random(); t = np.linspace(0, 1, 16); sweep(p+np.c_[0*t, 0*t, -l*t], .016*(1-t)**.6+.001, seg=10, m=ivory)
    place(ki, (0, .05, APEX+.10), UP, RT, .34); place(bc, (0, .05, APEX+.43), UP, RT, .075)
    for i, z in enumerate(np.arange(0, .62, .075)): box((.86, .42, 4.25+z), (.25-.012*(i % 2), .22, .066), wafer, .012, (0, 0, .05*(-1)**i))   # biscuit chimney
    place(ki, (.86, .42, 4.90), UP, RT, .24); run(ki, [(.76, .33, 4.90), (.96, .33, 4.90)], UP, .10)
def ground():
    lathe([(.001, -.17), (2.1, -.17), (2.18, -.15), (2.2, -.10), (2.16, -.055), (2.05, -.05), (.001, -.05)], butter("#f3dfc4", .1), n=160, at=(0, .35, 0), k=120)
    t = np.linspace(0, 2*np.pi, 240); run(shr, np.c_[2.17*np.cos(t), .35+2.17*np.sin(t), -.10+0*t][120:], (0, -1, .5), .15, .8)
    run(sh, [(-HW-.03, -.05, -.02), (HW+.03, -.05, -.02)], (0, -.7, .7), .13, .8)
    for i in range(70):
        s = .006+.02*rng.random()**4; c = p_crumb[i % 4].copy(); c.location = (rng.normal(0, .75), -.2-abs(rng.normal(0, .35)), -.045+s*.5); c.scale = (s,)*3; c.rotation_euler = (i, i*2, i*3); S.collection.objects.link(c)
    X, Y = grid(-9, 9, -6, 9, .04); sheet((0, 0, -.18), RT, (0, 1, 0), UP, X, Y, .035*nz(4, 60, X, Y, 9.)+.02*nz(9, 61, X, Y, 9., (1, 5)), butter("#8a2c44", .06, .03))
    X, Z = grid(-9, 9, -1, 11, .03); R = np.hypot(X-1.2, Z-3); sheet((0, 4.2, 0), RT, UP, FR, X, Z, .07*nz(3, 62, X, Z, 9.)+.012*nz(30, 63, X, Z, 9., (.12, 1))+.06*np.sin(R*2.6+1.6*nz(3, 64, X, Z, 9.)), butter("#74243a", .06, .03))
def crumbs():
    out = []; m = mat("#e9b06a", rough=.9, sss=.15, scale=.01, bump=.8, bscale=30)
    for s in range(4):
        u, v = np.meshgrid(np.linspace(0, 2*np.pi, 24, endpoint=False), np.linspace(.01, np.pi-.01, 14)); r = 1+.9*ndi.gaussian_filter(np.random.default_rng(s).standard_normal(u.shape), 1.3, mode=("nearest", "wrap")); i = np.arange(14*24).reshape(14, 24); j = np.roll(i, -1, 1)
        o = mesh("crumb", np.stack([r*np.sin(v)*np.cos(u), r*np.sin(v)*np.sin(u), .7*r*np.cos(v)], -1).reshape(-1, 3), np.stack([i[:-1], i[1:], j[1:], j[:-1]], -1).reshape(-1, 4), m); o.location = (0, 0, -90); out.append(o)
    return out
p_crumb = crumbs()

# ------------------------------------------------ the front that swings open
FY = -.16
def facade():
    X, Z = grid(-HW, HW, 0, APEX, .005); keep = outer(X, Z) > .002; win = np.full_like(X, 9.); f = lambda x, z, h=0: (x, FY-h, z); glass = sugarglass(); W = []
    def arch(x, z, w, h, t=.0, n=30): a = np.linspace(0, np.pi, n); r = w/2+t; return [(x-r, z-t)] + [(x-r*math.cos(q), z+h-w/2+r*math.sin(q)) for q in a] + [(x+r, z-t)]
    for z, h in ((1.52, .62), (2.58, .62)):
        for x in (-.86, 0, .86): W.append((x, z, .42, h))
    for x in (-.86, .86): W.append((x, .42, .50, .70))
    W.append((0, .16, .56, 1.02))
    for x, z, w, h in W: d = np.where(Z < z+h-w/2, np.maximum(np.abs(X-x)-w/2, z-Z), np.hypot(X-x, Z-(z+h-w/2))-w/2); win = np.minimum(win, d)
    win = np.minimum(win, np.hypot(X, Z-4.06)-.17)
    H = .010*nz(5, 50, X, Z, 2.)+.005*nz(40, 51, X, Z, 2., (1, .12))-.07*np.clip(-win/.012, 0, 1); sheet((0, FY, 0), RT, UP, FR, X, Z, H, duck, keep=keep)
    for x, z, w, h in W[:-1]:
        box((x, FY+.045, z+h/2), (w+.02, .02, h+.02), glass, .002)
        for a, b in (((x, z), (x, z+h)), ((x-w/2, z+h*.36), (x+w/2, z+h*.36)), ((x-w/2, z+h-w/2), (x+w/2, z+h-w/2))): sweep(np.linspace([a[0], FY+.028, a[1]], [b[0], FY+.028, b[1]], 20), .011, seg=10, m=ivory)
        run(sh, [f(*p, .0) for p in arch(x, z, w, h, .026)], FR, .062, .74); run(ba, [f(*p, .006) for p in arch(x, z, w, h, .066)], FR, .0095, 2.3); place(ro, f(x, z+h+.055, 0), FR, RT, .13, J(1)); place(bc, f(x, z+h+.055, .05), FR, RT, .022)
        box(f(x, z-.045, .035), (w+.16, .10, .035), mat("#f5e7cc", rough=.3, sss=.5, scale=.02), .008)
        for i in range(7): place(ror if i % 3 else ro, f(x-w/2+.0+i*w/6, z+.01+J(.008), .065), (J(.3), -1, .5), RT, .085+J(.008), J(2)); place(pt, f(x-w/2+i*w/6+J(.02), z-.01, .05), (J(.4), -1, .2), (-1, 0, J(.5)), .10)
        for i in range(8): place(pt, f(x-w/2-.03+i*w/6.2, z-.02, .075), (0, -1, .1), (-1, 0, J(.6)), .08+.03*rng.random())
    x, z, w, h = W[-1]; box((0, FY+.045, z+h/2), (w+.02, .02, h+.02), choc, .002); sheet((0, FY+.032, z+h-w/2), RT, UP, FR, *(lambda q: (q[0], q[1], .004*nz(8, 5, *q), glass, np.hypot(*q) < w/2-.03))(np.meshgrid(np.arange(-.3, .3, .006), np.arange(.01, .3, .006)))); [sweep(np.linspace([0, FY+.022, z+h-w/2], [.26*math.cos(a), FY+.022, z+h-w/2+.26*math.sin(a)], 9), .008, seg=8, m=ivory) for a in np.linspace(.0, np.pi, 6)]      # chocolate door
    for sx in (-1, 1):
        for zz, hh in ((.30, .20), (.58, .24)): box((sx*.125, FY+.032, z+zz-.14), (.19, .022, hh), choc, .010); box((sx*.125, FY+.022, z+zz-.14), (.13, .016, hh-.06), choc, .007)
        place(bg, f(sx*.028, z+.36, -.005), FR, RT, .014); run(sh, [f(sx*.012, z+.02, -.03), f(sx*.012, z+.70, -.03)], FR, .012, 1)
        t = np.linspace(0, 1, 90); pipe(np.c_[sx*.37+0*t, FY-.045+0*t, .16+t*.84], .040, 7, .32, twist=26, m=ivory, up=(1, 0, 0)); place(ki, f(sx*.37, 1.0, .045), UP, RT, .11); place(bg, f(sx*.37, 1.115, .045), UP, RT, .018)
        pipe(np.c_[sx*(HW-.055)+0*t, FY-.03+0*t, .10+t*(EAVE-.16)], .052, 7, .32, twist=90, m=ivory, up=(1, 0, 0))
    run(sh, [f(*p, 0) for p in arch(0, .16, .56, 1.02, .03)], FR, .075, .74); run(shr, [f(*p, 0) for p in arch(0, .16, .56, 1.02, .085)], FR, .045, .78); place(ro, f(0, 1.26, .01), FR, RT, .19); place(bc, f(0, 1.26, .085), FR, RT, .032)
    for i in range(3): box((0, FY-.05-.03*(2-i), .02+.05*i), (.72-.09*i, .10+.05*(2-i), .05), wafer, .008)
    for z in (1.33, 2.40, 3.42):                                        # cornices with swags
        run(sh, [f(-HW+.10, z, .01), f(HW-.10, z, .01)], FR, .115, .78); run(shr, [f(-HW+.10, z-.075, .0), f(HW-.10, z-.075, .0)], FR, .062, .80); run(ba, [f(-HW+.10, z+.068, .01), f(HW-.10, z+.068, .01)], FR, .012, 2.2)
        n = 6
        for i in range(n):
            a, b = -HW+.12+i*(2*HW-.24)/n, -HW+.12+(i+1)*(2*HW-.24)/n; t = np.linspace(-1, 1, 24)
            if z < 1.5 and i in (2, 3): continue
            for dr, vs, s in ((.10, sh, .055), (.055, shr, .038)): run(vs, np.c_[(a+b)/2+t*(b-a)/2, 0*t+FY, z-.10-dr*(1-t*t)], FR, s, .8)
            run(ba, np.c_[(a+b)/2+t*(b-a)/2, 0*t+FY-.004, z-.10-.145*(1-t*t)], FR, .008, 2.4)
        for i in range(n+1):
            a = -HW+.12+i*(2*HW-.24)/n
            if not (z < 1.5 and i == 3): place(ro, f(a, z-.10, 0), FR, RT, .10, J(1)); place(bg, f(a, z-.10, .035), FR, RT, .013)
    # nameplate in the gable, scales above it
    for j in range(9):
        for i in range(-12, 13):
            px, pz = i*.115+(j % 2)*.0575, 3.55+j*.112
            if pz < 4.62-abs(px)*SL-.03 and math.hypot(px, pz-4.06) > .19 and not (abs(px) < .70 and pz < 3.86): place(scal, f(px, pz+.05, .0), (0, -1, .05), (-1, 0, 0), .125)
    X2, Z2 = grid(-.78, .78, -.20, .20, .005); r = (np.abs(X2/.74)**2.6+np.abs(Z2/.165)**2.6)**(1/2.6); sheet((0, FY-.02, 3.68), RT, UP, FR, X2, Z2, .045*np.sqrt(np.clip(1-r**5, 0, 1))+.0012*nz(9, 33, X2, Z2), fond("#fdf3e2"), keep=r < 1)
    t = np.linspace(0, 2*np.pi, 140); e = lambda k: np.c_[k*.74*np.sign(np.cos(t))*np.abs(np.cos(t))**.77, 0*t+FY-.02, 3.68+k*.165*np.sign(np.sin(t))*np.abs(np.sin(t))**.77]; run(sh, e(1.0), FR, .058, .74); run(bg, e(.90)-[0, .034, 0], FR, .006, 2.6)
    text("Crafty Cakes", FONT, .30, mat("#4a1a10", rough=.25, sss=.2, coat=.6), (0, FY-.069, 3.675), (math.pi/2, 0, 0), .0085)
    box((0, FY+.045, 4.06), (.36, .02, .36), glass, .002); t = np.linspace(0, 2*np.pi, 50); run(sh, np.c_[.19*np.cos(t), 0*t+FY, 4.06+.19*np.sin(t)], FR, .07, .75); run(shr, np.c_[.235*np.cos(t), 0*t+FY, 4.06+.235*np.sin(t)], FR, .04, .8)
    for a in (0, math.pi/2): sweep(np.linspace([-.17*math.cos(a), FY+.028, 4.06-.17*math.sin(a)], [.17*math.cos(a), FY+.028, 4.06+.17*math.sin(a)], 9), .011, seg=10, m=ivory)
    for s in (-1, 1): run(sh, [f(s*(HW-.04), EAVE+.0, 0), f(s*.02, APEX-.06, 0)], FR, .085, .78)
    run(sh, [f(-HW+.05, .055, .01), f(-.42, .055, .01)], FR, .13, .76); run(sh, [f(.42, .055, .01), f(HW-.05, .055, .01)], FR, .13, .76)

warm = (1, .93, .84); w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; bgd = w.node_tree.nodes["Background"]; bgd.inputs[0].default_value = (.55, .42, .40, 1); bgd.inputs[1].default_value = .16
area((-6.0, -6.5, 6.6), (0, 0, 2.2), (2.6, 4.4), 900, warm); area((5.5, 2.4, 5), (0, .4, 2.6), (1.4, 4), 260, (1, .80, .70)); area((4.5, -8, 2.0), (0, 0, 2), (4, 4), 90, (1, .86, .80))
cd = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cd); S.collection.objects.link(co); S.camera = co; cd.sensor_fit = "HORIZONTAL"; cd.sensor_width = 36; co.rotation_euler = (math.pi/2, 0, 0)
def cam(loc, width, dist):
    co.location = loc; cd.lens = 36*dist/width
def visible(o): return o.location.z > -80
if MODE == "back": X, Z = grid(-HW, HW, 0, APEX, .005); H, col, wet = crumb(X+.4, Z, LAY, 1, coat=outer(X, Z)); sheet((0, FY, 0), RT, UP, FR, X, Z, H, cm, keep=outer(X, Z) > .002, col=col, wet=wet)
else:
    cutface(); outside(); ground(); need = range(7) if NAMES & {"master"} else sorted({j for a in NAMES if a[:4] == "room" for j in ({0: (0, 1, 2), 1: (1, 2, 3), 2: (1, 2, 4), 3: (1, 3, 4, 5), 4: (2, 3, 4, 6), 5: (3, 5, 6), 6: (4, 5, 6)}[int(a[4])])}); [room(j) for j in need]
had = set(S.objects)
if "front" in NAMES: scal = variants(p_petal, butter("#f6dcc6", scatter=.01), 3); facade()
for o in S.objects:
    if o not in had: o["fac"] = 1
cycles(SPP); S.render.image_settings.color_mode = "RGBA"; print("built", round(time.time()-T0), "s", len(S.objects), "objects", flush=True)
def shot(name, w, h, passes, sec):
    flat = name in ("front", "back")
    def aim():
        cd.dof.use_dof = not flat; S.render.film_transparent = flat; S.render.resolution_x, S.render.resolution_y = w, h
        for o in S.objects:
            if o.type != "LIGHT": o.hide_render = bool(o.get("fac")) != (name == "front")
        if flat: cd.type = "ORTHO"; cd.sensor_fit = "AUTO"; cd.ortho_scale = 4.90; co.location = (0, -8, 2.36); return
        cd.type = "PERSP"; cd.sensor_fit = "HORIZONTAL"
        if name == "master": cam((0, -11, 2.38), 5.75*w/h, 11); cd.dof.focus_distance = 11; cd.dof.aperture_fstop = .55
        else: x, z = ROOMS[int(name[4])]; cam((x, -2.2, z+.47), 1.76, 2.2); cd.dof.focus_distance = 2.85; cd.dof.aperture_fstop = 1.6
    def one(p):
        def f():
            if os.path.exists(f"{OUT_}/{name}.{p}.png"): return
            aim(); S.cycles.seed = p; S.cycles.time_limit = sec; S.render.filepath = f"{OUT_}/{name}.{p}.png"; bpy.ops.render.render(write_still=True)
            if p == 0 and name != "back": depth_pass(f"{OUT_}/{name}", *((w, h) if name == "front" else (w//2, h//2)))
        return f
    return [(f"{name}.{p}", sec*.9+4, one(p)) for p in range(passes) if not os.path.exists(f"{OUT_}/{name}.{p}.png")]
bpy.ops.wm.save_as_mainfile(filepath=OUT_+"/house.blend") if os.environ.get("KEEP") else None
turns([j for a in SHOTS for j in shot(*a)]); print("DONE", round(time.time()-T0), "s")
