"""Bronze and granite figures:  blender -b --python tools/blender/statues.py -- assets/models [names] [--shot DIR]
Anatomy comes from figurelib; every figure is laid out in metres with its feet at z = 0 and set on its pedestal at the end."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clothlib import *
import mathutils
DARK = (150, 150, 150)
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
    S = Set(); br = mat("BRONZE", DARK); k = .335; ham = who == "hamilton"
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
    hem = .80 if ham else .84; sc = (1.0, 1.0) if ham else (1.03, 1.05)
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
    if ham:                                                                                                                                                                                # cloak thrown back over the left shoulder
        cl = [(.70, .10, .20, .40, .135), (1.10, .10, .19, .36, .125), (1.60, .08, .16, .29, .100), (1.95, .06, .12, .27, .095), (2.12, .05, .07, .235, .10), (2.19, .03, .06, .15, .10)]; pc = pleats(16, lambda z: np.interp(z, [.7, 1.5, 2.1], [.052, .036, .012]), 7, .4, .7); cloth(G, cl, pc, lambda z: (np.full_like(z, .95), np.full_like(z, 3.6)), None, lambda th: .03 * np.sin(th * 4), sym=False)
        for i in range(5): t = i / 4; G.tube([V(.10 + .17 * t, -.105 + .06 * t, 2.12 - .03 * t), V(.17 + .13 * t, .02 + .03 * t, 2.185 - .025 * t), V(.16 + .15 * t, .15 + .02 * t, 2.13 - .03 * t)], [.012, .024, .020], .014, sp=4)
    else:                                                                                                                                                                                  # long cloak gathered over the left arm
        cl = [(.36, .46, .05, .185, .235), (.75, .44, .03, .165, .215), (1.20, .40, -.01, .135, .185), (1.55, .37, -.05, .125, .180), (1.80, .33, -.05, .150, .190), (1.93, .30, -.03, .130, .165), (2.05, .27, .02, .10, .12)]; pc = pleats(13, lambda z: np.interp(z, [.36, 1.2, 1.7, 2.0], [.060, .050, .034, .012]), 4, .5, .62, .4); cloth(G, cl, pc, None, None, lambda th: .05 * np.sin(th + 1.) + .03 * np.sin(th * 3), k=.012)
        for i in range(6): t = i / 5; G.tube([V(.12 + .10 * t, -.31 + .02 * t, 1.88 - .05 * t), V(.30 + .10 * t, -.27 + .05 * t, 1.84 - .06 * t), V(.44 + .05 * t, -.12 + .10 * t, 1.93 - .10 * t), V(.36, .10 + .08 * t, 2.08 - .10 * t)], [.014, .030, .032, .018], .012, sp=4)
        for i in range(4): t = i / 3; G.tube([V(.17 + .06 * t, -.33 + .02 * t, 1.78), V(.24 + .10 * t, -.31 + .05 * t, 1.45), V(.30 + .14 * t, -.26 + .06 * t, .95), V(.34 + .16 * t, -.22 + .05 * t, .46)], [.018, .030, .034, .024], .020, sp=4)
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
def statue_on_block(who):
    S = gentleman(who); top = 2.20; br = mat("BRONZE", DARK); g = mat("LIMESTONE", (246, 240, 230)) if False else mat("GRANITE", (236, 228, 214)); S.poly(block([(0, 0), (0, .10), (-.03, .115), (-.03, .13)] if who == "hamilton" else [(.02, 0), (.02, .05), (0, .055), (0, .10), (-.03, .105), (-.03, .13)], .56, .50, br)); S.up(0); move([o for l in S.l for o in l if not o.name.startswith("ped")], (0, 0, .108)); S.up(top)
    S.poly(block([(.27, 0), (.27, .24), (.255, .255), (.20, .26), (.20, .36), (.14, .40), (.12, .43), (.085, .46), (.06, .48), (.0, 1.78), (.01, 1.80), (.035, 1.82), (.045, 1.86), (.14, 1.93), (.15, 1.95), (.15, 2.04), (.13, 2.06), (.03, 2.17), (.0, 2.20)], .60, .56, g, ({"hamilton": "HAMILTON", "jefferson": "\u00b7JEFFERSON\u00b7"}[who], 1.18, .66, .085, -.56 - .06 * (1.78 - 1.18) / 1.30 + .0)))
    return S

# ---- The Thinker ---------------------------------------------------------------------------------------------------------------
def thinker():
    """seated on a rock, right elbow on the left thigh, chin on the back of the hand. 1.9 m from toes to crown."""
    S = Set(); br = mat("BRONZE", (128, 138, 130)); s = 1.32; G = Grid((-.68, -.86, -.02), (.68, .70, 1.66), .0068)
    J = dict(pel=(0, .22, .80), che=(.015, -.13, 1.235), nec=(.02, -.255, 1.44), shL=(.32, -.13, 1.345), shR=(-.275, -.27, 1.30), hipL=(.155, .16, .76), hipR=(-.155, .16, .76), knL=(.24, -.44, .82), knR=(-.23, -.40, .74), anL=(.20, -.34, .20), anR=(-.20, -.10, .17), elR=(.17, -.475, .955), wrR=(.055, -.545, 1.275), elL=(.42, -.30, .985), wrL=(.30, -.60, .86)); J = {k: V(*v) for k, v in J.items()}
    # rock with a cloth over it
    rs = np.random.RandomState(4); G.ell((0, .30, .34), (.40, .32, .36), .05); G.box((0, .26, .30), (.36, .28, .32), .06, .06, R=rot((0, 0, 1), 12)); G.ell((0, -.18, .02), (.50, .52, .13), .05); G.ell((.02, .34, .60), (.30, .24, .10), .05)
    for i in range(14): a = rs.uniform(0, 2 * PI); G.ell((.36 * math.cos(a), .28 + .28 * math.sin(a), rs.uniform(.05, .52)), rs.uniform(.08, .16, 3), .02, R=rot(rs.randn(3), rs.uniform(0, 90)))
    for i in range(12): a = rs.uniform(0, 2 * PI); G.ell((.42 * math.cos(a), -.16 + .46 * math.sin(a), rs.uniform(.0, .08)), (rs.uniform(.08, .15), rs.uniform(.08, .15), .05), .02)
    torso(G, J["pel"], J["che"], J["nec"], J["shL"], J["shR"], J["hipL"], J["hipR"], (0, -.88, -.47), 1.15)
    leg(G, J["hipL"], J["knL"], J["anL"], (0, -.35, 1), 1.15); leg(G, J["hipR"], J["knR"], J["anR"], (0, -.4, 1), 1.15)
    foot(G, J["anL"], (.23, -.70, .055), .37, 1); foot(G, J["anR"], (-.25, -.42, .045), .37, -1)
    arm(G, J["shR"], J["elR"], J["wrR"], 1.2, inner=(-.4, -.3, .8)); arm(G, J["shL"], J["elL"], J["wrL"], 1.2, inner=(-.3, -.6, .6))
    G.tube([J["nec"], V(.03, -.37, 1.52)], [.105, .10], .07)
    S.put(G.mesh("bod", br, T3(19000), weight=lambda p: .15 + .35 * (p[:, 2] > .55)))
    hd = V(.045, -.600, 1.365); Rh = rot((0, 0, 1), 8) @ rot((1, 0, 0), 34); k = .325; H = Grid(hd + V(-.23, -.24, -.10), hd + V(.23, .42, .42), .0036); head(H, Rh, hd, k, fem=0, age=.7, eyes=1, es=1., bl=.02, neck=False); H.local(Rh, hd, k); H.ell((0, .08, .70), (.325, .38, .325), .02); H.tube([(0, .12, .34), (0, .22, .05)], [.19, .22], .08)
    rs = np.random.RandomState(7)
    for i in range(120):                                                                                                          # short thick curls
        a = rs.uniform(-PI, PI); e = rs.uniform(-.1, 1.3); d = V(math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)); p = L((0, .08, .66)) + d * L((.325, .39, .355))
        if p[1] < -.12 and p[2] < .84 - .1 * abs(p[0]): continue
        t = unit(np.cross(d, rs.randn(3))); H.tube([p - t * .05, p + d * .035, p + t * .05], [.02, .042, .02], .012, sp=3)
    H.world(); S.put(H.mesh("head", br, T3(5200, .2), weight=lambda p: .2 + .4 * (p[:, 1] < hd[1] + .02)))
    M = Grid(J["wrR"] - .30, J["wrR"] + .30, .0045); hand(M, J["wrR"], (.02, -.30, .55), (-.05, .85, .50), .265, (1.0, 1.05, 1.1, 1.1), .02, (.2, .6), -1, fat=1.15); S.put(M.mesh("hR", br, T3(2300))); M = Grid(J["wrL"] - .30, J["wrL"] + .30, .0045); hand(M, J["wrL"], (-.50, -.62, -.32), (-.05, .30, -.90), .265, (.35, .4, .45, .5), .04, (.3, .2), 1, fat=1.15); S.put(M.mesh("hL", br, T3(2300)))
    S.up(1.30); S.poly(block([(.10, 0), (.10, .16), (.08, .18), (.0, .19), (0, 1.285), (-.015, 1.30)], .66, .80, mat("GRANITE", (232, 226, 218)))); return S

M_ = {"hamilton": (lambda: statue_on_block("hamilton"), (26, 80, 1e9)), "jefferson": (lambda: statue_on_block("jefferson"), (26, 80, 1e9)), "thinker": (thinker, (24, 75, 1e9))}
SHOT = {}
if __name__ == "__main__":
    want, shot = args()
    for name, (f, dist) in M_.items():
        if want and name not in want: continue
        reset(); S = f(); ship(name, S.l, dist=dist, ao=.8)
        if shot:
            for m in bpy.data.materials:
                if m.name.startswith(("BRONZE", "VERD")): q = m.node_tree.nodes["Principled BSDF"].inputs; q["Base Color"].default_value = (.20, .19, .18, 1); q["Metallic"].default_value = 0; q["Roughness"].default_value = .4
            for l in S.l[1:]:
                for o in l: o.hide_render = True
            P = np.concatenate([A([v.co for v in o.data.vertices]) for o in S.l[0]]); lo, hi = P.min(0), P.max(0); z0 = SHOT.get(name, .45); c = V((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lerp(lo[2], hi[2], (1 + z0) / 2)); r = max((hi[2] - lo[2]) * (1 - z0) / 2 * 1.12, (hi[0] - lo[0]) / 2 * 1.1); D = 5.2 * r
            for i, (x, y) in enumerate([(0, -1), (-.75, -.66), (.85, -.5), (.35, .94)]): preview(f"{shot}/{name}_{i}.png", S.l[0], cam=tuple(c + V(x * D, y * D, -.05 * D)), look=tuple(c), res=(470, 620), samples=16, lens=90)
