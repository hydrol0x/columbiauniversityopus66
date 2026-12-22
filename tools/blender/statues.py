"""Bronze and granite figures:  blender -b --python tools/blender/statues.py -- assets/models [names] [--shot DIR]
Anatomy comes from figurelib; every figure is laid out in metres with its feet at z = 0 and set on its pedestal at the end."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clothlib import *
import mathutils
DARK = (150, 150, 150)
BLACKENED = (88, 113, 154)                          # Jefferson reads blue-black in the footage (1904-1924 s)
def move(objs, d):
    done = set()
    for o in objs:
        if o.data.name not in done: done.add(o.data.name); o.data.transform(mathutils.Matrix.Translation(d))
class Set:
    """collects the LODs of the parts of one model"""
    def __init__(s): s.l = [[], [], []]
    def put(s, objs):
        for i, o in enumerate(objs): s.l[i].append(o)
    def up(s, z): [move(l, (0, 0, z)) for l in s.l]
    def poly(s, f, angle=38): s.put([f(i) for i in range(3)])
def T3(n, a=.24, c=.05): return [int(n), int(n * a), int(n * c)]
def folds(G, lines, amp, wid, y=None):
    """raised folds that follow the surface: each line is a list of (x, z) seen from the front (y=-1) or back (y=+1)"""
    for ln in lines:
        q = spline(np.asarray(ln[0], float), 5); sd = ln[3] if len(ln) > 3 else -1; o = np.stack([q[:, 0], np.full(len(q), sd * 1.6), q[:, 1]], 1); h, ok = G.hit(o, (0, -sd, 0), 3.2); h = h[ok]
        if len(h) < 3: continue
        yy = np.convolve(np.pad(h[:, 1], 2, "edge"), np.ones(5) / 5, "valid"); h[:, 1] = yy; n = len(h); e = np.clip(np.minimum(np.arange(n), n - 1 - np.arange(n)) / (n * .25), 0, 1) ** .6; w = wid * (ln[1] if len(ln) > 1 else 1); a = amp * (ln[2] if len(ln) > 2 else 1); G.tube(h + V(0, -sd * (w - abs(a)), 0) * (1 if a > 0 else -1), w * (.35 + .65 * e), wid * .9, cut=a < 0)
def flute(G, c, amp, n, z0, z1, ph=0., wob=.5, seed=0):
    """vertical drapery folds round the axis c=(x,y), fading out above z1: adds a ridged pattern in angle to the whole volume between z0 and z1"""
    rs = np.random.RandomState(seed); a1, a2 = rs.uniform(0, 6, 2)
    w, P = G.win((-9, -9, z0), (9, 9, z1), 0)
    if w is None: return
    x, y, z = P; th = np.arctan2(y - c[1], x - c[0]); t = np.clip((z1 - z) / (z1 - z0), 0, 1); u = th * n / (2 * PI) + ph + wob * np.sin(z * 2.3 + a1) * .35 + .25 * np.sin(th * 2 + a2); r = (np.abs(np.sin(PI * u)) ** .8 - .55) + .35 * (np.abs(np.sin(PI * u * 2.3 + z * 1.5)) - .5); G.f[w] -= np.where(np.abs(G.f[w]) < .15, amp * r * smooth(t * 2.2), 0).astype(np.float32)
def block(prof, hx, hy, m, text=None, tint=None):
    """rectangular moulded pedestal; text = (string, z, width, height)"""
    def f(lod):
        b = Build(); b.mat(m); p = prof if lod < 2 else [q for i, q in enumerate(prof) if i % 2 == 0 or i == len(prof) - 1]; b.rect(p, hx, hy)
        if text and lod < 2: t, z, w, h, y = text; b.mat(mat("BRONZE", tint or (110, 110, 110))); b.text(t, .2, (0, y, z), .012, 1.1, dims=(w, h), light=True, res=2 if lod == 0 else 1)
        return b.obj("ped", 35)
    return f

# ---- 18th-century gentlemen ------------------------------------------------------------------------------------------------
def gentleman(who):
    """standing figure 2.6 m tall in coat, waistcoat, breeches and buckled shoes. Viewer's left = the figure's right (-x)."""
    S = Set(); br = mat("BRONZE", BLACKENED if who == "jefferson" else DARK); k = .335; ham = who == "hamilton"
    hipR, hipL = V(-.115, .02, 1.34), V(.115, .02, 1.34); shR, shL = V(-.250, .035, 2.085), V(.250, .035, 2.085); hd = V(.0, -.035, 2.262)
    if ham: knR, anR, toeR = V(-.150, -.085, .735), V(-.165, -.02, .135), V(-.27, -.40, .035); knL, anL, toeL = V(.130, -.05, .735), V(.145, .07, .135), V(.27, -.29, .035)
    else: knR, anR, toeR = V(-.165, -.13, .74), V(-.215, -.12, .14), V(-.33, -.50, .035); knL, anL, toeL = V(.125, -.045, .735), V(.130, .08, .135), V(.24, -.29, .035)
    if ham: elR, wrR, dR, pR = V(-.44, -.13, 1.735), V(-.125, -.285, 1.865), V(.95, .03, .25), V(.03, 1., .05); elL, wrL, dL, pL = V(.405, .13, 1.67), V(.455, -.09, 1.385), V(.10, -.45, -.88), V(-1, -.1, .0)
    else: elR, wrR, dR, pR = V(-.435, -.09, 1.70), V(-.195, -.31, 1.905), V(.60, .05, .80), V(.55, .80, -.1); elL, wrL, dL, pL = V(.425, -.02, 1.70), V(.175, -.315, 1.815), V(-.88, .0, .25), V(.05, 1., -.1)
    G = Grid((-.62, -.60, -.01), (.74, .46, 2.27), .0066)
    for hp, kn, an, s in ((hipR, knR, anR, -1), (hipL, knL, anL, 1)):
        leg(G, hp, kn, an, (0, -1, 0), .75); wrap(G, hp, lerp(hp, kn, 1.03), (.150, .118, .094), .011, 6, (0, -1, 0), (.8, 1.1), 3 + s, .02, .6); bk = lerp(hp, kn, 1.05); G.tube([bk + V(-.03, 0, 0), bk + V(.03, 0, -.004)], .088, .006, flat=((0, 1, 0), 1.08)); G.box(bk + V(s * .100, -.02, .0), (.010, .026, .022), .004, .004)
    shoe(G, anR, toeR, .43, -1); shoe(G, anL, toeL, .43, 1)
    # waistcoat: solid trunk, buttoned, its two skirts parting in points over the breeches
    body = [(1.18, 0, .01, .235, .175), (1.36, 0, .005, .228, .172), (1.58, 0, .0, .195, .150), (1.80, 0, -.005, .222, .160), (2.00, 0, .01, .215, .135), (2.10, 0, .03, .150, .10), (2.20, 0, .04, .09, .085)]
    wr_ = pleats(9, lambda z: .007 * np.exp(-((z - 1.56) / .10) ** 2), 5, 1.2, 1.)
    cloth(G, body[1:], lambda th, z: wr_(th, z)); cloth(G, [(z, x, y, a + .008, b + .010) for z, x, y, a, b in body[:4]], None, lambda z: (np.clip((1.47 - z) * 1.55, 0, 2), np.full_like(z, 1.9)), .05, lambda th: .10 * np.clip(np.abs(np.abs(th) - .50) / .5, 0, 1.2)); edge(G, [(z, x, y, a + .012, b + .014) for z, x, y, a, b in body[:4]], lambda z: max(0, (1.47 - z) * 1.55) + .03, 1.21, 1.47, .0055)
    G.tube([V(0, -.158, 1.47), V(0, -.158, 1.60), V(0, -.168, 1.80), V(0, -.130, 1.98)], .0045, .010, cut=True, sp=3)
    for i in range(8): z = 1.43 + i * .064; p, ok = G.hit(V(.016, -1, z), (0, 1, 0)); G.ell(p[0], (.0125, .008, .0125), .002)
    for s in (1, -1): p, ok = G.hit(V(s * .125, -1, 1.345), (0, 1, 0)); G.box(p[0], (.058, .012, .024), .004, .004, R=rot((0, 0, 1), s * 38) @ rot((0, 1, 0), s * 5))                 # pocket flaps
    # coat: fitted to the waist, skirts flaring in pleats to just above the knee
    hem = .87 if ham else .84; sc = (1.0, 1.0) if ham else (1.03, 1.05)
    coat = [(hem, 0, .055, .325 * sc[0], .270 * sc[1]), (1.05, 0, .040, .295 * sc[0], .238 * sc[1]), (1.32, 0, .018, .262, .200), (1.60, 0, .012, .226, .172), (1.82, 0, .005, .252, .180), (2.00, 0, .018, .255, .160), (2.10, 0, .035, .205, .125), (2.17, 0, .045, .125, .105)]
    op = (lambda z: np.interp(z, [.8, 1.1, 1.45, 1.62, 1.9, 2.08], [.36, .26, .12, .10, .22, .60])) if ham else (lambda z: np.interp(z, [.8, 1.1, 1.45, 1.70, 1.9, 2.08], [1.05, .95, .78, .62, .50, .62]))
    pl = pleats(15, lambda z: np.interp(z, [.8, 1.25, 1.55, 1.75, 2.1], [.044, .028, .010, .006, .004]), 2 if ham else 9, .30, .7)
    def cf(th, z): q = np.clip((np.abs(th) - op(z)) / .5, 0, 1); return pl(th, z) * (.35 + .65 * q) + .012 * np.exp(-((np.abs(np.abs(th) - 1.75) / .16) ** 2)) * np.clip((1.5 - z) / .3, 0, 1) - .030 * np.exp(-(np.minimum(np.abs(th - PI), np.abs(th + PI)) / .05) ** 2) * np.clip((1.45 - z) / .1, 0, 1)
    cloth(G, coat, cf, lambda z: (op(z), np.full_like(z, 9.)), .030, lambda th: .018 * np.sin(th * 5 + 1) + .012 * np.sin(th * 11)); edge(G, coat, lambda z: float(op(z)) + .02, hem + .02, 1.62, .0075, 18, .001)
    lap = lambda z: np.interp(z, [1.55, 1.62, 1.80, 1.98, 2.10], [.10, .30, .58, .62, .75]) + op(z) * .75
    cloth(G, [(z, x, y, a + .018, b + .020) for z, x, y, a, b in coat[3:]], lambda th, z: .012 * np.clip((np.abs(th) - op(z)) / .5, 0, 1), lambda z: (op(z) - .02, lap(z) + op(z) * .2), .03, k=.004)                                                          # turned-back lapels
    for s in (1, -1): G.tube([V(s * .27, -.115, 1.955), V(s * .20, -.175, 1.985)], [.004, .004], .008, cut=True)
    G.tube([V(-.125, -.075, 2.075), V(-.140, .03, 2.165), V(-.09, .115, 2.215), V(0, .145, 2.23), V(.09, .115, 2.215), V(.140, .03, 2.165), V(.125, -.075, 2.075)], [.022, .032, .034, .034, .034, .032, .022], .012, sp=4, flat=((0, 0, 1), 1.7))
    for i in range(7):                                                                                                                                                                     # buttons down one edge
        z = lerp(1.18, 1.92, i / 6); a = float(op(z)) + .12; p, ok = G.hit(V(-1.0 * math.sin(a), -1.0 * math.cos(a), z), (math.sin(a), math.cos(a), 0)); G.ell(p[0], .0145, .003)
    # stock and lace jabot
    G.tube([V(0, .035, 2.17), V(0, .0, 2.24)], [.098, .090], .012); G.tube([V(-.07, -.06, 2.20), V(0, -.095, 2.185), V(.07, -.06, 2.20)], .012, .006, sp=3)
    for i in range(5): z = 2.15 - .048 * i; y = -.105 - .018 * i; w = .030 + .006 * i; G.tube([V(-w, y + .02, z + .008), V(-w * .5, y - .018, z - .010), V(0, y - .006, z + .004), V(w * .5, y - .020, z - .010), V(w, y + .02, z + .008)], [.012, .016, .013, .016, .012], .006, sp=3)
    # sleeves with deep turned-back cuffs and ruffles
    for sh, el, wr, sd in ((shR, elR, wrR, 11), (shL, elL, wrL, 21)):
        G.tube([sh + V(-.03 * np.sign(sh[0]), .0, .012), sh], [.085, .094], .05); sleeve(G, sh, el, wr, amp=.030, seed=sd, end=.84); c0, c1 = lerp(el, wr, .60), lerp(el, wr, .88); ax = unit(wr - el); w = np.linalg.norm(c1 - c0); mid = (c0 + c1) / 2; Rm = frame(ax); G.apply(mid - .16, mid + .16, .003, lambda P: cuff(P, mid, Rm, w / 2, .080, .098)); up = unit(np.cross(np.cross(el - sh, wr - el), ax))
        for i in range(3): p = lerp(c0, c1, .2 + .3 * i) - up * .094; G.ell(p, .0125, .003)
        G.tube([lerp(el, wr, .86), lerp(el, wr, .95)], [.055, .062], .004)
        for i in range(9): a = i * 2 * PI / 9; d = Rm @ V(math.cos(a), math.sin(a), 0); G.tube([lerp(el, wr, .88) + d * .050, lerp(el, wr, .99) + d * .066], [.010, .018], .006)
    if who == "cloaked":                                                                                                                                                                    # cloak thrown back over the left shoulder; Hamilton at Columbia has none (alumni film, 3:12)
        cl = [(.70, .10, .20, .40, .135), (1.10, .10, .19, .36, .125), (1.60, .08, .16, .29, .100), (1.95, .06, .12, .27, .095), (2.12, .05, .07, .235, .10), (2.19, .03, .06, .15, .10)]; pc = pleats(16, lambda z: np.interp(z, [.7, 1.5, 2.1], [.052, .036, .012]), 7, .4, .7); cloth(G, cl, pc, lambda z: (np.full_like(z, .95), np.full_like(z, 3.6)), None, lambda th: .03 * np.sin(th * 4), sym=False)
        for i in range(5): t = i / 4; G.tube([V(.10 + .17 * t, -.105 + .06 * t, 2.12 - .03 * t), V(.17 + .13 * t, .02 + .03 * t, 2.185 - .025 * t), V(.16 + .15 * t, .15 + .02 * t, 2.13 - .03 * t)], [.012, .024, .020], .014, sp=4)
    elif not ham:                                                                                                                                                                                  # long cloak gathered over the left arm
        cl = [(.42, .385, .05, .165, .225), (.78, .385, .03, .155, .210), (1.20, .375, -.01, .135, .185), (1.55, .37, -.05, .125, .180), (1.80, .33, -.05, .150, .190), (1.93, .30, -.03, .130, .165), (2.05, .27, .02, .10, .12)]; pc = pleats(13, lambda z: np.interp(z, [.42, 1.2, 1.7, 2.0], [.056, .050, .034, .012]), 4, .5, .62, .4); cloth(G, cl, pc, None, None, lambda th: .05 * np.sin(th + 1.) + .03 * np.sin(th * 3), k=.012)
        for i in range(6): t = i / 5; G.tube([V(.12 + .10 * t, -.31 + .02 * t, 1.88 - .05 * t), V(.30 + .10 * t, -.27 + .05 * t, 1.84 - .06 * t), V(.44 + .05 * t, -.12 + .10 * t, 1.93 - .10 * t), V(.36, .10 + .08 * t, 2.08 - .10 * t)], [.014, .030, .032, .018], .012, sp=4)
        for i in range(4): t = i / 3; G.tube([V(.17 + .06 * t, -.33 + .02 * t, 1.78), V(.24 + .10 * t, -.31 + .05 * t, 1.45), V(.28 + .13 * t, -.26 + .06 * t, .95), V(.29 + .14 * t, -.22 + .05 * t, .52)], [.018, .030, .034, .024], .020, sp=4)
    S.put(G.mesh("coat", br, T3(12000), weight=lambda p: .25 + .35 * (p[:, 2] > 1.5)))
    Rh = rot((0, 0, 1), 16 if ham else -8) @ rot((1, 0, 0), -7 if ham else 9); H = Grid(hd + V(-.21, -.25, -.10), hd + V(.21, .30, .42), .0036); head(H, Rh, hd, k, fem=0, age=.25, eyes=2, es=1.08, neck=False); H.local(Rh, hd, k); H.tube([(0, .10, .34), (0, .13, -.05)], [.185, .20], .08); rs = np.random.RandomState(1)
    H.ell((0, .10, .70), (.325, .35, .325), .03)
    for s in (1, -1):                                                                                                                                                                      # hair brushed back from the brow, full over the ears
        for x, y, z, x1, y1, z1, r in [(.03, -.335, .85, .07, .02, 1.055, .050), (.11, -.325, .83, .18, .02, 1.02, .052), (.185, -.285, .79, .27, .03, .92, .055), (.25, -.21, .72, .335, .06, .78, .055), (.285, -.12, .62, .37, .10, .63, .055)]: H.tube([(s * x, y, z), (s * lerp(x, x1, .5) * 1.05, lerp(y, y1, .5) - .03, lerp(z, z1, .5) + .045), (s * x1, y1, z1), (s * x1 * .92, y1 + .20, z1 - .13), (s * .08, .42, .45)], [.020, r * .8, r, r * .95, .05], .022, sp=5)
        for i in range(3): z = .55 - .13 * i; q = .02 * i; H.tube([(s * .28, -.03 + q, z), (s * .355, -.02 + q, z + .025), (s * .385, .06 + q, z), (s * .355, .15 + q, z - .035), (s * .29, .16 + q, z - .03)], [.028, .045, .052, .048, .03], .014, sp=4)
    if ham: H.tube([(0, .42, .45), (0, .47, .20), (0, .43, -.12)], [.10, .075, .040], .03); H.tube([(-.10, .47, .30), (0, .50, .29), (.10, .47, .30)], [.035, .025, .035], .012, sp=3)
    else:
        for i in range(7): a = (i - 3) * .42; H.tube([(math.sin(a) * .30, .10 + math.cos(a) * .27, .42), (math.sin(a) * .33, .11 + math.cos(a) * .30, .20), (math.sin(a) * .29, .12 + math.cos(a) * .30, .02)], [.07, .078, .045], .022, sp=4)
    for i in range(44): a = rs.uniform(-1.9, 1.9); q = abs(a); H.tube([(math.sin(a) * .22, -.36 + .13 * q, .88 - .07 * q), (math.sin(a) * .335, -.05, 1.07 - .22 * q), (math.sin(a) * .355, .24, .93 - .22 * q), (math.sin(a) * .20, .44, .60)], rs.uniform(.005, .009), .014, cut=True, sp=6)
    H.world(); S.put(H.mesh("head", br, T3(4800, .2), weight=lambda p: .2 + .5 * (p[:, 1] < hd[1] - .02)))
    for wr, d, p, sd, cu in ((wrR, dR, pR, -1, (.40, .5, .55, .6) if ham else (.75, .85, .9, .95)), (wrL, dL, pL, 1, (.5, .6, .65, .65) if ham else (.7, .8, .85, .9))): M = Grid(wr - .29, wr + .29, .0045); hand(M, wr, d, p, .262, cu, .04, (.35, .4), sd, wrist=.115, fat=1.05); S.put(M.mesh("hand", br, T3(1500)))
    if ham: S.poly(lambda l: scrollroll(br, wrL + V(-.01, -.125, -.13), l))
    return S
def cuff(P, c, R, h, r0, r1): x, y, z = loc(P, c, R); r = np.sqrt(x * x + y * y); return np.maximum(r - (r1 + (r0 - r1) * (z / h + 1) / 2 * .5), np.abs(z) - h)
def scrollroll(m, c, lod): b = Build(); b.mat(m); d = unit(V(.55, -.75, .10)); b.tube([c - d * .19, c + d * .19], .032, (12, 8, 5)[lod]); return b.obj("roll", 40)
PIER = [(.165, -.3), (.165, .185), (.155, .200), (.085, .222), (.045, .262), (.020, .305), (.012, .318), (.0, .330), (.0, 1.178), (.016, 1.184), (.018, 1.196), (.002, 1.206), (.006, 1.285), (.020, 1.305), (.125, 1.318), (.140, 1.326), (.140, 1.378), (.120, 1.388), (.060, 1.410), (.020, 1.445), (-.005, 1.485), (-.010, 1.500)]      # half die .44: margin, height
def pier(S, g, name):
    """the twin pedestals of Hamilton and Jefferson (4K film, seconds 1374, 1904, 1914): a straight die 1.50 m to the bronze, broad foot, frieze under a spreading cap, the same frame on every side, a lozenge in those left and right"""
    S.poly(block(PIER, .44, .44, g, ("\u00b7%s\u00b7" % name, .755, .70, .088, -.438)))
    def panel(l):
        b = Build(); b.mat(g)
        if l > 1: b.box((-.1, -.1, .5), (.1, .1, .6)); return b.obj("pedpanel", 35)
        def bar(R, p, q, w, h):                                                 # moulding on the face: p, q = (across, height)
            p, q = V(p[0], 0, p[1]), V(q[0], 0, q[1]); u = unit(q - p); n = np.cross(V(0, -1, 0), u); o = V(0, -.44, 0); P_ = lambda a, s_, d: R @ (a + n * s_ + o + V(0, -d, 0)); pr = [(-w / 2, 0), (-w / 2 + .004, h), (w / 2 - .004, h), (w / 2, 0)]
            b.grid(A([[P_(a, *c) for c in pr] for a in (p, q)]), flip=True)
        for k in range(4):
            R = rot((0, 0, 1), 90 * k)
            for x0, x1, z0, z1, w, h in ((-.405, .405, .372, 1.142, .020, .006), (-.335, .335, .452, 1.052, .016, .007)):
                for p, q in (((x0, z0), (x1, z0)), ((x1, z0), (x1, z1)), ((x1, z1), (x0, z1)), ((x0, z1), (x0, z0))): bar(R, p, q, w, h)
            if k % 2:
                for m, w, h in ((1., .012, .007), (.90, .008, .004)):
                    D = [(0, .752 - .292 * m), (.327 * m, .752), (0, .752 + .292 * m), (-.327 * m, .752)]
                    for a in range(4): bar(R, D[a], D[(a + 1) % 4], w, h)
        return b.obj("pedpanel", 35)
    S.poly(panel)
def statue_on_block(who):
    S = gentleman(who); jeff = who == "jefferson"; br = mat("BRONZE", BLACKENED if jeff else DARK); g = mat("LIMESTONE", (246, 240, 230))
    if not jeff: [d.transform(mathutils.Matrix.Scale(.89, 4)) for d in {o.data.name: o.data for l in S.l for o in l}.values()]             # 2.05 m tall in the film
    S.poly(block([(.02, 0), (.02, .035), (.005, .04), (.005, .07), (-.01, .075), (-.01, .105), (-.025, .11), (-.025, .13)] if jeff else [(.0, 0), (.0, .105), (-.012, .118), (-.02, .12)], .40, .425 if jeff else .40, br)); S.up(0); move([o for l in S.l for o in l if not o.name.startswith("ped")], (0, 0, .108 if jeff else .100)); S.up(1.50); pier(S, g, who.upper()); return S

# ---- The Thinker ---------------------------------------------------------------------------------------------------------------
def facet(G, c, r, n, seed, k=.02, lo=.72, hi=.95):
    """knock flat planes off a boulder, like chiselled rock"""
    rs = np.random.RandomState(seed); c = L(c); r = L(r)
    for i in range(n): d = unit(rs.randn(3) * V(1, 1, .7)); e = np.linalg.norm(d * r) * rs.uniform(lo, hi); G.box(c + d * (e + .5), (.9, .9, .5), 0, k, R=frame(d), cut=True)
def thinker():
    """seated on a rock, right elbow on the left thigh, chin on the back of the hand. 2.0 m from toes to crown."""
    S = Set(); br = mat("BRONZE", (128, 138, 130)); G = Grid((-.66, -.84, -.02), (.66, .80, 1.66), .0066); SOFT[0] = .62
    J = dict(pel=(0, .22, .82), che=(.02, -.06, 1.215), nec=(.03, -.215, 1.415), shL=(.300, -.07, 1.325), shR=(-.225, -.215, 1.275), hipL=(.150, .16, .775), hipR=(-.150, .16, .775), knL=(.225, -.42, .82), knR=(-.215, -.40, .74), anL=(.20, -.33, .20), anR=(-.20, -.12, .17), elR=(.140, -.415, .945), wrR=(.050, -.455, 1.250), elL=(.395, -.265, .985), wrL=(.290, -.560, .885)); J = {k: V(*v) for k, v in J.items()}
    rock = Grid((-.66, -.84, -.02), (.66, .80, 1.66), .0066); rock.ell((0, .29, .30), (.50, .44, .50), .05); rock.box((0, .30, .30), (.40, .36, .36), .10, .08, R=rot((0, 0, 1), 9)); facet(rock, (0, .30, .32), (.48, .43, .44), 30, 3, .010, .96, 1.10)      # boulder and ground slab are chiselled separately, then joined
    G.ell((0, -.20, -.02), (.52, .52, .16), .03); facet(G, (0, -.2, -.04), (.52, .52, .16), 14, 8, .02, .8, 1.); G.f = smin(G.f, rock.f, .03); G.box((0, 0, -.05), (2, 2, .05), 0, .004, cut=True); G.rough(.009, 17, 3)
    torso(G, J["pel"], J["che"], J["nec"], J["shL"], J["shR"], J["hipL"], J["hipR"], (0, -.88, -.47), 1.25); G.ell((.015, .00, 1.27), (.25, .17, .17), .10); G.ell((.0, .14, 1.04), (.22, .16, .20), .10)                                                                                            # rounded back
    leg(G, J["hipL"], J["knL"], J["anL"], (0, -.35, 1), 1.12); leg(G, J["hipR"], J["knR"], J["anR"], (0, -.4, 1), 1.12); foot(G, J["anL"], (.23, -.69, .055), .37, 1); foot(G, J["anR"], (-.25, -.44, .045), .37, -1)
    arm(G, J["shR"], J["elR"], J["wrR"], 1.1, inner=(-.4, -.3, .8)); arm(G, J["shL"], J["elL"], J["wrL"], 1.2, inner=(-.3, -.6, .6))
    hd = V(.045, -.490, 1.345); Rh = rot((0, 0, 1), 6) @ rot((1, 0, 0), 27); k = .325; sk = Rh @ (V(0, .13, .30) * k) + hd; c7 = J["nec"]
    G.tube([c7 + V(0, .06, -.03), c7, sk], [.13, .115, .105], .07)
    for s in (1, -1): G.tube([c7 + V(s * .16, .03, -.05), c7 + V(s * .07, -.02, .03), sk + V(s * .05, 0, .02)], [.05, .055, .05], .06, sp=3); G.tube([V(s * .05, -.27, 1.27), lerp(c7, sk, .6) + V(s * .07, -.02, -.05), sk + V(s * .085, -.01, .02)], [.025, .034, .036], .04, sp=3)
    SOFT[0] = 1.; S.put(G.mesh("bod", br, T3(19500), weight=lambda p: .15 + .35 * (p[:, 2] > .55)))
    H = Grid(hd + V(-.23, -.24, -.13), hd + V(.23, .36, .42), .0036); head(H, Rh, hd, k, fem=0, age=.7, eyes=1, es=1., bl=.02, neck=False); H.tube([c7, sk], [.108, .103], .05); H.local(Rh, hd, k); H.ell((0, .08, .70), (.325, .38, .325), .02); rs = np.random.RandomState(7)
    for i in range(130):                                                                                                          # short thick curls
        a = rs.uniform(-PI, PI); e = rs.uniform(-.25, 1.4); d = V(math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)); p = L((0, .08, .66)) + d * L((.325, .39, .355))
        if p[1] < -.10 and p[2] < .84 - .1 * abs(p[0]) or (p[1] < .1 and p[2] < .60): continue
        t = unit(np.cross(d, rs.randn(3))); H.tube([p - t * .055, p + d * .025, p + t * .055], [.022, .040, .022], .020, sp=3)
    H.world(); S.put(H.mesh("head", br, T3(5000, .2), weight=lambda p: .2 + .4 * (p[:, 1] < hd[1] + .02)))
    M = Grid(J["wrR"] - .29, J["wrR"] + .29, .0045); hand(M, J["wrR"], (.05, -.55, .62), (-.05, .62, .62), .265, (.95, 1.0, 1.05, 1.05), .02, (.2, .6), -1, wrist=.12, fat=1.15); S.put(M.mesh("hR", br, T3(1900))); M = Grid(J["wrL"] - .29, J["wrL"] + .29, .0045); hand(M, J["wrL"], (-.42, -.62, -.42), (-.10, .30, -.90), .265, (.25, .3, .35, .4), .04, (.3, .2), 1, wrist=.12, fat=1.15); S.put(M.mesh("hL", br, T3(1900)))
    [o.data.transform(mathutils.Matrix.Scale(1.18, 4)) for l in S.l for o in l]                                                         # to 2.0 m: lidar and the film put the crown 3.4 m above the lawn
    S.up(1.39); S.poly(block([(.10, 0), (.10, .16), (.08, .18), (.0, .19), (0, 1.375), (-.015, 1.39)], .64, .86, mat("GRANITE", (240, 222, 206)))); return S

# ---- Scholars' Lion ------------------------------------------------------------------------------------------------------------
def lion():
    """pacing lion, head raised and mouth open; the viewer at +x sees its left flank. Origin under the middle of the pedestal."""
    S = Set(); br = mat("VERDIGRIS"); G = Grid((-.42, -.98, -.03), (.42, 1.32, 1.24), .0098); rs = np.random.RandomState(8)
    G.ell((0, -.26, .80), (.225, .36, .285), .05); G.ell((0, .10, .84), (.195, .40, .235), .10); G.ell((0, .42, .88), (.155, .34, .175), .10); G.ell((0, .66, .88), (.185, .24, .21), .08); G.ell((0, -.48, .80), (.19, .20, .27), .10)
    G.tube([(0, -.50, 1.07), (0, -.10, 1.055), (0, .35, 1.035), (0, .70, 1.065), (0, .90, .99)], [.07, .045, .045, .055, .05], .08, sp=4)
    for s, el, wr, pw in ((1, (.165, -.40, .565), (.150, -.60, .200), (.150, -.70, .050)), (-1, (-.165, -.20, .560), (-.150, -.20, .200), (-.150, -.28, .050))):                                                # forelegs
        sh = V(s * .165, -.44, .88); el, wr, pw = V(*el), V(*wr), V(*pw); G.tube([sh, lerp(sh, el, .5) + V(s * .02, .03, 0), el], [.13, .125, .085], .05); G.tube([sh + V(s * .02, .12, .10), el + V(0, .05, .02)], [.08, .06], .05); G.tube([el, lerp(el, wr, .35), wr], [.082, .072, .054], .03); G.tube([el + V(s * .02, .02, 0), lerp(el, wr, .7)], [.05, .03], .03); G.tube([wr, lerp(wr, pw, .6)], [.056, .062], .03); paw(G, pw, s)
    for s, kn, hk, pw in ((1, (.170, .52, .580), (.150, .755, .330), (.155, .600, .050)), (-1, (-.170, .66, .555), (-.150, 1.000, .345), (-.155, .960, .050))):                                                # hind legs
        hp = V(s * .115, .72, .90); kn, hk, pw = V(*kn), V(*hk), V(*pw); G.tube([hp, lerp(hp, kn, .5) + V(s * .03, .02, 0), kn], [.17, .155, .092], .05); G.tube([hp + V(s * .01, .13, -.06), lerp(kn, hk, .35) + V(0, .04, .02)], [.12, .06], .05); G.tube([kn, lerp(kn, hk, .4), hk], [.085, .068, .042], .03); G.tube([lerp(kn, hk, .3) + V(0, .04, .03), hk + V(0, .02, .01)], [.03, .022], .02); G.tube([hk, lerp(hk, pw, .7)], [.045, .046], .025); G.ell(kn + V(s * .0, -.03, .01), .07, .03); paw(G, pw, s)
    for s in (1, -1):                                                                                                                                                                          # ribs, flank and shoulder muscles
        for i in range(9): y = -.20 + .072 * i; q = 1 - i / 13; pts = spline([(y - .04, 1.00), (y + .015, .86), (y - .01, .72), (y - .08, .60 + .012 * i)], 5); h, ok = G.hit(np.stack([np.full(len(pts), s * .6), pts[:, 0], pts[:, 1]], 1), (-s, 0, 0)); G.tube(h[ok] - V(s * .004, 0, 0), .0135 * (.6 + .4 * q), .020)
        for pts, r in [([(-.42, 1.02), (-.30, .88), (-.32, .72)], .035), ([(-.52, .98), (-.46, .80), (-.42, .64)], .035), ([(.58, 1.02), (.62, .86), (.56, .68)], .035), ([(.74, 1.00), (.78, .84), (.72, .66)], .035), ([(.36, .78), (.46, .70), (.52, .60)], .030)]: h, ok = G.hit(A([(s * .6, a, b) for a, b in spline(pts, 4)]), (-s, 0, 0)); h = h[ok]; G.tube(h, np.interp(np.linspace(0, 1, len(h)), [0, .5, 1], [r * .4, r, r * .4]), .05)
    tl = [(0, .86, .99), (.0, .98, 1.055), (.0, 1.10, 1.045), (.0, 1.20, .94), (.0, 1.225, .79), (.0, 1.19, .65), (.0, 1.12, .56)]; G.tube(tl, [.045, .032, .027, .025, .025, .025, .03], .03, sp=5)
    for i in range(9): a = i * .7; G.tube([(.0, 1.165, .62), (.028 * math.cos(a), 1.10 + .02 * math.sin(a), .555), (.022 * math.cos(a + 1), 1.03 + .02 * math.sin(a), .495), (.0, .965 + .012 * i % .03, .47)], [.024, .030, .024, .006], .010, sp=4)
    G.rough(.0045, 30, 2)
    S.put(G.mesh("body", br, T3(9000, .22, .05), weight=lambda p: .2 + .2 * (np.abs(p[:, 0]) > .1)))
    # head and mane
    H = Grid((-.46, -1.24, .48), (.46, -.12, 1.62), .0078); c = V(0, -.62, 1.06); H.ell(c, (.27, .27, .36), .05); H.tube([(0, -.80, 1.20), (0, -.55, 1.05), (0, -.36, .92)], [.19, .27, .24], .08); H.ell((0, -.62, .78), (.185, .19, .24), .10)
    Rh = rot((1, 0, 0), -12); ht = V(0, -.90, 1.215); H.local(Rh, ht, 1.); T, E = H.tube, H.ell
    E((0, .03, .02), (.150, .17, .150), .03); E((0, -.10, .02), (.095, .14, .085), .06); T([(0, -.02, .125), (0, -.14, .075), (0, -.245, .035)], [.055, .044, .040], .04); E((0, -.262, .028), (.043, .026, .028), .010)                                                               # skull, bridge, nose pad
    for s in (1, -1):
        E((s * .046, -.225, -.022), (.052, .058, .046), .02); E((s * .105, -.045, -.04), (.060, .09, .075), .05); T([(s * .022, -.115, .112), (s * .066, -.105, .112), (s * .110, -.055, .088)], [.022, .025, .018], .02, sp=3); E((s * .066, -.122, .068), (.030, .024, .022), .014, cut=True); E((s * .066, -.108, .068), (.022, .018, .018), .004); T([(s * .040, -.140, .056), (s * .066, -.136, .050), (s * .095, -.110, .060)], [.004, .007, .004], .006, sp=3); E((s * .020, -.283, .020), (.009, .012, .008), .005, cut=True)
        T([(s * .015, -.275, -.005), (s * .045, -.265, -.052), (s * .085, -.200, -.062)], [.004, .005, .003], .012, cut=True, sp=3); E((s * .165, .075, .125), (.048, .030, .055), .02, R=rot((0, 0, 1), s * 30)); E((s * .172, .050, .130), (.028, .026, .036), .012, R=rot((0, 0, 1), s * 30), cut=True)
    E((0, -.165, -.088), (.060, .115, .040), .012, cut=True); E((0, -.120, -.110), (.055, .12, .045), .010, cut=True); Rj = rot((1, 0, 0), 24); T([(0, -.02, -.130), (0, -.120, -.158), (0, -.200, -.150)], [.070, .055, .044], .03, flat=((1, 0, 0), 1.25), sp=3); E((0, -.140, -.105), (.045, .10, .040), .010, cut=True); E((0, -.130, -.128), (.036, .080, .016), .008); E((0, -.195, -.185), (.040, .035, .040), .03)   # open mouth, jaw, tongue
    for s in (1, -1): T([(s * .040, -.238, -.050), (s * .038, -.240, -.098)], [.012, .003], .003); T([(s * .034, -.222, -.120), (s * .035, -.224, -.086)], [.010, .003], .003); T([(s * .070, -.10, -.075), (s * .072, -.06, -.110), (s * .060, .0, -.13)], [.018, .022, .02], .02, sp=3)
    for i in range(5): x = (i - 2) * .012; T([(x, -.232, -.056), (x, -.234, -.066)], .005, .002)
    H.world()
    # mane: rows of flame-like locks swept back from the face and down the chest
    ax = unit(V(0, -.80, .42)); fr = frame(ax, (1, 0, 0)); face = ht + Rh @ V(0, .02, -.01)
    for row, (off, rad, ln, n, r) in enumerate([(-.01, .165, .17, 15, .036), (-.10, .215, .22, 17, .044), (-.21, .265, .25, 18, .050), (-.33, .295, .26, 17, .052), (-.46, .280, .25, 15, .050)]):
        for i in range(n):
            a = 2 * PI * (i + .5 * (row % 2) + rs.uniform(-.2, .2)) / n; d = fr[:, 0] * math.cos(a) + fr[:, 1] * math.sin(a); low = max(0, -d[2]); p = face + ax * off + d * rad * (1 + .22 * low) * V(1, 1, 1); fl = unit(-ax * 1.0 + d * (.45 - .1 * row) + V(0, 0, -.55 - .5 * abs(d[0]))); if_ = np.cross(fl, d) * rs.choice((-1, 1)) * .35; l = ln * rs.uniform(.8, 1.15) * (1 + .5 * low)
            if d[2] > .85 and row == 0: l *= .8
            H.tube([p - d * .035, p + fl * l * .35 + d * .030, p + fl * l * .72 + if_ * l * .30 + d * .022, p + fl * l + if_ * l * .75 + d * .035], [r * .75, r, r * .72, .008], .012, sp=5)
    for j in range(4):                                                                                                                                                                         # crest standing up over the brow
        for i in range(7): x = (i - 3) * .055 + (j % 2) * .02; q = 1 - (x / .24) ** 2; p = V(x, -.850 + .090 * j, 1.300 + .040 * q - .020 * j - .05 * (1 - q)); l = .15 * rs.uniform(.85, 1.15); H.tube([p - V(0, 0, .04), p + V(x * .25, .02, .040 * q), p + V(x * .6, .08, .035 * q - .02), p + V(x * 1.0 + rs.uniform(-.03, .03), l, -.075)], [.034, .044, .036, .008], .014, sp=5)
    for j in range(5):
        for i in range(5): x = (i - 2) * .075 + (j % 2) * .03; p = V(x, -.80 + .055 * j + abs(x) * .4, .92 - .085 * j); l = .19; H.tube([p + V(0, .03, .02), p + V(0, -.025, -.07), p + V(rs.uniform(-.03, .03), -.01, -.14), p + V(rs.uniform(-.05, .05), -.005, -l)], [.030, .044, .032, .007], .012, sp=5)
    H.rough(.0025, 40, 5); S.put(H.mesh("mane", br, T3(10800, .22, .05), weight=lambda p: .2 + .5 * (p[:, 1] < -.98))); S.up(.10); S.up(1.12)
    S.poly(block([(.16, 0), (.16, .10), (.14, .12), (.045, .155), (0, .19), (0, .93), (.03, .955), (.085, .965), (.115, .985), (.12, 1.015), (.105, 1.045), (.06, 1.06), (.02, 1.12)], .47, 1.24, mat("GRANITE", (232, 208, 198)))); S.poly(plaque); S.poly(block([(.01, 0), (.01, .03), (0, .035), (0, .092), (-.008, .10)], .37, 1.13, br)); move(S.l[0][-1:] , (0, 0, 1.12)); move(S.l[1][-1:], (0, 0, 1.12)); move(S.l[2][-1:], (0, 0, 1.12)); return S
def paw(G, c, s):
    c = L(c); G.ell(c + V(0, .01, .012), (.074, .098, .052), .025)
    for i in range(4): x = (i - 1.5) * .037; y = -.075 - (.016 if i in (1, 2) else 0); G.tube([c + V(x * .9, -.02, .030), c + V(x, y, .018), c + V(x * 1.03, y - .034, -.010)], [.024, .027, .021], .008); G.tube([c + V(x * 1.03, y - .045, .008), c + V(x * 1.05, y - .072, -.022)], [.009, .003], .003)
def plaque(lod):
    b = Build(); b.mat(mat("VERDIGRIS", (225, 240, 225))); b.box((.470, -.21, .50), (.482, .21, .76), "l"); b.box((.470, -.07, .40), (.480, .07, .455), "l"); return b.obj("plaque")

# ---- Henry Moore, Three Way Piece: Points --------------------------------------------------------------------------------------
def points():
    S = Set(); br = mat("VERDIGRIS"); G = Grid((-1.42, -1.05, -.02), (1.30, 1.05, 2.25), .0145); e, t = G.ell, G.tube
    t([(-.10, .0, 1.38), (.45, .05, 1.42)], [.60, .56], .2); e((.30, .10, 1.62), (.62, .50, .46), .25); e((.80, .16, 1.42), (.36, .42, .46), .14); e((.74, -.12, 1.00), (.34, .36, .40), .16); e((.15, .45, 1.15), (.45, .42, .50), .20)
    t([(-.10, -.02, 1.70), (-.66, -.06, 1.80), (-1.24, -.12, 1.64)], [.44, .28, .055], .18, flat=((0, 1, 0), 2.3), sp=6); t([(-.55, -.45, 1.68), (-1.10, -.42, 1.50)], [.20, .06], .16); t([(-.55, .35, 1.70), (-1.05, .25, 1.55)], [.20, .07], .16)
    for (x, y), top, r in (((-.44, -.36), (-.10, -.12, 1.10), .52), ((.70, -.42), (.52, -.10, 1.00), .52), ((.24, .64), (.18, .30, 1.00), .54)): t([top, (x, y, .05)], [r, .042], .14)
    e((-1.04, -.10, 1.00), (.62, .80, .56), .035, cut=True); e((.14, -.86, .42), (.24, .52, .52), .08, cut=True); e((-.24, .78, .38), (.30, .50, .50), .08, cut=True); e((.98, .40, .34), (.28, .46, .44), .08, cut=True); t([(.42, -.75, 1.75), (.52, -.55, 1.25), (.42, -.70, .85)], [.10, .16, .12], .14, cut=True, sp=3); t([(.36, .10, 2.16), (.60, -.30, 1.95), (.62, -.62, 1.55)], [.04, .07, .05], .16, cut=True, sp=3)
    G.box((1.42, .1, 1.30), (.40, 2, 2), 0, .10, R=rot((0, 1, 0), 9) @ rot((0, 0, 1), 24), cut=True); G.box((.75, -1.32, 1.35), (1.2, .60, 1.1), 0, .10, R=rot((1, 0, 0), -10) @ rot((0, 0, 1), 16), cut=True); G.box((-.30, 0, 2.62), (2, 2, .5), 0, .10, R=rot((0, 1, 0), -7), cut=True); G.blur(1); S.put(G.mesh("pts", br, T3(7300, .25, .06))); S.up(.90 + .03)
    def base(l):
        b = Build(); n = (48, 24, 12)[l]; b.mat(mat("LIMESTONE", (238, 230, 212))); b.lathe([(1.22, 0), (1.22, .885), (1.205, .90), (0, .90)], n); b.mat(br); b.lathe([(1.02, .90), (1.02, .925), (1.01, .93), (0, .93)], n); return b.obj("drum", 40)
    S.poly(base); return S

# ---- Kees Verkade, Tightrope Walker --------------------------------------------------------------------------------------------
def acrobat(G, J, H, m, front=(0, -1, 0)):
    torso(G, J["pel"], J["che"], J["nec"], J["shL"], J["shR"], J["hipL"], J["hipR"], front, m)
    for q in "LR": leg(G, J["hip" + q], J["kn" + q], J["an" + q], (0, -1, .1), m); foot(G, J["an" + q], J["toe" + q], H * .150, 1 if q == "L" else -1); arm(G, J["sh" + q], J["el" + q], J["wr" + q], m)
def tightrope():
    """one man on another's shoulders, stepping along a bar; lean, roughly modelled bodies"""
    S = Set(); br = mat("BRONZE", (128, 128, 128)); H = 2.12; SOFT[0] = 1.15; heads = []; hands = []
    Z = .055; lo = dict(pel=(0, .02, 1.12), che=(0, -.02, 1.52), nec=(0, .01, 1.755), shL=(.205, .0, 1.700), shR=(-.205, .0, 1.700), hipL=(.095, .02, 1.07), hipR=(-.095, .02, 1.07), knL=(.075, -.19, .60), anL=(.025, -.17, .125), toeL=(.0, -.45, .045), knR=(-.075, .04, .59), anR=(-.025, .33, .185), toeR=(.0, .10, .045), elL=(.52, -.05, 1.58), wrL=(.82, -.16, 1.52), elR=(-.52, .02, 1.60), wrR=(-.82, -.03, 1.70))
    U = 1.735; up = dict(pel=(.03, -.04, 1.09), che=(.055, -.03, 1.49), nec=(.055, .0, 1.72), shL=(.255, -.02, 1.685), shR=(-.145, .01, 1.655), hipL=(.120, -.03, 1.04), hipR=(-.065, -.03, 1.04), knL=(.185, -.14, .56), anL=(.165, .0, .125), toeL=(.175, -.27, .04), knR=(-.165, -.12, .56), anR=(-.165, .0, .125), toeR=(-.175, -.27, .04), elL=(.50, -.06, 1.93), wrL=(.72, -.10, 2.22), elR=(-.45, .02, 1.56), wrR=(-.74, -.06, 1.66))
    lo = {k: V(*v) for k, v in lo.items()}; up = {k: V(*v) + V(0, 0, U) for k, v in up.items()}; G = Grid((-.92, -.52, -.01), (.84, .52, 4.10), .0105); G.tube([(0, -.62, .03), (0, .62, .03)], .030, .004); acrobat(G, lo, H, .72); acrobat(G, up, H, .70); G.rough(.0055, 34, 3); SOFT[0] = 1.
    S.put(G.mesh("bodies", br, T3(10200, .24, .06)))
    for J, yaw, pit in ((lo, 0, -4), (up, 22, -14)):
        k = H / 7.9; hd = J["nec"] + V(0, -.075, .075); Rh = rot((0, 0, 1), yaw) @ rot((1, 0, 0), pit); g = Grid(hd + V(-.17, -.20, -.14), hd + V(.17, .24, .33), .0045); head(g, Rh, hd, k, fem=0, age=.3, eyes=1, neck=True); g.local(Rh, hd, k); g.ell((0, .09, .70), (.33, .37, .33), .02); g.world(); g.rough(.0018, 60, 4); S.put(g.mesh("hd", br, T3(1700, .2)))
        for q, sd in (("L", 1), ("R", -1)): w = J["wr" + q]; d = unit(w - J["el" + q]); M = Grid(w - .24, w + .24, .0055); hand(M, w, d + V(0, -.1, .1), (0, -.4, -1) if J is lo else (0, -1, -.2), .225, (.15, .2, .2, .25), .10, (.6, .1), sd, wrist=.115); S.put(M.mesh("h", br, T3(520, .25)))
    top = 2.0; S.up(top + .03)
    def base(l):
        b = Build(); g = mat("GRANITE", (212, 178, 168)); n = 5 if l == 0 else 1; P = [(.62 - .20 * t, .78 - .16 * t, top * t) for t in np.linspace(0, 1, n + 1)]; b.mat(g)
        R = A([[(x, -y, z), (x, y, z), (-x, y, z), (-x, -y, z)] for x, y, z in P])
        for i in range(4): b.grid(np.stack([R[:, i], R[:, (i + 1) % 4]]))
        b.ngon(R[-1]); b.mat(br); b.box((-.40, -.60, top), (.40, .60, top + .03), "d"); return b.obj("block")
    S.poly(base); return S

# ---- Jacques Lipchitz, Bellerophon Taming Pegasus -----------------------------------------------------------------------------
def bellerophon():
    """winged horse and man knotted together on a tall shaft, all bulging, simplified masses. 11.6 m to the wing tips."""
    S = Set(); br = mat("BRONZE", (104, 104, 104)); G = Grid((-3.7, -2.0, 5.0), (3.7, 2.0, 11.7), .034); e, t = G.ell, G.tube
    t([(0, 0, 4.4), (0, 0, 5.0), (.0, 0, 5.6), (.05, 0, 6.3), (.1, 0, 7.0)], [.57, .60, .70, .92, 1.0], .3, sp=3); t([(-1.0, -.1, 8.75), (.1, .05, 8.25), (1.15, .15, 7.75)], [.78, .70, .84], .3, sp=4); e((-.95, -.1, 8.55), (.70, .82, .80), .25)
    t([(-.95, -.1, 8.9), (-1.35, -.2, 9.7), (-1.55, -.35, 10.35), (-1.95, -.5, 10.72)], [.66, .54, .42, .36], .25, sp=5); t([(-1.95, -.5, 10.72), (-2.45, -.68, 10.35), (-2.95, -.85, 9.90)], [.40, .30, .21], .12, sp=3); t([(-2.05, -.55, 10.42), (-2.50, -.72, 10.05), (-2.82, -.85, 9.78)], [.26, .17, .12], .10, sp=3); e((-2.98, -.86, 9.90), (.20, .20, .18), .08); t([(-3.0, -.95, 9.78), (-2.55, -.95, 9.98)], .035, .05, cut=True)                        # neck and head
    for s in (1, -1): t([(-1.75, -.45 + s * .20, 10.95), (-1.55, -.45 + s * .30, 11.25)], [.13, .04], .06); e((-2.25, -.62 + s * .27, 10.58), .10, .04); e((-2.93, -.86 + s * .15, 9.98), (.05, .06, .05), .03, cut=True)
    for i in range(6): q = i / 5; p = V(lerp(-1.75, -.55, q), lerp(-.45, .05, q), lerp(11.0, 9.55, q)); t([p + V(-.12, 0, -.15), p + V(.32, .02, .12), p + V(.62, .10, -.18)], [.16, .20, .07], .06, sp=4, flat=((0, 1, 0), 1.5))                                                      # mane
    LEG = [([(-1.25, -.50, 8.35), (-2.35, -.85, 8.95), (-2.75, -.95, 8.00), (-3.05, -1.0, 7.62)], [.46, .27, .19, .21]), ([(-1.15, .50, 8.25), (-2.20, .75, 7.95), (-2.10, .80, 7.02), (-2.45, .85, 6.72)], [.46, .27, .19, .21]), ([(1.10, -.45, 7.70), (1.95, -.80, 7.25), (1.60, -.85, 6.35), (1.95, -.90, 5.75), (2.15, -.95, 5.52)], [.60, .36, .20, .17, .21]), ([(1.20, .55, 7.80), (2.25, .75, 7.85), (2.45, .75, 6.95), (3.00, .80, 6.62), (3.22, .82, 6.40)], [.60, .36, .20, .17, .21])]
    for P, r in LEG: t(P, r, .12, sp=5); P = L(P); d = unit(P[-1] - P[-2]); t([P[-1], P[-1] + d * .20], [.20, .27], .04); [e(P[i], r[i] * 1.12, .10) for i in range(1, len(P) - 1)]
    t([(1.75, .2, 8.15), (2.35, .2, 8.95), (3.05, .15, 8.85), (3.30, .1, 8.05), (3.05, .1, 7.55)], [.20, .28, .30, .22, .07], .10, sp=5); t([(1.80, .1, 8.05), (2.45, -.05, 8.55), (2.95, -.1, 8.25), (2.95, -.1, 7.75)], [.16, .22, .20, .06], .10, sp=5)
    for s, y0, spread in ((-1, -.55, 0), (1, .55, .12)):                                                                                                                                      # wings: fans of thick curved feathers
        root = V(-.15, y0, 8.85); t([root, root + V(.35, s * .35, .75), root + V(.25, s * .55, 1.45)], [.42, .36, .24], .15, sp=4)
        for i in range(6): a = math.radians(98 - 19 * i - 60 * spread); l = (2.35, 2.55, 2.55, 2.40, 2.10, 1.70)[i]; d = V(math.cos(a), 0, math.sin(a)); n = V(math.sin(a), 0, -math.cos(a)); r0 = root + V(.12, s * .30, .35); t([r0 + d * .3, r0 + d * l * .55 + n * -.16 + V(0, s * .42, 0), r0 + d * l + n * .16 + V(0, s * .62, 0)], [.20, .235, .085], .045, sp=5, flat=(n, 1.45))
    # the man, braced on the shaft with both arms round the neck
    J = {k: V(*v) for k, v in dict(pel=(.25, -1.05, 6.95), che=(-.05, -1.18, 7.75), nec=(-.12, -1.22, 8.25), shL=(.40, -1.12, 8.10), shR=(-.55, -1.18, 8.12), hipL=(.45, -1.0, 6.85), hipR=(.05, -1.0, 6.85), knL=(.85, -1.45, 6.10), knR=(-.45, -1.45, 6.15), anL=(.45, -.80, 5.45), anR=(-.45, -.80, 5.40)).items()}
    SOFT[0] = .8; torso(G, J["pel"], J["che"], J["nec"], J["shL"], J["shR"], J["hipL"], J["hipR"], (0, -1, 0), 1.3); [leg(G, J["hip" + q], J["kn" + q], J["an" + q], (0, -1, .2), 1.35) for q in "LR"]; [t([J["an" + q], J["an" + q] + V(0, -.38, -.10)], [.15, .11], .08) for q in "LR"]
    arm(G, J["shR"], V(-1.15, -1.35, 8.75), V(-1.35, -.85, 9.45), 1.4); arm(G, J["shL"], V(.55, -1.35, 8.95), V(-.45, -.95, 9.35), 1.4); e((-1.38, -.72, 9.55), .19, .08); e((-.60, -.85, 9.42), .19, .08); SOFT[0] = 1.; e((-.20, -1.38, 8.62), (.24, .29, .32), .06); e((-.22, -1.62, 8.54), (.12, .10, .15), .06); t([(-.12, -1.22, 8.2), (-.18, -1.33, 8.5)], [.20, .18], .08)
    for P, r in [([(-1.95, -.75, 9.35), (-1.45, -.95, 9.30), (-.85, -.80, 9.10), (-.55, -.20, 9.15), (-.75, .45, 9.35), (-1.40, .40, 9.55), (-1.95, -.10, 9.50), (-1.95, -.75, 9.35)], .075), ([(-.95, -.95, 9.2), (.35, -1.35, 8.35), (1.25, -1.10, 7.55), (1.10, -.85, 6.55), (.2, -.95, 6.0)], .070), ([(-1.55, -.95, 9.1), (-1.35, -1.25, 7.9), (-.85, -1.10, 6.9), (-.70, -.75, 5.9)], .065)]: t(P, r, .02, sp=8)                                                        # ropes
    G.rough(.022, 5.5, 9); S.put(G.mesh("mass", br, T3(27500, .24, .05)))
    def shaft(l):
        b = Build(); b.mat(br); n = (28, 16, 10)[l]; b.lathe([(.82, 0), (.82, .12), (.70, .20), (.56, .45), (.50, 1.2), (.50, 3.4), (.56, 4.6), (.625, 4.98), (.635, 5.03), (.58, 5.08)], n, mod=lambda a, r, z: r * (1 + .03 * np.sin(a * 3 + z * 1.4) + .02 * np.sin(a * 5 - z * 2.3))); return b.obj("shaft", 50)
    S.poly(shaft); return S

# ---- Charles Keck, Letters and Science (116th Street gate) -------------------------------------------------------------------
STONE = (238, 234, 226)
def keck(who):
    """draped granite figure 2.7 m tall standing on the origin: a woman reading from an open book, or a bearded man with a globe"""
    S = Set(); st = mat("GRANITE", STONE); let = who == "letters"; k = .355; hd = V(0, -.055, 2.335); w = 0 if let else .018; G = Grid((-.60, -.60, -.005), (.62, .44, 2.36), .0072)
    kn = V(-.13, -.21, .80); an = V(-.16, -.07, .14); hp = V(-.12, .0, 1.38)
    robe = [(-.01, .0, .02, .335, .275), (.45, .0, .01, .290, .235), (1.00, .0, .01, .275, .215), (1.42, .0, .0, .262 + w, .200), (1.78, .0, .0, .200 + 2 * w, .158 + w), (2.02, .0, -.005, .240 + w, .175), (2.17, .0, .02, .215 + w, .125), (2.27, .0, .035, .125, .095), (2.33, .0, .04, .095, .085)]
    pl = pleats(23, lambda z: np.interp(z, [0, .7, 1.3, 1.75, 1.95, 2.2], [.062, .046, .026, .012, .018, .006]), 3 if let else 6, .25, .62); bend = lambda th, z: pl(th, z) * (1 - .75 * np.exp(-((th + .55) / .42) ** 2) * np.clip((1.45 - z) / .3, 0, 1) * np.clip((z - .25) / .3, 0, 1))
    cloth(G, robe, bend, None, None, lambda th: .02 * np.sin(th * 7)); G.tube([hp, kn, an + V(0, 0, .12)], [.150, .115, .085], .10); folds(G, [([(-.20, 1.30), (-.12, 1.05), (-.02, .85)],), ([(-.25, 1.10), (-.17, .90), (-.06, .72)],), ([(-.16, .72), (-.10, .45), (-.09, .15)],), ([(-.22, .75), (-.22, .45), (-.21, .12)],)], .020, .030)
    foot(G, (-.165, -.10, .13), (-.21, -.44, .035), .37, -1); foot(G, (.15, .0, .13), (.20, -.33, .035), .37, 1)
    if let:                                                                                                                       # high belt, bloused bodice
        for s in (1, -1): G.ell((s * .105, -.120, 1.985), (.092, .088, .088), .07)
        G.tube([(0, -.165, 1.80), (.20, -.02, 1.80), (0, .165, 1.80), (-.20, -.02, 1.80), (0, -.165, 1.80)], .016, .008, sp=6); folds(G, [([(x * 1.3, 2.12), (x, 1.97), (x * .7, 1.83)], .7) for x in (-.16, -.11, -.05, .0, .05, .11, .16)] + [([(-.13, 2.20), (-.05, 2.11), (0, 2.085), (.05, 2.11), (.13, 2.20)],), ([(-.12, 2.15), (0, 2.03), (.12, 2.15)], .8)], .012, .018)
    else: folds(G, [([(-.17 + .02 * i, 2.20 - .03 * i), (-.04, 2.02 - .07 * i), (.10, 1.98 - .06 * i), (.18, 2.04 - .05 * i)], .9) for i in range(4)] + [([(x, 1.80), (x * .9, 1.62), (x * 1.1, 1.45)], .7) for x in (-.18, -.1, .1, .18)], .014, .022)
    # mantle wrapped round the hips and thrown over the left arm
    man = [(.40, .0, .015, .335, .275), (.80, .0, .01, .322, .262), (1.20, .0, .005, .315, .250), (1.50, .0, .0, .295 + w, .232), (1.72, .0, .0, .255 + 2 * w, .205 + w)]
    pm = pleats(13, lambda z: np.interp(z, [.4, 1.1, 1.5, 1.72], [.044, .038, .030, .016]), 12, .3, .62, 1.6); cloth(G, man, lambda th, z: pm(th - 1.2 * (z - 1.), z), None, .040, lambda th: .26 + .22 * np.sin(th + .3) + .03 * np.sin(th * 5)); folds(G, [([(-.30, 1.42 + .05 * i), (-.12, 1.50 + .055 * i), (.08, 1.60 + .045 * i), (.24, 1.70 + .02 * i)], 1.1) for i in range(4)], .024, .030)
    shR, shL = V(-.245 - w, .03, 2.145), V(.245 + w, .03, 2.145)
    if let: elR, wrR, elL, wrL = V(-.375, -.06, 1.715), V(-.125, -.355, 1.800), V(.375, -.03, 1.700), V(.150, -.335, 1.610)
    else: elR, wrR, elL, wrL = V(-.415, -.10, 1.745), V(-.130, -.385, 1.900), V(.410, -.01, 1.710), V(.170, -.300, 1.590)
    for sh, el, wr, sd in ((shR, elR, wrR, 31), (shL, elL, wrL, 41)):
        inn = (sh + wr) / 2 - el; s = np.sign(sh[0]); G.tube([sh - V(s * .05, 0, -.01), sh], [.09, .098], .05); wrap(G, sh, el, (.100, .108, .118), .034, 3.6, inn, (.5, 1.2), sd, .03)
        if let: arm(G, sh, el, wr, .55, inner=(0, -.4, 1)); wrap(G, el, lerp(el, wr, .16), (.112, .118), .026, 2, inn, (1, 1), sd + 1, .02)
        else: wrap(G, el, lerp(el, wr, .82), (.112, .105, .118), .030, 4, inn, (1.2, .8), sd + 1, .03); G.tube([lerp(el, wr, .75), wr], [.058, .046], .006)
        for i in range(5): t = i / 4; p = lerp(el, lerp(el, wr, .5), t); G.tube([p + V(0, 0, -.06), p + V(s * .01, .015, -.20), p + V(s * .02, .03, -.34 - .10 * math.sin(t * PI))], [.040, .038, .022], .030, sp=4)                      # sleeve hanging from the forearm
    fall = [(.62, .36, -.03, .115, .165), (1.05, .355, -.06, .105, .150), (1.45, .34, -.10, .100, .135), (1.70, .33, -.10, .100, .115)]; pf = pleats(11, lambda z: np.interp(z, [.62, 1.3, 1.7], [.050, .038, .018]), 5, .4, .62); cloth(G, fall, pf, None, None, lambda th: .07 * np.sin(th + .6) + .03 * np.sin(th * 4), k=.02)
    G.tube([shL + V(-.10, -.08, .06), shL + V(-.02, .02, .10), shL + V(-.04, .14, .02), V(.20, .19, 1.75)], [.05, .065, .060, .02], .08, sp=4)
    S.put(G.mesh("robe", st, T3(9000 if let else 8800, .24, .06), weight=lambda p: .25 + .25 * (p[:, 2] > 1.4)))
    Rh = rot((0, 0, 1), -8 if let else 9) @ rot((1, 0, 0), 11 if let else 7); H = Grid(hd + V(-.215, -.26, -.24 if not let else -.15), hd + V(.215, .31, .45), .0040); head(H, Rh, hd, k, fem=1. if let else 0, age=0 if let else .55, eyes=1, es=1.12, ears=not let, neck=False, bl=.012); H.tube([V(0, .045, 2.26), Rh @ (V(0, .11, .30) * k) + hd], [.078, .066] if let else [.086, .074], .05); H.local(Rh, hd, k); T = H.tube
    H.ell((0, .10, .70), (.335, .365, .335), .03); rs = np.random.RandomState(6)
    if let:
        for s in (1, -1):
            for P, r in [([(.01, -.300, .885), (.15, -.285, .815), (.285, -.190, .660), (.340, -.05, .50), (.28, .16, .38)], [.03, .055, .065, .065, .05]), ([(.01, -.23, .985), (.19, -.19, .92), (.35, -.06, .74), (.385, .08, .56), (.26, .28, .42)], [.035, .068, .08, .075, .05]), ([(.01, -.10, 1.05), (.22, -.04, .98), (.39, .10, .78), (.35, .24, .60), (.16, .38, .48)], [.04, .07, .085, .075, .05])]:
                lock(H, [(s * x, y, z) for x, y, z in P], r, (0, .08, .62), 3, .014, .010, 5)
        H.ell((0, .45, .50), (.14, .13, .13), .03); T([(-.36, .02, .74), (-.24, -.16, .97), (0, -.245, 1.075), (.24, -.16, .97), (.36, .02, .74)], [.018, .026, .034, .026, .018], .010, sp=5)
    else:
        for i in range(90):                                                                                                       # hair and full beard in short curved locks
            a = rs.uniform(-PI, PI); e = rs.uniform(-.35, 1.4); d = V(math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)); p = L((0, .10, .68)) + d * L((.335, .375, .345))
            if p[1] < -.08 and p[2] < .86 - .3 * abs(p[0]) or (p[1] < .08 and p[2] < .58): continue
            t = unit(V(d[0] * .3 + rs.uniform(-.3, .3), .9 * d[2] + .1, -1.0 + .8 * d[2])); T([p - t * .08, p + d * .025, p + t * .10], [.02, .042, .012], .014, sp=4)
        H.ell((0, -.24, .07), (.165, .13, .15), .06)
        for j in range(5):
            for i in range(7): x = (i - 3) * .062 + (j % 2) * .03; q = abs(x) / .2; z = .185 - .075 * j + .16 * q * q; y = -.350 + .16 * q * q + .015 * j; T([(x, y + .03, z + .03), (x * 1.04, y - .012, z - .03), (x * 1.0 + rs.uniform(-.03, .03), y + .01, z - .13)], [.024, .036, .010], .012, sp=4)
        for s in (1, -1): T([(s * .012, -.400, .262), (s * .07, -.372, .235), (s * .13, -.310, .175)], [.022, .030, .012], .012, sp=4); T([(s * .235, -.05, .48), (s * .215, -.10, .32), (s * .16, -.20, .18)], [.03, .05, .06], .03, sp=4)
    H.world(); S.put(H.mesh("head", st, T3(3700, .2), weight=lambda p: .2 + .5 * (p[:, 1] < hd[1] - .02)))
    if let: HD = [(wrR, (.62, -.30, -.15), (.1, .2, -1), -1, (.15, .2, .25, .3)), (wrL, (-.55, -.55, .30), (-.1, .35, .9), 1, (.3, .3, .35, .35))]
    else: HD = [(wrR, (.80, -.05, .15), (.45, -.10, -.85), -1, (.35, .4, .45, .5)), (wrL, (-.40, -.72, .10), (-.15, .2, .95), 1, (.45, .45, .5, .5))]
    for wr, d, p, sd, cu in HD: M = Grid(wr - .29, wr + .29, .0050); hand(M, wr, d, p, .262, cu, .04, (.4, .3), sd, wrist=.112, fat=1.02); S.put(M.mesh("hand", st, T3(900)))
    S.poly(book if let else globe); return S
def book(lod):
    """open book lying across the left hand, tilted towards the reader"""
    b = Build(); b.mat(mat("GRANITE", STONE)); b.at(rot((0, 0, 1), -6) @ rot((1, 0, 0), 38), (.02, -.455, 1.735)); n = (7, 4, 2)[lod]
    for s in (1, -1):
        u = np.linspace(0, 1, n); top = np.stack([s * .285 * u, .052 * np.sin(PI * np.clip(u * 1.05, 0, 1)) ** .7 * (1 - .45 * u) + .012], 1); P = np.stack([np.stack([top[:, 0], np.full(n, y), top[:, 1]], 1) for y in (-.19, .19)], 1); b.grid(P, flip=s < 0)
        for y, f in ((-.19, s < 0), (.19, s > 0)): lo = np.stack([top[:, 0], np.full(n, y), np.full(n, -.022)], 1); hi = np.stack([top[:, 0], np.full(n, y), top[:, 1]], 1); b.grid(np.stack([lo, hi], 1), flip=f)
        e = top[-1]; q = [(e[0], -.19, -.022), (e[0], .19, -.022), (e[0], .19, e[1]), (e[0], -.19, e[1])]; b.ngon(q, flip=s < 0); b.box((min(0, s * .305), -.205, -.040), (max(0, s * .305), .205, -.020))
    return b.obj("book", 30)
def globe(lod):
    b = Build(); b.mat(mat("GRANITE", STONE)); c = V(.085, -.435, 1.810); r = .185; n = (28, 16, 10)[lod]; b.at(rot((0, 1, 0), 23) @ rot((1, 0, 0), -12), c); b.ball((0, 0, 0), r, n, n // 2)
    if lod < 2:
        for a in range(3): t = np.linspace(0, 2 * PI, n + 1); u = V(math.cos(a * PI / 3), math.sin(a * PI / 3), 0); b.tube(np.stack([u * math.cos(q) * r + V(0, 0, 1) * math.sin(q) * r for q in t]), .0055, 4, caps=False)
        for z, w in ((0, .012), (.085, .005), (-.085, .005)): q = math.sqrt(r * r - z * z); t = np.linspace(0, 2 * PI, n + 1); b.tube(np.stack([q * np.cos(t), q * np.sin(t), np.full(n + 1, z)], 1), w, 4, caps=False)
    return b.obj("globe", 40)

M_ = {"hamilton": (lambda: statue_on_block("hamilton"), (26, 80, 1e9)), "jefferson": (lambda: statue_on_block("jefferson"), (26, 80, 1e9)), "thinker": (thinker, (24, 75, 1e9)), "scholars_lion": (lion, (24, 75, 1e9)), "three_way_points": (points, (22, 70, 1e9)), "tightrope_walker": (tightrope, (30, 90, 1e9)), "bellerophon": (bellerophon, (50, 140, 1e9)), "keck_letters": (lambda: keck("letters"), (26, 80, 1e9)), "keck_science": (lambda: keck("science"), (26, 80, 1e9))}
SHOT = {"keck_letters": 0, "keck_science": 0, "three_way_points": 0, "bellerophon": .3, "tightrope_walker": .28, "scholars_lion": .35}
if __name__ == "__main__":
    want, shot = args()
    for name, (f, dist) in M_.items():
        if want and name not in want: continue
        reset(); S = f(); ship(name, S.l, dist=dist, ao=.8)
        if shot:
            for m in bpy.data.materials:
                if m.name.startswith(("BRONZE", "VERD", "GRANITE")) and not (m.name.startswith("GRANITE") and not name.startswith("keck")): q = m.node_tree.nodes["Principled BSDF"].inputs; q["Base Color"].default_value = (.20, .19, .18, 1); q["Metallic"].default_value = 0; q["Roughness"].default_value = .4
            for l in S.l[1:]:
                for o in l: o.hide_render = True
            P = np.concatenate([A([v.co for v in o.data.vertices]) for o in S.l[0]]); lo, hi = P.min(0), P.max(0); z0 = SHOT.get(name, .45); c = V((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lerp(lo[2], hi[2], (1 + z0) / 2)); r = max((hi[2] - lo[2]) * (1 - z0) / 2 * 1.12, (hi[0] - lo[0]) / 2 * 1.35, (hi[1] - lo[1]) / 2 * 1.35); D = 5.2 * r
            for i, (x, y) in enumerate(([(0, -1), (1, -.15), (.75, -.66), (-.8, .6)] if name == 'scholars_lion' else [(0, -1), (-.75, -.66), (.85, -.5), (.35, .94)])): preview(f"{shot}/{name}_{i}.png", S.l[0], cam=tuple(c + V(x * D, y * D, -.05 * D)), look=tuple(c), res=(470, 620), samples=16, lens=90)
