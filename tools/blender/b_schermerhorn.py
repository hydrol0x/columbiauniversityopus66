"""Schermerhorn Hall: carved stone, copper cresting and letters, sized from two Library of Congress plates of about 1900 and 1905 and the walk-through video.
   blender -b --python tools/blender/b_schermerhorn.py -- assets/models [names] [--shot DIR]
  sch_cap     Corinthian capital of the porch, origin at the foot of the bell      sch_swag   fruit festoon between two rosettes (panels beside the porch)
  sch_wreath  laurel ring round the clock and the round windows, .74 to 1.20 m     sch_waves  running scrolls under the clock
  sch_dial    clock face with hands and numerals
  sch_crest   1.362 m of the copper gutter wall with the egg moulding under it     sch_brk    small scroll bracket under a ground-floor sill
  sch_console S-shaped bracket with a hanging leaf beside the ground-floor windows, 1.25 m, origin at its top; it, the capital and the festoon follow 4K drone frames taken 20 m away
Pieces on a wall have their back plane at y = 0 and face -Y."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.environ["ONLY"] = "-"
from sculptlib import *
from courtlib import *
from b_mathematics import fruit
import glyphs, bpy
from ornaments import lobe, spiral_relief, strip, bracket
import mathutils
LIME = "LIMESTONE"
STONE, COPPER = (250, 243, 232), (232, 226, 214)      # the tints ST and CU of src/b_schermerhorn.cpp
def new(m=LIME, t=(255, 255, 255)): b = Build(); b.mat(mat(m, t)); return b
three = lambda f: [f(i) for i in range(3)]

def cap(l):
    """Corinthian: two rows of eight acanthus leaves, corner volutes, small helices and a flower on each hollow side of the abacus; .70 m to the abacus, .81 in all"""
    b = new(LIME, STONE); R, H = .335, .70; n = (32, 16, 8)[l]; b.lathe([(R + .03, -.04), (R + .045, -.02), (R + .03, .01), (R - .005, .02), (R - .005, .22), (R + .02, .46), (R + .085, H)] if l < 2 else [(R + .03, -.03), (R + .06, .30), (R + .13, H)], n); rot8 = lambda a: np.stack([V(-math.sin(a), math.cos(a), 0), V(math.cos(a), math.sin(a), 0), UP3], 1)
    if l < 2:
        for h, w, ph, o in ((.30, .285, 0, .0), (.52, .28, .5, .010)):
            for i in range(8): a = 2 * PI * (i + ph) / 8; M = rot8(a); r = R + o; c = [M @ V(0, y, z) for y, z in ((r + .012, .02), (r + .046, h * .40), (r + .060, h * .74), (r + .092, h * .93), (r + .140, h * .985), (r + .172, h * .93), (r + .165, h * .84))]; N = [M @ V(0, y, z) for y, z in ((1, .1), (1, 0), (1, -.1), (.8, -.6), (.1, -1), (-.8, -.6), (-1, 0))]; acan(b, c, [-n if k > 3 and False else n for k, n in enumerate(N)], A([.88, 1.0, 1.0, .92, .80, .60, .25]) * w, 5, l, ser=.34, cup=.04, rel=1.0, rib=.12)
    for i in range(4):
        ca = PI / 4 + i * PI / 2; M = rot8(ca); m = (24, 9, 5)[l]; c = V(0, R + .235, .575); P = [M @ V(0, R + .03, .34), M @ V(0, R + .07, .50), M @ V(0, R + .13, .62)]
        for t in np.linspace(0, 1, m): q = .105 * (1 - t) ** .8 + .014; g = PI * .62 - t * 2 * PI * (1.6 if l == 0 else .9); P.append(M @ (c + V(0, q * math.cos(g), q * math.sin(g))))
        P = A(P); T = np.gradient(P, axis=0); s = M @ V(1, 0, 0); N = A([unit(np.cross(s, q)) for q in T]); hw = np.interp(np.linspace(0, 1, len(P)), [0, .2, 1], [.030, .055, .042]); b.grid(A([[p - s * w + m_ * .012, p + s * w + m_ * .012, p + s * w - m_ * .012, p - s * w - m_ * .012] for p, m_, w in zip(P, N, hw)]), cv=True)
        if l < 2:
            M = rot8(i * PI / 2); b.at(np.stack([M[:, 0], -M[:, 1], M[:, 2]], 1), M @ V(0, R + .080, 0))
            for e in (1, -1): spiral_relief(b, (e * .070, .590), .055, 1.2, .022, .035, (12, 6)[l], 90 + e * 60, -e, 0, l == 0); acan(b, [(e * .13, -.0, .36), (e * .115, -.03, .47), (e * .085, -.04, .545)], (0, -1, 0), [.05, .075, .02], 2, 1)
            b.at(); c = M @ V(0, R + .150, H + .045)
            for k in range(5 if l == 0 else 0): a = 2 * PI * k / 5; b.ball(c + M @ V(.045 * math.cos(a), 0, .045 * math.sin(a)), (.030, .030, .030), 6, 4)
            b.ball(c + M @ V(0, .02, 0), (.028, .028, .028) if l == 0 else (.07, .05, .07), 6, 4)
    R_ = []; m = (7, 3, 1)[l]
    for f, z in ([(.44, H - .01), (.475, H + .025), (.485, H + .045), (.52, H + .055), (.525, H + .11)] if l < 2 else [(.47, H - .01), (.52, H + .11)]):          # abacus with hollowed sides
        q = []
        for i in range(4):
            c0, c1 = [V(math.cos(u), math.sin(u)) * f * 1.38 for u in (-PI / 4 + i * PI / 2, PI / 4 + i * PI / 2)]; mid = V(math.cos(i * PI / 2), math.sin(i * PI / 2))
            for t in np.linspace(.05, .95, m + 1): p = lerp(c0, c1, t) - mid * .085 * (1 - (2 * t - 1) ** 2); q.append((p[0], p[1], z))
        R_.append(q)
    b.grid(A(R_).transpose(1, 0, 2), cu=True); b.ngon(R_[-1]); b.ngon(R_[0], flip=True); return b.obj("cap", 42)
def capsoot(P, N, A_): f = np.clip(1.1 - P[:, 2] / .78, .0, 1) * .25 + .62; f = np.where((P[:, 2] > .70) | (P[:, 2] < .012), .12, f) * np.clip(1.15 - .7 * np.maximum(N[:, 2], 0), 0, 1); return 1 - f[:, None] * (1 - A([.24, .24, .245]))

def swag(tris=(5200, 1300, 260)):
    """a cloth caught up by ribbons at two buttons, a heap of fruit and leaves in its lap, chains of bellflowers under two rosettes; 1.86 by .72 m about the origin"""
    G = Grid((-.92, -.20, -.42), (.92, -.0, .36), .0085)
    for s in (1, -1):
        for r, w, y in ((.082, .016, -.045), (.046, .014, -.060)): G.tube([(s * .74 + r * math.cos(t), y, .20 + r * math.sin(t)) for t in np.linspace(0, 2 * PI, 25)], w, .004)
        G.ell((s * .74, -.03, .20), (.070, .030, .070), .006); G.ell((s * .74, -.060, .20), (.024, .030, .024), .004)
        for k, (z, q) in enumerate(((.075, .036), (.0, .046), (-.085, .050), (-.17, .046), (-.245, .034))):
            G.ell((s * .74, -.045, z), (q * .62, .034, q * .95), .005)
            for e in (1, -1): G.tube([(s * .74, -.035, z + .02), (s * .74 + e * q * .9, -.052, z - .012), (s * .74 + e * q * 1.35, -.040, z - .045)], [.016, .017, .006], .005, sp=3)
        G.tube([(s * .74, -.03, .13), (s * .74, -.03, -.27)], .010, .004)
        for k in range(5):                                                                     # folds of the cloth, gathered at the button
            o = (k - 2) * .034; G.tube([(s * .50, -.055, .17 + o * .35), (s * .42, -.075, .10 + o * .8), (s * .31, -.082, .02 + o * 1.25), (s * .19, -.080, -.035 + o * 1.5), (s * .05, -.070, -.055 + o * 1.6)], [.017, .020, .022, .022, .018], .006, sp=5)
        G.tube([(s * .52, -.03, .17), (s * .36, -.045, .05), (s * .18, -.045, -.045), (0, -.045, -.06)], [.03, .055, .075, .08], .01, sp=5)
        fruit(G, [(s * .60, -.04, .245), (s * .54, -.055, .18), (s * .47, -.06, .12)], lambda t: .040 + .012 * math.sin(PI * t), 11 + s, 7, .004)                    # knots of leaves
        for q in range(3): G.tube([(s * (.47 - .055 * q), -.03, .285 + .012 * q), (s * (.42 - .05 * q), -.060, .255 - .03 * q), (s * (.38 - .035 * q), -.045, .19 - .035 * q)], [.012, .026, .010], .006, sp=4)      # loops of the ribbon
        G.tube([(s * .57, -.03, .15), (s * .585, -.045, .08), (s * .56, -.040, .02), (s * .60, -.045, -.05), (s * .575, -.03, -.09)], [.020, .024, .014, .022, .008], .005, sp=4)
        for a, q in ((-150, .20), (-120, .19), (-95, .16)): a = math.radians(90 + s * (a + 90)) if False else math.radians(-90 - s * (abs(a) - 90)); G.tube([(s * .10, -.05, -.13), (s * .10 + q * .55 * math.cos(a), -.075, -.13 + q * .55 * math.sin(a)), (s * .10 + q * math.cos(a), -.05, -.13 + q * math.sin(a))], [.030, .042, .010], .005, sp=3)
    fruit(G, [(-.17, -.07, -.085), (0, -.10, -.135), (.17, -.07, -.085)], lambda t: .045 + .055 * math.sin(PI * t), 5, 11, .004); fruit(G, [(-.09, -.09, -.19), (0, -.10, -.225), (.09, -.09, -.19)], lambda t: .035 + .03 * math.sin(PI * t), 8, 9, .004)
    return G.mesh("swag", mat(LIME, STONE), list(tris))

def console(l): b = new(LIME, STONE); sconsole(b, l, .285, .88, (.195, -.150), .150, (.205, -.785), .092, .40, 1.7, .10, xf=lambda p: np.asarray(p) * [1, -1, 1]); return b.obj("console", 40)

def wreath(l):
    b = new(); seg = (40, 26, 18)[l]; R = .97; rs = np.random.RandomState(2)
    b.grid(A([[((R + q * math.cos(g) * 1.35) * math.cos(a), -.02 - max(0, q * math.sin(g)) * .8, (R + q * math.cos(g) * 1.35) * math.sin(a)) for g, q in ((0, .165), (.7, .16), (1.57, .15), (2.45, .16), (PI, .165))] for a in 2 * PI * np.arange(seg) / seg]), cu=True, flip=True)
    if l < 2:
        n = (34, 20)[l]
        for i in range(n):
            u = (i + .5) / n; half = 1 if u < .5 else -1; a = -PI / 2 + half * (u if u < .5 else 1 - u) * 2 * PI; tn = V(-math.sin(a), 0, math.cos(a)) * half; rd = V(math.cos(a), 0, math.sin(a))
            for dr, tilt, h in [(.10, 38, .02), (-.10, -38, .02), (.035, 14, .05), (-.04, -14, .05)][:(4, 2)[l]]:
                d = unit(tn * math.cos(math.radians(tilt)) + rd * math.sin(math.radians(tilt))); L = .24 * rs.uniform(.9, 1.1); t = np.linspace(0, 1, (5, 3)[l]); p = rd * (R + dr) + V(0, -.09 - h, 0); strip(b, [p + d * L * q + V(0, -.025 * math.sin(q * PI * .8), 0) for q in t], np.repeat(V(0, -1, 0)[None], len(t), 0), .10 * np.sin(np.clip(.15 + .85 * t, 0, 1) * PI) ** .75 + .002, .014, .006, .014, 3)
            if l == 0 and i % 2: b.ball(rd * (R + rs.uniform(-.09, .09)) + V(0, -.17, 0), (.032, .032, .032), 6, 4)
    return b.obj("wreath", 45)

def waves(l):
    b = new(); n = (24, 11, 6)[l]; b.box((-1.32, -.05, 0), (1.32, 0, .06), "b")
    for e in (1, -1):
        for x, r, sg, ph in ((1.10, .185, 1, 200), (.43, .185, -1, -20)): b.at(None); spiral_relief(b, (e * x, .24), r, 1.5 if l < 2 else 1., r * .40, .07, n, ph if e > 0 else 180 - ph, sg * e, 0, l < 2)
        t = np.linspace(0, 1, (9, 5, 3)[l]); strip(b, np.stack([e * lerp(.55, .98, t), 0 * t - .03, .24 + .16 * np.cos(t * PI)], 1), np.repeat(V(0, -1, 0)[None], len(t), 0), .085 + 0 * t, .03, 0, .015, 3)
        if l < 2: lobe(b, (e * .76, .22), 90 - e * 25, .24, .13, .05, 0, 5); lobe(b, (e * .76, .22), -90 - e * 25, .17, .10, .05, 0, 4); lobe(b, (e * .10, .10), 90 - e * 32, .30, .13, .06, 0, 5)
    if l < 2: lobe(b, (0, .08), 90, .36, .14, .08, 0, 5)
    return b.obj("waves", 45)

def crest(l):
    """middle of a bowl at x = 0, half a period to either side; z = 0 is the top of the stone cornice, y = 0 its outer edge. Drawn after 4K drone frames: shallow bowls with a small bud, and between them a disc in a sunk panel between two strips under one long cap"""
    P = 1.362; h = P / 2; b = Build(); C = mat("COPPER", COPPER); D = mat("COPPER", (150, 158, 146)); yf = .10
    b.mat(D); b.box((-h, yf, .05), (h, yf + .05, .50)); b.mat(C); b.box((-h, yf - .045, 0), (h, yf, .13), "bd"); b.box((-h, yf - .060, .115), (h, yf, .145), "b")      # sheet, plain foot, its bead
    for e in (1, -1):
        x0, x1 = sorted((e * .375, e * h)); b.box((x0, yf - .085, .505), (x1, yf + .07, .560)); b.box((x0, yf - .055, .465), (x1, yf + .05, .505), "")
        for u0, u1 in ((.385, .455),) + (((.500, .525),) if l < 2 else ()): x0, x1 = sorted((e * u0, e * u1)); b.box((x0, yf - (.055 if u1 < .47 else .028), .145), (x1, yf, .465), "b")
        if l == 0: x0, x1 = sorted((e * .525, e * h)); b.box((x0, yf - .028, .44), (x1, yf, .465), "b"); b.box((x0, yf - .028, .145), (x1, yf, .17), "b"); b.ball((e * .372, yf - .03, .545), (.045, .045, .045), 8, 5)      # curl where the cap drops to the bowl
    m = (18, 9, 5)[l]; t = np.linspace(PI, 2 * PI, m + 1)
    for r0, r1, y0, y1 in (((.350, .275, yf - .03, yf - .10), (.235, .19, yf - .01, yf - .055)) if l < 2 else ((.350, .26, yf - .02, yf - .08),)): b.grid(A([[(q * math.cos(g), y, .475 + q * .92 * math.sin(g)) for q, y in ((r0, yf), (r0, (y0 + y1) / 2), ((r0 + r1) / 2, y1), (r1, (y0 + y1) / 2), (r1, yf))] for g in t]), flip=False)
    b.box((-.045, yf - .035, .40), (.045, yf + .05, .50)); b.ball((0, yf + .005, .525), (.070, .070, .035), (10, 6, 4)[l], (4, 3, 2)[l]); b.ball((0, yf + .005, .595), (.052, .052, .062), (10, 6, 4)[l], (6, 4, 3)[l])
    if l < 2:
        for i in range(5 if l == 0 else 3): lobe(b, (0, .33), 90 + (i - (2 if l == 0 else 1)) * (30 if l == 0 else 50), .15, .055, .030, 0, 4, yf)
        n = (14, 8)[l]
        for r0, r1, y1 in ((.115, .085, yf - .035), (.055, .0, yf - .045)): b.grid(A([[(h + q * math.cos(g), y, .305 + q * math.sin(g)) for q, y in ((r0, yf), ((r0 + r1) / 2 if r1 else r0 * .7, y1), (max(r1, .001), yf if r1 else y1 - .01))] for g in 2 * PI * np.arange(n) / n]), cu=True, flip=True)
        b.mat(C); k = 22
        for i in range(k): x = -h + P * (i + .5) / k; b.ball((x, .045, -.075), (.022, .036, .044), (6, 4)[l], (4, 3)[l])
    return b.obj("crest", 40)

def brk(l): o = bracket(l, .34, (.085, .30), .078, (.085, .088), .078, .40, .18, .035, LIME, 9, False, True); o.data.transform(mathutils.Matrix.Translation((0, -.18, -.40))); return o

def words(name, items, depth, m):
    """items (string, cap height, x, z of the middle, width to fit)"""
    P = []
    for s, h, x0, z0, W in items: v, t, e = glyphs.text_mesh(s, os.path.join(mx.ROOT, "tools/fonts", "Cinzel-SemiBold.ttf"), 1.12, 2 if h > .15 else 1); lo, hi = v.min(0), v.max(0); k = h / (hi - lo)[1]; P.append(((v - (lo + hi) / 2) * [W / (hi - lo)[0], k] + [x0, z0], t, e))
    o = glyphs.slab(name, P, depth); o.data.materials.append(mat(*m)); return o
def dial(l):
    """clock face .72 m in radius with Roman numerals, hands at twenty-five to five"""
    b = Build(); b.mat(mat("GLOBE", (235, 226, 196))); n = (48, 28, 16)[l]; b.ngon([(.72 * math.cos(a), 0, .72 * math.sin(a)) for a in 2 * PI * np.arange(n) / n]); o = b.obj("dial", 40)
    if l == 2: return [o]
    h = Build(); h.mat(mat("PAINT", (30, 30, 34)))
    for r in (.70, .43): h.grid(A([[(q * math.cos(a), -.006, q * math.sin(a)) for q in (r, r - .014)] for a in 2 * PI * np.arange(n) / n]), cu=True)
    for ang, L, w in ((-(4 + 35 / 60) * 30 + 90, .36, .055), (-35 * 6 + 90, .60, .040)): d = V(math.cos(math.radians(ang)), 0, math.sin(math.radians(ang))); s = V(-d[2], 0, d[0]); h.ngon([tuple(q) for q in (d * -.10 - s * w * .4 + V(0, -.02, 0), d * L * .8 - s * w * .5 + V(0, -.02, 0), d * L + V(0, -.02, 0), d * L * .8 + s * w * .5 + V(0, -.02, 0), d * -.10 + s * w * .4 + V(0, -.02, 0))])
    P = []
    for i, s in enumerate("XII I II III IIII V VI VII VIII IX X XI".split()): v, t, e = glyphs.text_mesh(s, os.path.join(mx.ROOT, "tools/fonts", "Cinzel-SemiBold.ttf"), 1.0, 1); lo, hi = v.min(0), v.max(0); k = .20 / (hi - lo)[1]; q = (v - (lo + hi) / 2) * [k * .8, k]; a = PI / 2 - i * PI / 6; c, n_ = math.cos(a - PI / 2), math.sin(a - PI / 2); P.append((np.stack([q[:, 0] * c - q[:, 1] * n_ + .565 * math.cos(a), q[:, 0] * n_ + q[:, 1] * c + .565 * math.sin(a)], 1), t, e))
    num = glyphs.slab("num", P, .008); num.data.materials.append(mat("PAINT", (30, 30, 34))); return [o, h.obj("hands", 40), num]
CUT, OLD = (LIME, (150, 132, 116)), (LIME, (112, 100, 88))
TX = dict(ao=0, shadow=False, ground=False)
M = {
    "sch_cap": (lambda: three(cap), (22, 60, 1e9), dict(ao=.3, paint=dirt((.42, .40, .38), 1.5, 0, capsoot))), "sch_swag": (swag, (22, 60, 1e9), dict(ao=.22, paint=dirt((.24, .23, .22), 2.0))), "sch_console": (lambda: three(console), (22, 60, 1e9), dict(ao=.3, paint=dirt((.36, .33, .31), 1.6, .15))), "sch_wreath": (lambda: three(wreath), (34, 80, 1e9), dict(ao=.3)), "sch_waves": (lambda: three(waves), (34, 80, 1e9), dict(ao=.3)),
    "sch_crest": (lambda: three(crest), (30, 75, 1e9), dict(ao=0)), "sch_brk": (lambda: three(brk), (12, 40, 1e9), dict(ao=.3)),
    "sch_dial": (lambda: three(dial), (60, 200, 1e9), TX),
    "txt_sch_tablet": (lambda: [words("t", [("FOR·THE·ADVANCEMENT·OF", .18, 0, .425, 2.80), ("NATURAL·SCIENCE", .235, 0, .115, 2.56), ("“SPEAK TO THE EARTH", .13, 0, -.205, 1.97), ("AND IT SHALL TEACH THEE”", .13, 0, -.39, 2.48)], .004, CUT)], (90,), TX),
    "txt_sch_erected": (lambda: [words("e", [("ERECTED MDCCCXCVII", .185, 0, 0, 2.26)], .004, CUT)], (70,), TX),
    "txt_sch_name": (lambda: [words("n", [("SCHERMERHORN", .27, 0, 0, 3.08)], .004, OLD)], (120,), TX),
    "txt_sch_corner": (lambda: [words("c", [("CORNER STONE LAID", .075, 0, .075, 1.05), ("MAY SECOND MDCCCXCVI", .075, 0, -.075, 1.20)], .003, CUT)], (30,), TX),
}
if __name__ == "__main__":
    want, shot = args()
    for name, (f, dist, kw) in M.items():
        if want and name not in want: continue
        reset(); L = [q if isinstance(q, list) else [q] for q in f()]; print(name, "tris", [sum(len(p.vertices) - 2 for o in l for p in o.data.polygons) for l in L]); ship(name, L, dist=dist, **kw)
        if shot:
            for i, l in enumerate(L[:3 if "lods" in shot else 1]):
                for j, q in enumerate(L):
                    for o in q: o.hide_render = i != j
                preview(f"{shot}/{name}_{i}.png", L[i], res=(640, 480), samples=12)
