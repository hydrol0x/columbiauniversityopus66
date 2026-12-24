"""Figures along Riverside Drive:  blender -b --python tools/blender/river_statues.py -- assets/models [names]
rp_tilden: Samuel J. Tilden (William Ordway Partridge, 1926), long frock coat, a hand on the book of the law. rp_kossuth: Lajos Kossuth (Janos Horvay, 1928) in a braided coat under a cloak, one arm held out over
rp_kpair: the old regime and the new republic, two men clasping hands at the foot of his pedestal. rp_stele: two draped women lifting a lamp between them, the carving on the stele of the Woman's Health Protective
Association (Bruno Louis Zimm, 1910). Modelled free hand from written descriptions; feet at z = 0, facing -y."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import park_statues as ps, gents
from park_statues import *
def civil(S, right, left, hr, hl, cloak=False, beard=False, age=.8, turn=0, op1=.62, long=.30, seed=1):
    """a man in a long coat; right, left: shoulder, elbow, wrist; hr, hl: how the hands lie"""
    G = Grid((-.95, -.75, -.01), (.95, .60, 2.62), .0078)
    for s, hp, kn, an, toe in ((-1, (-.115, .01, 1.30), (-.125, -.10, .74), (-.135, -.08, .13), (-.20, -.46, .035)), (1, (.115, .01, 1.30), (.135, -.05, .74), (.150, .02, .13), (.24, -.34, .035))):
        hp, kn, an = V(*hp), V(*kn), V(*an); wrap(G, hp, kn, (.150, .128, .112), .006, 3, (0, -1, 0), (.4, 1.), 3 + s + seed, .03); wrap(G, kn, an - V(0, 0, .03), (.112, .106, .112), .010, 3.2, (0, -1, 0), (.8, 1.2), 5 + s + seed, .03); shoe(G, an - V(0, 0, .02), V(*toe), .40, s, buckle=False)
    cloth(G, [(1.10, 0, .01, .255, .200), (1.36, 0, .0, .262, .212), (1.58, 0, -.005, .248, .200), (1.80, 0, -.012, .250, .190), (1.99, 0, .005, .232, .150), (2.09, 0, .03, .155, .105), (2.20, 0, .04, .09, .085)], lambda th, z: .006 * np.sin(z * 30 + 1.5 * np.cos(th * 2)) * np.exp(-((z - 1.45) / .16) ** 2))
    op = lambda z: np.interp(z, [.5, 1.0, 1.5, 1.8, 2.0, 2.1], [op1 + .3, op1 + .15, op1, .42, .36, .55]); pl = pleats(11, lambda z: np.interp(z, [.45, 1.1, 1.5, 1.8, 2.1], [.046, .030, .012, .006, .003]), 7 + seed, .30, .8)
    coat = [(long, 0, .040, .375, .300), (.85, 0, .035, .345, .275), (1.25, 0, .020, .300, .235), (1.50, 0, .008, .272, .212), (1.82, 0, .0, .290, .208), (1.99, 0, .012, .282, .176), (2.09, 0, .03, .220, .134), (2.17, 0, .045, .135, .108)]
    cloth(G, coat, lambda th, z: pl(th, z) * (.35 + .65 * np.clip((np.abs(th) - op(z)) / .5, 0, 1)), lambda z: (op(z), np.full_like(z, 9.)), .032, gents.rag(5 + seed, .010, 4)); edge(G, coat, lambda z: float(op(z)) + .02, long + .03, 1.95, .009, 24, .001)
    cloth(G, [(z, x, y, a + .020, b + .022) for z, x, y, a, b in coat if z > 1.4], lambda th, z: .012 * np.clip((np.abs(th) - op(z)) / .5, 0, 1), lambda z: (op(z) - .04, op(z) + np.interp(z, [1.5, 1.7, 1.9, 2.05], [.04, .30, .48, .42])), .028, k=.004)
    if cloak:      # a heavy cloak thrown back from the shoulders, falling to the ground behind
        q = pleats(13, lambda z: np.interp(z, [.05, 1.0, 1.7, 2.1], [.085, .060, .026, .008]), 21 + seed, .30, .8); cloth(G, [(.04, 0, .16, .52, .36), (.8, 0, .12, .47, .32), (1.4, 0, .07, .41, .27), (1.85, 0, .035, .355, .235), (2.04, 0, .03, .290, .185), (2.14, 0, .04, .170, .135)], q, lambda z: (np.interp(z, [.05, 1.0, 1.8, 2.1], [1.55, 1.50, 1.25, .75]), np.full_like(z, 9.)), .045, gents.rag(9, .02, 3))
    G.tube([(-.14, -.06, 2.05), (-.155, .035, 2.14), (-.10, .125, 2.19), (0, .155, 2.20), (.10, .125, 2.19), (.155, .035, 2.14), (.14, -.06, 2.05)], [.022, .036, .042, .044, .042, .036, .022], .012, sp=4, flat=((0, 0, 1), 1.9)); G.tube([(0, .035, 2.10), (0, .0, 2.22)], [.105, .095], .012); G.box((0, -.115, 2.10), (.075, .012, .028), .008, .006)
    for i in range(6): h, ok = G.hit(V(.0, -1, 1.30 + i * .11), (0, 1, 0)); G.ell(h[0], (.012, .008, .012), .002)
    if cloak:      # frogs across the breast of the Hungarian coat
        for i in range(6): z = 1.42 + i * .095; G.tube([(-.17, -.155, z), (-.06, -.222, z - .012), (.06, -.222, z - .012), (.17, -.155, z)], .010, .004)
    for (sh, el, wr), k in ((right, 11), (left, 21)): G.tube([V(*sh) + V(-.05 * np.sign(sh[0]), 0, .018), V(*sh), lerp(V(*sh), V(*el), .2)], [.09, .104, .10], .06); sleeve(G, sh, el, wr, r=(.112, .108, .104, .094, .086), amp=.010, seed=k + seed, end=.94)
    hd = V(.0, -.050, 2.240); H = Grid(hd + V(-.23, -.29, -.24), hd + V(.23, .30, .42), .0048); R = rot((0, 0, 1), turn) @ rot((1, 0, 0), -2); head(H, R, hd, .345, fem=0, age=age, eyes=2, es=1.05, neck=False, deep=.012); H.local(R, hd, .345); H.tube([(0, .10, .34), (0, .13, -.12)], [.185, .20], .08); H.ell((0, .10, .69), (.300, .345, .305), .05)
    for s in (1, -1):
        for i, P in enumerate([[(.10, -.28, .93), (.24, -.12, .97), (.31, .10, .84), (.24, .32, .56)], [(.23, -.23, .80), (.32, -.06, .80), (.35, .12, .64), (.20, .36, .42)], [(.28, -.10, .62), (.345, .02, .60), (.33, .20, .44), (.14, .38, .28)]]): lock(H, [(s * a, b, c) for a, b, c in P], [.045, .060, .056, .030], (0, .10, .60), n=4, k=.030, groove=.006, seed=i + seed + (7 if s > 0 else 0), wave=.05)
        if beard:
            lock(H, [(s * .012, -.42, .285), (s * .09, -.42, .262), (s * .17, -.35, .20), (s * .20, -.27, .10)], [.020, .036, .032, .014], (0, -.1, .3), n=4, k=.016, groove=.006, seed=3 + s)
            for i in range(6): x = .05 + .045 * i; lock(H, [(s * x, -.36 + .30 * x, .16 + .30 * x), (s * (x + .010), -.40 + .32 * x, .05 + .27 * x), (s * (x * .95), -.41 + .36 * x, -.02 + .32 * x), (s * x * .8, -.38 + .3 * x, -.08 + .36 * x)], [.032, .046, .040, .016], (0, -.05, .2), n=3, k=.030, groove=.007, seed=i * 2 + (s > 0) + seed, wave=.06)
    H.world(); S.put(G, "coat", 12000, lambda p: .25 + .35 * (p[:, 2] > 1.5)); S.put(H, "head", 4400, lambda p: .2 + .5 * (p[:, 1] < hd[1] - .02)); gents.hands(lambda g, n, k, w: S.put(g, n, k, w), ((right[2], *hr[:2], -1, hr[2]), (left[2], *hl[:2], 1, hl[2]))); GRIDS.extend([G, H])
def slab(S, w, d): S.T = None; S.poly(lambda l: (lambda b: (b.mat(S.m), b.rect([(0, -.10), (0, .0), (-.012, .012)], w, d), b.obj("plinth", 35))[-1])(Build()))
HANG = ((-.280, .02, 2.02), (-.405, .070, 1.60), (-.400, -.080, 1.22)); DOWN = ((.05, -.25, -1.), (-1., .0, .1), (.55, .6, .65, .7))
def tilden(shot=None):
    S = start("rp_tilden", BROWN); civil(S, HANG, ((.280, .02, 2.02), (.450, .060, 1.62), (.470, -.150, 1.36)), DOWN, ((.10, -.8, -.45), (-.2, .2, -1.), (.2, .22, .25, .3)), age=.9, turn=4, long=.42, seed=4)
    G = Grid((.22, -.46, -.01), (.78, .10, 1.36), .0085); G.box((.50, -.20, .52), (.17, .16, .52), .012, .01); G.box((.50, -.20, 1.06), (.20, .19, .030), .01, .004); G.box((.50, -.20, 1.13), (.17, .13, .038), .008, .002); G.box((.49, -.20, 1.205), (.155, .12, .034), .008, .002); G.box((.50, -.20, .06), (.20, .19, .06), .01, .006); S.put(G, "books", 1800); GRIDS.append(G); slab(S, .62, .46); ps.ship2("rp_tilden", S.l, (24, 80, 1e9)); return S.l[0]
def kossuth(shot=None):
    S = start("rp_kossuth", BROWN); civil(S, ((-.285, .0, 2.03), (-.50, -.16, 1.78), (-.62, -.44, 1.66)), ((.280, .02, 2.02), (.405, .080, 1.62), (.240, -.190, 1.50)), ((-.35, -1, -.12), (.2, .1, -1.), (.10, .12, .15, .2)), ((-.9, -.4, .05), (.0, .3, -1.), (.5, .55, .6, .65)), cloak=True, beard=True, age=.7, turn=-8, seed=9); slab(S, .66, .52); ps.ship2("rp_kossuth", S.l, (30, 100, 1e9)); return S.l[0]
def kpair(shot=None):
    S = start("rp_kpair", BROWN); hold = ((.2, -1, -.05), (1, .2, 0), (.35, .4, .45, .5))
    S.T = mathutils.Matrix.Translation((-.52, 0, 0)) @ mathutils.Matrix.Rotation(math.radians(62), 4, "Z"); civil(S, ((-.27, .0, 2.03), (-.33, -.14, 1.69), (-.03, -.43, 1.55)), ((.280, .02, 2.02), (.405, .080, 1.62), (.400, -.08, 1.24)), hold, ((-.05, -.25, -1.), (1., 0, .1), (.5, .55, .6, .65)), beard=True, age=.95, turn=10, seed=15)
    S.T = mathutils.Matrix.Translation((.52, 0, 0)) @ mathutils.Matrix.Rotation(math.radians(-62), 4, "Z"); civil(S, ((-.27, .0, 2.03), (-.39, -.13, 1.69), (-.15, -.45, 1.50)), ((.280, .02, 2.02), (.46, .02, 1.70), (.44, -.23, 1.56)), hold, ((-.2, -1, .2), (-.2, .1, -1.), (.7, .75, .8, .85)), age=.3, turn=-8, seed=27, long=.95, op1=.40)
    slab(S, 1.02, .62); ps.ship2("rp_kpair", S.l, (24, 80, 1e9)); return S.l[0]
def marble(P, N, A):
    n = fbm(P, 9, 4); c = mix(rgb(206, 198, 186), rgb(226, 220, 210), (n - .3) * 2); return mix(c, rgb(120, 112, 100), np.clip(1.10 - A * 1.15, 0, .75))
def lamp(shot=None):
    S = start("rp_stele", BROWN); g = mat("LIMESTONE", (78, 78, 78)); S.m = g; MARK[(78, 78, 78)] = marble; G = Grid((-.72, -.34, -.02), (.72, .12, 1.98), .0078); G.box((0, .06, .97), (.70, .05, .97), .004, 0); G.local(np.diag([1., .62, 1.]), (0, -.02, 0), 1.)
    for s in (1, -1):
        x = s * .40; fold = pleats(9, lambda z: np.interp(z, [.05, .7, 1.1, 1.5], [.036, .024, .012, .005]), 31 + s, .5, .8); cloth(G, [(.04, x, -.02, .205, .20), (.45, x, -.02, .180, .175), (.86, x - s * .01, -.02, .172, .160), (1.06, x - s * .01, -.02, .130, .125), (1.24, x, -.03, .148, .140), (1.38, x, -.01, .125, .095), (1.45, x, .0, .062, .065)], fold)
        for i in range(5): t = i / 4; G.tube([(x + s * .14, -.10, 1.34 - .10 * t), (x, -.19 + .02 * t, 1.12 - .16 * t), (x - s * .15, -.10, .98 - .10 * t)], [.010, .018, .012], .014, sp=5)      # the mantle drawn across
        hd = V(x - s * .015, -.045, 1.475); R = rot((0, 0, 1), -s * 52) @ rot((1, 0, 0), -10); G.world(); head(G, R, hd, .225, fem=1, age=0, eyes=1); G.local(R, hd, .225); G.ell((0, .12, .68), (.32, .36, .32), .05); G.ell((0, .50, .60), (.15, .14, .14), .05)
        for i in range(6): a = -.9 + .36 * i; G.tube([(.30 * math.sin(a), -.22, .80 + .06 * math.cos(a)), (.36 * math.sin(a), .10, .78 + .22 * math.cos(a)), (.12 * math.sin(a), .46, .62)], [.03, .045, .03], .02, sp=4)
        G.world(); G.local(np.diag([1., .62, 1.]), (0, -.02, 0), 1.); G.tube([(x - s * .10, -.07, 1.36), (x - s * .24, -.13, 1.40), (s * .075, -.10, 1.60)], [.052, .042, .028], .02, sp=3); G.ell((s * .06, -.10, 1.625), (.03, .03, .036), .015); G.tube([(x + s * .13, -.05, 1.34), (x + s * .19, -.12, 1.10), (x + s * .07, -.21, .96)], [.052, .044, .030], .02, sp=3)
        for i in range(2): G.ell((x - s * (.03 + .09 * i), -.20 - .03 * i, .035), (.045, .09, .03), .02)
    G.ell((0, -.10, 1.66), (.120, .085, .045), .01); G.ell((0, -.10, 1.62), (.05, .05, .035), .01); G.tube([(0, -.10, 1.69), (.015, -.10, 1.76), (-.01, -.10, 1.85)], [.030, .036, .006], .01, sp=4)
    for i in range(11): a = math.radians(20 + 14 * i); G.tube([(.15 * math.cos(a), .0, 1.74 + .10 * math.sin(a)), (.52 * math.cos(a), .0, 1.72 + .20 * math.sin(a))], [.007, .003], .004)
    G.world(); S.put(G, "relief", 16000, lambda p: .3 + .5 * (p[:, 2] > 1.42)); GRIDS.append(G); ps.ship2("rp_stele", S.l, (12, 40, 260), stone=.9); return S.l[0]
ALL = {"rp_stele": lamp, "rp_tilden": tilden, "rp_kossuth": kossuth, "rp_kpair": kpair}
if __name__ == "__main__" and "--" in sys.argv:
    names, shot = args()
    for n in names or ALL: ALL[n](shot)
