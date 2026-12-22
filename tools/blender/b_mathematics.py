"""Carved stone and pressed copper of the 1896 halls, modelled from the 1903 and 1907 Library of Congress views of
Mathematics Hall (then Engineering). Used by src/hall1896.h.   blender -b --python tools/blender/b_mathematics.py -- assets/models [names] [--shot DIR]
  h96_carving  attic pier slab with bowl, rosette and plume      h96_shield  cartouche with fruit drops over the campus arch
  h96_boss     small oval shield over the Broadway window        h96_lunette shell and scrolls in the arched window pediment
  h96_crestF/B/C slots of the copper cresting (.756 m)           h96_acro    its scrolled corner piece
  h96_doric    fluted column of the porch                        h96_console bracket under the hood of the arch window
Everything faces -Y with the wall at y = 0; heights start at the bottom centre unless noted."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sculptlib import *
from ornaments import lobe, spiral_relief, strip, bracket, UP
import mathutils
STONE = (235, 219, 205)          # the same tint as the walls (Spec::stone)
L = lambda: mat("LIMESTONE", STONE)
COPPER = (216, 218, 222)      # same as Spec::copper in src/hall1896.h
C = lambda: mat("COPPER", COPPER)
def fruit(G, path, rad, seed, n=7, k=.006):
    """bunch of fruit and leaves along a path; rad(t) gives its half-thickness"""
    rs = np.random.RandomState(seed); P = spline(A(path, float), 6); G.tube(P, [rad(i / (len(P) - 1)) * .8 for i in range(len(P))], .01)
    for i, p in enumerate(P):
        r = rad(i / (len(P) - 1))
        for _ in range(n): d = rs.randn(3); d[1] = -abs(d[1]); d = unit(d); s = r * rs.uniform(.34, .58); G.ell(p + d * r * .85, (s, s, s * rs.uniform(1, 1.5)), k)
def plume(G, c, ang, l, w, y, bend=0., k=.006):
    """one curling acanthus frond rising from c"""
    a = math.radians(ang); t = np.linspace(0, 1, 6); g = a + math.radians(bend) * t ** 2; q = np.stack([np.cos(g), 0 * t, np.sin(g)], 1); p = V(c[0], y, c[1]) + np.concatenate([[V(0, 0, 0)], np.cumsum(q[1:] * (l / 5), 0)]); p[:, 1] -= .035 * np.sin(t * PI * .8); G.tube(p, w * np.array([.55, .9, 1., .95, .8, .45]), k, sp=3, flat=((q[2][2], 0, -q[2][0]), 1.25))

# ---- attic pier slab -------------------------------------------------------------------------------------------------------
def carving(lods=(1900, 460, 70)):
    out = []; H = 2.46; G = Grid((-.37, -.20, .20), (.37, -.02, 2.26), .0085)
    for i in range(18): a = 2 * PI * i / 18; d = V(math.cos(a), 0, math.sin(a)); G.tube([V(0, -.060, 1.23) + d * .075, V(0, -.052, 1.23) + d * .215], [.010, .024], .004)
    for r, w, y in ((.255, .030, -.065), (.285, .016, -.050)): G.tube([(r * math.cos(t), y, 1.23 + r * math.sin(t)) for t in np.linspace(0, 2 * PI, 33)], w, .006)
    G.ell((0, -.070, 1.23), (.062, .045, .062), .005)
    for s in (1, -1):                                                                                              # lion-foot leaves at the bottom
        for a, l, w in ((90 - s * 62, .27, .040), (90 - s * 32, .24, .045)): plume(G, (0, .30), a, l, w, -.055, s * 40)
        G.tube([(s * .03, -.06, .34), (s * .16, -.075, .30), (s * .25, -.06, .345)], [.03, .036, .016], .01, sp=4)
        G.tube([(s * .05, -.07, .99), (s * .15, -.08, .97), (s * .215, -.075, .905), (s * .17, -.07, .865)], [.020, .026, .022, .012], .006, sp=4)      # horns over the bowl
        fruit(G, [(s * .245, -.06, 1.80), (s * .25, -.065, 1.72), (s * .235, -.06, 1.62)], lambda t: .020 + .022 * math.sin(PI * min(1, t * 1.1 + .1)), 3 + s, 4)
        G.tube([(s * .06, -.055, 1.60), (s * .15, -.065, 1.545), (s * .24, -.06, 1.60), (s * .22, -.055, 1.655)], [.022, .028, .022, .010], .006, sp=4)
        for a, l, w, b in ((90 - s * 9, .47, .033, -s * 55), (90 - s * 24, .45, .034, -s * 80), (90 - s * 44, .38, .034, -s * 95), (90 - s * 68, .24, .030, -s * 95)): plume(G, (0, 1.72), a, l, w, -.055, b)
    G.tube([(0, -.06, .32), (0, -.07, .46), (0, -.065, .60)], [.060, .042, .070], .012, sp=4)
    G.ell((0, -.055, .72), (.255, .070, .060), .012); G.ell((0, -.070, .775), (.270, .060, .018), .006); G.tube([(-.20, -.10, .70), (0, -.125, .665), (.20, -.10, .70)], .010, .004, sp=4)
    G.tube([(0, -.065, .80), (0, -.080, .87), (0, -.065, .935)], [.055, .085, .045], .012, sp=4); G.tube([(0, -.06, 1.50), (0, -.075, 1.62), (0, -.06, 1.74)], [.030, .055, .040], .012, sp=4); plume(G, (0, 1.70), 90, .44, .036, -.06)
    rel = G.mesh("rel", L(), list(lods))
    for l in range(3):
        b = Build(); b.mat(L()); f = -.075; bv = (.02, .015, 0)[l]
        for x0, x1, z0, z1 in ((-.49, -.36, 0, 2.30), (.36, .49, 0, 2.30), (-.36, .36, 0, .22), (-.36, .36, 2.24, 2.30)): b.box((x0, f, z0), (x1, .0, z1), "b")
        if l < 2: b.grid(A([[(-.36, f, .22), (-.33, f + .035, .25)], [(.36, f, .22), (.33, f + .035, .25)], [(.36, f, 2.24), (.33, f + .035, 2.21)], [(-.36, f, 2.24), (-.33, f + .035, 2.21)]]), cu=True)
        q = .033 if l < 2 else 0; b.ngon([(-.36 + q, f + .035, .22 + q), (.36 - q, f + .035, .22 + q), (.36 - q, f + .035, 2.24 - q), (-.36 + q, f + .035, 2.24 - q)])
        for o, z0, z1 in (((.02, 2.30, 2.335), (.045, 2.335, 2.38), (.07, 2.38, H)) if l < 2 else ((.05, 2.30, H),)): b.box((-.49 - o * .6, f - o, z0), (.49 + o * .6, 0, z1), "b")
        out.append([b.obj("slab", 30), rel[l]])
    return out

# ---- cartouches --------------------------------------------------------------------------------------------------------------
def oval(G, c, rx, rz, w, y, dy, k=.012): G.apply((c[0] - rx - w, y - dy, c[1] - rz - w), (c[0] + rx + w, 0, c[1] + rz + w), k, lambda P: np.maximum(np.abs(np.sqrt(((P[0] - c[0]) / rx) ** 2 + ((P[2] - c[1]) / rz) ** 2) - 1) * min(rx, rz) - w, np.abs(P[1] - (y + 0)) - dy) - .012)
def rolled(G, c, r, y0, y1, turns=1.5, ph=0., sg=1, w=.030):
    """end of a scroll seen from the front: a drum with a raised spiral"""
    m, h = (y0 + y1) / 2, abs(y1 - y0) / 2; G.apply((c[0] - r - .02, y1 - .02, c[1] - r - .02), (c[0] + r + .02, y0 + .02, c[1] + r + .02), .008, lambda P: np.maximum(np.hypot(P[0] - c[0], P[2] - c[1]) - r * .95, np.abs(P[1] - m) - h)); t = np.linspace(0, 1, 26); q = r * (1 - t) ** .85 + r * .10; g = math.radians(ph) + sg * t * turns * 2 * PI; G.tube(np.stack([c[0] + q * np.cos(g), y1 - .03 * t - .005, c[1] + q * np.sin(g)], 1), w * (1 - .35 * t), .004)
def shield(tris=(4400, 1100, 200)):
    """the plate is one dished slab: an oval on a foot that flares to two sharp horns"""
    G = Grid((-.98, -.46, -.02), (.98, .02, 2.20), .0125); m = L(); z = 1.60
    def plate(P):
        x = np.abs(P[0]); e = (np.sqrt((x / .68) ** 2 + ((P[2] - z) / .53) ** 2) - 1) * .53; t = np.clip((1.40 - P[2]) / .38, 0, 1); o = np.minimum(e, np.maximum(np.maximum(x - .54 - .28 * t ** 2, .99 + .10 * (x / .8) ** 2 - P[2]), P[2] - 1.5))
        r = np.sqrt((x / .47) ** 2 + ((P[2] - z) / .345) ** 2); return np.maximum(np.maximum(o, -.135 - .085 * smooth((r - 1) / .40) - P[1]), P[1])
    G.apply((-.86, -.24, .97), (.86, .0, 2.16), .012, plate); G.ell((0, -.12, z), (.455, .115, .330), .006); oval(G, (0, z), .478, .350, .016, -.145, .02, .006); a = np.linspace(.22, PI - .22, 25); G.tube(np.stack([.66 * np.cos(a), 0 * a - .215, z + .51 * np.sin(a)], 1), .034, .012)
    for s in (1, -1):
        rolled(G, (s * .755, 1.74), .118, .0, -.25, 1.4, 90, -s); G.tube([(s * .54, -.16, 1.96), (s * .66, -.17, 1.90), (s * .76, -.17, 1.83)], [.05, .06, .045], .02, sp=4); G.box((s * .755, -.10, 1.62), (.10, .09, .07), .03, .02)
        fruit(G, [(s * .66, -.10, 1.03), (s * .69, -.12, .80), (s * .735, -.13, .52), (s * .76, -.12, .24)], lambda t: .042 + .085 * t ** 1.4, 5 + s, 6); G.tube([(s * .765, -.12, .16), (s * .77, -.10, .02)], [.07, .015], .01)
        fruit(G, [(s * .60, -.13, .98), (s * .50, -.16, .74), (s * .37, -.17, .62), (s * .22, -.15, .66)], lambda t: .055 + .045 * math.sin(PI * t), 9 + s, 7)
    G.box((0, -.16, .96), (.44, .16, .05), .01, .008); G.box((0, -.145, .875), (.40, .145, .06), .01, .008); G.tube([(0, -.13, .84), (0, -.10, .50), (0, -.07, .05)], [.20, .18, .15], .02, sp=5)
    for x in (-.13, 0, .13): G.tube([(x * 1.12, -.30, .80), (x * 1.1, -.26, .56), (x * .95, -.185, .32), (x * .86, -.175, .12)], [.082, .080, .070, .062], .008, sp=5)
    G.tube([(-.235, -.32, .77), (.235, -.32, .77)], .085, .012); G.tube([(-.18, -.20, .065), (.18, -.20, .065)], .058, .012)
    return G.mesh("shield", m, list(tris))
def boss(tris=(1500, 380, 90)):
    """small oval shield between scrolls, .8 m high, under the pointed pediment of the Broadway front"""
    G = Grid((-.80, -.30, -.02), (.80, .02, .86), .0095); m = L(); z = .40
    G.ell((0, -.05, z), (.33, .10, .40), .015); oval(G, (0, z), .285, .355, .032, -.08, .08, .008); G.ell((0, -.10, z), (.235, .09, .305), .006)
    for s in (1, -1):
        rolled(G, (s * .47, .62), .085, .0, -.15, 1.3, 90, -s, .022); rolled(G, (s * .63, .28), .070, .0, -.12, 1.2, -90, s, .018); G.tube([(s * .30, -.08, .74), (s * .42, -.09, .72), (s * .50, -.09, .70)], [.035, .04, .02], .015, sp=4); G.tube([(s * .54, -.08, .58), (s * .60, -.08, .44), (s * .68, -.07, .33)], [.035, .045, .025], .015, sp=4); G.tube([(s * .60, -.07, .22), (s * .42, -.08, .14), (s * .20, -.08, .06)], [.02, .045, .03], .015, sp=4); G.box((s * .42, -.03, .42), (.14, .03, .20), .03, .03)
    G.tube([(-.10, -.10, .80), (0, -.12, .83), (.10, -.10, .80)], [.02, .04, .02], .01, sp=4); return G.mesh("boss", m, list(tris))
def lunette(tris=(620, 170, 40)):
    G = Grid((-1.0, -.15, -.01), (1.0, .02, .46), .0095); m = L()
    for i in range(7): a = math.radians(-78 + 26 * i); G.tube([(0, -.03, .08), (.13 * math.sin(a), -.075, .08 + .14 * math.cos(a)), (.24 * math.sin(a), -.05, .08 + .27 * math.cos(a))], [.018, .034, .030], .006, sp=3)
    for s in (1, -1): G.tube([(s * .10, -.05, .07), (s * .34, -.06, .12), (s * .52, -.06, .20), (s * .66, -.05, .15), (s * .60, -.05, .07), (s * .52, -.05, .11)], [.03, .036, .032, .028, .022, .014], .008, sp=5); G.tube([(s * .60, -.045, .18), (s * .78, -.045, .10), (s * .95, -.035, .035)], [.026, .024, .008], .008, sp=4); G.ell((s * .30, -.05, .20), (.05, .03, .07), .012)
    return G.mesh("lunette", m, list(tris))

# ---- copper cresting -----------------------------------------------------------------------------------------------------------
PITCH = .756
def crest(l, kind):
    """one slot of the cresting, PITCH wide round x = 0. F: finial with a garland to either side; B: fluted block with volutes and a disc towards the next one; C: block without the disc"""
    b = Build(); b.mat(C()); h = PITCH / 2; back = .09
    if kind == "F": top = [(-h, .335), (-.12, .36), (-.09, .42), (.09, .42), (.12, .36), (h, .335)]
    else: top = [(-h, .335), (-.29, .36), (-.24, .46), (.24, .46), (.29, .36), (h, .335)]
    b.extrude([(-h, -.01), (h, -.01)] + top[::-1], -.015, back, 0)
    if kind == "F":
        if l == 2: b.box((-.075, -.06, .30), (.075, .06, .72), "b"); b.box((-.5, -.06, .22), (.5, -.01, .33)); return b.obj("crest", 30)
        b.box((-.085, -.06, 0), (.085, .05, .40), "bd"); b.lathe([(.085, .40), (.105, .43), (.105, .455), (.06, .47), (.05, .49), (.09, .515), (.105, .56), (.095, .63), (.055, .69), (0, .72)][::(1, 2)[l]] + ([(0, .72)] if l else []), (12, 6)[l])
        if l == 0:
            for a in range(8): t = 2 * PI * a / 8; o = V(math.cos(t), math.sin(t), 0); strip(b, [o * r + UP * z for r, z in ((.07, .50), (.112, .55), (.120, .62), (.150, .665))], np.repeat((o * .9 - UP * .3)[None], 4, 0), [.05, .07, .05, .01], .010, .010, .006, 3)
            for q in range(4): lobe(b, (0, .10 + .06 * q), 90 + (-30, 30)[q % 2], .17, .065, .03, 0, 4, -.06)
        for s in (1, -1):
            t = np.linspace(0, 1, (13, 5)[l]); P = np.stack([s * (.10 + .44 * t), -.045 - .02 * np.sin(PI * t), .335 - .11 * np.sin(PI * t)], 1); b.tube(P, .026 + .034 * np.sin(PI * t) * (1 + .30 * np.cos(np.arange(len(t)) * PI) * (l == 0)), (7, 4)[l])
    else:
        b.box((-.20, -.055, 0), (.20, 0, .47), "bd"); b.box((-.25, -.095, .475), (.25, back + .02, .525), "" if l < 2 else "b")
        if l < 2:
            b.box((-.215, -.075, .44), (.215, 0, .475), "b"); b.box((-.22, -.075, 0), (.22, 0, .05), "bd"); b.extrude([(-.21, .525), (.21, .525), (.13, .58), (-.13, .58)], -.07, back, .0)
            for s in (1, -1): b.extrude([(s * .285 + .038 * math.cos(q), .425 + .038 * math.sin(q)) for q in 2 * PI * np.arange((9, 6)[l]) / (9, 6)[l]], -.075, .05, .008 if l == 0 else 0)
        if l == 0:
            for q in (-.115, .115): b.box((q - .055, -.078, .05), (q + .055, -.05, .44), "b")
        if kind == "B" and l < 2:
            n = (14, 7)[l]
            for r0, r1, y0, y1 in ((.085, .075, -.015, -.050), (.075, .055, -.050, -.040), (.055, .030, -.040, -.030), (.030, .001, -.030, -.060)): b.grid(A([[(h + r * math.cos(t), y, .17 + r * math.sin(t)) for r, y in ((r0, y0), (r1, y1))] for t in 2 * PI * np.arange(n) / n]), cu=True, flip=True)
    if l == 0:
        for k in range(7): x = -h + (k + .5) * PITCH / 7; b.grid(A([[(x + rx * math.cos(a), -.034 - .028 * d, -.115 + rz * math.sin(a)) for a in 2 * PI * np.arange(7) / 7] for rx, rz, d in ((.036, .052, 0), (.024, .036, 1), (.001, .001, 1.25))]), cv=True, flip=False)
    return b.obj("crest", 34)
def acro(l):
    """corner scroll on both faces: origin at the outer corner, one arm to -X (facing -Y), its mirror image to +Y (facing +X)"""
    b = Build(); b.mat(C()); Q = np.diag([.64, 1., .88]); mir = A([[0, -1, 0], [-1, 0, 0], [0, 0, 1.]]) @ Q; out = [(-.97, 0), (0, 0), (0, .80), (-.05, .845), (-.14, .85), (-.24, .80), (-.30, .70), (-.38, .58), (-.52, .50), (-.68, .47), (-.80, .52), (-.90, .53), (-.97, .47)]
    if l == 2: out = [(-.97, 0), (0, 0), (0, .82), (-.2, .82), (-.38, .55), (-.97, .48)]
    for R in (Q, mir):
        b.at(R); b.extrude(out, -.02, .08, .012 if l == 0 else 0)
        if l < 2:
            n = (22, 9)[l]; spiral_relief(b, (-.155, .69), .135, 1.35, .050, .045, n, 160, 1, -.02, False); b.at(R); spiral_relief(b, (-.84, .41), .085, 1.2, .034, .035, (14, 7)[l], 20, -1, -.02, False); b.at(R)
            t = np.linspace(0, 1, (12, 5)[l]); P = np.stack([-.80 + .56 * t, 0 * t - .035, .47 + .10 * np.sin(t * 5.2 + 3.4) + .17 * t ** 2], 1); b.tube(P, .030, (6, 4)[l])
            for x, z, a, q in ((-.10, .10, 100, .36), (-.12, .10, 128, .34), (-.16, .08, 152, .30), (-.05, .12, 84, .34)): lobe(b, (x, z), a, q, .10, .05, 10, (5, 3)[l], -.02)
            b.box((-.97, -.05, 0), (0, 0, .06), "bd")
    b.at(); return b.obj("acro", 34)

# ---- porch column, hood bracket ---------------------------------------------------------------------------------------------------
def doric(l):
    b = Build(); b.mat(L()); H = 5.05; rb, rt = .325, .272; seg = (80, 40, 12)[l]; b.rect([(0, 0), (0, .07)], .40, .40); b.lathe([(.395, .07), (.415, .095), (.415, .125), (.385, .15), (.355, .155), (.355, .17), (.365, .185), (.36, .205), (rb + .01, .215), (rb, .24)][::(1, 1, 3)[l]] + ([(rb, .24)] if l == 2 else []), (32, 18, 12)[l])
    z = np.linspace(.24, 4.52, (9, 5, 2)[l]); r = rb + (rt - rb) * ((z - .24) / 4.28) ** 1.5; fl = 20
    def mod(a, q, zz): u = np.abs(np.sin(a * fl / 2)); return q - (.020 if l == 0 else .014) * (1 - u ** 1.6 * 0 - np.abs(np.cos(a * fl / 2)) ** 1.5) * smooth((zz - .28) / .06) * smooth((4.47 - zz) / .05)
    zz = np.concatenate([[.24, .30, .36], z[1:-1], [4.36, 4.44, 4.52]]) if l < 2 else z; rr = rb + (rt - rb) * ((zz - .24) / 4.28) ** 1.5; b.lathe(list(zip(rr, zz)), seg, mod=mod if l < 2 else None)
    b.lathe([(rt, 4.52), (rt + .025, 4.535), (rt + .025, 4.56), (rt, 4.575), (rt, 4.70), (rt + .02, 4.71), (rt + .02, 4.73), (rt + .045, 4.75), (rt + .10, 4.80), (rt + .125, 4.85), (rt + .12, 4.87)] if l < 2 else [(rt, 4.52), (rt, 4.72), (rt + .12, 4.87)], (36, 18, 12)[l]); b.rect([(0, 4.87), (0, 4.98), (.02, 4.99), (.035, 5.02), (.035, H)] if l < 2 else [(.01, 4.87), (.01, H)], .405, .405, bottom=True)
    if l == 0:
        for k in range(8): a = 2 * PI * (k + .5) / 8; R = np.stack([V(-math.sin(a), math.cos(a), 0), V(-math.cos(a), -math.sin(a), 0), UP], 1); b.at(R, V(math.cos(a), math.sin(a), 0) * rt + UP * 4.638); b.grid(A([[(q * math.cos(t), -d, q * math.sin(t)) for q, d in ((.045, 0), (.036, .022), (.018, .012), (.001, .028))] for t in 2 * PI * np.arange(8) / 8]), cu=True, flip=True)
        b.at()
        for k in range(24): a = 2 * PI * k / 24; b.ball(V(math.cos(a), math.sin(a), 0) * (rt + .085) + UP * 4.80, (.026, .026, .040), 6, 4)
    return b.obj("doric", 40)
def consol(l):
    """hood bracket: 1.45 m tall with a leaf drop, origin at the top centre of its back"""
    o = bracket(l, .32, (.155, 1.10), .135, (.275, .20), .095, 1.30, .38, .05, "LIMESTONE", 11, True, True, .10); o.data.transform(mathutils.Matrix.Translation((0, -.38, -1.30))); o.data.materials[0] = L(); b = Build(); b.mat(L())
    if l < 2:
        for a, q in ((-90, .30), (-118, .22), (-62, .22)): lobe(b, (0, -1.24), a, q, .11, .06, 0, (5, 3)[l], -.03)
        b.box((-.10, -.045, -1.30), (.10, 0, -1.18), "b")
    else: b.box((-.09, -.05, -1.50), (.09, 0, -1.2), "b")
    return [o, b.obj("drop", 40)]

M = {"h96_carving": (carving, (20, 60, 1e9)), "h96_shield": (shield, (22, 65, 1e9)), "h96_boss": (boss, (18, 55, 1e9)), "h96_lunette": (lunette, (18, 50, 160)), **{f"h96_crest{k}": (lambda k=k: [crest(l, k) for l in range(3)], (24, 60, 1e9)) for k in "FBC"}, "h96_acro": (lambda: [acro(l) for l in range(3)], (28, 80, 1e9)), "h96_doric": (lambda: [doric(l) for l in range(3)], (18, 55, 1e9)), "h96_console": (lambda: [consol(l) for l in range(3)], (18, 55, 1e9))}
if __name__ == "__main__":
    want, shot = args()
    for name, (f, dist) in M.items():
        if want and name not in want: continue
        reset(); lods = [l if isinstance(l, list) else [l] for l in f()]; print(name, "tris", [sum(len(p.vertices) - 2 for o in l for p in o.data.polygons) for l in lods]); ship(name, lods, dist=dist, ao=0 if name[4:6] in ("cr", "ac") else .35)
        if shot:
            for i in range(3):
                for j, l in enumerate(lods):
                    for o in l: o.hide_render = j != i
                if i == 0 or "lods" in shot: preview(f"{shot}/{name}_{i}.png", lods[i], res=(560, 640), samples=16)
