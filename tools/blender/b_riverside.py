"""Carved stone and door ironwork of Riverside Church: statues of the portal's jambs on their crouching bearers, seated figures under canopies for the arches, the two friezes and the
tympanum over the doors, the group in the gable, the capitals with little figures, the beasts on the shafts, the chapel's tympanum and lintel, scrolls and straps of the doors.
Arrangement and sizes after two photographs in the designation report (LP-2037); the figures themselves are our own. Wall pieces look along -Y with their back near y = 0. b_riverside.cpp stamps them in.
blender -b -P tools/blender/b_riverside.py -- [OUTDIR] [names] [--shot DIR]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from b_cathedral import *
def out(G, name, t, dist, ao=.4, w=None, back=None, more=None):
    """back: what lies behind this y is never seen and left out; more: a list of further objects for every level"""
    q = [[o] for o in G.mesh(name, stone(), list(t), w, None if back is None else (lambda P: back - P[:, 1]))]
    for i, m in enumerate(more or []): q[i] += m
    return ship(name, q, dist, ao)
def hood(b, R, o, w, h, d, fine=True):
    """three little pointed arches with gables and a wall of windows over them, half an octagon in plan, into a Build; o: middle of the back edge, below"""
    p = [V(-w / 2, 0, 0), V(-w * .27, -d, 0), V(w * .27, -d, 0), V(w / 2, 0, 0)]
    for a, c in zip(p, p[1:]):
        l = np.linalg.norm(c - a); u = (c - a) / l; n = V(u[1], -u[0], 0); M = R @ np.stack([u, -n, UP], 1); b.at(M, L(o) + R @ ((a + c) / 2)); e = l * .36; T = [(e * math.cos(t), h * (.04 + .34 * math.sin(t) ** .8)) for t in np.linspace(0, PI, 7 if fine else 5)]
        b.extrude([(-l / 2, 0), (-e, 0)] + T[::-1][1:-1] + [(e, 0), (l / 2, 0), (l / 2, h), (-l / 2, h)], 0, h * .10, 0, False)
        b.extrude([(-l * .46, h * .22), (l * .46, h * .22), (0, h * .74)], -h * .09, h * .02, 0, False)
        if fine:
            for x in (-.34, 0, .34): b.box((l * x - l * .10, -h * .035, h * .78), (l * x + l * .10, .01, h * .84)); b.box((l * x - l * .03, -h * .035, h * .84), (l * x + l * .03, .01, h * .97))
            b.box((-l * .5, -h * .10, h * .97), (l * .5, .02, h * 1.05))
    b.at(R, L(o)); b.ngon([(p[0][0], 0, h * 1.05), (p[1][0], -d, h * 1.05), (p[2][0], -d, h * 1.05), (p[3][0], 0, h * 1.05)]); b.at()
def hoods(name, rows):
    """for `more`: rows of hood() arguments, fine, plain and plain"""
    q = []
    for l in range(3): b = Build(); b.mat(stone()); [hood(b, *a, fine=l == 0) for a in rows]; q.append([b.obj(name + "_hood", 25)])
    return q

# ---- the statues of the jambs: 2.6 m from the hem to the halo, hardly wider than their column -----------------------------------------------------------------------
def bearer(G, kind):
    """a crouching man under the statue's feet, from z = -.46 up to 0"""
    rs = np.random.RandomState(kind + 70); T = lambda p, r, k=.02, **q: G.tube([V(*a) for a in p], r, k, **q)
    T([(0, .02, -.48), (0, -.01, -.36), (0, -.03, -.22), (0, -.01, -.03)], [.110, .150, .165, .170], .03, sp=3); face_(G, V(.012 * (kind % 3 - 1), -.165, -.165), .82, kind + 3, halo=False, bearded=kind % 2 == 0)
    for s in (1, -1):      # the elbows out, the hands flat under the load
        T([(s * .115, -.05, -.27), (s * .190, -.075, -.20), (s * .178, -.075, -.09), (s * .110, -.13, -.030)], [.052, .048, .038, .034], .012, sp=3); G.ell((s * .098, -.150, -.028), (.034, .026, .020), .006); [T([(s * (.075 + .016 * i), -.165, -.030), (s * (.070 + .016 * i), -.180, -.012)], [.008, .007], .003) for i in range(4)]
        for i in range(3): T([(s * (.055 + .040 * i), -.150 + .020 * i, -.265), (s * (.045 + .030 * i), -.150 + .010 * i, -.36), (s * (.010 + .018 * i), -.105, -.46)], [.011, .015, .010], .006, sp=3)
        T([(s * .15, -.07, -.10), (s * .16, -.09, -.17), (s * .15, -.08, -.24)], [.010, .012, .009], .006, sp=2)
    for s in (1, -1): T([(s * .125, -.02, -.44), (s * .105, -.165, -.335), (s * .060, -.120, -.455)], [.050, .054, .040], .010, sp=4); [T([(s * (.125 - .018 * i), -.190 + .006 * i, -.31), (s * (.115 - .022 * i), -.175, -.38), (s * (.095 - .022 * i), -.140, -.45)], [.007, .010, .007], .004, sp=3) for i in range(3)]
def column(kind, h=.0115):
    """0 book held in both hands, 1 scroll, 2 tablet and a raised hand, 3 blessing with a book, 4 young man with a casket"""
    sw = [1, -1, 1, -1, 1][kind]; k = .292; chin = V(0, -.075, 2.185); G = Grid((-.36, -.40, -.50), (.36, .16, 2.72), h); bearer(G, kind)
    gown = [(.02, 0, .0, .178, .145), (.30, 0, .0, .166, .135), (1.0, 0, .0, .162, .130), (1.45, 0, .0, .172, .132), (1.75, 0, .0, .196, .135), (1.95, 0, .01, .190, .118), (2.05, 0, .01, .118, .092), (2.14, 0, .01, .075, .070)]
    cloth(G, gown, pleats([14, 16, 15, 13, 15][kind], lambda z: np.interp(z, [0, .4, 1.1, 1.6, 1.9], [.062, .056, .044, .020, .0]), kind + 3, .06, 1.5, .52))
    cloth(G, [(-.015, 0, -.01, .200, .165), (.05, 0, -.005, .186, .150), (.11, 0, .0, .165, .135)], pleats(12, lambda z: 0 * z + .060, kind + 21, .10, 1.4, .50), k=.012)      # the hem spreads and curls over the bearer
    for s in (1, -1): G.tube([(s * .062, -.13, .05), (s * .075, -.215, -.02)], [.040, .030], .012)
    head(G, rot((0, 0, 1), 6 * sw) @ rot((1, 0, 0), 6), chin, k, fem=.25 if kind == 4 else 0., age=.2 if kind == 4 else .9, eyes=1., ears=True, deep=.02)
    op = lambda z: np.interp(z, [0, .9, 1.45, 1.8, 2.05], [.98, .86, .50, .45, .9]); hem = [.20, .32, .12, .26, .16][kind]; cl = [(hem, 0, .01, .205, .165), (.8, 0, .01, .190, .152), (1.2, 0, .01, .190, .148), (1.6, 0, .005, .214, .150), (1.86, 0, .01, .214, .134), (1.98, 0, .02, .150, .106), (2.08, 0, .03, .098, .088)]
    cloth(G, cl, pleats(15, lambda z: np.interp(z, [hem, 1.0, 1.7, 2.0], [.058, .048, .022, .0]), kind + 9, .06, 1.5, .5), lambda z: (op(z), np.full_like(z, 9.)), .035, lambda th: .10 * np.sin(th * sw) + .03 * np.sin(th * 11), k=.006)
    for s in (1, -1):      # the zigzag of the cloak's falling edge
        z = np.linspace(hem + .04, 1.42, 15); a = A([op(q) for q in z]); w = .026 * (np.arange(15) % 2 * 2 - 1); G.tube(np.stack([s * (np.sin(a) * .208 + w), -np.cos(a) * .168 - .006, z], 1), .017, .006, sp=2, flat=((0, 1, 0), .8))
    shR, shL = V(-.170, .0, 1.93), V(.170, .0, 1.93); D = [((-.230, -.06, 1.55), (-.085, -.205, 1.52), (.230, -.06, 1.56), (.085, -.205, 1.66)), ((-.230, -.06, 1.56), (-.05, -.20, 1.72), (.230, -.05, 1.55), (.085, -.21, 1.36)), ((-.235, -.08, 1.60), (-.215, -.22, 1.82), (.230, -.05, 1.55), (.06, -.21, 1.50)), ((-.232, -.07, 1.58), (-.10, -.225, 1.80), (.230, -.05, 1.55), (.07, -.21, 1.46)), ((-.230, -.05, 1.55), (-.08, -.21, 1.44), (.230, -.05, 1.55), (.08, -.21, 1.44))][kind]
    elR, wrR, elL, wrL = (V(*q) for q in D)
    for sh, el, wr, sd in ((shR, elR, wrR, 3), (shL, elL, wrL, 7)): G.tube([sh + V(-np.sign(sh[0]) * .04, 0, .02), sh], [.058, .070], .05); sleeve(G, sh, el, wr, (.066, .062, .054, .054, .058), .018, sd + kind, .025, .78); G.tube([lerp(el, wr, .80), lerp(el, wr, 1.02)], [.038, .028], .008)
    for i in range(4): z = 1.90 - .085 * i; w = .150; G.tube([(-sw * w, -.060, z + .075), (-sw * w * .55, -.118, z - .01), (0, -.140, z - .055), (sw * w * .6, -.128, z - .060), (sw * w, -.085, z - .035)], [.004, .010, .013, .012, .005], .020, sp=4)
    q = lambda *p: ([(sw * a, b) for a, b in p]); lines(G, [(q((-.15, 1.80), (-.02, 1.60), (.12, 1.50)), .013), (q((-.16, 1.70), (-.02, 1.48), (.13, 1.38)), .014), (q((-.15, 1.42), (.0, 1.22), (.13, 1.24)), .015), (q((-.15, 1.28), (.0, 1.06), (.13, 1.08)), .015), (q((-.14, 1.12), (.02, .88), (.13, .90)), .014), (q((-.12, .92), (.04, .66), (.12, .68)), .013), (q((-.09, .70), (.05, .45), (.11, .47)), .012)])
    fing = lambda w, z, p, s, c=(.5, .55, .6, .6): hand(G, w, z, p, .168, c, 0, (.5, .4), s); B = lambda c, hx, hz, t=0: (G.box(c, (hx, .024, hz), .006, .003, rot((0, 1, 0), t)), G.box(V(*c) - V(0, .020, 0), (hx * .72, .012, hz * .78), .004, .002, rot((0, 1, 0), t)))
    if kind == 0: B((0, -.255, 1.60), .062, .092); fing(wrR, (.6, -.3, .2), (.3, .3, .9), 1); fing(wrL, (-.6, -.3, .1), (0, .5, .9), -1); hair(G, k, chin, .55, 4); beard(G, k, chin, .62, 5)
    elif kind == 1: G.tube(spline(A([(-.03, -.255, 1.78), (.0, -.270, 1.60), (.03, -.262, 1.42), (.05, -.235, 1.24)]), 6), .050, .004, flat=((0, 1, 0), .24)); G.tube([(-.085, -.250, 1.785), (.03, -.250, 1.79)], .022, .003); G.tube([(.0, -.232, 1.235), (.11, -.232, 1.23)], .022, .003); fing(wrR, (.45, -.3, .5), (.6, .6, 0), 1); fing(wrL, (-.6, -.3, .1), (0, .6, .8), -1); hair(G, k, chin, .62, 14, 1.04); beard(G, k, chin, .85, 15)
    elif kind == 2: B((.045, -.250, 1.58), .055, .110, 6); fing(wrR, (.0, -.1, 1), (0, -1, 0), 1, (.05, .06, .08, .1)); fing(wrL, (-.4, -.35, .3), (0, .5, .8), -1); hair(G, k, chin, .70, 8); beard(G, k, chin, .45, 9)
    elif kind == 3: B((.055, -.252, 1.55), .060, .090, -8); fing(wrR, (.12, -.12, 1), (0, -1, 0), 1, (.05, .05, .9, .95)); fing(wrL, (-.4, -.35, .3), (0, .5, .8), -1); hair(G, k, chin, .78, 11); beard(G, k, chin, .34, 12, .15)
    else: G.box((0, -.262, 1.50), (.075, .045, .045), .006, .003); G.box((0, -.262, 1.552), (.082, .050, .010), .004, .002); fing(wrR, (.6, -.3, .1), (0, .2, .9), 1); fing(wrL, (-.6, -.3, .1), (0, .2, .9), -1); hair(G, k, chin, .30, 16, .97)
    c = V(0, .045, 2.335); G.apply(c - V(.26, .05, .26), c + V(.26, .05, .26), .008, lambda P: np.maximum(np.sqrt((P[0] - c[0]) ** 2 + (P[2] - c[2]) ** 2) - .235, np.abs(P[1] - c[1]) - .022)); [G.ell(c + V(.205 * math.sin(a), -.022, .205 * math.cos(a)), (.014, .008, .014), .004) for a in np.linspace(-2.2, 2.2, 17)]
    weather(G, kind + 101, .0015, 24, .015); f = lambda P: np.clip((P[:, 2] - 2.05) / .1, 0, 1) * .5 + .5 * np.clip((-P[:, 1] - .08) / .12, 0, 1) + .45 * (P[:, 2] < .02) * (P[:, 1] < -.08); return out(G, f"rs_col{kind}", (17000, 2400, 260), (9, 30, 170), .42, f, .075)

# ---- little people ---------------------------------------------------------------------------------------------------------------------------------------------------
def face_(G, c, s, seed, halo=True, bearded=True, crowned=False):
    """a head about .30 s high round c, looking along -y"""
    G.ell(c, (.090 * s, .110 * s, .135 * s), .02 * s); G.ell(c + V(0, .025, .030) * s, (.118 * s, .118 * s, .122 * s), .012 * s); G.ell(c + V(0, -.112, -.005) * s, (.022 * s, .034 * s, .040 * s), .012 * s)
    G.tube([c + V(-.075, -.075, .045) * s, c + V(0, -.104, .040) * s, c + V(.075, -.075, .045) * s], .018 * s, .010 * s, sp=2)
    for q in (1, -1):
        if .022 * s > 1.7 * G.h: G.ell(c + V(q * .040, -.100, .020) * s, (.022 * s, .016 * s, .014 * s), .006 * s, cut=True)
        G.tube([c + V(q * .092, -.03, .06) * s, c + V(q * .098, -.012, -.08) * s, c + V(q * .088, -.005, -.17) * s], [.035 * s, .045 * s, .025 * s], .015 * s, sp=3)
    G.tube([c + V(-.03, -.098, -.050) * s, c + V(.03, -.098, -.050) * s], .008 * s, .004 * s, cut=True)
    if bearded: G.tube([c + V(0, -.075, -.095) * s, c + V(0, -.085, -.20) * s], [.060 * s, .020 * s], .010 * s)
    if halo: d = c + V(0, .09, .02) * s; G.apply(d - V(.22, .05, .22) * s, d + V(.22, .05, .22) * s, .006 * s, lambda P: np.maximum(np.sqrt((P[0] - d[0]) ** 2 + (P[2] - d[2]) ** 2) - .195 * s, np.abs(P[1] - d[1]) - .030 * s))
    if crowned: [G.ell(c + V(.105 * math.sin(a), -.105 * math.cos(a), .125) * s, (.022 * s, .018 * s, .045 * s), .006 * s) for a in np.linspace(-2.4, 2.4, 9)]
def robed(G, x, y, z, h, seed, lean=0., arms=None, **kw):
    """standing figure in the round, h high, with real folds"""
    rs = np.random.RandomState(seed); s = h / 1.93; w = rs.uniform(.92, 1.08); P = lambda a, b, c: V(x + a * s + lean * c * s, y + b * s, z + c * s); L_ = lean * s
    g = [(z + a * s, x + L_ * a, y + b * s, r * s * w, q * s) for a, b, r, q in ((.0, 0, .235, .185), (.35, 0, .210, .165), (.95, 0, .180, .140), (1.25, 0, .200, .135), (1.46, .01, .185, .115), (1.56, .01, .10, .08), (1.62, .01, .07, .065))]
    cloth(G, g, pleats(int(rs.randint(8, 11)), lambda q: np.interp((q - z) / s, [0, .6, 1.1, 1.4], [.085 * s, .072 * s, .038 * s, 0]), seed, .12, 1.4, .5)); face_(G, P(0, -.03, 1.75), s, seed, **kw)
    t = rs.randint(0, 4) if arms is None else arms; e = [((-.02, 1.22), (.03, 1.14)), ((-.10, 1.36), (.04, 1.08)), ((-.05, 1.05), (.10, 1.38)), ((-.03, 1.30), (.03, 1.30))][t]
    for q, (a, b) in ((-1, e[0]), (1, e[1])): G.tube([P(q * .17, .0, 1.40), P(q * .235, -.05, 1.12), P(a, -.19, b)], [.068 * s, .072 * s, .056 * s], .02 * s); G.ell(P(a - q * .03, -.205, b + .02), (.040 * s, .026 * s, .050 * s), .012 * s)
    if t in (0, 1): G.box(P(.0, -.215, 1.24), (.060 * s, .022 * s, .085 * s), .006 * s, .003, rot((0, 1, 0), rs.uniform(-15, 15)))
    q = 1 if rs.rand() < .5 else -1
    for i in range(5): u = 1.10 - .17 * i; G.tube([P(-q * .16, -.10, u + .06), P(q * .0, -.165, u - .10), P(q * .13, -.12, u - .06)], [.012 * s, .022 * s, .012 * s], .014 * s, sp=3)
def throned(G, x, y, z, h, seed, bench=True, scale=1., **kw):
    """seated figure, h high from the footstool to the crown of the head"""
    rs = np.random.RandomState(seed); s = h / 1.42; P = lambda a, b, c: V(x + a * s, y + b * s, z + c * s); T = lambda p, r, k=.03, **q: G.tube([P(*a) for a in p], [a * s for a in np.atleast_1d(r) * np.ones(len(p))], k * s, **q)
    if bench: G.box(P(0, .0, .27), (.27 * s, .13 * s, .25 * s), .01 * s, .004); [G.box(P(e * .17, -.135, .28), (.055 * s, .02 * s, .14 * s), .01 * s, .003, cut=True) for e in (1, -1)]
    T([(0, -.03, .52), (0, -.03, .80), (0, -.02, .99)], [.17, .145, .135], .04, sp=3); T([(-.15, -.01, 1.00), (0, -.01, 1.02), (.15, -.01, 1.00)], [.065, .085, .065], .03); T([(0, -.02, 1.03), (0, -.05, 1.14)], [.068, .058], .015)
    T([(0, -.24, .50), (0, -.24, .06)], [.15, .17], .04, flat=((0, 1, 0), .55))
    for e in (1, -1):
        T([(e * .09, -.06, .55), (e * .15, -.34, .56), (e * .14, -.33, .28), (e * .12, -.30, .06)], [.105, .098, .080, .088], .035, sp=3); G.ell(P(e * .12, -.40, .03), (.045 * s, .085 * s, .032 * s), .015 * s)
        a = (e * .02, -.27, .80 + e * .05) if seed % 3 else (e * .11, -.27, .70 + (.24 if e < 0 else 0)); T([(e * .16, -.02, 1.01), (e * .235, -.08, .76), a], [.075, .078, .058], .02); G.ell(P(a[0], a[1] - .025, a[2] + .02), (.040 * s, .030 * s, .048 * s), .012 * s)
        for i in range(3): T([(e * (.20 + .02 * i), -.05 - .04 * i, .95), (e * (.235 + .01 * i), -.14 - .03 * i, .55), (e * (.21 - .02 * i), -.20 - .05 * i, .10)], [.018, .026, .022], .02, sp=3)
    for i in range(5): a = -.14 + .07 * i; T([(a * .7, -.28, .50), (a, -.335 - .015 * math.cos(i * 2.3), .28), (a * 1.25, -.345, .05)], [.014, .022, .026], .010, sp=3)
    for i in range(4): u = .62 - .11 * i; T([(-.19, -.36 + .01 * i, u), (0, -.385 + .02 * i, u - .11), (.19, -.36 + .01 * i, u)], [.013, .026, .013], .010, sp=3)
    for i in range(4): a = -.12 + .08 * i; T([(a, -.14, 1.04), (a * .5 + .02, -.21, .80), (a * .8, -.20, .60)], [.013, .020, .015], .010, sp=3)
    if seed % 3: G.box(P(0, -.315, .84), (.085 * s, .022 * s, .062 * s), .008 * s, .004)
    face_(G, P(0, -.085, 1.265), s * .96, seed, **kw)
def seat(kind):
    """for the hollows of the arches: seated or standing, 1 unit = 1 m high with the canopy that carries the next one"""
    G = Grid((-.24, -.34, -.03), (.24, .05, 1.03), .0085); G.box((0, .02, .40), (.19, .02, .42), .01, .004)
    if kind < 3: throned(G, 0, -.02, .02, .75, kind + 1, bearded=kind != 1, halo=kind != 2, crowned=kind == 2)
    else: robed(G, 0, -.13, .02, .76, 40 + kind, arms=kind % 4, bearded=kind == 3, halo=True)
    weather(G, kind + 120, .0012, 10, .012); return out(G, f"rs_seat{kind}", (2000, 460, 70), (12, 34, 120), .5, None, .012, hoods("s", [(I3, (0, .02, .80), .44, .20, .27)]))

# ---- over the doors ----------------------------------------------------------------------------------------------------------------------------------------------------
def winged(G, c, k, s, eagle=False):
    """the beasts round the mandorla: body lying towards the middle, head turned back and up, wing raised. s: +1 the middle lies at larger x"""
    T = lambda p, r, kk=.03, **q: G.tube([V(c[0] + s * a * k, -.02 - b * k, c[2] + z * k) for a, b, z in p], [a * k for a in np.atleast_1d(r) * np.ones(len(p))], kk * k, **q)
    if eagle:
        T([(-.10, .06, -.30), (0, .10, .0), (.08, .09, .26)], [.10, .15, .10], .05, sp=3); T([(.08, .11, .30), (.05, .13, .42)], [.085, .08], .03); T([(.02, .16, .42), (-.07, .19, .38)], [.045, .015], .02)
        for i in range(6): T([(-.08, .10, .15 - .05 * i), (-.42 - .05 * i, .08, .36 - .15 * i), (-.62 - .02 * i, .05, .10 - .16 * i)], [.05, .045, .018], .008, sp=3); T([(-.10 + .03 * i, .06, -.28), (-.22 + .05 * i, .04, -.62)], [.04, .02], .008)
        for i in range(5): T([(.12, .08, .16 - .07 * i), (.30, .07, .22 - .16 * i), (.34, .04, -.05 - .13 * i)], [.045, .04, .016], .008, sp=3)
        return
    T([(-.62, .05, .02), (-.25, .09, .06), (.15, .10, .10)], [.16, .165, .17], .08, sp=4); T([(.15, .11, .14), (.05, .14, .42)], [.15, .11], .06); T([(.05, .15, .44), (-.06, .19, .50), (-.16, .20, .46)], [.115, .09, .055], .04, sp=3)
    for q in (1, -1): T([(.05 + .05 * q, .16, .52), (.08 + .09 * q, .15, .66)], [.030, .010], .02); T([(.20 + .08 * q, .08, .02), (.40 + .06 * q, .09, -.10), (.34 + .10 * q, .08, -.34), (.46 + .10 * q, .09, -.40)], [.075, .055, .034, .045], .03, sp=3); T([(-.62 + .10 * q, .07, -.05), (-.46 + .10 * q, .08, -.24), (-.62 + .10 * q, .07, -.36), (-.50 + .10 * q, .08, -.42)], [.105, .07, .036, .045], .03, sp=3)
    T([(-.76, .04, .05), (-.95, .04, .0), (-.98, .05, .24), (-.86, .05, .32)], [.03, .024, .022, .04], .02, sp=5)
    for i in range(7): t = i / 6; T([(.02 - .26 * t, .16, .18 - .02 * t), (-.30 - .42 * t, .19, .60 - .34 * t), (-.62 - .40 * t, .10, .72 - .50 * t)], [.050, .048, .016], .008, sp=3)
    for i in range(6): a = i / 5; T([(.18 - .02 * i, .17, .32 - .03 * i), (.24 - .05 * i, .16, .14 - .03 * i)], [.035, .012], .01)
    G.box((c[0] + s * .52 * k, -.04, c[2] - .30 * k), (.13 * k, .035, .11 * k), .01, .004)
def tympanum():
    """a throned Christ in the almond, four winged creatures; 5.6 m wide, 2.6 m high at the middle"""
    G = Grid((-2.80, -.52, -.04), (2.80, .05, 2.66), .0175); arc_ = lambda P: np.sqrt((np.abs(P[0]) + 1.30) ** 2 + np.maximum(P[2] + 1.42, 0) ** 2) - 4.40
    G.apply(V(-2.8, -.06, -.04), V(2.8, .05, 2.66), .0, lambda P: np.maximum(np.abs(P[1]) - .03, np.maximum(arc_(P) * 0 - 1, -P[2])))
    al = lambda P, r: np.sqrt((np.abs(P[0]) + 1.02) ** 2 + (P[2] - 1.31) ** 2) - r; f = lambda P: np.maximum(np.abs(al(P, 1.76) + .035) - .045, np.maximum(-P[1] - .13, P[1])); G.apply(V(-.86, -.2, -.02), V(.86, .03, 2.66), .012, f); f2 = lambda P: np.maximum(np.abs(al(P, 1.62)) - .018, np.maximum(-P[1] - .075, P[1])); G.apply(V(-.8, -.2, .02), V(.8, .03, 2.6), .012, f2)
    throned(G, 0, -.05, .28, 1.98, 3, True, bearded=True); [G.tube([(e * .30, -.10, .62), (e * .38, -.10, 1.25)], [.05, .045], .02) for e in (1, -1)]; G.box((0, -.20, .24), (.30, .16, .05), .02, .01)
    for e in (1, -1): winged(G, V(e * 1.52, 0, .52), 1.02, -e); winged(G, V(e * 1.14, 0, 1.66), .86, -e, True); [G.tube([(e * (.80 + .22 * i), -.05, 1.08 + .02 * math.sin(i * 2)), (e * (.92 + .22 * i), -.10, 1.14), (e * (1.04 + .22 * i), -.05, 1.08)], .035, .02, sp=3) for i in range(5)]
    face_(G, V(-1.10, -.14, 2.06), .95, 3, bearded=False)
    weather(G, 131, .003, 40, .025); return out(G, "rs_tymp", (24000, 4600, 420), (20, 60, 220), .5, None, .012)
def arch_(G, x, w, z, zs, d, r=.028):
    a = np.linspace(0, PI, 11); G.tube([V(x + w / 2 * math.cos(t), -d, zs + w * .5 * math.sin(t)) for t in a], r, .008); G.tube([V(x + (w / 2 - .055) * math.cos(t), -d + .02, zs + (w * .5 - .055) * math.sin(t)) for t in a], r * .6, .006)
def shaftlet(G, x, z0, z1, d, r=.030): G.tube([(x, -d, z0), (x, -d, z1)], r, .006); G.tube([(x, -d, z1 - .07), (x, -d, z1 - .01)], [r, r * 2.0], .008); G.tube([(x, -d, z0), (x, -d, z0 + .04)], [r * 1.9, r * 1.2], .008)
def lintel():
    """twelve standing men by threes under an arcade and one more at either end, 6.1 m by 1.44"""
    G = Grid((-3.08, -.36, -.02), (3.08, .05, 1.46), .0135); G.box((0, .02, .72), (3.06, .02, .72), .0, .0); G.box((0, -.06, 1.41), (3.06, .10, .035), .01, .004); G.box((0, -.08, .012), (3.06, .10, .02), .01, .004); xs = []; n = 0
    for g in range(4):
        c = -2.07 + 1.38 * g
        for i in range(3): x = c + (i - 1) * .435; xs.append(x); arch_(G, x, .43, 0, 1.08, .11)
    for x in (-2.93, 2.93): xs.append(x); arch_(G, x, .28, 0, 1.12, .11)
    for g in range(5): x = -2.76 + 1.38 * g; shaftlet(G, x, .03, 1.08, .13)
    for i, x in enumerate(xs): robed(G, x, -.135, .03, 1.16 if abs(x) < 2.9 else 1.08, 200 + i, .04 * math.sin(i * 2.1))
    weather(G, 133, .0018, 40, .016); return out(G, "rs_lintel", (26000, 5200, 420), (18, 55, 200), .42, None, .012)
def scenes():
    """three crowded scenes between four tall saints under a row of little buildings, 5.9 m by 1.23"""
    G = Grid((-2.98, -.36, -.02), (2.98, .05, 1.25), .0135); G.box((0, .02, .61), (2.96, .02, .61), .0, .0); G.box((0, -.06, .012), (2.96, .10, .02), .01, .004)
    for a, b in ((-2.36, -.98), (-.78, .78), (.98, 2.36)):
        w = (b - a); G.box(((a + b) / 2, -.09, 1.10), (w / 2, .10, .10), .008, .004); m = int(w / .17)
        for i in range(m): x = a + (i + .5) * w / m; G.tube([(x, -.20, 1.05), (x, -.20, 1.14)], .028, .004, cut=True); G.tube([(x - w / m / 2, -.195, 1.0), (x, -.205, 1.035), (x + w / m / 2, -.195, 1.0)], .013, .005, sp=2)
        k = int(round(w / .235))
        for i in range(k):
            x = a + (i + .5) * w / k; mid = abs(a + b) < .1 and i in (k // 2, k // 2 - (1 - k % 2)); 
            if abs(a + b) < .1 and abs(x) < .16: continue
            robed(G, x, -.12, .03, .86 + .05 * math.sin(i * 1.9 + a), 260 + int(i + a * 31) % 97, .06 * math.sin(i * 1.3), halo=(i % 3 == 0))
        if abs(a + b) < .1: throned(G, 0, -.06, .06, .94, 4, halo=True)
    for i, x in enumerate((-2.47, -.88, .88, 2.47)): robed(G, x, -.17, .02, 1.08, 310 + i, arms=i % 4); shaftlet(G, x - .13, .03, 1.18, .08, .018); shaftlet(G, x + .13, .03, 1.18, .08, .018)
    for e in (1, -1): throned(G, e * 2.76, -.05, .05, .62, 7 + e, bearded=e > 0); robed(G, e * 2.70, -.09, .70, .50, 330 + e, .1 * e)
    weather(G, 135, .0018, 40, .016); return out(G, "rs_scenes", (24000, 4800, 420), (18, 55, 200), .42, None, .012)
def gable():
    """the throned Virgin between two kneeling angels, angels lying in the corners; feet on z = 0, 4.6 m wide"""
    G = Grid((-2.35, -.46, -.62), (2.35, .05, 1.85), .0165); G.box((0, -.20, -.10), (.98, .22, .08), .01, .005); throned(G, 0, -.10, .02, 1.30, 5, bearded=False, crowned=True); G.tube([(-.02, -.42, .62), (-.02, -.44, .84)], [.085, .06], .02); G.ell((-.02, -.45, .94), (.052, .06, .068), .02)
    for e in (1, -1):
        shaftlet(G, e * .46, .0, 1.12, .22, .045); shaftlet(G, e * .92, .0, .92, .20, .045)
        T = lambda p, r, k=.03, **q: G.tube([(e * a, b, c) for a, b, c in p], r, k, **q); T([(.74, -.12, .06), (.70, -.17, .38), (.67, -.18, .62)], [.17, .14, .11], .04, sp=3); T([(.62, -.20, .16), (.84, -.16, .12)], [.10, .09], .04); face_(G, V(e * .65, -.21, .80), .72, e + 7, bearded=False); T([(.69, -.20, .58), (.60, -.30, .50), (.55, -.32, .64)], [.05, .05, .035], .02)
        for i in range(5): T([(.76, -.08, .60 - .05 * i), (.87, -.07, .72 - .11 * i), (.88, -.05, .45 - .09 * i)], [.035, .032, .012], .008, sp=3)
        for j, (x, z, s) in enumerate(((1.20, .10, .80), (1.62, -.22, .66), (2.00, -.44, .44))):
            U = lambda p, r, k=.03, **q: G.tube([(e * (x + a * s), b * s - .03, z + c * s) for a, b, c in p], [a * s for a in np.atleast_1d(r) * np.ones(len(p))], k * s, **q); U([(.42, -.10, -.26), (.20, -.16, -.14), (.0, -.18, .10), (-.05, -.18, .30)], [.11, .16, .15, .10], .05, sp=3); face_(G, V(e * (x - .08 * s), -.23 * s, z + .52 * s), s * .95, j, bearded=False); U([(0, -.2, .24), (-.18, -.26, .12), (-.22, -.26, .30)], [.06, .055, .04], .02)
            for i in range(5): U([(.06, -.08, .26 - .05 * i), (.30, -.10, .34 - .09 * i), (.52, -.05, .20 - .11 * i)], [.05, .045, .015], .008, sp=3)
    G.apply(V(-.62, -.40, 1.05), V(.62, .03, 1.80), .008, lambda P: np.maximum(np.maximum(np.abs(np.sqrt((np.abs(P[0]) + .18) ** 2 + (P[2] - 1.10) ** 2) - .66) - .055, 1.10 - P[2]), np.maximum(-P[1] - .30, P[1]))); weather(G, 137, .003, 30, .025); return out(G, "rs_gable", (13000, 2800, 360), (24, 70, 240), .5, None, .012)
def hcap():
    """capital of the jambs: small people in front of a bell, little gables over them; 1 wide, 1 high, round the axis"""
    G = Grid((-.56, -.56, -.02), (.56, .56, 1.02), .0115); G.tube([(0, 0, .0), (0, 0, .35), (0, 0, .70)], [.23, .26, .36], .02, sp=3); G.tube([(0, 0, .02), (0, 0, .03)], .30, .01); G.box((0, 0, .93), (.50, .50, .07), .02, .006, rot((0, 0, 1), 0))
    for a in range(-3, 4):
        t = a * .52; R = rot((0, 0, 1), math.degrees(t)); G.local(R, V(0, 0, 0)); p = lambda x, y, z: (x, y, z); s = .30
        G.tube([p(0, -.33, .10), p(0, -.35, .36), p(0, -.35, .52)], [.080, .064, .050], .006); G.ell(p(0, -.38, .61), (.045, .052, .062), .004); [G.tube([p(e * .06, -.35, .48), p(e * .09, -.38, .36), p(e * .01, -.43, .38)], [.024, .024, .020], .004) for e in (1, -1)]; [G.tube([p(x, -.41, .10), p(x * .7, -.41, .34)], .012, .012, cut=True) for x in (-.04, 0, .04)]
        G.world()
    weather(G, 139, .002, 14, .02); return out(G, "rs_hcap", (3400, 700, 110), (14, 38, 130), .5, None, None, hoods("h", [(rot((0, 0, 1), a * 45), V(0, 0, .70) + rot((0, 0, 1), a * 45) @ V(0, -.33, 0), .30, .24, .13) for a in range(-2, 3)]))
def beast():
    """winged lion sitting on the shafts beside the gable, 1 m high, looking along -y"""
    G = Grid((-.46, -.52, -.03), (.46, .42, 1.12), .0125); T = lambda p, r, k=.03, **q: G.tube([V(*a) for a in p], r, k, **q); T([(0, .22, .20), (0, .06, .42), (0, -.10, .66)], [.21, .20, .16], .08, sp=3); T([(0, -.12, .72), (0, -.24, .82)], [.16, .13], .05); T([(0, -.30, .78), (0, -.42, .74)], [.085, .070], .03); G.box((0, -.44, .715), (.05, .04, .012), .004, .006, cut=True)
    for e in (1, -1):
        T([(e * .12, -.12, .56), (e * .14, -.20, .28), (e * .13, -.24, .06), (e * .13, -.32, .03)], [.085, .060, .045, .055], .03, sp=3); T([(e * .17, .16, .24), (e * .24, -.02, .22), (e * .21, .08, .05), (e * .21, -.06, .04)], [.13, .09, .05, .055], .03, sp=3); T([(e * .09, -.16, .92), (e * .14, -.13, 1.03)], [.045, .015], .02); G.ell((e * .055, -.335, .855), (.024, .02, .018), .006, cut=True); T([(e * .12, -.27, .89), (e * .03, -.33, .90)], [.02, .025], .015)
        for i in range(5): t = i / 4; T([(e * .12, .06 + .05 * t, .66 - .08 * t), (e * (.30 + .06 * t), .12 + .06 * t, .98 - .26 * t), (e * (.38 - .02 * t), .24 + .06 * t, .84 - .40 * t)], [.05, .045, .015], .008, sp=3)
        for i in range(5): T([(e * (.05 + .035 * i), -.20 + .03 * i, .90 - .05 * i), (e * (.10 + .035 * i), -.19 + .035 * i, .66 - .05 * i)], [.04, .014], .012)
    T([(0, .34, .10), (.18, .36, .06), (.30, .20, .05)], [.04, .03, .05], .02, sp=4); G.box((0, 0, .0), (.30, .32, .03), .01, .008); weather(G, 141, .002, 16, .02); return out(G, "rs_beast", (3600, 800, 160), (20, 50, 200), .45)
def chapel():
    """over the chapel's door: the Virgin under her canopy, two standing and two kneeling men; 2.1 m wide, 1.45 high"""
    G = Grid((-1.12, -.34, -.02), (1.12, .05, 1.42), .0115); G.apply(V(-1.1, -.05, -.02), V(1.1, .04, 1.42), .0, lambda P: np.maximum(np.abs(P[1]) - .025, np.maximum(np.sqrt((np.abs(P[0]) + .10) ** 2 + np.maximum(P[2] - .14, 0) ** 2) - 1.24, -P[2]))); throned(G, 0, -.05, .08, .94, 5, bearded=False, crowned=True); G.tube([(0, -.27, .55), (0, -.28, .68)], [.055, .045], .015); G.ell((0, -.285, .75), (.036, .042, .048), .012)
    for e in (1, -1): shaftlet(G, e * .22, .03, .98, .16, .024); robed(G, e * .42, -.10, .03, 1.08 if e < 0 else 1.04, 350 + e, .05 * e); T = lambda p, r, k=.02, **q: G.tube([(e * a, b, c) for a, b, c in p], r, k, **q); T([(.92, -.07, .06), (.80, -.11, .16), (.75, -.12, .42), (.73, -.12, .52)], [.07, .115, .095, .05], .03, sp=3); face_(G, V(e * .72, -.14, .62), .52, e, bearded=e < 0, halo=False, crowned=e > 0); T([(.76, -.13, .46), (.68, -.20, .36), (.61, -.21, .42)], [.036, .036, .026], .012); [T([(.70 + .06 * i, -.19 + .02 * i, .28), (.70 + .07 * i, -.18 + .02 * i, .05)], .010, .012, cut=True) for i in range(4)]
    G.local(I3, V(0, 0, 1.0)); [G.tube([(x - .075, -.17, .0), (x, -.19, .16 if x == 0 else .10), (x + .075, -.17, .0)], .018, .008) for x in (-.15, 0, .15)]; G.world(); weather(G, 143, .0016, 20, .015); return out(G, "rs_chapel", (9000, 2000, 260), (16, 42, 160), .42, None, .012)
def maidens():
    """nine standing figures under a corbel table, 2 m by .68"""
    G = Grid((-1.05, -.24, -.02), (1.05, .04, .70), .0095); G.box((0, .015, .34), (1.03, .015, .34), .0, .0); G.box((0, -.05, .66), (1.03, .07, .025), .006, .004); G.box((0, -.05, .010), (1.03, .07, .014), .006, .004)
    for i in range(9): x = -.92 + .23 * i; robed(G, x, -.075, .02, .58, 400 + i, .03 * math.sin(i * 1.7), bearded=i % 4 == 1); arch_(G, x, .225, 0, .54, .085, .014)
    weather(G, 145, .0012, 20, .012); return out(G, "rs_maidens", (12000, 2600, 240), (14, 38, 140), .42, None, .012)

# ---- the doors: bent iron on wood, back at y = 0 ---------------------------------------------------------------------------------------------------------------------------
def strap(b, P, r, l, taper=1.):
    """a flat band of iron, three faces wide, along points x, z"""
    P = A(P, float); n = len(P); T = np.gradient(P, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-6); N = np.stack([-T[:, 1], T[:, 0]], 1); w = np.linspace(1, taper, n)[:, None] * r; a, c = P + N * w, P - N * w; h = .008 if l == 0 else .006
    b.grid(np.stack([np.stack([a[:, 0], np.zeros(n), a[:, 1]], 1), np.stack([P[:, 0], np.full(n, -h * 1.6), P[:, 1]], 1), np.stack([c[:, 0], np.zeros(n), c[:, 1]], 1)], 1))
def spiral(c, r, a0, turns, n, s=1): t = np.linspace(0, 1, n); a = a0 + s * turns * 2 * PI * t; q = r * (1 - .80 * t); return np.stack([c[0] + q * np.cos(a), c[1] + q * np.sin(a)], 1)
def scroll():
    """fixed upper leaf of the great doors: rows of paired scrolls between beaded rails; unit square, x -.5 .. .5, z 0 .. 1 for a panel 2.3 m wide and high"""
    lods = []; W = 2.3
    for l in range(3):
        b = Build(); b.mat(mat("WOOD", (158, 172, 160))); b.box((-W / 2, -.0, 0), (W / 2, .03, W), "")
        if l < 2:
            b.mat(mat("BRONZE", (132, 112, 84))); n = (13, 7)[l]
            for z in np.linspace(.06, W - .06, 6): cbox(b, (0, -.008, z), (W / 2 - .02, .010, .016)); [b.ball((x, -.022, z), (.015, .010, .015), 5, 3) for x in np.linspace(-W / 2 + .08, W / 2 - .08, 16)] if l == 0 else None
            for i in range(5):
                z = .06 + (W - .12) * (i + .5) / 5
                for half in (-1, 1):
                    for j in range(3):
                        x = half * (.20 + .375 * j); up = 1 if (i + j) % 2 else -1; q = spiral((x, z + up * .012), .188, -half * up * .0 + (PI if half > 0 else 0), 1.55, (26, 11)[l], -half * up); strap(b, q, .0105, l, .75); b.ball((q[-1][0], -.014, q[-1][1]), (.020, .014, .020), 6 if l == 0 else 4, 3)
                        if l == 0:
                            for t, r_ in ((5, .055), (9, .045), (13, .04)): d = q[t + 1] - q[t - 1]; d /= np.linalg.norm(d); m = V(-d[1], d[0]) * (1 if half * up > 0 else -1); strap(b, [q[t], q[t] + d * r_ * .6 + m * r_ * .35, q[t] + d * r_ * .7 + m * r_ * .95, q[t] + d * r_ * .2 + m * r_ * 1.15], .009, l, .5)
                            strap(b, [(x + half * .155, z + up * .15), (x + half * .19, z + up * .185)], .012, l, .4); strap(b, [(x - half * .13, z - up * .165), (x - half * .175, z - up * .19)], .012, l, .4)
            cbox(b, (0, -.012, W / 2), (.022, .014, W / 2 - .02))
        o = b.obj("scroll", 40); o.data.transform(mathutils.Matrix.Diagonal((1 / W, 1, 1 / W, 1))); lods.append([o])
    return ship_("rs_scroll", lods, (14, 40, 160), ao=.10, ground=False)
def iron():
    """one leaf of the chapel's door, 1 m by 4 m: straps with nails, lozenges with a boss, stars of six arms with curled ends"""
    lods = []; W, H = 1., 4.
    for l in range(3):
        b = Build(); b.mat(mat("WOOD", (156, 170, 160))); b.box((-W / 2, 0, 0), (W / 2, .05, H), "")
        if l < 2:
            for x in np.linspace(-W / 2, W / 2, 6)[1:-1]: b.box((x - .004, -.001, 0), (x + .004, .004, H), "")
            b.mat(mat("IRON", (64, 62, 60)))
            for z in (.05, .93, 2.02, 2.74): cbox(b, (0, -.008, z), (W / 2 - .01, .010, .026)); [b.ball((x, -.022, z), (.013, .010, .013), 5, 3) for x in np.linspace(-.44, .44, 9)]
            for z, kind in ((.28, 0), (.62, 1), (1.22, 1), (1.52, 0), (1.78, 1), (2.26, 1), (2.50, 1), (3.00, 1), (3.28, 1), (3.58, 0), (3.84, 2)):
                for x in (-.32, 0., .32):
                    if kind == 0: strap(b, [(x, z - .12), (x + .07, z), (x, z + .12), (x - .07, z), (x, z - .12)], .009, l); b.ball((x, -.016, z), (.026, .016, .026), 6, 3); [strap(b, [(x, z + e * .12), (x + e * .03, z + e * .15)], .010, l, .5) for e in (1, -1)]
                    elif kind == 1:
                        for a in range(6 if l == 0 else 4):
                            t = a * (PI / 3 if l == 0 else PI / 2) + PI / 6; d = V(math.cos(t), math.sin(t)); q = V(-d[1], d[0]); c = V(x, z); strap(b, [c, c + d * .10], .010, l, .8)
                            if l == 0: [strap(b, [c + d * .085, c + d * .125 + q * e * .022, c + d * .118 + q * e * .050, c + d * .092 + q * e * .046], .009, l, .5) for e in (1, -1)]
                        b.ball((x, -.018, z), (.030, .018, .030), 6, 3)
                    else: strap(b, [(x - .10, z + .08), (x, z - .06), (x + .10, z + .08)], .010, l)
        o = b.obj("iron", 40); o.data.transform(mathutils.Matrix.Diagonal((1 / W, 1, 1 / H, 1))); lods.append([o])
    return ship_("rs_iron", lods, (12, 36, 150), ao=.10, ground=False)
S_ = dict(tymp=tympanum, lintel=lintel, scenes=scenes, gable=gable, hcap=hcap, beast=beast, chapel=chapel, maidens=maidens, scroll=scroll, iron=iron, **{f"col{i}": (lambda i=i: column(i)) for i in range(5)}, **{f"seat{i}": (lambda i=i: seat(i)) for i in range(5)})
if __name__ == "__main__":
    names, shot = args()
    for n in names or list(S_):
        reset(); t0 = __import__("time").time(); S_[n]()
        if shot:
            ob = [o for o in bpy.context.scene.objects if o.type == "MESH"]
            for o in ob:
                if not o.name.endswith("_0") and len(ob) > 1 and n not in ("scroll", "iron"): o.hide_render = True
            clay = bpy.data.materials.new("clay"); clay.use_nodes = True; clay.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.20, .19, .17, 1); show = [o for o in ob if not o.hide_render][:1] + [o for o in ob if o.name.endswith("_hood")]; [setattr(o, "hide_render", False) for o in show]
            for o in show: k = len(o.data.materials); [o.data.materials.__setitem__(i, clay) for i in range(k)]
            P = np.array([o.matrix_world @ mathutils.Vector(c) for o in show for c in o.bound_box]); lo, hi = P.min(0), P.max(0); c = (lo + hi) / 2; w, h = hi[0] - lo[0], hi[2] - lo[2]; res = (1400, max(300, int(1400 * h / w))) if w > h else (max(300, int(1100 * w / h * 1.2)), 1100); d = max(w, h) * 1.75; preview(os.path.join(shot, n + ".png"), show, tuple(c + V(-.18, -1., .02) * d), tuple(c), res, 12)
        print("TIME", n, round(__import__("time").time() - t0, 1), flush=True)
