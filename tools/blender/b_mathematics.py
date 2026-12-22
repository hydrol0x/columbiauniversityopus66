"""Carved stone and pressed copper of the 1896 halls, modelled from the 1903 and 1907 Library of Congress views of
Mathematics Hall (then Engineering). Used by src/hall1896.h.   blender -b --python tools/blender/b_mathematics.py -- assets/models [names] [--shot DIR]
  h96_carving  attic pier slab with bowl, rosette and plume      h96_shield  cartouche with fruit drops over the campus arch
  h96_boss     small oval shield over the Broadway window        h96_lunette shell and scrolls in the arched window pediment
  h96_crest    one length of the copper cresting (2.27 m)        h96_acro    its scrolled corner piece
  h96_doric    fluted column of the porch                        h96_console bracket under the hood of the arch window
Everything faces -Y with the wall at y = 0; heights start at the bottom centre unless noted."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sculptlib import *
from ornaments import lobe, spiral_relief, strip, bracket, UP
import mathutils
L = lambda: mat("LIMESTONE")
C = lambda: mat("COPPER")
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
def carving(lods=(1500, 420, 70)):
    out = []; H = 2.46; G = Grid((-.37, -.20, .20), (.37, -.02, 2.26), .0085)
    G.box((0, -.03, 1.23), (.36, .012, 1.02), .0, .0)                                                             # ground of the sunk panel
    for i in range(18): a = 2 * PI * i / 18; d = V(math.cos(a), 0, math.sin(a)); G.tube([V(0, -.060, 1.23) + d * .075, V(0, -.052, 1.23) + d * .215], [.010, .024], .004)
    for r, w, y in ((.255, .030, -.065), (.285, .016, -.050)): G.tube([(r * math.cos(t), y, 1.23 + r * math.sin(t)) for t in np.linspace(0, 2 * PI, 33)], w, .006)
    G.ell((0, -.070, 1.23), (.062, .045, .062), .005)
    for s in (1, -1):                                                                                              # lion-foot leaves at the bottom
        for a, l, w in ((90 - s * 62, .27, .040), (90 - s * 32, .24, .045)): plume(G, (0, .30), a, l, w, -.055, s * 40)
        G.tube([(s * .03, -.06, .34), (s * .16, -.075, .30), (s * .25, -.06, .345)], [.03, .036, .016], .01, sp=4)
        G.tube([(s * .05, -.07, .99), (s * .15, -.08, .97), (s * .215, -.075, .905), (s * .17, -.07, .865)], [.020, .026, .022, .012], .006, sp=4)      # horns over the bowl
        fruit(G, [(s * .245, -.06, 1.80), (s * .25, -.065, 1.72), (s * .235, -.06, 1.62)], lambda t: .020 + .022 * math.sin(PI * min(1, t * 1.1 + .1)), 3 + s, 4)
        G.tube([(s * .06, -.055, 1.60), (s * .15, -.065, 1.545), (s * .24, -.06, 1.60), (s * .22, -.055, 1.655)], [.022, .028, .022, .010], .006, sp=4)
        for a, l, w, b in ((90 - s * 16, .46, .045, -s * 10), (90 - s * 38, .42, .045, -s * 55), (90 - s * 62, .28, .036, -s * 80)): plume(G, (0, 1.72), a, l, w, -.055, b)
    G.tube([(0, -.06, .32), (0, -.07, .46), (0, -.065, .60)], [.060, .042, .070], .012, sp=4)
    G.ell((0, -.055, .72), (.255, .070, .060), .012); G.ell((0, -.070, .775), (.270, .060, .018), .006); G.tube([(-.20, -.10, .70), (0, -.125, .665), (.20, -.10, .70)], .010, .004, sp=4)
    G.tube([(0, -.065, .80), (0, -.080, .87), (0, -.065, .935)], [.055, .085, .045], .012, sp=4); G.tube([(0, -.06, 1.50), (0, -.075, 1.62), (0, -.06, 1.74)], [.030, .055, .040], .012, sp=4); plume(G, (0, 1.70), 90, .48, .050, -.06)
    rel = G.mesh("rel", L(), list(lods))
    for l in range(3):
        b = Build(); b.mat(L()); f = -.075; bv = (.02, .015, 0)[l]
        for x0, x1, z0, z1 in ((-.49, -.36, 0, 2.30), (.36, .49, 0, 2.30), (-.36, .36, 0, .22), (-.36, .36, 2.24, 2.30)): b.box((x0, f, z0), (x1, .0, z1), "b")
        if l < 2: b.grid(A([[(-.36, f, .22), (-.33, f + .035, .25)], [(.36, f, .22), (.33, f + .035, .25)], [(.36, f, 2.24), (.33, f + .035, 2.21)], [(-.36, f, 2.24), (-.33, f + .035, 2.21)]]), cu=True)
        else: b.ngon([(-.36, f + .03, .22), (.36, f + .03, .22), (.36, f + .03, 2.24), (-.36, f + .03, 2.24)])
        for o, z0, z1 in (((.02, 2.30, 2.335), (.045, 2.335, 2.38), (.07, 2.38, H)) if l < 2 else ((.05, 2.30, H),)): b.box((-.49 - o * .6, f - o, z0), (.49 + o * .6, 0, z1), "b")
        out.append([b.obj("slab", 30), rel[l]])
    return out

# ---- cartouches --------------------------------------------------------------------------------------------------------------
def oval(G, c, rx, rz, w, y, dy, k=.012): G.apply((c[0] - rx - w, y - dy, c[1] - rz - w), (c[0] + rx + w, 0, c[1] + rz + w), k, lambda P: np.maximum(np.abs(np.sqrt(((P[0] - c[0]) / rx) ** 2 + ((P[2] - c[1]) / rz) ** 2) - 1) * min(rx, rz) - w, np.abs(P[1] - (y + 0)) - dy) - .012)
def rolled(G, c, r, y0, y1, turns=1.5, ph=0., sg=1, w=.030):
    """end of a scroll seen from the front: a drum with a raised spiral"""
    m, h = (y0 + y1) / 2, abs(y1 - y0) / 2; G.apply((c[0] - r - .02, y1 - .02, c[1] - r - .02), (c[0] + r + .02, y0 + .02, c[1] + r + .02), .008, lambda P: np.maximum(np.hypot(P[0] - c[0], P[2] - c[1]) - r * .95, np.abs(P[1] - m) - h)); t = np.linspace(0, 1, 26); q = r * (1 - t) ** .85 + r * .10; g = math.radians(ph) + sg * t * turns * 2 * PI; G.tube(np.stack([c[0] + q * np.cos(g), y1 - .03 * t - .005, c[1] + q * np.sin(g)], 1), w * (1 - .35 * t), .004)
def shield(tris=(3600, 900, 150)):
    G = Grid((-.98, -.46, -.02), (.98, .02, 2.18), .0125); m = L(); z = 1.58
    G.ell((0, -.05, z), (.60, .13, .47), .02); oval(G, (0, z), .55, .425, .055, -.10, .10); G.ell((0, -.13, z), (.465, .115, .335), .008)
    G.tube([(-.42, -.12, 2.02), (-.20, -.15, 2.10), (.20, -.15, 2.10), (.42, -.12, 2.02)], [.05, .06, .06, .05], .03, sp=5)
    for s in (1, -1):
        G.tube([(s * .50, -.10, 1.93), (s * .70, -.12, 1.86), (s * .74, -.12, 1.66)], [.06, .075, .06], .03, sp=5); rolled(G, (s * .745, 1.72), .125, .0, -.21, 1.4, 90, -s)
        G.tube([(s * .72, -.09, 1.58), (s * .70, -.08, 1.36), (s * .80, -.09, 1.20)], [.055, .055, .035], .03, sp=5); G.tube([(s * .80, -.08, 1.21), (s * .55, -.10, 1.15), (s * .25, -.10, 1.10)], [.03, .055, .05], .03, sp=5); G.box((s * .50, -.05, 1.26), (.27, .05, .10), .03, .03)
        fruit(G, [(s * .78, -.12, 1.10), (s * .79, -.13, .88), (s * .80, -.12, .62), (s * .79, -.10, .36), (s * .77, -.08, .20)], lambda t: .055 + .075 * math.sin(PI * min(1, .12 + .85 * t)) ** 1.2, 5 + s, 6); G.tube([(s * .77, -.08, .22), (s * .76, -.07, .10)], [.05, .015], .01)
        fruit(G, [(s * .70, -.12, 1.03), (s * .56, -.15, .78), (s * .38, -.15, .68), (s * .24, -.12, .80)], lambda t: .055 + .045 * math.sin(PI * t), 9 + s, 6)
    G.box((0, -.17, .985), (.44, .17, .035), .01, .008); G.box((0, -.15, .915), (.40, .15, .05), .01, .008)
    for i in range(12):                                                                                              # scrolled keystone, deeper at the top
        t = i / 11; zz = .86 - .80 * t; G.box((0, -.10 - .06 * (1 - t), zz), (.235 - .065 * t, .12 + .09 * (1 - t) + .02 * math.sin(t * 6), .045), .015, .02)
    G.tube([(-.23, -.33, .80), (.23, -.33, .80)], .075, .015); G.tube([(-.18, -.21, .07), (.18, -.21, .07)], .055, .015)
    for x in (-.11, 0, .11): G.tube([(x * 1.1, -.40, .74), (x, -.335, .50), (x * .85, -.26, .28), (x * .8, -.245, .12)], .020, .006, sp=4)
    return G.mesh("shield", m, list(tris))
def boss(tris=(900, 240, 60)):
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
def crest(l):
    """finial at x = -.567, two blocks at .19 and .945 with a disc between them; the gutter moulding with its eggs hangs below z = 0"""
    b = Build(); b.mat(C()); X0, X1 = -1.134, 1.134; fx = -.567; back = .09; top = [(X0, .40), (X0 + .06, .34), (fx - .12, .38), (fx - .09, .44), (fx + .09, .44), (fx + .12, .38), (-.10, .34), (-.03, .46), (.41, .46), (.47, .37), (.567, .335), (.665, .37), (.725, .46), (X1, .46)]
    if l == 2: top = [(X0, .36), (-.03, .36), (-.02, .52), (.42, .52), (.45, .36), (.69, .36), (.72, .52), (X1, .52)]
    b.extrude([(X0, -.01), (X1, -.01)] + top[::-1], -.015, back, 0)
    if l == 2: b.box((fx - .06, -.05, .35), (fx + .06, .06, .72)); return b.obj("crest", 30)
    for x in (.19, .945):
        b.box((x - .20, -.055, 0), (x + .20, 0, .47), "bd"); b.box((x - .25, -.095, .47), (x + .25, back + .02, .525), ""); b.box((x - .215, -.075, .44), (x + .215, 0, .47), "b")
        if l == 0:
            for q in (-.115, .115): b.box((x + q - .055, -.078, .05), (x + q + .055, -.05, .44), "b")
            b.extrude([(x - .20, .525), (x + .20, .525), (x + .13, .575), (x - .13, .575)], -.07, back, .0)
        b.box((x - .22, -.075, 0), (x + .22, 0, .05), "bd")
    s = (12, 6)[l]
    for r0, r1, y0, y1 in ((.085, .075, -.015, -.050), (.075, .055, -.050, -.040), (.055, .030, -.040, -.030), (.030, .001, -.030, -.060)): b.grid(A([[(.567 + r * math.cos(t), y, .17 + r * math.sin(t)) for r, y in ((r0, y0), (r1, y1))] for t in 2 * PI * np.arange(s) / s]), cu=True, flip=True)
    b.box((fx - .085, -.06, 0), (fx + .085, .05, .40), "bd"); b.lathe([(.085, .40), (.10, .44), (.10, .46), (.055, .48), (.05, .51), (.085, .54), (.095, .59), (.080, .66), (.045, .72), (0, .745)][::(1, 2)[l]] + ([(0, .745)] if l else []), (12, 6)[l], (fx, 0, 0))
    if l == 0:
        for a in range(6): t = 2 * PI * a / 6; o = V(math.cos(t), math.sin(t), 0); strip(b, [V(fx, 0, 0) + o * r + UP * z for r, z in ((.06, .47), (.10, .52), (.135, .565), (.13, .60))], np.repeat((o * .9 - UP * .3)[None], 4, 0), [.05, .07, .06, .01], .010, .010, .006, 3)
        for q in range(4): lobe(b, (fx, .10 + .06 * q), 90 + (-28, 28)[q % 2], .16, .06, .03, 0, 4, -.06)
    for s_ in (1, -1):                                                                                                # little garland on each side of the finial
        t = np.linspace(0, 1, (9, 4)[l]); P = np.stack([fx + s_ * (.10 + .36 * t), -.035 - .02 * np.sin(PI * t), .30 - .10 * np.sin(PI * t)], 1); b.tube(P, .020 + .024 * np.sin(PI * t) * (1 + .35 * np.cos(np.arange(len(t)) * PI) * (l == 0)), (6, 4)[l])
    if l == 0:
        for k in range(20): x = X0 + (k + .5) * (X1 - X0) / 20; b.grid(A([[(x + rx * math.cos(a), -.034 - .028 * d, -.115 + rz * math.sin(a)) for a in 2 * PI * np.arange(7) / 7] for rx, rz, d in ((.036, .052, 0), (.024, .036, 1), (.001, .001, 1.25))]), cv=True, flip=False); 
    return b.obj("crest", 34)
def acro(l):
    """corner scroll on both faces: origin at the outer corner, one arm to -X (facing -Y), its mirror image to +Y (facing +X)"""
    b = Build(); b.mat(C()); mir = A([[0, -1, 0], [-1, 0, 0], [0, 0, 1.]]); out = [(-.97, 0), (0, 0), (0, .80), (-.05, .845), (-.14, .85), (-.24, .80), (-.30, .70), (-.38, .58), (-.52, .50), (-.68, .47), (-.80, .52), (-.90, .53), (-.97, .47)]
    if l == 2: out = [(-.97, 0), (0, 0), (0, .82), (-.2, .82), (-.38, .55), (-.97, .48)]
    for R in (np.eye(3), mir):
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
    o = bracket(l, .32, (.155, 1.10), .135, (.275, .20), .095, 1.30, .38, .05, "LIMESTONE", 11, True, True, .10); o.data.transform(mathutils.Matrix.Translation((0, -.38, -1.30))); b = Build(); b.mat(L())
    if l < 2:
        for a, q in ((-90, .30), (-118, .22), (-62, .22)): lobe(b, (0, -1.24), a, q, .11, .06, 0, (5, 3)[l], -.03)
        b.box((-.10, -.045, -1.30), (.10, 0, -1.18), "b")
    else: b.box((-.09, -.05, -1.50), (.09, 0, -1.2), "b")
    return [o, b.obj("drop", 40)]

M = {"h96_carving": (carving, (20, 60, 1e9)), "h96_shield": (shield, (22, 65, 1e9)), "h96_boss": (boss, (18, 55, 1e9)), "h96_lunette": (lunette, (18, 50, 160)), "h96_crest": (lambda: [crest(l) for l in range(3)], (24, 70, 1e9)), "h96_acro": (lambda: [acro(l) for l in range(3)], (28, 80, 1e9)), "h96_doric": (lambda: [doric(l) for l in range(3)], (18, 55, 1e9)), "h96_console": (lambda: [consol(l) for l in range(3)], (18, 55, 1e9))}
if __name__ == "__main__":
    want, shot = args()
    for name, (f, dist) in M.items():
        if want and name not in want: continue
        reset(); lods = [l if isinstance(l, list) else [l] for l in f()]; print(name, "tris", [sum(len(p.vertices) - 2 for o in l for p in o.data.polygons) for l in lods]); ship(name, lods, dist=dist, ao=.35)
        if shot:
            for i in range(3):
                for j, l in enumerate(lods):
                    for o in l: o.hide_render = j != i
                if i == 0 or "lods" in shot: preview(f"{shot}/{name}_{i}.png", lods[i], res=(560, 640), samples=16)
