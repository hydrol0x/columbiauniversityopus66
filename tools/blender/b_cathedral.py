"""Carved stone of the Cathedral of St John the Divine: column saints, Christ in glory, the frieze of small figures, foliage, crockets, capitals, shields, doors, lettering.
Wall pieces have their back plane near y = 0 and look along -Y. b_cathedral.cpp stamps them into the portals by name (src/gothic.h, Carver).
blender -b -P tools/blender/b_cathedral.py -- [OUTDIR] [names] [--shot DIR]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clothlib import *
from sculptlib import *
from sculptlib import ship as ship_
import glyphs, bpy, mathutils
CS = "CATHSTONE"; UP = V(0, 0, 1); I3 = np.eye(3)
def stone(): return mat(CS)
def weather(G, seed, amp=.0022, chips=26, big=.02):
    """a century of rain: blunt edges, tool marks, spalls on what stands out"""
    G.blur(1); G.rough(amp, 26., seed); G.rough(amp * .55, 74., seed + 1); rs = np.random.RandomState(seed + 5); P, Q = G.nets(2); N = G.normal(P, 2.5 * G.h); q = G.sample(P + N * big * 1.6); w = np.clip(q / (big * 1.6) - .80, 0, 1) ** 2 + 1e-6
    for i in rs.choice(len(P), min(chips, len(P)), p=w / w.sum(), replace=False): G.ell(P[i] + N[i] * big * .55, big * rs.uniform(.45, 1.05, 3), G.h * 1.2, cut=True)
def ship(name, lods, dist=(25, 70, 400), ao=.30): return ship_(name, lods, dist, ao=ao, ground=False)
def tris(G, name, t, dist=(25, 70, 400), ao=.30, w=None, sc=None):
    out = [[o] for o in G.mesh(name, stone(), list(t), w)]
    if sc: [o.data.transform(mathutils.Matrix.Diagonal((*sc, 1))) for q in out for o in q]
    return ship(name, out, dist, ao)

# ---- the saints ----------------------------------------------------------------------------------------------------------------------------------------------------
def beard(G, k, chin, long, seed, wid=.17):
    rs = np.random.RandomState(seed); G.local(I3, chin, k); G.ell((0, -.20, .02), (.20, .15, .13), .05)
    for x in np.linspace(-wid, wid, 7): e = -long * (1 - 1.4 * abs(x) ** 1.0) + rs.uniform(-.05, .05); G.tube([(x * 1.05, -.17 - .16 * (1 - (x / wid) ** 2), .12), (x * 1.10 + rs.uniform(-.02, .02), -.24 - .12 * (1 - (x / wid) ** 2), -.10), (x * .55 + rs.uniform(-.03, .03), -.22 - .04 * long, e)], [.055, .062, .018], .022, sp=5)
    for s in (1, -1): G.tube([(s * .02, -.40, .262), (s * .10, -.37, .235), (s * .15, -.31, .13)], [.022, .026, .016], .02, sp=3)
    G.world()
def hair(G, k, chin, long, seed, vol=1.):
    rs = np.random.RandomState(seed); G.local(I3, chin, k); G.ell((0, .10, .70), (.345 * vol, .41, .35), .02)
    for s in (1, -1):
        for i in range(6): a = .15 + i * .30; x, y = s * .31 * math.cos(a * .7) * vol + s * .02, -.08 + .34 * math.sin(a); G.tube([(s * .10, -.10 + .1 * i * .5, 1.0), (x, y - .06, .80), (x * 1.12 + rs.uniform(-.02, .02), y, .45), (x * 1.08 + rs.uniform(-.03, .03), y + .04, .45 - long * .55), (x * 1.15, y + .02, .45 - long)], [.05, .085, .085, .075, .03], .02, sp=5)
    G.world()
def crown(G, k, chin):
    def f(P):
        x, y, z = G.inv(P); y = y - .04; r = np.sqrt((x / .37) ** 2 + (y / .43) ** 2); th = np.arctan2(x, -y); top = 1.00 + .15 * np.abs(np.cos(th * 4)) ** 2.5; return np.maximum(np.abs(r - 1) * .38 - .045, np.maximum(.76 - z, z - top)) * k
    G.local(I3, chin, k); c = G.tr((0, .04, .95)); G.world(); G.local(I3, chin, k); G.apply(c - .45 * k * 1.2, c + .45 * k * 1.2, .004, f); G.world()
def veil(G, k, chin, seed):
    G.local(I3, chin, k); g = lambda P: G.inv(P)
    def f(P):
        x, y, z = g(P); q = np.sqrt((x / .40) ** 2 + ((y - .10) / .46) ** 2 + ((z - .62) / .47) ** 2); d = (q - 1) * .40; lo = np.sqrt((x / (.40 + .30 * np.clip(.62 - z, 0, 2))) ** 2 + ((y - .14) / (.44 + .12 * np.clip(.62 - z, 0, 2))) ** 2) - 1; d = np.where(z < .62, lo * .40, d) + .018 * np.sin(np.arctan2(x, -y) * 13 + z * 3) * np.clip(.9 - z, 0, 1); face = np.maximum(np.abs(x) - .235 - .10 * np.clip(.1 - z, 0, 1), y + .02); face = np.maximum(face, z - .86); return np.maximum(np.maximum(d, -face), -.62 - z) * k
    c = G.tr((0, .1, .3)); G.apply(c - 1.05 * k, c + 1.05 * k, .008, f); G.world()
def lines(G, L_, amp=.017, k=.02):
    """ropes of cloth laid over the front: each a list of points x, z (thrown onto the surface) and a radius"""
    for pts, r in L_:
        p = spline(np.asarray(pts, float), 5); o = np.stack([p[:, 0], np.full(len(p), -1.), p[:, 1]], 1); h, ok = G.hit(o, (0, 1, 0), 2.0); h = h[ok]
        if len(h) > 2: n = len(h); G.tube(h + V(0, r * .35, 0), r * np.sin(np.linspace(.35, PI - .35, n)) ** .7, k)
def saint(kind, h=.0125):
    """0 lawgiver with tablets, 1 woman with a jar, 2 patriarch with a staff, 3 king with a harp, 4 prophet with a scroll, 5 woman with a book, 6 John with book and pen"""
    rs = np.random.RandomState(kind + 40); fem = 1. if kind in (1, 5) else 0.; k = .272; chin = V(0, -.055, 1.895 if not kind == 3 else 1.875); G = Grid((-.46, -.42, -.03), (.46, .33, 2.30), h); sw = [1, -1, 1, -1, 1, -1, 1][kind]
    # gown, falling straight like the shafts behind it
    n = [15, 19, 17, 16, 18, 21, 17][kind]; lean = .035 * sw; gown = [(0, 0, .0, .262, .215), (.30, 0, .01, .240, .195), (.85, lean, .0, .205, .165), (1.10, lean, .0, .196, .150), (1.34, 0, -.005, .212, .152), (1.58, 0, .0, .236, .140), (1.72, 0, .01, .205, .122), (1.80, 0, .01, .120, .095), (1.86, 0, .01, .085, .080)]
    cloth(G, gown, pleats(n, lambda z: np.interp(z, [0, .5, 1.1, 1.5, 1.75], [.066, .056, .034, .018, .0]), kind + 3, .22, .62, .45), None, None, lambda th: .02 * np.sin(th * 7 + kind))
    for s in (1, -1): shoe(G, (s * .09, -.02, .10), (s * .115, -.27, .012), .235, s, False)
    head(G, rot((0, 0, 1), 7 * sw) @ rot((1, 0, 0), 5), chin, k, fem=fem, age=.2 if fem else .9, eyes=1., ears=not fem, deep=.02)
    # cloak: open in front, thrown over one arm
    op = lambda z: np.interp(z, [0, .9, 1.45, 1.75, 1.9], [.95, .80, .42, .55, .9]); hem = [.34, .22, .46, .16, .30, .40, .24][kind]; cl = [(hem, 0, .02, .292, .232), (.8, lean, .01, .262, .200), (1.2, lean, .005, .250, .182), (1.5, 0, .0, .268, .172), (1.68, 0, .01, .248, .150), (1.78, 0, .02, .165, .120), (1.86, 0, .03, .115, .105)]
    cloth(G, cl, pleats(13, lambda z: np.interp(z, [hem, 1.0, 1.6, 1.8], [.056, .040, .020, .0]), kind + 9, .3, .6, .4, .5 * sw), lambda z: (op(z), np.full_like(z, 9.)), .045, lambda th: .10 * np.sin(th * 1.0 * sw) + .025 * np.sin(th * 9), k=.008); edge(G, cl, lambda z: float(op(z)), hem + .06, 1.70, .013, 16, .0, .012)
    # hands and what they hold
    shR, shL = V(-.235, .01, 1.66), V(.235, .01, 1.66); D = dict(
        a=((-.30, -.06, 1.30), (-.10, -.27, 1.30), (.31, -.04, 1.28), (.13, -.27, 1.18)), b=((-.31, -.04, 1.30), (-.24, -.27, 1.42), (.30, -.05, 1.29), (.05, -.27, 1.25)), c=((-.30, -.05, 1.31), (-.05, -.25, 1.42), (.30, -.05, 1.31), (.06, -.26, 1.16)))
    elR, wrR, elL, wrL = (V(*q) for q in D["abcbacb"[kind]])
    if kind == 5: wrR = V(-.12, -.27, 1.36)
    for sh, el, wr, sd in ((shR, elR, wrR, 3), (shL, elL, wrL, 7)): G.tube([sh + V(-np.sign(sh[0]) * .05, 0, .03), sh], [.075, .092], .06); sleeve(G, sh, el, wr, (.095, .094, .092, .098, .104), .020, sd + kind, .035, .86); G.tube([lerp(el, wr, .80), lerp(el, wr, 1.02)], [.050, .036], .008)
    lines(G, [([(sw * -.20, 1.10), (sw * -.02, .95), (sw * .14, 1.02)], .020), ([(sw * -.20, 1.00), (.0, .80), (sw * .15, .86)], .022), ([(sw * -.19, .86), (sw * .02, .62), (sw * .15, .66)], .020), ([(sw * -.16, 1.52), (sw * .0, 1.38), (sw * .10, 1.40)], .016), ([(sw * -.20, 1.17), (sw * -.03, 1.05), (sw * .13, 1.13)], .019), ([(sw * -.18, .74), (sw * .04, .48), (sw * .14, .52)], .019), ([(sw * -.10, .60), (sw * .06, .33), (sw * .13, .36)], .016), ([(-.17, 1.62), (-.02, 1.50), (.14, 1.60)], .014), ([(sw * .13, 1.56), (sw * .02, 1.44), (sw * -.06, 1.46)], .012)])
    fing = lambda w, z, p, s: hand(G, w, z, p, .185, (.5, .55, .6, .6), 0, (.5, .4), s)
    if kind == 0:
        R = rot((0, 0, 1), 10) @ rot((1, 0, 0), -10)
        for x in (-.075, .075): c = V(.02, -.300, 1.34) + R @ V(x, 0, 0); G.box(c, (.070, .022, .125), .010, .004, R); G.tube([c + R @ V(0, 0, .10), c + R @ V(0, 0, .125)], .068, .004, flat=(R @ V(0, 1, 0), .34))
        fing(wrR, (.5, -.35, -.2), (.4, .4, .8), 1); fing(wrL, (-.7, -.3, .1), (0, .5, .9), -1); hair(G, k, chin, .62, 4); beard(G, k, chin, .92, 5)
    elif kind == 1:
        c = V(.035, -.315, 1.24); G.ell(c, (.090, .080, .105), .01); G.tube([c + V(0, 0, .07), c + V(0, 0, .15), c + V(0, 0, .19)], [.052, .034, .058], .012); G.tube([c + V(0, 0, -.13), c + V(0, 0, -.08)], [.052, .04], .01); fing(wrR, (.6, -.3, .1), (.3, .9, 0), 1); fing(wrL, (-.6, -.3, .2), (0, .6, .8), -1); hair(G, k, chin, .30, 6, .95); veil(G, k, chin, 1)
    elif kind == 2:
        G.tube([(-.255, -.31, .02), (-.245, -.315, 1.2), (-.235, -.305, 1.98)], [.017, .018, .020], .004); G.ell((-.235, -.305, 2.0), (.035, .035, .045), .01); fing(V(-.19, -.27, 1.40), (-.25, -.8, .25), (-.7, -.3, 0), 1); G.box((.06, -.300, 1.26), (.075, .028, .105), .008, .004, rot((0, 0, 1), -8)); fing(wrL + V(0, 0, -.05), (-.6, -.4, .2), (0, .5, .8), -1); hair(G, k, chin, .55, 8, 1.03); beard(G, k, chin, .62, 9)
    elif kind == 3:
        c = V(.09, -.30, 1.34); G.tube([c + V(-.08, 0, -.15), c + V(.10, 0, -.08), c + V(.12, 0, .10), c + V(.05, 0, .17), c + V(-.06, 0, .14)], [.020, .022, .020, .018, .020], .008, sp=5); G.tube([c + V(-.06, 0, .14), c + V(-.09, 0, 0), c + V(-.08, 0, -.15)], .020, .008, sp=4)
        for i in range(5): t = i / 5; G.tube([c + V(-.05 + .13 * t, 0, .14 - .01 * i), c + V(-.05 + .13 * t, 0, -.13 + .05 * t)], .0075, .002)
        fing(V(-.10, -.27, 1.36), (.7, -.3, .1), (.3, .9, 0), 1); fing(V(.10, -.27, 1.18), (-.4, -.5, .2), (0, .5, .8), -1); hair(G, k, chin, .50, 11); beard(G, k, chin, .42, 12); crown(G, k, chin)
    elif kind == 4:
        G.tube([(-.10, -.315, 1.46), (-.10, -.315, 1.40)], [.036, .036], .004); p = spline(A([(-.10, -.325, 1.40), (-.07, -.335, 1.22), (-.02, -.320, 1.02), (.01, -.300, .84), (.05, -.290, .74)]), 6); G.tube(p, .062, .004, flat=((0, 1, 0), .22)); G.tube([(.02, -.29, .74), (.10, -.29, .74)], .026, .004)
        fing(wrR + V(0, 0, .05), (.3, -.6, .5), (.6, .6, 0), 1); fing(wrL, (-.75, -.25, .3), (.0, .8, .3), -1); hair(G, k, chin, .78, 14, 1.05); beard(G, k, chin, 1.05, 15)
    elif kind == 5:
        G.box((.04, -.300, 1.27), (.080, .030, .115), .008, .004, rot((0, 1, 0), 6)); G.box((.04, -.318, 1.27), (.055, .020, .088), .004, .003, rot((0, 1, 0), 6)); fing(wrR, (.6, -.2, .5), (.5, .8, 0), 1); fing(wrL, (-.7, -.3, .1), (0, .5, .9), -1); hair(G, k, chin, .95, 16); G.local(I3, chin, k); G.tube([(-.3, -.15, .86), (0, -.33, .90), (.3, -.15, .86)], .03, .02, sp=4); G.world()
    else:
        G.box((.10, -.300, 1.30), (.095, .035, .130), .008, .004, rot((0, 1, 0), -10)); G.box((.10, -.330, 1.30), (.070, .014, .100), .004, .003, rot((0, 1, 0), -10)); fing(V(-.16, -.28, 1.44), (.25, -.35, .9), (.2, -.9, 0), 1); fing(wrL, (-.5, -.4, .5), (-.2, .5, .8), -1); hair(G, k, chin, .72, 18); beard(G, k, chin, .30, 19, .15)
    G.box((0, .0, .0), (.26, .23, .025), .01, .006); weather(G, kind + 1, .0018, 30, .018); return G
FACE = lambda P: np.clip((P[:, 2] - 1.75) / .1, 0, 1) * .5 + .5 * np.clip((-P[:, 1] - .1) / .15, 0, 1)
def saints(i): G = saint(i); return tris(G, "cath_john" if i == 6 else f"cath_saint{i}", (8400, 1300, 220), (14, 40, 200), .42, FACE, (.80, .90, 1.))

# ---- Christ in glory, the group of the side portals, beast, frieze ------------------------------------------------------------------------------------------------
def majesty():
    """seated, both arms lifted outwards, mantle over the knees; no throne to be seen, only a cushion of cloth"""
    G = Grid((-1.25, -.66, -.02), (1.25, .16, 3.0), .0165); k = .40; chin = V(0, -.20, 2.30); T = lambda p, r, kk=.04, **q: G.tube([V(*a) for a in p], r, kk, **q)
    T([(0, -.02, .98), (0, -.05, 1.35), (0, -.07, 1.80), (0, -.05, 2.02)], [.33, .27, .30, .22], .10, sp=3, flat=((0, 1, 0), .74)); T([(-.33, -.03, 1.98), (0, -.05, 2.10), (.33, -.03, 1.98)], [.13, .16, .13], .12); T([(0, -.08, 2.05), (0, -.12, 2.30)], [.12, .11], .05)
    for s in (1, -1):
        T([(s * .17, -.06, 1.02), (s * .25, -.44, 1.00), (s * .23, -.42, .55), (s * .19, -.36, .10)], [.21, .19, .145, .13], .08, sp=4); shoe(G, (s * .17, -.36, .11), (s * .20, -.58, .03), .27, s, False)
        sh, el, wr = V(s * .36, -.05, 1.98), V(s * .70, -.16, 1.72), V(s * .98, -.32, 2.02 if s > 0 else 1.92); sleeve(G, sh, el, wr, (.135, .13, .13, .15, .17), .030, 5 + s, .10, .80); G.tube([lerp(el, wr, .72), wr], [.066, .050], .01); hand(G, wr, (s * .35, -.15, 1), (0, -1, 0), .27, (.15, .15, .2, .25), .05, (.2, .2), -s)
        for i in range(5): t = i / 4; T([(s * (.50 + .06 * math.sin(i * 2.1)), -.05 - .05 * t, 1.55 - .16 * i), (s * (.47 + .05 * t), -.10, 1.05 - .12 * i), (s * (.44 + .10 * t), -.12, .42 - .06 * i)], [.035, .05, .03], .05, sp=3)      # the mantle falls beside him
    for i in range(9): x = -.24 + .06 * i; T([(x * .8, -.30, .95), (x, -.36 - .03 * math.cos(i * 2.2), .55), (x * 1.18, -.37, .09)], [.030, .045, .050], .035, sp=3)      # pleats between the shins
    T([(-.28, -.24, .52), (0, -.27, .50), (.28, -.24, .52)], [.17, .19, .17], .08); T([(-.24, -.20, .14), (0, -.23, .12), (.24, -.20, .14)], [.12, .13, .12], .06)
    for i in range(6): z = 1.12 - .125 * i; w = .30 - .018 * i; T([(-w, -.52 + .012 * i, z), (-w * .5, -.545 + .02 * i, z - .13), (0, -.55 + .025 * i, z - .19), (w * .5, -.545 + .02 * i, z - .13), (w, -.52 + .012 * i, z)], [.018, .034, .038, .034, .018], .028, sp=3)      # swags from knee to knee
    for i in range(7): a = -.30 + .10 * i; T([(a, -.26 + .5 * a * a, 2.00), (a * .55 + .04, -.34, 1.70), (a * .5 + .05, -.30, 1.28), (a * .9, -.34, 1.06)], [.020, .030, .026, .022], .030, sp=3)
    T([(-.36, -.16, 2.0), (-.12, -.33, 1.72), (.16, -.33, 1.38), (.34, -.30, 1.10)], [.05, .060, .062, .05], .03, sp=4); T([(-.34, -.20, 1.86), (-.10, -.34, 1.58), (.12, -.33, 1.28), (.24, -.36, 1.08)], [.035, .042, .044, .035], .03, sp=4); T([(-.30, -.28, 1.12), (0, -.34, 1.10), (.30, -.28, 1.12)], [.05, .05, .05], .04)
    head(G, rot((1, 0, 0), 8), chin, k, age=.6, deep=.02); hair(G, k, chin, .75, 3); beard(G, k, chin, .45, 5); crown(G, k, chin); G.apply(V(-.5, -.1, 2.0), V(.5, .1, 3.0), .01, lambda P: np.maximum(np.sqrt(P[0] ** 2 + (P[2] - 2.50) ** 2) - .37, np.abs(P[1] - .03) - .03)); weather(G, 31, .003, 30, .03); return tris(G, "cath_majesty", (9000, 1800, 300), (30, 80, 300), .5, lambda P: np.clip((P[:, 2] - 2.1) / .2, 0, 1))
def small(G, x, z, h, seed, y=-.06, lean=0.):
    """little robed figure in the round, h high"""
    rs = np.random.RandomState(seed); s = h / 2.2; w = .23 * s * rs.uniform(.9, 1.1); T = lambda a, b, c: V(x + a * s + lean * c * s, y + b * s, z + c * s); G.tube([T(0, 0, .04), T(0, 0, .9), T(0, 0, 1.45), T(0, 0, 1.75)], [.27 * s, .21 * s, .23 * s, .11 * s], .05 * s, sp=3); G.ell(T(0, -.02, 2.03), (.115 * s, .14 * s, .165 * s), .03 * s); G.ell(T(0, .03, 2.08), (.14 * s, .15 * s, .15 * s), .02 * s); G.ell(T(0, -.15, 2.0), (.03 * s, .05 * s, .05 * s), .02 * s)
    if rs.rand() < .6: G.ell(T(0, -.12, 1.86), (.075 * s, .06 * s, .13 * s), .03 * s)
    for i in range(6): a = (i - 2.5) * .40 + rs.uniform(-.1, .1); G.tube([T(.26 * math.sin(a), -.26 * math.cos(a), .05), T(.18 * math.sin(a), -.20 * math.cos(a), 1.0 + rs.uniform(-.2, .3))], [.024 * s, .012 * s], .03 * s, cut=True)
    u = rs.uniform(1.15, 1.6, 2); v = rs.uniform(-.12, .12, 2)
    for i, q in enumerate((1, -1)): G.tube([T(q * .22, 0, 1.62), T(q * .30, -.06, 1.28), T(v[i], -.30, u[i])], [.085 * s, .085 * s, .06 * s], .03 * s)
    G.tube([T(-.2, -.18, 1.55), T(.05, -.24, 1.2), T(.2, -.16, .8)], [.03 * s, .05 * s, .03 * s], .03 * s, sp=3)
def rood():
    G = Grid((-1.15, -.34, -.02), (1.15, .10, 2.65), .0145); G.box((0, 0, 1.30), (.085, .05, 1.28), .012, .004); G.box((0, 0, 1.95), (.92, .05, .080), .012, .004); [G.box((s * .92, 0, 1.95), (.05, .055, .13), .02, .01) for s in (1, -1)]; G.box((0, 0, 2.58), (.13, .055, .05), .02, .01)
    H = V(0, -.13, 2.16); G.ell(H, (.085, .105, .13), .02); G.ell(H + V(0, .04, .02), (.115, .11, .13), .02); G.ell(H + V(0, -.06, -.12), (.06, .05, .08), .02); G.tube([(0, -.10, 1.88), (0, -.12, 1.62), (.02, -.10, 1.38)], [.155, .125, .115], .06, sp=3)
    for s in (1, -1): arm(G, (s * .15, -.10, 1.92), (s * .46, -.09, 1.98), (s * .76, -.08, 1.97), .7, (0, -1, 0)); hand(G, (s * .76, -.08, 1.97), (s, 0, 0), (0, -1, 0), .13, side=-s); leg(G, (s * .065, -.09, 1.36), (s * .06, -.19, .98), (s * .025, -.10, .60), (0, -1, 0), .7)
    cloth(G, [(1.10, .01, -.11, .155, .10), (1.38, .01, -.10, .145, .11)], pleats(9, lambda z: 0 * z + .02, 3), k=.02); small(G, -.62, .0, 1.42, 3, -.10, .02); small(G, .62, .0, 1.42, 8, -.10, -.02); weather(G, 33, .0024, 24, .022); return tris(G, "cath_rood", (6000, 1300, 240), (28, 70, 260), .4)
def beast():
    """winged ox, leaping towards the middle (-x)"""
    G = Grid((-.95, -.24, -.95), (.95, .06, 1.15), .0145); T = lambda p, r, k=.04, **q: G.tube([(a, -b, c) for a, b, c in p], r, k, **q)
    T([(-.30, .02, .42), (.0, .03, .18), (.30, .02, -.20)], [.17, .20, .17], .08, sp=4); T([(-.30, .03, .45), (-.46, .05, .72)], [.15, .11], .06); T([(-.46, .06, .74), (-.62, .08, .70), (-.74, .08, .62)], [.12, .095, .07], .04, sp=3); [T([(-.44 + .05 * s, .10, .86), (-.44 + .16 * s, .10, .96), (-.42 + .15 * s, .09, 1.07)], [.035, .028, .012], .02, sp=3) for s in (1, -1)]; T([(-.36, .10, .80), (-.24, .10, .84)], [.045, .02], .02)
    T([(-.32, .08, .38), (-.62, .10, .32), (-.70, .08, .06), (-.76, .08, .0)], [.095, .065, .042, .05], .04, sp=3); T([(-.22, .06, .26), (-.44, .08, .08), (-.44, .08, -.20), (-.50, .08, -.26)], [.09, .065, .042, .05], .04, sp=3); T([(.30, .06, -.18), (.14, .10, -.44), (.28, .08, -.68), (.20, .08, -.78)], [.125, .08, .045, .05], .05, sp=3); T([(.38, .04, -.24), (.40, .06, -.52), (.56, .06, -.72), (.50, .06, -.82)], [.11, .07, .045, .05], .05, sp=3); T([(.44, .02, -.16), (.62, .03, -.12), (.60, .03, .10), (.72, .03, .18)], [.03, .022, .022, .05], .02, sp=5)
    for i in range(9): t = i / 8; a = V(-.18 + .30 * t, 0, .46 - .30 * t); L_ = .72 - .34 * t; d = V(math.cos(.45 + .30 * t), 0, math.sin(.95 - .55 * t)); b = a + d / np.linalg.norm(d) * L_; T([(a[0], .10, a[2]), ((a[0] + b[0]) / 2 - .03, .13, (a[2] + b[2]) / 2 + .05), (b[0], .05, b[2])], [.060, .055, .018], .010, sp=4, flat=((0, 1, 0), .5))
    T([(-.26, .10, .50), (-.10, .14, .38), (.10, .12, .16)], [.05, .08, .05], .03, sp=3); weather(G, 35, .0024, 18, .02); return tris(G, "cath_beast", (4200, 900, 200), (26, 70, 260), .3)
def frieze():
    G = Grid((-1.62, -.30, -.02), (1.62, .04, .98), .0115); G.box((0, .02, .47), (1.60, .05, .47), .0, .0); rs = np.random.RandomState(6); x = -1.50; i = 0
    while x < 1.52: h = rs.uniform(.74, .88) if rs.rand() < .8 else rs.uniform(.52, .62); small(G, x, .03, h, 60 + i, -.115 + rs.uniform(-.02, .02), rs.uniform(-.05, .05)); x += rs.uniform(.155, .215); i += 1
    G.box((0, -.10, .015), (1.60, .10, .03), .008, .01); weather(G, 37, .0018, 24, .015); return tris(G, "cath_frieze", (6400, 1600, 240), (20, 55, 200), .30)

# ---- ornament -----------------------------------------------------------------------------------------------------------------------------------------------------
def leaf(G, c, d, n, L_, w, seed=0, bend=.25, lobes=5, th=.10, k=.02):
    """lobed oak-like leaf on the surface: root c, direction d, normal n; veins cut, tips curling forward"""
    d = unit(L(d)); n = unit(L(n)); s = np.cross(d, n); c = L(c); q = lambda a, b, h: c + d * a * L_ + s * b * w + n * (h * L_ + bend * L_ * (a ** 2 * .9 - .35 * abs(b) ** 2 * .2))
    G.tube([q(0, 0, .02), q(.5, 0, .06), q(.95, 0, .03)], [.10 * L_, .15 * L_, .06 * L_], k, sp=3, flat=(n, .55))
    for i in range(lobes):
        a = .16 + .62 * i / max(lobes - 1, 1); l = math.sin(PI * (.22 + .62 * i / max(lobes - 1, 1)))
        for e in (1, -1): G.tube([q(a, 0, .05), q(a + .10, e * .30 * l, .08), q(a + .17, e * .56 * l, .04)], [th * L_, th * L_ * 1.05, th * L_ * .62], k, sp=3, flat=(n, .55))
    G.tube([q(.02, 0, .17), q(.5, 0, .19), q(.9, 0, .15)], .018 * L_, .01 * L_, cut=True, sp=3)
class Facets:
    """small faceted pieces for what repeats by the hundred: a leaf is sixteen triangles, a berry four"""
    def __init__(s): s.P = []; s.T = []
    def add(s, P, T): n = len(s.P); s.P += [tuple(map(float, p)) for p in P]; s.T += [tuple(i + n for i in t) for t in T]
    def leaf(s, c, d, n, L_, w, rise=.10, curl=.30, fine=True):
        """root c, direction d, facing n; the lobes' tips and the end of the leaf come forward"""
        d = unit(L(d)); n = unit(L(n) - d * (L(n) @ d)); e = np.cross(n, d); c = L(c); q = lambda a, b, h: c + d * a * L_ + e * b * w + n * h * L_
        if fine:
            M = [q(0, 0, .02), q(.30, 0, rise * 1.3), q(.60, 0, rise * 1.6), q(1, 0, curl)]; S_ = [q(.10, .20, .05), q(.24, .50, curl * .6), q(.38, .24, .04), q(.58, .46, curl * .7), q(.72, .20, .05)]; T = [(0, 1, 4), (4, 1, 5), (5, 1, 6), (6, 1, 2), (6, 2, 7), (7, 2, 8), (8, 2, 3)]
        else: M = [q(0, 0, .02), q(.5, 0, rise * 1.6), q(1, 0, curl)]; S_ = [q(.40, .46, .08)]; T = [(0, 1, 3), (3, 1, 2)]
        mir = lambda v: v - e * 2 * ((v - c) @ e); k = len(M)
        s.add(M + S_, [t[::-1] for t in T]); s.add(M + [mir(v) for v in S_], T)
    def berry(s, c, r, n=(0, -1, 0)): c = L(c); n = L(n); s.add([c + V(r, 0, 0), c + V(0, 0, r), c - V(r, 0, 0), c - V(0, 0, r), c + n * r * 1.1], [(0, 4, 1), (1, 4, 2), (2, 4, 3), (3, 4, 0)][::1])
    def stem(s, P, r, n=(0, -1, 0)):
        P = [L(p) for p in P]; n = L(n); Q = []
        for i, p in enumerate(P): t = unit(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]); e = np.cross(n, t); Q += [p + e * r, p + n * r * 1.2, p - e * r]
        s.add(Q, [f for i in range(len(P) - 1) for a in (0, 1) for f in ((3 * i + a, 3 * i + a + 1, 3 * i + a + 4), (3 * i + a, 3 * i + a + 4, 3 * i + a + 3))])
    def obj(s, name, m=None):
        P = np.array(s.P); T = np.array(s.T); return mesh_obj(name, P, T, m or stone())
def foliage():
    """undulating stem with leaves and berries: one wave of a running band, tiles in x, one high; faceted, about 130 / 40 / 8 triangles"""
    z = lambda x: .5 + .22 * math.sin(2 * PI * x); out = []
    for l in range(3):
        f = Facets()
        if l == 0: f.stem([(x, -.05, z(x)) for x in np.linspace(-.5, .5, 9)], .055)
        for e, x0 in ((1, -.25), (-1, .25)):
            f.leaf((x0 - .16, -.08, .5 + e * .16), (.62, -.10, -e * .72), (0, -1, 0), .70, .62, .12, .34, l < 2)
            if l == 0: f.leaf((x0 + .02, -.08, .5 + e * .20), (.75, -.1, e * .62), (0, -1, 0), .36, .36, .14, .36)
            if l < 2: [f.berry((x0 + .21 + .07 * math.cos(a), -.10, .5 - e * .26 + .07 * math.sin(a)), .062) for a in ((0, 2.1, 4.2) if l == 0 else (1,))]
        out.append([f.obj("fol")])
    return ship("cath_foliage", out, (14, 40, 120), .25)
def ball():
    G = Grid((-.62, -.62, -.12), (.62, .12, 1.12), .03)
    for a in range(4): t = a * PI / 2 + .4; G.tube([(.10 * math.cos(t), -.05, .5 + .10 * math.sin(t)), (.34 * math.cos(t), -.22, .5 + .34 * math.sin(t)), (.26 * math.cos(t), -.48, .5 + .26 * math.sin(t))], [.14, .20, .09], .05, sp=3)
    G.ell((0, -.34, .5), .22, .02); G.tube([(-.6, .0, .5), (.6, .0, .5)], .20, .08); weather(G, 43, .008, 0); return tris(G, "cath_ball", (170, 48, 12), (14, 40, 120), .3)
def crocket_():
    """stem springing from the edge and rolling over into a knot of leaves: origin on the edge, out = -y, up along the edge = +z"""
    G = Grid((-.52, -1.12, -.50), (.52, .22, .62), .026); G.tube([(0, .10, -.40), (0, -.14, -.30), (0, -.42, -.10), (0, -.62, .16)], [.20, .17, .13, .13], .05, sp=4, flat=((1, 0, 0), 1.25)); G.tube([(0, -.60, .10), (0, -.70, .32), (0, -.88, .38), (0, -1.0, .22), (0, -.92, .06)], [.17, .19, .19, .16, .10], .05, sp=4, flat=((1, 0, 0), 1.5))
    for s in (1, -1): G.tube([(s * .08, -.45, .0), (s * .28, -.62, .24), (s * .36, -.80, .28), (s * .32, -.92, .12)], [.08, .13, .14, .07], .04, sp=4); G.tube([(s * .06, -.05, -.34), (s * .20, -.25, -.12), (s * .26, -.36, .02)], [.07, .09, .04], .04, sp=3)
    G.tube([(0, -.55, .30), (0, -.80, .58), (0, -1.05, .42)], .035, .03, cut=True, sp=4); weather(G, 45, .008, 4, .06); return tris(G, "cath_crocket", (260, 64, 16), (14, 45, 120), .4)
def finial_():
    G = Grid((-.42, -.42, -.03), (.42, .42, 1.10), .019); G.tube([(0, 0, 0), (0, 0, .95)], [.085, .06], .03); G.ell((0, 0, 1.0), (.10, .10, .09), .04); G.ell((0, 0, .22), (.13, .13, .05), .03)
    for lv, z, r, s in ((0, .40, .30, 1.), (1, .72, .21, .72)):
        for a in range(4): t = a * PI / 2 + (PI / 4 if lv else 0); d = V(math.cos(t), math.sin(t), 0); e = V(-d[1], d[0], 0); G.tube([d * .04 + UP * (z - .16 * s), d * r * .7 + UP * (z - .02), d * r + UP * (z + .10 * s), d * r * 1.12 + UP * (z + .01)], [.06 * s, .085 * s, .095 * s, .05 * s], .03, sp=4); [G.tube([d * r * .6 + UP * (z - .04), d * r * .85 + e * q * .12 * s + UP * (z + .05), d * r * 1.0 + e * q * .15 * s + UP * (z - .02)], [.05 * s, .06 * s, .03 * s], .03, sp=3) for q in (1, -1)]
    weather(G, 47, .006, 5, .04); return tris(G, "cath_finial", (620, 150, 30), (16, 50, 140), .4)
def rosette():
    G = Grid((-1.05, -.52, -1.05), (1.05, .10, 1.05), .034)
    for a in range(6): t = a * PI / 3; G.tube([(.2 * math.cos(t), -.12, .2 * math.sin(t)), (.62 * math.cos(t), -.30, .62 * math.sin(t)), (.90 * math.cos(t), -.12, .90 * math.sin(t))], [.18, .27, .13], .05, sp=3, flat=((0, 1, 0), .7)); u = t + PI / 6; G.tube([(.3 * math.cos(u), -.05, .3 * math.sin(u)), (.8 * math.cos(u), -.08, .8 * math.sin(u))], [.12, .10], .05)
    G.ell((0, -.30, 0), (.22, .18, .22), .03); weather(G, 49, .01, 0); return tris(G, "cath_rosette", (300, 80, 20), (14, 45, 120), .4)
def cap():
    """bell with two rows of leaves turning over at the tips; one wide, one high"""
    G = Grid((-.62, -.62, -.04), (.62, .62, 1.06), .024); G.tube([(0, 0, 0), (0, 0, .5), (0, 0, .92)], [.26, .29, .42], .02, sp=3); G.tube([(math.cos(t) * .27, math.sin(t) * .27, .045) for t in np.linspace(0, 2 * PI, 24)], .05, .01)
    for lv, z0, z1, r, m in ((0, .06, .50, .40, 8), (1, .28, .93, .55, 8)):
        for a in range(m): t = (a + .5 * lv) * 2 * PI / m; d = V(math.cos(t), math.sin(t), 0); e = V(-d[1], d[0], 0); G.tube([d * .26 + UP * z0, d * (.32 + .03 * lv) + UP * lerp(z0, z1, .55), d * r + UP * (z1 - .03), d * (r + .05) + UP * (z1 - .13)], [.075, .085, .085, .045], .03, sp=4, flat=(d, .6)); [G.tube([d * .28 + UP * lerp(z0, z1, .3), d * (r - .08) + e * q * .10 + UP * lerp(z0, z1, .72), d * (r - .01) + e * q * .12 + UP * lerp(z0, z1, .66)], [.04, .055, .03], .02, sp=3, flat=(d, .6)) for q in (1, -1)]
    weather(G, 51, .006, 4, .05); out = [[G.mesh("cap", stone(), 620)]]
    for l in (1, 2):
        b = Build(); b.mat(stone()); b.lathe([(.27, 0), (.32, .05), (.27, .10), (.29, .55), (.42, .95)] if l == 1 else [(.28, 0), (.31, .5), (.46, .95)], 8 if l == 1 else 6); o = b.obj("cap", 30); f = Facets()
        for lv, z0, r, m in ((0, .08, .40, 8), (1, .40, .55, 8)):
            for a in range(m if l == 1 else 4 * lv): t = (a + .5 * lv) * 2 * PI / (m if l == 1 else 4); d = V(math.cos(t), math.sin(t), 0); f.leaf(d * .27 + UP * z0, d * (r - .27) + UP * .46, d, .56, .20, .10, .34, False)
        out.append([o, f.obj("leaves")])
    return ship("cath_cap", out, (15, 45, 130), .35)
def corbel():
    """bracket under a saint: a crouching figure below a moulded table"""
    G = Grid((-.34, -.34, -.66), (.34, .30, .03), .012); G.box((0, 0, -.03), (.29, .27, .03), .01, .005); G.box((0, 0, -.075), (.26, .24, .025), .012, .006); G.ell((0, -.04, -.27), (.17, .16, .16), .05); G.ell((0, -.20, -.23), (.075, .085, .095), .02); G.ell((0, -.17, -.20), (.095, .09, .09), .02)
    for s in (1, -1): G.tube([(s * .15, -.05, -.15), (s * .24, -.10, -.26), (s * .10, -.24, -.36)], [.05, .05, .035], .02, sp=3); G.tube([(s * .10, -.10, -.36), (s * .19, -.20, -.32), (s * .13, -.15, -.50)], [.06, .06, .04], .03, sp=3)
    G.tube([(0, .02, -.34), (0, .06, -.62)], [.15, .06], .05); weather(G, 53, .002, 10, .018); return tris(G, "cath_corbel", (900, 220, 40), (15, 45, 130), .25)
def beastling():
    G = Grid((-.20, -.55, -.15), (.75, .35, .80), .019); T = lambda p, r, k=.04, **q: G.tube(p, r, k, **q); T([(-.05, .05, .15), (.20, .0, .30), (.42, -.05, .42)], [.17, .19, .13], .06, sp=3); T([(.42, -.05, .44), (.56, -.10, .50), (.68, -.12, .42)], [.14, .11, .07], .04, sp=3); [T([(.42, -.05 + s * .08, .54), (.38, -.05 + s * .13, .68)], [.045, .015], .02) for s in (1, -1)]; [T([(.24, s * .16, .26), (.40, s * .20, .10), (.44, s * .18, -.06)], [.09, .065, .06], .03, sp=3) for s in (1, -1)]
    for i in range(5): T([(.12, -.12, .36), (-.02 - .05 * i, -.24 - .02 * i, .62 - .09 * i)], [.05, .02], .02)
    G.box((.05, .02, -.02), (.24, .20, .10), .02, .03); weather(G, 55, .004, 6, .03); return tris(G, "cath_beastling", (800, 190, 40), (18, 50, 150), .4)
def shield(name, w, h, charge):
    G = Grid((-w * .8, -.20, -h * .75), (w * .8, .05, h * .95), .012)
    def f(P): x, y, z = P; t = np.clip((h * .10 - z) / (h * .62), 0, 1); hw = w * .5 * np.sqrt(np.clip(1 - t ** 2.2, 0, 1)); return np.maximum(np.maximum(np.abs(x) - hw, z - h * .5), np.maximum(-y - .09 - .03 * np.cos(x / w * 2.6), y - .03)) * .8
    G.apply(V(-w * .6, -.14, -h * .6), V(w * .6, .04, h * .55), .008, f); y = -.125; r = .024
    if charge: G.tube([(0, y, h * .48), (0, y, -h * .44)], .040, .006); G.tube([(-w * .46, y, h * .10), (w * .46, y, h * .10)], .040, .006); [G.ell((s * w * .24, y, h * .30), (.075, .03, .075), .01) for s in (1, -1)]; [G.ell((s * w * .20, y, -h * .13), (.065, .03, .065), .01) for s in (1, -1)]
    else: [G.tube([(-s * w * .36, y, h * .36), (s * w * .24, y, -h * .28)], .030, .006) for s in (1, -1)]; G.ell((0, y, h * .06), (.09, .04, .09), .01)
    if name == "cath_arms":                                          # mitre above, crosier and key behind
        for s in (1, -1): G.tube([(s * w * .60, -.03, h * .72), (0, -.02, -h * .0), (-s * w * .60, -.03, -h * .60)], .030, .006); G.ell((s * w * .60, -.04, h * .74), (.085, .035, .085), .01); G.tube([(s * .02, -.08, h * .52), (s * .24, -.09, h * .62), (s * .20, -.08, h * .80), (0, -.07, h * .93)], [.05, .055, .05, .02], .03, sp=4)
        G.ell((0, -.05, h * .68), (.20, .06, .16), .04)
    weather(G, 57, .002, 8, .02); return tris(G, name, (1500, 340, 60), (22, 60, 200), .25)
def cross():
    """white cross with trefoil ends on the great gable; z runs from the eight-sided foot at 0 to 3.95"""
    b = Build(); b.mat(stone()); s = .150
    def tre(c, d, q): return [c + d * .12 + q * .0]
    out = []; G = Grid((-1.05, -.24, -.05), (1.05, .24, 4.02), .020); G.box((0, 0, 1.6), (.135, .125, 1.65), .02, .01); G.box((0, 0, 2.86), (.70, .125, .135), .02, .01); [G.tube([(x, -.11, z), (x, .11, z)], r, .03) for x, z, r in ((-.72, 2.86, .13), (-.82, 3.02, .12), (-.82, 2.70, .12), (-.93, 2.86, .11), (.72, 2.86, .13), (.82, 3.02, .12), (.82, 2.70, .12), (.93, 2.86, .11), (0, 3.62, .13), (-.16, 3.70, .12), (.16, 3.70, .12), (0, 3.84, .12))]
    G.tube([(.30 * math.cos(a), 0, 2.86 + .30 * math.sin(a)) for a in np.linspace(0, 2 * PI, 25)], .05, .02); G.tube([(0, 0, 0), (0, 0, .22)], [.26, .17], .03); G.tube([(0, 0, .30), (0, 0, .36)], [.20, .20], .03); weather(G, 59, .002, 0); return tris(G, "cath_cross", (1500, 340, 60), (30, 90, 300), .3)

# ---- doors --------------------------------------------------------------------------------------------------------------------------------------------------------
def cbox(b, c, h): b.box(tuple(np.subtract(c, h)), tuple(np.add(c, h)))
def doorleaf(name, m, rows, cols, fig):
    """one leaf, 1 wide, 1 high (stretched by the caller to about 1.4 x 5.3 m), relief along -y in metres. Barbedienne's panels: frames, small figures"""
    lods = []; W = 1.40; H = 5.35
    for l in range(3):
        b = Build(); b.mat(mat("BRONZE", (56, 64, 60))); cbox(b, (0, -.02, .5), (.5, .03, .5)); fw = .055 / W; fh = .055 / H; o = []
        if l < 2:
            for i in range(cols + 1): x = -.5 + i / cols; x = min(max(x, -.5 + fw), .5 - fw); cbox(b, (x, -.065, .5), (fw, .022, .5))
            for j in range(rows + 1): z = min(max(j / rows, fh), 1 - fh); cbox(b, (0, -.063, z), (.5, .020, fh))
            if l == 0:
                for i in range(cols + 1):
                    for j in range(rows + 1): x = min(max(-.5 + i / cols, -.5 + fw), .5 - fw); z = min(max(j / rows, fh), 1 - fh); b.ball((x, -.088, z), (.030 / W, .020, .030 / H), 8, 4)
        lods.append([b.obj(name, 30)])
        if fig:
            pw, ph = W / cols, H / rows; G = Grid((-W / 2, -.115, 0), (W / 2, .0, H), .0135 if l == 0 else .0135); rs = np.random.RandomState(3)
            if l < 2:
                for i in range(cols):
                    for j in range(rows):
                        cx, cz = -W / 2 + (i + .5) * pw, (j + .5) * ph; n = rs.randint(2, 4); G.box((cx, -.045, cz), (pw * .40, .010, ph * .40), 0, .0)
                        if j == rows - 1: G.apply(V(cx - .3, -.11, cz - .33), V(cx + .3, 0, cz + .33), .004, lambda P: np.maximum(np.abs(np.sqrt((P[0] - cx) ** 2 * 2.6 + (P[2] - cz) ** 2) - .235) - .016, np.abs(P[1] + .055) - .022))
                        for q in range(n): small(G, cx + (q - (n - 1) / 2) * pw * .27, cz - ph * .37, ph * rs.uniform(.56, .72), 100 + i * 31 + j * 7 + q, -.052, rs.uniform(-.1, .1))
                        G.tube([(cx - pw * .38, -.05, cz - ph * .37), (cx + pw * .38, -.05, cz - ph * .36)], .018, .01)
                G.blur(1); q = G.mesh("r", m, (4800, 1100)[l]); q.data.transform(mathutils.Matrix.Diagonal((1 / W, 1, 1 / H, 1))); lods[-1].append(q)
    return ship_(name, lods, (18, 50, 200), ao=.12, ground=False)
def oakleaf():
    lods = []
    for l in range(3):
        b = Build(); b.mat(mat("WOOD", (66, 46, 36))); cbox(b, (0, -.02, .5), (.5, .03, .5))
        if l < 2:
            for x in (-.44, 0, .44): cbox(b, (x, -.06, .5), (.06, .022, .5))
            for z in (.02, .16, .34, .52, .70, .88, .985): cbox(b, (0, -.058, z), (.5, .020, .018))
            b.mat(mat("IRON", (60, 58, 56)))
            for z in (.20, .62): cbox(b, (-.06, -.090, z), (.44, .010, .012)); [b.ball((x, -.10, z), (.028, .015, .008), 6, 3) for x in np.linspace(-.42, .30, 6)]
        lods.append([b.obj("oak", 30)])
    return ship_("cath_oakleaf", lods, (18, 50, 200), ao=.12, ground=False)

# ---- lettering ----------------------------------------------------------------------------------------------------------------------------------------------------
FONT = os.path.join(mx.ROOT, "tools/fonts/Cinzel-SemiBold.ttf")
BLACK = os.path.join(mx.ROOT, "tools/fonts/PirataOne-Regular.ttf")
def text(name, s, size, length=None, deep=.022, font=BLACK, dist=(34, 60, 90), m=None, back=0.):
    """raised letters with their feet on z = 0, from x = 0 on; size = height of a capital; length: the line is stretched or closed up to fit"""
    lods = []; h = glyphs.text_mesh("H", font, 1., 1)[0][:, 1]; k = size / (h.max() - h.min())
    for st in (2, 1): v, f, e = glyphs.text_mesh(s, font, 1.06, st); lo, hi = v[:, 0].min(), v[:, 0].max(); q = (v - [lo, 0]) * [k if length is None else length / (hi - lo), k]; o = glyphs.slab(name, [(q, f, e)], deep); o.data.materials.append(m or stone()); lods.append([o])
    return ship_(name, lods, dist, ao=.06, ground=False)
S_ = dict(majesty=majesty, rood=rood, beast=beast, frieze=frieze, foliage=foliage, ball=ball, crocket=crocket_, finial=finial_, rosette=rosette, cap=cap, corbel=corbel, beastling=beastling, arms=lambda: shield("cath_arms", .86, 1.02, True), shield=lambda: shield("cath_shield", .80, 1.0, False), cross=cross, door=lambda: doorleaf("cath_doorleaf", mat("BRONZE", (104, 142, 128)), 8, 2, True), oak=oakleaf, tl=lambda: text("cath_text_l", "Lift up your heads O ye gates and be ye lift up ye everlasting doors and the King of Glory shall come in", .40, 12.6), tr=lambda: text("cath_text_r", "Who is this King of Glory? The Lord strong and mighty the Lord mighty in battle he is the King of Glory", .40, 12.6),
    ttl=lambda: text("cath_text_tl", "Holy Holy Holy Lord God of Hosts", .28, 7.4), ttr=lambda: text("cath_text_tr", "Heaven and earth are full of thy glory", .28, 7.4), name=lambda: text("cath_name", "THE CATHEDRAL CHURCH OF SAINT JOHN THE DIVINE", .16, None, .012, FONT, (30, 60, 120), mat("IRON", (70, 66, 60))), **{f"s{i}": (lambda i=i: saints(i)) for i in range(7)})
if __name__ == "__main__":
    names, shot = args()
    for n in names or list(S_):
        reset(); t0 = __import__("time").time(); S_[n]()
        if shot:
            ob = [o for o in bpy.context.scene.objects if o.type == "MESH"]
            for o in ob:
                if not o.name.endswith("_0") and len(ob) > 1 and n not in ("door", "oak", "foliage"): o.hide_render = True
            P = np.concatenate([np.array([o.matrix_world @ mathutils.Vector(c) for c in o.bound_box]) for o in ob]); lo, hi = P.min(0), P.max(0); c = (lo + hi) / 2; r = np.linalg.norm(hi - lo); preview(os.path.join(shot, n + ".png"), [o for o in ob if not o.hide_render][:1], tuple(c + V(-.55, -1.55, .30) * r), tuple(c), (420, 640), 12)
        print("TIME", n, round(__import__("time").time() - t0, 1), flush=True)
