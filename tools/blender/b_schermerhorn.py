"""Schermerhorn Hall: carved stone, copper cresting and letters, sized from two Library of Congress plates of about 1900 and 1905 and the walk-through video.
   blender -b --python tools/blender/b_schermerhorn.py -- assets/models [names] [--shot DIR]
  sch_cap     Corinthian capital of the porch, origin at the foot of the bell      sch_swag   fruit festoon between two rosettes (panels beside the porch)
  sch_wreath  laurel ring round the clock and the round windows, .74 to 1.20 m     sch_waves  running scrolls under the clock
  sch_dial    clock face with hands and numerals
  sch_crest   1.362 m of the copper gutter wall with the egg moulding under it     sch_brk    small scroll bracket under a ground-floor sill
Pieces on a wall have their back plane at y = 0 and face -Y."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.environ["ONLY"] = "-"
from sculptlib import *
import glyphs, bpy
from ornaments import lobe, spiral_relief, strip, bracket
import mathutils
LIME = "LIMESTONE"
def new(m=LIME, t=(255, 255, 255)): b = Build(); b.mat(mat(m, t)); return b
three = lambda f: [f(i) for i in range(3)]

def cap(l):
    b = new(); R, H = .365, .56; n = (28, 14, 8)[l]; b.lathe([(R, -.02), (R + .035, 0), (R + .035, .025), (R - .01, .04), (R, .20), (R + .03, .40), (R + .09, H)], n)
    k = (8, 4, 0)[l]
    for tier, (h, w, ph) in enumerate(((.26, .27, 0), (.43, .25, .5))):                              # two rows of eight leaves that nod outwards
        for i in range(8 if l < 2 else 0):
            a = 2 * PI * (i + ph) / 8; o = V(math.cos(a), math.sin(a), 0); t = np.linspace(0, 1, k); out = R + .015 + .02 * tier + .02 * t + .12 * np.clip((t - .55) / .45, 0, 1) ** 1.6; z = .03 + h * np.sin(np.clip(t * 1.12, 0, 1.25) * PI / 2) - .05 * np.clip((t - .85) / .15, 0, 1)
            P = [o * r + V(0, 0, q) for r, q in zip(out, z)]; T = np.gradient(np.array(P), axis=0); N = [unit(np.cross(V(-o[1], o[0], 0), q)) for q in T]; strip(b, P, A(N), w * (.80 + .20 * np.cos(t * 5 * PI) * (l == 0)) * (1 - .55 * t ** 3) + .004, .020, .025, .030 if l == 0 else .015, 5 if l == 0 else 3)
    for i in range(4):
        ca = PI / 4 + i * PI / 2; o = V(math.cos(ca), math.sin(ca), 0); s = V(-o[1], o[0], 0); c = o * .56 + V(0, 0, .47); m = (22, 9, 5)[l]; P = [o * .40 + V(0, 0, .26), o * .45 + V(0, 0, .40)]
        for t in np.linspace(0, 1, m): q = .105 * (1 - t) ** .8 + .016; g = PI * .8 - t * 2 * PI * (1.5 if l == 0 else .9); P.append(c + o * q * math.cos(g) + V(0, 0, q * math.sin(g)))
        P = np.array(P); T = np.gradient(P, axis=0); N = np.array([unit(np.cross(s, q)) for q in T]); b.grid(A([[p - s * .05 + m_ * .012, p + s * .05 + m_ * .012, p + s * .05 - m_ * .012, p - s * .05 - m_ * .012] for p, m_ in zip(P, N)]), cv=True)
        if l < 2:                                                                                        # helices and the flower of the abacus in the middle of each side
            a = i * PI / 2; o = V(math.cos(a), math.sin(a), 0); s = V(-o[1], o[0], 0); b.at(np.stack([s, -o, V(0, 0, 1)], 1), o * (R + .075))
            for e in (1, -1): spiral_relief(b, (e * .085, .47), .055, 1.2, .022, .03, (12, 6)[l], 90 + e * 60, -e, 0, l == 0)
            b.at(); b.ball(o * (R + .15) + V(0, 0, H + .05), (.055, .055, .055), (8, 5)[l], (5, 3)[l])
    R_ = []; m = (7, 3, 1)[l]
    for f, z in ([(.47, H - .01), (.49, H + .03), (.50, H + .05), (.535, H + .06), (.535, H + .11)] if l < 2 else [(.50, H - .01), (.535, H + .11)]):          # abacus with hollowed sides
        q = []
        for i in range(4):
            c0, c1 = [V(math.cos(u), math.sin(u)) * f * 1.38 for u in (-PI / 4 + i * PI / 2, PI / 4 + i * PI / 2)]; mid = V(math.cos(i * PI / 2), math.sin(i * PI / 2))
            for t in np.linspace(.05, .95, m + 1): p = lerp(c0, c1, t) - mid * .075 * (1 - (2 * t - 1) ** 2); q.append((p[0], p[1], z))
        R_.append(q)
    b.grid(A(R_).transpose(1, 0, 2), cu=True); b.ngon(R_[-1]); b.ngon(R_[0], flip=True); return b.obj("cap", 42)

def swag(l):
    b = new(); rs = np.random.RandomState(5); s, r = ((10, 6), (6, 4), (5, 3))[l]; n = (30, 16, 9)[l]
    for i in range(n):
        t = (i + .5) / n * 2 - 1; x = .60 * t; z = .15 - .33 * (1 - t * t); w = .035 + .062 * (1 - abs(t)) ** .7
        for k in range(3 if l == 0 else 1): q = w * (.62 if l == 0 else 1); d = rs.uniform(-1, 1, 2) * w * .6 * (l == 0); b.ball((x + d[0], -.035 - .03 * (k == 1), z + d[1]), (q, q * .95, q), s, r)
    for e in (1, -1):
        for i in range(5 if l < 2 else 0): lobe(b, (e * .66 + .02 * math.cos(i * 1.2566), .19 + .02 * math.sin(i * 1.2566)), i * 72 + 18, .105, .085, .045, 0, 4 if l == 0 else 3)
        b.ball((e * .66, -.03, .19), (.035 if l < 2 else .09, .04, .035 if l < 2 else .09), s, r)
        for i in range((7, 4, 2)[l]): t = i / (7, 4, 2)[l]; q = .055 * (1 - .4 * t); b.ball((e * (.79 + .02 * math.sin(i * 2)), -.03, .06 - .38 * t), (q, .04, q * 1.15), s, r)                   # drops
        if l == 0: strip(b, [V(e * (.60 - .14 * t), -.02 - .02 * math.sin(t * 7), .26 + .035 * math.sin(t * 8)) for t in np.linspace(0, 1, 7)], np.repeat(V(0, -1, 0)[None], 7, 0), .055 + 0 * np.linspace(0, 1, 7), .010)      # ribbon ends
    return b.obj("swag", 45)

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

STONE, COPPER = (235, 219, 205), (216, 218, 222)
def crest(l):
    """middle of a crescent at x = 0, half a period to either side; z = 0 is the top of the stone cornice, y = 0 its outer edge"""
    P = 1.362; h = P / 2; b = Build(); C = mat("COPPER", COPPER); b.mat(C); yf = .10
    b.box((-h, yf, 0), (h, yf + .05, .37)); b.box((-h, yf - .045, 0), (h, yf, .045), "bd")                                                   # sheet and its foot
    for e in (1, -1):
        a, c = e * .335, e * h; x0, x1 = min(a, c), max(a, c); b.box((x0, yf, .37), (x1, yf + .05, .50), "d"); b.box((x0, yf - .03, .47), (x1, yf + .06, .515), "")
        x0, x1 = sorted((e * .36, e * .55)); b.box((x0, yf - .05, .045), (x1, yf, .50), "bd"); b.box((x0 - .025, yf - .075, .50), (x1 + .025, yf + .07, .565))
        if l == 0: b.box((x0 + .045, yf - .062, .11), (x1 - .045, yf - .05, .43), "b")
    m = (14, 8, 5)[l]; t = np.linspace(PI, 2 * PI, m + 1)                                                                                  # crescent: a deep moulded bowl with a bud on its rim
    for r0, r1, y0, y1 in (((.335, .27, yf - .02, yf - .085), (.24, .19, yf - .01, yf - .05)) if l < 2 else ((.335, .25, yf - .02, yf - .07),)): b.grid(A([[(q * math.cos(g), y, .44 + q * math.sin(g)) for q, y in ((r0, yf), (r0, (y0 + y1) / 2), ((r0 + r1) / 2, y1), (r1, (y0 + y1) / 2), (r1, yf))] for g in t]), flip=False)
    b.box((-.05, yf - .03, .36), (.05, yf + .06, .47)); b.ball((0, yf + .015, .52), (.075, .075, .05), (10, 6, 4)[l], (4, 3, 2)[l]); b.ball((0, yf + .015, .62), (.066, .066, .115), (10, 6, 4)[l], (6, 4, 3)[l])
    if l < 2:
        for i in range(3 if l == 0 else 1): lobe(b, (0, .22), 90 + (i - (1 if l == 0 else 0)) * 38, .17, .08, .035, 0, 4, yf)
        b.at(); b.ball((h, yf - .005, .25), (.075, .045, .075), (12, 7)[l], (6, 4)[l]); b.ball((h, yf - .05, .25), (.03, .02, .03), 6, 3) if l == 0 else None
        k = 12; b.mat(mat(LIME, STONE))
        for i in range(k): x = -h + P * (i + .5) / k; b.ball((x, .045, -.085), (.037, .042, .058), (6, 4)[l], (4, 3)[l])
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
    "sch_cap": (lambda: three(cap), (16, 45, 1e9), dict(ao=.4)), "sch_swag": (lambda: three(swag), (16, 45, 1e9), dict(ao=.3)), "sch_wreath": (lambda: three(wreath), (34, 80, 1e9), dict(ao=.3)), "sch_waves": (lambda: three(waves), (34, 80, 1e9), dict(ao=.3)),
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
