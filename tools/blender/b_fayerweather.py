"""Carved stone and pressed copper of Fayerweather Hall, sized from the frontal Library of Congress plate of about 1905 (det.4a11093, 1 px = 1.5 cm)
then remodelled on 4K film frames of the walk-through and of two drone flights (seconds 446 to 450 stand 9 m from the north door). Used by src/b_fayerweather.cpp.   blender -b --python tools/blender/b_fayerweather.py -- assets/models [names] [--shot DIR]
  fw_wreath   oval laurel wreath round the window over each door, origin at its centre       fw_garland  panel with a swag of fruit above it
  fw_horns    the two horns of plenty lying on the tablet                                    fw_scrolls  scrolled leaves at both ends of the tablet
  fw_shield   small oval shield over the narrow window                                       fw_crest    one length (1.38 m) of the copper cresting: palmette over a mask between two half piers
  fw_console  S-shaped bracket under the hood of the doors with its hanging leaf, 2.2 m; origin at the top of the wall plane
  fw_rwreath, fw_ovalatt, fw_cart   carvings of the avenue front after frames 533 to 545 of the October 2023 film
  txt_fw_name the name on the frieze of the doors
Everything faces -Y with the wall at y = 0; heights start at the bottom centre unless noted."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sculptlib import *
from b_mathematics import fruit, plume, rolled, oval
from courtlib import *
import glyphs
STONE, COPPER = (248, 239, 226), (236, 214, 196)      # the tints ST and CU of src/b_fayerweather.cpp
L = lambda: mat("LIMESTONE", STONE)
C = lambda: mat("COPPER", COPPER)
UP = V(0, 0, 1)
def petal(b, base, ang, l, w, h, n=5, y0=0., back=True, blunt=False):
    """leaf with a central ridge on the plane y = y0, ang from +X in the XZ plane"""
    a = math.radians(ang); t = np.linspace(0, 1, n); d = V(math.cos(a), 0, math.sin(a)); s = V(-math.sin(a), 0, math.cos(a)); p = V(base[0], y0, base[1]) + d * (t * l)[:, None]; wd = w * np.sin(np.clip(.12 + .80 * t ** 1.3, 0, 1) * PI) ** .8 * .5; wd[-1] = .001; wd = w * .5 * np.interp(t, [0, .75, .93, 1], [.12, .92, .85, .45]) if blunt else wd; hh = h * (.55 + .45 * np.sin(t * PI * .9)); hh[-1] *= .5; Y = V(0, -1, 0)
    F = np.stack([p + s * wd[:, None], p + s * wd[:, None] * .35 + Y * hh[:, None], p - s * wd[:, None] * .35 + Y * hh[:, None], p - s * wd[:, None]], 1); b.grid(F, flip=True)
    if back: b.grid(F * [1, 0, 1] + [0, y0 + .05, 0])

# ---- oval wreath ------------------------------------------------------------------------------------------------------------
AX, AZ, BX, BZ = .70, 1.0, 1.02, 1.33          # half axes of the opening and of the outer edge
def wreath(l):
    """a thick torus of small laurel leaves in rows that climb from the foot to the crown, a moulded stone ring set back in the opening"""
    b = Build(); b.mat(L()); n = (26, 20, 16)[l]; q = np.linspace(0, 1, (22, 9, 6)[l]); S = ((0, .30, .62, .97), (0, .9), (0,))[l]; rows = []      # n rows on either side
    for s in (1, -1):
        g = []
        for i in range(n):
            for f in S:
                u = q * 4.5 + .5 * (i % 2); lf = 1 - np.abs(u % 1 * 2 - 1); tip = .35 * lf if l == 0 else 0 * u; a = -PI / 2 + PI * (i + (f + tip * f) * 1.0) / n; rel = (.003 + .013 * f + (.006 * lf if l == 0 else 0)) if l < 2 else .008 + 0 * u
                rx, rz = AX + (BX - AX) * q, AZ + (BZ - AZ) * q; h = .055 + (.115 + rel) * np.sin(PI * np.clip(q, .02, .98)) ** .62; h[0], h[-1] = -.03, 0; k = (1 - .5 * np.cos(q * PI)) * 0 + 1; g.append(np.stack([s * rx * np.cos(a) * k, -h, rz * np.sin(a) * k], 1))
        a = PI / 2; rx, rz = AX + (BX - AX) * q, AZ + (BZ - AZ) * q; g.append(np.stack([0 * q, -(.055 + .10 * np.sin(PI * np.clip(q, .02, .98)) ** .62) * (q > 0) * (q < 1), rz], 1)); b.grid(A(g), flip=s > 0)
    t = 2 * PI * np.arange((64, 32, 16)[l]) / (64, 32, 16)[l]; R = [(0, .03), (0, .13), (-.012, .15), (-.035, .155), (-.05, .175), (-.055, .235), (-.075, .25), (-.095, .255), (-.10, .27), (-.10, .345)] if l == 0 else [(0, .03), (0, .14), (-.05, .16), (-.055, .235), (-.10, .255), (-.10, .345)] if l == 1 else [(0, .03), (0, .15), (-.10, .25), (-.10, .345)]
    b.grid(A([[((AX + o) * math.cos(a), y, (AZ + o) * math.sin(a)) for o, y in R] for a in t]), cu=True)
    return b.obj("wreath", 32)

def garland(tris=(5200, 1300, 260)):
    G = Grid((-.92, -.24, .16), (.92, -.02, 1.16), .010)
    for s in (1, -1):
        fruit(G, [(s * .60, -.055, .90), (s * .50, -.075, .66), (s * .30, -.09, .47), (0, -.10, .39)], lambda t: .045 + .055 * math.sin(PI * min(1, .12 + t * .62)), 4 + s, 8)
        G.ell((s * .665, -.055, .92), (.075, .045, .075), .006)
        for a in range(6): g = 2 * PI * a / 6; G.ell((s * .665 + .055 * math.cos(g), -.075, .92 + .055 * math.sin(g)), (.030, .025, .030), .004)
        for z, r in ((.80, .038), (.70, .050), (.60, .046), (.50, .056), (.41, .034)): G.ell((s * .665, -.05, z), (r, .040, r * .95), .006)
        G.tube([(s * .60, -.045, .98), (s * .47, -.065, .99), (s * .38, -.05, .93), (s * .30, -.06, 1.00), (s * .21, -.045, .96)], [.022, .034, .020, .032, .012], .006, sp=4); G.tube([(s * .30, -.05, .98), (s * .26, -.055, .90), (s * .20, -.04, .86)], [.016, .024, .010], .006, sp=4)
    rel = G.mesh("rel", L(), list(tris)); out = []
    for l in range(3):
        b = Build(); b.mat(L()); W, H = 1.09, 1.27; f = -.085                                       # frame with ears at the four corners round a sunk field
        for x0, x1, z0, z1 in ((-W, -.90, .02, H), (.90, W, .02, H), (-.90, .90, .04, .17), (-.90, .90, 1.10, H)): b.box((x0, f, z0), (x1, 0, z1), "b")
        for s in (1, -1): b.box((s * .92 - .22, f - .012, 0), (s * .92 + .22, 0, .30), "b"); b.box((s * .92 - .22, f - .012, .96), (s * .92 + .22, 0, H + .02), "b")
        b.box((-.90, -.035, .17), (.90, 0, 1.10), "b")
        if l < 2:
            for k, (o, y) in enumerate(((0, -.068), (.035, -.050))): b.box((-.90 + o, y, 1.10 - o - .035), (.90 - o, 0, 1.10 - o), "b"); b.box((-.90 + o, y, .17 + o), (.90 - o, 0, .17 + o + .035), "b"); [b.box((s * (.90 - o) - (.035 if s > 0 else 0), y, .17 + o), (s * (.90 - o) + (0 if s > 0 else .035), 0, 1.10 - o), "b") for s in (1, -1)]
        out.append([b.obj("panel", 30), rel[l]])
    return out

def horns(tris=(9000, 2300, 420)):
    """two horns of plenty covered with acanthus, heaps of fruit over their dark mouths, a palmette over two volutes between their tails"""
    G = Grid((-1.46, -.40, -.02), (1.46, .02, .86), .012); G.box((0, -.09, .03), (1.36, .09, .045), .01, .01)
    for s in (1, -1):
        G.tube([(s * .20, -.12, .13), (s * .38, -.14, .10), (s * .60, -.17, .13), (s * .84, -.18, .22)], [.050, .085, .140, .180], .02, sp=8); G.ell((s * .85, -.08, .40), (.23, .09, .20), .02)
        for t in np.linspace(.0, 1, 8): x = .32 + .50 * t; G.tube([(s * x, -.14 - .05 * t, .03), (s * (x + .05), -.27 - .06 * t, .11 + .05 * t), (s * (x + .15), -.24 - .07 * t, .21 + .13 * t)], [.024, .034, .012], .012, sp=3)      # leaves wrapped round the horn
        for k in range(8): x = .62 + .062 * k; z = .37 + .02 * math.sin(k * 2.1); G.tube([(s * x, -.24, .17), (s * (x + .015), -.335, .28), (s * (x + .03), -.35, z), (s * (x + .035), -.375, z + .015)], [.026, .032, .020, .010], .006, sp=4)      # toothed lip of the mouth
        G.ell((s * .86, -.17, .57), (.25, .14, .11), .012); rs = np.random.RandomState(7 + s)
        for i in range(46): a = rs.uniform(0, 2 * PI); r = math.sqrt(rs.uniform(0, 1)); q = rs.uniform(.034, .062); G.ell((s * .86 + .26 * r * math.cos(a), -.22 - .10 * (1 - r) - rs.uniform(0, .05), .57 + .13 * r * math.sin(a)), (q, q, q * rs.uniform(.9, 1.3)), .005)
        G.ell((s * .84, -.29, .425), (.19, .13, .045), .010, cut=True)
        for a, q in ((58, .22), (30, .24), (6, .22)): plume(G, (s * .98, .16), 90 - s * (90 - a), q, .030, -.19, s * 70)
        G.tube([(s * .50, -.18, .24), (s * .46, -.20, .34), (s * .52, -.20, .39), (s * .57, -.19, .35)], [.022, .024, .020, .014], .006, sp=5)                            # curl at the inner end of the lip
        rolled(G, (s * .165, .165), .140, .0, -.20, 1.5, 100 if s > 0 else 80, s, .026); rolled(G, (s * 1.27, .15), .115, .0, -.17, 1.3, 80, -s, .024)
        G.tube([(s * 1.06, -.12, .08), (s * 1.14, -.15, .17), (s * 1.24, -.15, .26)], [.04, .05, .022], .014, sp=4)
    for a, q in ((90, .26), (62, .25), (118, .25), (36, .21), (144, .21)): plume(G, (0, .27), a, q, .034, -.13, (90 - a) * -1.6, .006)
    G.box((0, -.13, .15), (.050, .10, .12), .012, .01); G.box((0, -.15, .205), (.066, .10, .016), .008, .004); G.box((0, -.15, .10), (.066, .10, .016), .008, .004)
    return G.mesh("horns", L(), list(tris))

def scrolls(l):
    """S-shaped scrolls at either end of the tablet: a heavy one at the foot, a light one under the shelf, a drop of bellflowers down the front"""
    b = Build(); b.mat(L())
    for s in (1, -1):
        sconsole(b, l, .27, 1.06, (.27, -.245), .245, (.20, -.93), .105, 0, 1.7, .25, False, lambda p, s=s: np.stack([s * (1.395 + p[..., 1]), -.155 + p[..., 0], .005 - p[..., 2]], -1))
        if l < 2:
            for k, (z, q) in enumerate(((.88, .040), (.79, .050), (.69, .056), (.585, .060), (.475, .052), (.395, .036))): b.ball((s * (1.50 + .014 * math.sin(k)), -.300, z), (q, .042, q * 1.15), (8, 5)[l], (5, 3)[l])
            if l == 0:
                for k, z in enumerate((.83, .73, .62, .51)): acan(b, [(s * 1.50, -.315, z - .05), (s * (1.50 + .055), -.335, z), (s * (1.50 + .085), -.315, z + .035)], (0, -1, 0), [.05, .07, .004], 2, 1); acan(b, [(s * 1.50, -.315, z - .05), (s * (1.50 - .055), -.335, z), (s * (1.50 - .085), -.315, z + .035)], (0, -1, 0), [.05, .07, .004], 2, 1)
    return b.obj("scrolls", 40)

def console(l): b = Build(); b.mat(L()); sconsole(b, l, .37, 1.14, (.365, -.185), .180, (.35, -1.0), .140, .50, 1.8, .16); return b.obj("console", 40)

def shield(tris=(1500, 380, 80)):
    G = Grid((-.34, -.22, -.02), (.34, .02, .90), .0085); z = .43
    G.ell((0, -.03, z), (.275, .10, .415), .012); oval(G, (0, z), .245, .375, .030, -.085, .05, .008); G.ell((0, -.085, z), (.165, .085, .255), .008); oval(G, (0, z), .175, .270, .012, -.105, .03, .005)
    for s in (1, -1):
        rolled(G, (s * .085, .735), .060, .0, -.165, 1.2, -90, s, .016); rolled(G, (s * .065, .135), .050, .0, -.155, 1.2, 90, -s, .014); G.tube([(s * .15, -.12, .74), (s * .21, -.12, .62), (s * .225, -.11, .43), (s * .20, -.11, .25), (s * .12, -.12, .12)], [.018, .026, .026, .026, .018], .010, sp=4)
    G.box((0, -.10, .79), (.055, .06, .05), .012, .012); return G.mesh("shield", L(), list(tris))

# ---- copper cresting ----------------------------------------------------------------------------------------------------------
PITCH = 1.38
def crest(tris=(2600, 620, 110)):
    """palmette over a bearded mask between two volutes at x = 0, half a capped pier at either end, sunk panels between; stands on the ledge, 0.74 m high"""
    h = PITCH / 2; G = Grid((-.40, -.26, .06), (.40, .07, .76), .0075)
    for s in (1, -1):                                                                          # volutes, and the band that climbs from them to the caps
        rolled(G, (s * .235, .405), .085, .05, -.075, 1.4, 90 if s > 0 else 90, -s, .020); G.tube([(s * .235, -.03, .485), (s * .32, -.03, .475), (s * .40, -.03, .50)], [.022, .024, .026], .008, sp=4); G.tube([(s * .17, -.05, .37), (s * .12, -.07, .43), (s * .06, -.06, .46)], [.028, .032, .02], .01, sp=4)
    for i in range(9): a = math.radians(90 + (i - 4) * 25); r = .235 - .018 * abs(i - 4); c = V(0, -.055, .475); d = V(math.cos(a), 0, math.sin(a)); G.tube([c + d * .03, c + d * r * .6 + V(0, -.035, 0), c + d * r], [.014, .026, .027], .004, sp=3)
    G.ell((0, -.03, .49), (.13, .05, .16), .01)
    G.ell((0, -.085, .325), (.085, .080, .115), .012); G.ell((0, -.155, .315), (.022, .030, .040), .010); G.ell((0, -.130, .362), (.070, .030, .018), .010); G.ell((0, -.125, .225), (.055, .050, .060), .014)                     # head: skull, nose, brow, beard
    for s in (1, -1): G.ell((s * .036, -.158, .340), (.016, .012, .010), .002, cut=True); G.ell((s * .045, -.135, .292), (.026, .028, .026), .008); G.ell((s * .095, -.060, .33), (.030, .040, .060), .010); G.ell((s * .080, -.070, .22), (.030, .035, .050), .012)
    G.ell((0, -.163, .262), (.030, .014, .008), .002, cut=True); rel = G.mesh("rel", C(), list(tris)); out = []
    for l in range(3):
        b = Build(); b.mat(C()); bk = .07
        b.box((-h, -.004, -.01), (h, bk, .50)); b.box((-h, -.055, 0), (h, 0, .060), "bd"); b.box((-h, -.030, .060), (h, 0, .085), "bd")
        for s in (1, -1):
            x = lambda u, v: tuple(sorted((s * u, s * v))); X = x(.525, h); b.box((X[0], -.060, .06), (X[1], 0, .56), "bd"); b.box((X[0], 0, .49), (X[1], bk, .56), "fd")
            if l == 0: Y = x(.560, .585); b.box((Y[0], -.072, .10), (Y[1], -.06, .50), "b"); Y = x(.63, .655); b.box((Y[0], -.072, .10), (Y[1], -.06, .50), "b")
            for o, z0, z1 in (((.012, .535, .56), (.030, .56, .60), (.018, .60, .635)) if l < 2 else ((.025, .54, .63),)): Y = x(.525 - o, h); b.box((Y[0], -.060 - o, z0), (Y[1], bk + o, z1))
            if l < 2:
                q = np.linspace(.16, .535, 9 if l == 0 else 4); top = lambda u: .455 + .125 * max(0, (u - .20) / .335) ** 2.4; b.grid(A([[(s * u, -.030, .085), (s * u, -.030, top(u) - .02), (s * u, -.045, top(u) - .015), (s * u, -.045, top(u)), (s * u, bk, top(u))] for u in q]), flip=s < 0)
        out.append([b.obj("wall", 30), rel[l]])
    return out

def ringed(G, rx, rz, tube, n, seed, y=-.10, z0=0.):
    """wreath of fruit and leaves: lumps wound round an oval ring"""
    rs = np.random.RandomState(seed)
    for i in range(n):
        a = 2 * PI * i / n; c = V(rx * math.cos(a), y, z0 + rz * math.sin(a)); G.ell(c, (tube * .95, tube * .80, tube * .95), .03)
        for k in range(3): g = rs.uniform(0, 2 * PI); q = rs.uniform(.030, .050); e = rs.uniform(-.9, .9) * tube; G.ell(c + V(math.cos(a) * e, -tube * .72 * math.sqrt(1 - (e / tube) ** 2) - .008, math.sin(a) * e) + V(-math.sin(a), 0, math.cos(a)) * rs.uniform(-.04, .04), (q, q * .8, q), .008)
def child(G, s, x, z, k):
    """small winged figure crouching against the ring; s: side, k: size"""
    e = lambda dx, y, dz, r, f=.02: G.ell((s * (x + dx * k), y, z + dz * k), tuple(q * k for q in r), f * k); e(0, -.16, .56, (.085, .085, .095)); e(.0, -.13, .36, (.11, .09, .15), .03); e(.03, -.13, .20, (.13, .10, .10), .03); G.tube([(s * (x + .02 * k), -.18, z + .17 * k), (s * (x - .16 * k), -.21, z + .17 * k), (s * (x - .18 * k), -.17, z + .02 * k)], [.06 * k, .055 * k, .04 * k], .02, sp=4); G.tube([(s * (x - .04 * k), -.17, z + .44 * k), (s * (x - .20 * k), -.17, z + .40 * k), (s * (x - .28 * k), -.14, z + .50 * k)], [.045 * k, .035 * k, .03 * k], .015, sp=4)
    G.tube([(s * (x + .08 * k), -.08, z + .44 * k), (s * (x + .20 * k), -.07, z + .50 * k), (s * (x + .24 * k), -.05, z + .30 * k)], [.05 * k, .06 * k, .02 * k], .02, sp=4); rolled(G, (s * (x + .14 * k), z + .11 * k), .12 * k, .0, -.13, 1.3, 90, -s, .028 * k)
def boss(b, rx, rz, y0, y1, l, z0=0.): n = (32, 20, 12)[l]; q = [(1, y0), (1, y1), (.93, y1 - .012), (.6, y1 - .035), (0, y1 - .045)]; b.grid(A([[(rx * r * math.cos(a), y, z0 + rz * r * math.sin(a)) for r, y in q] for a in np.linspace(0, 2 * PI, n + 1)]), cu=True)
def rwreath(tris=(7000, 1500, 260)):
    """round wreath about a plain boss over the window of the stair bays, a crouching child on either side; stands on the hood, 1.45 m high"""
    G = Grid((-1.22, -.36, -.02), (1.22, .04, 1.50), .0125); ringed(G, .565, .545, .185, 30, 3, -.11, .72); child(G, 1, .90, .02, .92); child(G, -1, .90, .02, .92); G.box((0, -.10, .04), (.62, .10, .06), .02, .02); rel = G.mesh("rel", L(), list(tris)); out = []
    for l in range(3): b = Build(); b.mat(L()); boss(b, .40, .39, .02, -.07, l, .72); out.append([b.obj("boss", 32), rel[l]])
    return out
def oval_att(tris=(9000, 1900, 320)):
    """tall oval wreath in the middle of the attic on the avenue, 2.6 m high, with a child at either foot"""
    G = Grid((-1.42, -.44, -.02), (1.42, .04, 2.72), .016); ringed(G, .80, 1.09, .19, 44, 5, -.17, 1.36); child(G, 1, 1.12, .0, 1.05); child(G, -1, 1.12, .0, 1.05); G.box((0, -.13, .05), (1.25, .13, .07), .02, .02); rel = G.mesh("rel", L(), list(tris)); out = []
    for l in range(3): b = Build(); b.mat(L()); boss(b, .68, .97, .02, -.10, l, 1.36); out.append([b.obj("boss", 32), rel[l]])
    return out
def cart(tris=(6500, 1400, 260)):
    """carving of the two panels between the third-floor windows on the avenue: a boss in a fruit wreath, ribbons above, fruit and scrolls below; origin at the boss"""
    G = Grid((-.64, -.24, -1.0), (.64, .04, .98), .011); ringed(G, .37, .40, .125, 22, 9, -.07); rs = np.random.RandomState(4)
    for s in (1, -1):
        for z, w in ((.74, .56), (.60, .50)): G.tube([(s * .06, -.07, z - .03), (s * .20, -.10, z + .05), (s * .34, -.06, z - .02), (s * .46, -.10, z + .06), (s * w, -.05, z + .01)], [.040, .055, .035, .050, .015], .012, sp=5)
        for z in (.36, .12, -.14, -.38): G.tube([(s * .44, -.06, z), (s * .55, -.10, z + .07), (s * .59, -.05, z + .16)], [.055, .045, .012], .015, sp=4)
        rolled(G, (s * .42, -.80), .12, .0, -.14, 1.4, 90, -s, .026); G.tube([(s * .10, -.08, -.86), (s * .28, -.10, -.90), (s * .44, -.08, -.92)], [.05, .05, .03], .015, sp=4)
    for i in range(34): x = rs.uniform(-.52, .52); q = rs.uniform(.035, .065); G.ell((x, -.08 - rs.uniform(0, .05), -.62 + .10 * math.cos(x * 5) + rs.uniform(-.06, .06)), (q, q, q), .008)
    G.ell((0, -.08, .62), (.10, .07, .09), .02); rel = G.mesh("rel", L(), list(tris)); out = []
    for l in range(3): b = Build(); b.mat(L()); boss(b, .27, .30, .02, -.08, l); out.append([b.obj("boss", 32), rel[l]])
    return out

def name():
    v, t, e = glyphs.text_mesh("FAYERWEATHER", os.path.join(mx.ROOT, "tools/fonts/Cinzel-SemiBold.ttf"), 1.18, 2); lo, hi = v.min(0), v.max(0); q = (v - (lo + hi) / 2) * [2.59 / (hi - lo)[0], .255 / (hi - lo)[1]]; o = glyphs.slab("n", [(q, t, e)], .003); o.data.materials.append(mat("LIMESTONE", (138, 116, 98))); return o

def soot(P, N, A_):
    """the front of the big consoles is stained brown to black where no rain reaches, clean on top of the lower scroll"""
    f = np.clip(-P[:, 1] / .5, 0, 1) * np.clip(1 - np.maximum(N[:, 2], 0) * 1.6, 0, 1) * (P[:, 2] < -.12) * np.clip(np.maximum(-N[:, 1], .55), 0, 1); return 1 - (f * .72)[:, None] * (1 - A([.40, .33, .28]))
D = dirt((.34, .30, .27), 1.7, .15)
three = lambda f: (lambda: [f(l) for l in range(3)])
M = {"fw_wreath": (three(wreath), (22, 60, 1e9), dict(ao=.3, paint=D)), "fw_garland": (garland, (22, 60, 1e9), dict(ao=.25, paint=D)), "fw_horns": (horns, (22, 60, 1e9), dict(ao=.35, paint=D)), "fw_scrolls": (three(scrolls), (22, 60, 1e9), dict(ao=.3, paint=D)), "fw_rwreath": (rwreath, (26, 70, 1e9), dict(ao=.3, paint=D)), "fw_ovalatt": (oval_att, (30, 80, 1e9), dict(ao=.3, paint=D)), "fw_cart": (cart, (26, 70, 1e9), dict(ao=.3, paint=D)), "fw_shield": (shield, (22, 60, 1e9), dict(ao=.3, paint=D)), "fw_console": (three(console), (22, 60, 1e9), dict(ao=.4, paint=dirt((.26, .22, .20), 1.5, .3, soot))),
     "fw_crest": (crest, (24, 60, 1e9), dict(ao=.25, paint=dirt((.42, .50, .47), 1.5, .2))), "txt_fw_name": (lambda: [name()], (70,), dict(ao=0, shadow=False, ground=False))}
if __name__ == "__main__":
    want, shot = args()
    for nm, (f, dist, kw) in M.items():
        if want and nm not in want: continue
        reset(); lods = [q if isinstance(q, list) else [q] for q in f()]; ship(nm, lods, dist=dist, **{"ground": False, **kw})
        if shot:
            for j, l in enumerate(lods):
                for o in l: o.hide_render = j > 0
            preview(f"{shot}/{nm}.png", lods[0], res=(560, 480), samples=10)
