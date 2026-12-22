"""Ironwork and carving of Barnard College's main gate and of Barnard Hall, after the walk-through (seconds 2272-2340).
Used by src/b_barnard.cpp.
   blender -b --python tools/blender/b_barnard.py -- assets/models [names] [--shot DIR]
  bn_gate     posts, beam, letter band and overthrow with the bear shield and two medallions (x = 0 middle, z = 0 pavement)
  bn_leaf     one leaf of the middle gate, hinge at x = 0           bn_side    side gate, 1.4 m
  bn_lantern  glass lantern on a scrolled bracket, wall at y = 0, with the round sign hanging under it
  bn_text     letters of the hall's frieze, .38 m high
  bn_pine     pineapple of the gate piers    bn_relief  shield on their street face    bn_key  carving over the arches of the hall"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sculptlib import *
from ornaments import cartouche
from glyphs import text_mesh, slab
import mexport as mx, mathutils
FONT_ = os.path.join(mx.ROOT, "tools/fonts/Cinzel-SemiBold.ttf")
I = lambda: mat("IRON")
GOLD = lambda: mat("BRONZE", (255, 214, 140))
ZB = 4.84                                                                                       # top of the main beam above the pavement
def curl(p, ang, s, r, turns, n):
    """points of a spiral that leaves p in direction ang and winds in towards its eye; s = +1 anticlockwise"""
    c = V(p[0] - s * r * math.sin(ang), p[1] + s * r * math.cos(ang)); a0 = math.atan2(p[1] - c[1], p[0] - c[0]); out = []
    for i in range(1, n + 1): t = i / n; q = r * ((1 - t) ** .9 * .80 + .20); a = a0 + s * t * turns * 2 * PI; out.append((c[0] + q * math.cos(a), c[1] + q * math.sin(a)))
    return out
def scroll(b, P, e0=None, e1=None, rad=.017, y=0., lod=0, bud=True):
    """bar through the points P, each end rolled into a spiral: e = (side, radius, turns)"""
    rad *= 1.32; k = (4, 2, 2)[lod]; n = (12, 7, 4)[lod]; S = [tuple(q[:2]) for q in spline(A([(p[0], p[1], 0) for p in P], float), k)] if len(P) > 2 else [tuple(p) for p in P]; seg = (5, 3, 3)[lod]; ends = []
    if e1: d = A(S[-1]) - A(S[-2]); q = curl(S[-1], math.atan2(d[1], d[0]), e1[0], e1[1], e1[2], n); S = S + q; ends.append(q[-1])
    if e0: d = A(S[0]) - A(S[1]); q = curl(S[0], math.atan2(d[1], d[0]), -e0[0], e0[1], e0[2], n); S = q[::-1] + S; ends.append(q[-1])
    b.tube([(p[0], y, p[1]) for p in S], rad * (1, 1, 1.25)[lod], seg, up=(0, 1, 0), ell=.8)
    if bud and lod < 2:
        for q in ends: b.ball((q[0], y, q[1]), rad * 1.7, (6, 4)[lod], (3, 2)[lod])
def leaf(b, p, ang, l, w, y=0., lod=0):
    """small beaten leaf, pointed, with a raised rib"""
    d = V(math.cos(ang), math.sin(ang)); s = V(-d[1], d[0]); R = [(0, .10), (.3, .5), (.6, .42), (1, .02)]; L = [(p[0] + d[0] * l * t + s[0] * w * q, y - .004, p[1] + d[1] * l * t + s[1] * w * q) for t, q in R]; M = [(p[0] + d[0] * l * t, y - .02 * (1 - t) - .006, p[1] + d[1] * l * t) for t, _ in R]; Q = [(p[0] + d[0] * l * t - s[0] * w * q, y - .004, p[1] + d[1] * l * t - s[1] * w * q) for t, q in R]
    b.grid(A([L, M, Q]).transpose(1, 0, 2)); b.grid(A([[(x, 2 * y - yy, z) for x, yy, z in r] for r in (L, M, Q)]).transpose(1, 0, 2), flip=True)
def finial(b, x, z, k, lod, y=0.):
    """stem with knops and a spear, and three pairs of curling sprigs"""
    b.tube([(x, y, z), (x, y, z + .62 * k)], .015 * k ** .5, (6, 4, 3)[lod]); b.lathe([(.012 * k, z + .58 * k), (.030 * k, z + .66 * k), (.012 * k, z + .76 * k), (0, z + .90 * k)], (8, 5, 3)[lod], (x, y, 0))
    if lod < 2:
        for h, r in ((.34, .05), (.56, .036)): b.ball((x, y, z + h * k), r * k, (10, 6)[lod], (5, 3)[lod])
    for s in (1, -1):
        for h, o, r in ((.02, .17, .06), (.24, .13, .045), (.42, .08, .03)):
            if lod == 2 and h > .3: continue
            scroll(b, [(x + s * .01, z + h * k), (x + s * o * .5 * k, z + (h + .17) * k), (x + s * o * k, z + (h + .20) * k)], None, (-s, r * k, 1.1), .011 * k ** .5, y, lod)
            if lod == 0: leaf(b, (x + s * o * .55 * k, z + (h + .17) * k), PI / 2 - s * .5, .11 * k, .05 * k, y, lod)

def post(b, xc, w, lod, d=.13):
    """open box post: four corner bars, a scrolled filling in the front and back planes"""
    for sx in (-1, 1):
        for y in (-d, d): b.box((xc + sx * (w / 2 - .022) - .022, y - .022, 0), (xc + sx * (w / 2 - .022) + .022, y + .022, ZB - .1))
    zs = (.10, 1.42, 2.95, ZB - .40)
    for z in zs + (0,): b.box((xc - w / 2, -d - .02, z), (xc + w / 2, d + .02, z + (.05 if z else .14)))
    planes = (-d, d) if lod == 0 else (-d,) if lod == 1 else (0,); q = w / 2 - .06
    for z0, z1 in zip(zs, zs[1:]):
        m = max(1, int(round((z1 - z0) / .50))); h = (z1 - z0) / m
        for i in range(m):
            for y in planes:
                s = 1 if i % 2 else -1; z = z0 + i * h + .05
                scroll(b, [(xc - s * q * .75, z + h * .16), (xc - s * q * .2, z + h * .36), (xc + s * q * .2, z + h * .52), (xc + s * q * .75, z + h * .72)], (-s, q * .42, 1.2), (s, q * .42, 1.2), .0125, y, lod)
                if lod == 0: leaf(b, (xc, z + h * .44), PI / 2 + s * 1.9, .13, .06, y, lod); leaf(b, (xc, z + h * .44), -PI / 2 + s * 1.9, .13, .06, y, lod)

BEAR = [(-.075, -.235), (-.03, -.24), (-.02, -.19), (.005, -.13), (.03, -.17), (.035, -.235), (.085, -.235), (.09, -.20), (.075, -.18), (.10, -.09), (.105, .02), (.085, .11), (.05, .165), (.045, .20), (.02, .215), (.0, .20), (-.045, .195), (-.10, .165), (-.105, .145), (-.06, .13), (-.035, .11), (-.04, .075), (-.10, .085), (-.125, .065), (-.12, .045), (-.045, .025), (-.03, -.01), (-.045, -.035), (-.105, -.03), (-.125, -.055), (-.115, -.075), (-.04, -.085), (-.045, -.15), (-.08, -.20)]
def shield(b, lod):
    """blue-bordered shield with the standing bear, on both faces"""
    out = lambda k: [(-.30 * k, .33 * k), (-.27 * k, .02), (-.25 * k, -.19 * k), (0, -.33 * k), (.25 * k, -.19 * k), (.27 * k, .02), (.30 * k, .33 * k)][::1]; zc = 5.745; P = lambda k: [(x, z + zc) for x, z in out(k)]
    b.mat(mat("PAINT", (34, 60, 112))); b.extrude(P(1.), -.045, .045, .010); b.mat(mat("PAINT", (168, 204, 226))); b.extrude(P(.83), -.053, .053, .0)
    b.mat(mat("PAINT", (24, 30, 48))); b.extrude([(x, z * 1.0 + zc + .02) for x, z in BEAR], -.062, .062, .004 if lod == 0 else 0.)

def gate(lod):
    b = Build(); b.mat(I()); up = (0, 1, 0)
    b.box((-4.60, -.075, ZB - .15), (4.60, .075, ZB)); b.box((-4.60, -.105, ZB - .03), (4.60, .105, ZB + .02)); b.box((-4.60, -.05, ZB - .49), (4.60, .05, ZB - .37)); b.box((-4.60, -.07, ZB - .41), (4.60, .07, ZB - .37))
    for s in (1, -1):
        post(b, s * 2.395, .47, lod); post(b, s * 4.25, .40, lod)
        # band over the side gates: running scrolls between the rails
        n = 5; a0, a1 = 2.66, 4.03
        for i in range(n):
            u = (a1 - a0) / n; x = a0 + u * (i + .5); zc = ZB - .26; e = 1 if i % 2 else -1
            if lod < 2: scroll(b, [(s * (x - u * .28), zc - e * .05), (s * x, zc), (s * (x + u * .28), zc + e * .05)], (-e * s, .045, 1.1), (e * s, .045, 1.1), .010, 0, lod)
            else: b.box((min(s * (x - .1), s * (x + .1)), -.005, zc - .02), (max(s * (x - .1), s * (x + .1)), .005, zc + .02))
    # overthrow
    z = ZB
    for s in (1, -1):
        X = lambda P: [(s * x, z + h) for x, h in P]; sc = lambda P, e0, e1, r=.017: scroll(b, X(P), e0 and (e0[0] * s, e0[1], e0[2]), e1 and (e1[0] * s, e1[1], e1[2]), r, 0, lod)
        sc([(1.98, .02), (1.86, .22), (1.62, .47), (1.36, .66), (1.12, .86)], None, (-1, .07, 1.2), .021)                      # sloping shoulder
        sc([(1.62, .47), (1.42, .60), (1.22, .55)], None, (1, .11, 1.3)); sc([(1.86, .22), (1.98, .36), (1.90, .42)], None, (1, .05, 1.1), .013)
        sc([(1.80, .03), (1.76, .24), (1.60, .30)], None, (1, .105, 1.5)); sc([(1.12, .03), (1.10, .22), (1.26, .32), (1.38, .28)], None, (-1, .085, 1.4))
        sc([(1.04, .30), (.92, .44), (.78, .42)], (1, .05, 1.), (1, .10, 1.4)); sc([(1.00, .02), (.90, .16), (.76, .20)], None, (1, .10, 1.4))
        sc([(.12, .40), (.30, .46), (.50, .38), (.56, .20)], (1, .085, 1.3), (-1, .12, 1.5), .019); sc([(.10, .04), (.18, .20), (.34, .22)], None, (-1, .085, 1.3)); sc([(.62, .03), (.66, .28), (.52, .52), (.44, .62)], None, (1, .06, 1.1))
        sc([(.90, .56), (.74, .62), (.52, .64), (.38, .84), (.42, 1.06)], (1, .09, 1.3), (-1, .13, 1.45), .021)                 # great scroll beside the shield
        sc([(.96, .98), (.90, 1.18), (.72, 1.38), (.50, 1.52), (.36, 1.56)], (1, .07, 1.2), (-1, .08, 1.2), .021); sc([(.40, 1.24), (.30, 1.36), (.12, 1.40)], (1, .05, 1.), (-1, .07, 1.2), .014)
        sc([(.36, 1.52), (.38, 1.72), (.28, 1.84)], None, (1, .075, 1.3)); sc([(.30, 1.86), (.44, 1.96), (.46, 2.06)], None, (1, .04, 1.), .012); sc([(.05, 1.42), (.10, 1.62), (.20, 1.68)], None, (-1, .055, 1.2), .013)
        b.tube([(s * .33, 0, z + .50), (s * .33, 0, z + .56)], .014, 4); finial(b, s * 1.08, z + .52, 1.02, lod); b.tube([(s * 1.08, 0, z), (s * 1.08, 0, z + .60)], .016, (6, 4, 3)[lod])
        for i in range(7 if lod < 2 else 4):                                                     # low running scrolls that close the foot of the overthrow
            u = 1.86 / (7 if lod < 2 else 4); x = .12 + u * (i + .5); e = 1 if i % 2 else -1; sc([(x - u * .36, .09), (x, .15), (x + u * .36, .21)], (e, .045, 1.), (e, .055, 1.1), .011)
        sc([(1.30, .60), (1.30, .78), (1.20, .90)], (-1, .05, 1.), (1, .045, 1.), .012); sc([(.84, .66), (.90, .84), (.80, .98)], (-1, .05, 1.), (1, .06, 1.1), .013); sc([(.60, 1.02), (.66, 1.16), (.56, 1.30)], (1, .06, 1.), (1, .06, 1.1), .013); sc([(.20, 1.70), (.12, 1.80), (.06, 1.76)], None, (1, .04, 1.), .011)
        if lod < 2:
            for x, h, a, l in ((1.24, .32, 1.2, .14), (.92, .44, 1.7, .14), (.30, .46, 1.4, .15), (.74, .62, 1.3, .15), (.50, 1.52, .5, .15), (.90, 1.18, .2, .15), (1.76, .24, 1.7, .12), (.90, .16, 1.6, .12), (.38, .84, 2.2, .12), (.42, .20, .6, .12), (1.62, .47, .9, .16), (1.36, .66, 1.1, .15), (.72, 1.38, 1.0, .16), (.96, .98, .4, .13), (.52, .64, 4.0, .13), (.36, 1.56, 1.9, .16), (1.86, .22, .8, .13), (.56, .20, 4.6, .12), (.30, 1.86, 1.2, .13)): leaf(b, (s * x, z + h), a if s > 0 else PI - a, l, .07, 0, lod)
        # medallion over the side gate, crests over the posts
        c = s * 3.33; zc = z + .53; k = (14, 7, 4)[lod]
        for t in range(4 if lod < 2 else 2):
            for e in (1, -1):
                a = PI / 2 + e * (.35 + t * .74); p = lambda r, da=0.: (c + r * math.cos(a + da), zc + r * math.sin(a + da)); scroll(b, [p(.235, -.25 * e), p(.30), p(.36, .22 * e)], None, (-e, .042, 1.1), .012, 0, lod)
                if lod == 0: leaf(b, p(.25, .3 * e), a + .3 * e, .13, .06, 0, lod)
        for e in (1, -1): scroll(b, [(c + e * .30, zc - .28), (c + e * .46, zc - .33), (c + e * .58, zc - .43)], (-e, .07, 1.2), (e, .05, 1.), .014, 0, lod); scroll(b, [(c + e * .18, z + .02), (c + e * .24, z + .16), (c + e * .36, z + .13)], None, (-e, .05, 1.1), .012, 0, lod)
        finial(b, c, zc + .20, .34, lod); b.tube([(c + .215 * math.cos(a), 0, zc + .215 * math.sin(a)) for a in np.linspace(0, 2 * PI, (33, 17, 9)[lod])], .022, (6, 4, 3)[lod], False); b.box((c - .015, -.015, z), (c + .015, .015, zc - .2))
        for x, k in ((2.395, .62), (4.25, .56)): finial(b, s * x, z, k, lod); b.ball((s * x, 0, z + .06), (.13, .09, .10), (10, 6, 4)[lod], (5, 3, 2)[lod])
        b.mat(mat("PAINT", (112, 196, 220))); b.at(rot((1, 0, 0), 90), (c, 0, zc)); b.lathe([(0, -.02), (.20, -.02), (.20, .02), (0, .02)], (32, 18, 10)[lod]); b.at(); b.mat(I())
    b.tube([(0, 0, z), (0, 0, z + .42)], .015, 4); b.tube([(0, 0, z + 1.2), (0, 0, z + 1.95)], .018, 5); b.ball((0, 0, z + .16), (.10, .05, .12), (12, 7, 4)[lod], (6, 4, 2)[lod])
    b.mat(GOLD()); b.lathe([(.13, z + 1.80), (.15, z + 1.83), (.13, z + 1.87), (.19, z + 1.99), (.16, z + 2.0), (.09, z + 1.93)], (16, 10, 6)[lod], (0, 0, 0)); b.ball((0, 0, z + 2.06), .045, (10, 6, 4)[lod], (5, 3, 2)[lod])          # small crown
    for i in range((8, 5, 0)[lod]): a = 2 * PI * i / (8, 5, 1)[lod]; b.tube([(.17 * math.cos(a), .17 * math.sin(a), z + 1.98), (.12 * math.cos(a), .12 * math.sin(a), z + 2.08), (0, 0, z + 2.10)], .010, 4)
    shield(b, lod); out = [b.obj("gate", 40)]
    if lod < 2:
        T = text_mesh("BARNARD COLLEGE OF COLUMBIA UNIVERSITY", FONT_, 1.0, (3, 1)[lod]); v, t, e = T; lo, hi = v.min(0), v.max(0); v = (v - lo) / (hi - lo) * V(4.12, .185) + V(-2.06, ZB - .355); o = slab("txt", [(v, t, e)], .025); o.data.materials.append(I())
        b = Build(); b.mat(I()); out += [o]
    else: b = Build(); b.mat(I()); [b.box((x, -.01, ZB - .35), (x + .055, .01, ZB - .18)) for x in np.arange(-2.05, 2.0, .11)]; out.append(b.obj("txt"))
    return out

def bars(b, x0, x1, top, n, lod, dog=True):
    """panel of a gate leaf: stiles, rails, round pickets, spear-headed dog bars up to the lock rail"""
    H = .032
    for x in (x0 + H, x1 - H): b.box((x - H, -H, .06), (x + H, H, top))
    for z0, z1 in ((.06, .13), (1.30, 1.34), (1.44, 1.48), (top - .06, top)): b.box((x0, -.026, z0), (x1, .026, z1))
    seg = (6, 4, 3)[lod]
    for i in range(n):
        x = x0 + .064 + (x1 - x0 - .128) * (i + 1) / (n + 1); b.tube([(x, 0, .1), (x, 0, top - .03)], .0125, seg, False)
        if lod == 0: b.ball((x, 0, 1.39), .024, 8, 4)
    if dog and lod < 2:
        for i in range(n + 1): x = x0 + .064 + (x1 - x0 - .128) * (i + .5) / (n + 1); b.tube([(x, 0, .1), (x, 0, 1.50)], .010, seg, False); b.lathe([(.010, 1.49), (.027, 1.56), (0, 1.70)], (7, 4)[lod], (x, 0, 0))
def leafgate(lod): b = Build(); b.mat(I()); bars(b, .02, 2.11, ZB - .50, 13, lod); return b.obj("leaf", 40)
def side(lod):
    b = Build(); b.mat(I()); bars(b, -.69, .69, ZB - .50, 8, lod); b.box((-.69, -.024, ZB - .87), (.69, .024, ZB - .83))
    if lod < 2:
        for i in range(9): x = -.63 + 1.26 * (i + .5) / 9; b.lathe([(.010, ZB - .84), (.028, ZB - .77), (0, ZB - .60)], (7, 4)[lod], (x, 0, 0))
    return b.obj("side", 40)

def lantern(lod):
    b = Build(); b.mat(I()); c = (0, -.74, 0); seg = (12, 8, 6)[lod]; tb = (8, 5, 3)[lod]
    b.box((-.045, -.03, -.30), (.045, .01, .42)); yz = lambda P, e0, e1, r: None
    def bar(P, e0, e1, r=.016):                                                                 # scroll drawn in the plane of the bracket
        q = Build(); q.mat(I()); scroll(q, P, e0, e1, r, 0, lod)
        for i, m in enumerate(q.P): b.P.append(np.stack([m[:, 1], m[:, 0], m[:, 2]], 1))
        b.F += [tuple(j + b.n for j in f[::-1]) for f in q.F]; b.M += [b.m] * len(q.F); b.n += q.n
    bar([(0, .06), (-.30, .10), (-.58, .16), (-.74, .30)], None, None, .021); bar([(-.02, -.22), (-.18, -.14), (-.34, .04), (-.44, .10)], (1, .06, 1.2), (-1, .06, 1.2)); bar([(-.02, .36), (-.12, .28), (-.22, .10)], (-1, .05, 1.1), (1, .05, 1.1), .013)
    b.lathe([(.03, .26), (.06, .34), (.045, .40), (.10, .45), (.135, .48), (.14, .51)], seg, c); b.lathe([(.215, .905), (.25, .92), (.255, .95), (.21, .985), (.15, 1.03), (.10, 1.06), (.05, 1.075), (.035, 1.11), (.05, 1.14), (.03, 1.175), (0, 1.22)], seg, c)
    for i in range(6 if lod < 2 else 4): a = 2 * PI * (i + .5) / (6 if lod < 2 else 4); b.tube([(c[0] + .142 * math.cos(a), c[1] + .142 * math.sin(a), .50), (c[0] + .217 * math.cos(a), c[1] + .217 * math.sin(a), .915)], .009, 4, False)
    # round sign on two hooks: dark disc, white rim and B on both sides
    zc = -.12; yc = -.34
    for dy in (-.09, .09): b.tube([(0, yc + dy, zc + .16), (0, yc + dy, .09)], .007, 4, False)
    b.at(rot((0, 1, 0), 90), (0, yc, zc)); b.lathe([(0, -.012), (.185, -.012), (.185, .012), (0, .012)], (32, 18, 10)[lod]); b.mat(mat("PAINT", (226, 226, 220))); b.lathe([(.145, -.0165), (.172, -.0165), (.172, .0165), (.145, .0165)][::1], (32, 18, 10)[lod]); b.at()
    b.mat(mat("LAMPGLOW")); b.lathe([(.135, .505), (.205, .91)], seg, c); out = [b.obj("lan", 45)]
    if lod < 2:
        v, t, e = text_mesh("B", FONT_, 1.0, 2); lo, hi = v.min(0), v.max(0); v = (v - (lo + hi) / 2) / (hi[1] - lo[1]) * .19
        for s in (1, -1): o = slab("B", [(v, t, e)], .018); o.data.transform(mathutils.Matrix.Translation((0, yc, zc)) @ mathutils.Matrix.Rotation(s * PI / 2, 4, "Z")); o.data.materials.append(mat("PAINT", (226, 226, 220))); out.append(o)
    return out

def pine(lod):
    b = Build(); b.mat(mat("LIMESTONE")); seg = (20, 12, 8)[lod]; b.lathe([(.19, 0), (.19, .04), (.12, .08), (.10, .11), (.17, .15), (.19, .18)], seg); r = lambda t: .185 * math.sin(PI * (.10 + .86 * t)) ** .62 * (1 - .28 * t)
    b.lathe([(r(t), .17 + .50 * t) for t in np.linspace(0, 1, (9, 6, 4)[lod])] + [(0, .70)], seg)
    if lod < 2:
        for i in range((9, 6)[lod]):
            t = (i + .5) / (9, 6)[lod]; n = (11, 8)[lod]
            for j in range(n): a = 2 * PI * (j + .5 * (i % 2)) / n; q = r(t); b.ball((q * math.cos(a), q * math.sin(a), .17 + .50 * t), (.034, .034, .036), (6, 5)[lod], (4, 3)[lod])
    return b.obj("pine", 50)
def carving(w, h, d, tris):
    L = cartouche(list(tris)); P = np.concatenate([[tuple(v.co) for v in o.data.vertices] for o in L[:1]]); lo, hi = P.min(0), P.max(0); c = (lo + hi) / 2; k = (w / (hi - lo)[0], d / (hi - lo)[1], h / (hi - lo)[2])
    for o in L: o.data.transform(mathutils.Matrix.Diagonal((*k, 1)) @ mathutils.Matrix.Translation((-c[0], -hi[1], -c[2])))
    return L
def frieze():
    v, t, e = text_mesh("BARNARD HALL", FONT_, 1.05, 2); lo, hi = v.min(0), v.max(0); v = (v - (lo + hi) / 2) / (hi[1] - lo[1]) * .38; o = slab("fr", [(v, t, e)], .02); o.data.materials.append(L()); return [o]
L = lambda: mat("LIMESTONE")
ALL = {"bn_gate": (lambda: [gate(l) for l in range(3)], (16, 48, 1e9)), "bn_leaf": (lambda: [leafgate(l) for l in range(3)], (14, 45, 1e9)), "bn_side": (lambda: [side(l) for l in range(3)], (14, 45, 1e9)), "bn_lantern": (lambda: [lantern(l) for l in range(3)], (14, 50, 1e9)),
       "bn_pine": (lambda: [pine(l) for l in range(3)], (18, 60, 1e9)), "bn_relief": (lambda: carving(.40, .70, .030, (2600, 800, 160)), (18, 60, 1e9)), "bn_text": (lambda: [frieze()], (1e9,)), "bn_key": (lambda: carving(.46, .56, .13, (1600, 500, 120)), (30, 80, 1e9))}
if __name__ == "__main__":
    want, shot = args()
    for n, (f, d) in ALL.items():
        if want and n not in want: continue
        reset(); L = f(); ship(n, L, dist=d, ao=.35, ground=n in ("bn_gate", "bn_leaf", "bn_side"))
        if shot:
            for l in L[1:]:
                for o in (l if isinstance(l, (list, tuple)) else [l]): o.hide_render = True
            F = L[0] if isinstance(L[0], (list, tuple)) else [L[0]]
            if n == "bn_gate": preview(f"{shot}/{n}.png", F, cam=(-1.5, -9, 4.2), look=(0, 0, 5.2), res=(1200, 560), samples=12, lens=40)
            else: preview(f"{shot}/{n}.png", F, cam=(3.2, -2.2, .8) if n == "bn_lantern" else None, look=(0, -.4, .4) if n == "bn_lantern" else None, res=(560, 560), samples=12)
