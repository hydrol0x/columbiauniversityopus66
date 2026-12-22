"""Carved parts of Low Memorial Library, sized from the 1900s glass negatives and the first floor plan (Library of Congress) and checked against the walk-through video:
   blender -b --python tools/blender/b_low.py -- assets/models [names] [--shot DIR]
Wall pieces have their back plane at y = 0, face -Y and sit on z = 0 unless noted. Strips repeat along X with the pitch given in M."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.environ["ONLY"] = "-"
from sculptlib import *
import ornaments as orn, columns as col, bpy, b_low_carving as cv
from ornaments import lobe, spiral_relief, bracket
LIME = "LIMESTONE"; UP = V(0, 0, 1)
def new(m=LIME, t=(255, 255, 255)): b = Build(); b.mat(mat(m, t)); return b

# ---- mouldings: one metre of each, carved as a displaced grid so that the far versions keep the profile --------------------------------------
def strip(name, L, prof, nx, relief, tint=(255, 255, 255)):
    """prof [(projection, z)] bottom to top; relief(u, v) metres along the outward normal, u in metres along the strip, v 0..1 up the profile"""
    P = np.asarray(prof, float); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); v = s / s[-1]; out = []
    for k, (n, m) in enumerate(nx):
        b = new(t=tint); t = np.linspace(0, 1, m + 1) if m >= len(P) else v[np.linspace(0, len(P) - 1, m + 1).round().astype(int)]; o, z = np.interp(t, v, P[:, 0]), np.interp(t, v, P[:, 1]); d = np.stack([np.gradient(o), np.gradient(z)], 1); d /= np.linalg.norm(d, axis=1, keepdims=True)
        x = np.linspace(-L / 2, L / 2, n + 1)[:, None]; r = relief(x, t[None]) if k < 2 else 0 * (x + t[None]); no, nz = d[:, 1][None], -d[:, 0][None]; b.grid(np.stack([x + 0 * o, -(o + r * no), z + r * nz], 2)); out.append(b.obj(name, 55))
    return out
# ---- crestings ---------------------------------------------------------------------------------------------------------------------------
def rosette(b, c, r, h, n, y0=0., lod=0):
    for i in range(n): a = 360 * i / n; lobe(b, (c[0] + r * .18 * math.cos(math.radians(a)), c[1] + r * .18 * math.sin(math.radians(a))), a, r * .80, r * 1.9 * PI / n * .62, h, 0, 4 if lod == 0 else 3, y0)
    b.ball((c[0], y0 - h * .5, c[1]), (r * .22, h * .9, r * .22), 8 if lod == 0 else 5, 4 if lod == 0 else 2)
def palmette(b, c, r, h, y0, lod, n=9, span=200, lean=0.):
    """fan of petals on a half disc; c is the foot of the fan"""
    m = 14 if lod == 0 else 8; a = np.linspace(-span / 2, span / 2, m + 1) * PI / 180; edge = [(c[0] + r * math.sin(t) * .92, c[1] + r * .22 + r * .78 * math.cos(t)) for t in a][::-1]; b.extrude(edge, y0, y0 + .07 if y0 + .07 < .12 else .12, 0)
    for i in range(n if lod == 0 else 5): k = n if lod == 0 else 5; t = lerp(-span / 2, span / 2, (i + .5) / k); g = math.radians(90 - t); lobe(b, (c[0] + r * .10 * math.cos(g), c[1] + r * .22 + r * .10 * math.sin(g)), 90 - t, r * (.88 - .10 * abs(t) / 100), r * 2.2 / k, h, -t * .10, 5 if lod == 0 else 3, y0 - .004)
def lionhead(m, tris, k):
    o = orn.lionmask(tris); o = o if isinstance(o, list) else [o]
    for q in o:
        import mathutils; q.data.transform(mathutils.Matrix.Scale(k, 4)); q.data.materials.clear(); q.data.materials.append(m)
    return o
LC = 3.638
def crest_a():
    """cresting of the lower roofs: a band of leafy scrolls under a bead, a lion's head with a shell on top in the middle of each module, a rosette at its right end"""
    heads = lionhead(mat(LIME), [1500, 420, 90], 1.42); out = []
    for l in range(3):
        b = new(); h = LC / 2; b.box((-h, -.01, 0), (h, .16, .62), "lr"); b.box((-h, -.05, .60), (h, .18, .74), "lr"); b.box((-h, -.04, 0), (h, .02, .05), "lr")
        if l == 0:
            for i in range(28): b.ball((-h + (i + .5) * LC / 28, -.05, .68), (.040, .030, .036), 6, 4)
        if l < 2:
            n = (16, 8)[l]
            for s in (1, -1):
                for x, z, r, g, ph in ((.55, .30, .21, 1, 200), (1.03, .30, .21, -1, 160), (1.44, .31, .17, 1, 200)): spiral_relief(b, (s * x, z), r, 1.5, .060, .058, n, 90 + s * (ph - 90), s * g, -.01, l == 0)
                b.tube(spline([(s * .30, -.03, .12), (s * .60, -.045, .07), (s * .80, -.045, .30), (s * 1.02, -.045, .53), (s * 1.24, -.04, .32), (s * 1.46, -.04, .08), (s * 1.62, -.03, .34)], (4, 2)[l]), .026, (6, 4)[l], False)
                for x, z, a, L in ((.36, .50, 60, .20), (.72, .50, 120, .18), (.72, .12, -60, .17), (1.10, .10, 200, .18), (1.10, .52, 40, .17), (.95, .28, 80, .13), (.52, .28, 100, .13)): lobe(b, (s * x, z), a if s > 0 else 180 - a, L, .11, .05, 25 * s, (5, 3)[l], -.01)
            for a in (90, 62, 118): lobe(b, (h, .06), a, .58 if a == 90 else .40, .17, .075, 0, (5, 3)[l], -.012)          # an upright leaf between two heads
        # shell over the head, small palmette over the rosette
        palmette(b, (0, .70), .235, .05, -.09, l, 7, 190) if l < 2 else b.extrude([(-.21, .72), (.21, .72), (.17, .88), (0, .95), (-.17, .88)], -.09, .05); b.ball((h, .02, .80), (.13, .10, .15), (9, 6)[l], (5, 3)[l]) if l < 2 else b.extrude([(h - .12, .73), (h + .12, .73), (h, .94)], -.04, .08)
        o = heads[l]; q = bpy.data.objects.new("lh", o.data); bpy.context.scene.collection.objects.link(q); q.location = (0, -.03, .36); out.append([b.obj("ca", 40), q])
    for o in heads: bpy.data.objects.remove(o)
    bpy.context.view_layer.update(); return out
PB = 1.68
def crest_b(l):
    """cresting of the octagon: running scrolls cut free against the sky, a palmette in the middle, a bud at the right end"""
    b = new(); h = PB / 2; b.box((-h, -.02, 0), (h, .09, .56), "lr"); b.box((-h, -.07, .50), (h, .11, .60), "lr"); b.box((-h, -.06, 0), (h, .02, .06), "lr")
    if l < 2:
        for s in (1, -1):
            for x, z, r, g in ((.28, .27, .165, -1), (.60, .27, .150, 1)): spiral_relief(b, (s * x, z), r, 1.4, .050, .055, (14, 11)[l], 90, s * g, -.02, l == 0)
            for x, z, a, L in ((.44, .42, 60, .13), (.44, .12, -60, .13), (.72, .42, 50, .12)): lobe(b, (s * x, z), a if s > 0 else 180 - a, L, .09, .04, 15 * s, (4, 3)[l], -.02)
            lobe(b, (h - .001, .08) if s > 0 else (h - .001, .08), 90, .44, .16, .06, 0, (5, 3)[l], -.02)
        palmette(b, (0, .56), .185, .045, -.06, l, 7, 200); b.ball((h, .02, .66), (.09, .08, .11), (8, 5)[l], (4, 3)[l])
        for i in range((14, 0)[l]): b.ball((-h + (i + .5) * PB / 14, -.07, .55), (.040, .025, .032), 5, 3)
    else: b.extrude([(-.17, .56), (.17, .56), (.14, .70), (0, .76), (-.14, .70)], -.05, .05)
    for q in range(len(b.P)): b.P[q] = np.asarray(b.P[q]) * [1, 1, 1.42]                                       # December 2022: 1.1 m with its shells
    return b.obj("cb", 40)
def acro_a(l):
    """corner of the lower roofs: an upright leaf that curls over outward"""
    b = new(); n = (13, 7, 4)[l]; t = np.linspace(0, 1, n); c = spline([(.10, 0), (.05, .30), (.01, .60), (-.05, .84), (-.16, .965), (-.27, .93), (-.30, .83), (-.255, .765)], 3)[:: (1, 2, 4)[l]]; m = len(c); u = np.linspace(0, 1, m); w = np.interp(u, (0, .35, .7, .9, 1), (.21, .205, .20, .17, .09)); th = np.interp(u, (0, .5, .8, 1), (.17, .15, .115, .07)); d = np.gradient(A(c), axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); nr = np.stack([-d[:, 1], d[:, 0]], 1); k = (12, 8, 6)[l]; a = 2 * PI * np.arange(k) / k
    b.grid(A([[(w[i] * math.cos(q), c[i][0] + nr[i][0] * th[i] * math.sin(q) * (1 + .35 * abs(math.sin(q * 2.5)) * (l == 0)), c[i][1] + nr[i][1] * th[i] * math.sin(q) * (1 + .35 * abs(math.sin(q * 2.5)) * (l == 0))) for q in a] for i in range(m)]), cv=True); b.ngon([(w[-1] * math.cos(q), c[-1][0] + nr[-1][0] * th[-1] * math.sin(q), c[-1][1] + nr[-1][1] * th[-1] * math.sin(q)) for q in a])
    if l < 2:
        for s in (1, -1): b.ball((s * .13, -.20, .88), (.045, .075, .075), (9, 6)[l], (5, 3)[l]); lobe(b, (s * .10, .10), 90 - s * 14, .42, .12, .05, 0, 4, -.02)
    b.box((-.22, -.03, 0), (.22, .24, .60)); return b.obj("aa", 45)
def acro_b(l):
    """corner palmette of the octagon, bowed outward"""
    b = new(); r = .62; k = (9, 7, 0)[l]
    a = np.radians(np.linspace(-6, 186, (37, 22, 12)[l])); q = np.linspace(0, 1, (5, 4, 3)[l]); R_ = (r - (.075 if l < 2 else .03)) * (1 - .12 * np.abs(np.cos(a)) ** 2); shell = np.stack([np.outer(q, np.cos(a) * R_), np.tile((.005 - .20 * (q * .86) ** 2.2)[:, None], (1, len(a))), .12 + np.outer(q, np.sin(a) * R_)], -1); b.grid(shell); b.grid(shell + [0, .09, 0], flip=True)      # solid shell behind the leaves
    for i in range(k):
        t = lerp(-95, 95, (i + .5) / k); g = math.radians(90 - t); L = r * (1 - .18 * abs(t) / 95); m = (6, 4, 3)[l]; q = np.linspace(0, 1, m); c = np.stack([math.cos(g) * L * (.12 + .88 * q), -.02 - .20 * q ** 2.2, .12 + math.sin(g) * L * (.12 + .88 * q)], 1); s = V(-math.sin(g), 0, math.cos(g)); wd = .13 * np.sin(np.clip(.15 + .75 * q, 0, 1) * PI) ** .7 + .01; f = V(0, -1, 0)
        F = np.stack([c - s * wd[:, None], c + f * .05, c + s * wd[:, None]], 1); b.grid(F); b.grid(F * [1, 1, 1] + [0, .06, 0], flip=True)
    b.box((-.30, -.05, 0), (.30, .16, .20)); 
    if l == 0: [spiral_relief(b, (s * .17, .12), .10, 1.2, .04, .04, 10, 90, -s, -.05) for s in (1, -1)]
    return b.obj("ab", 45)

# ---- octagon frieze, modillions, keystone, consoles ----------------------------------------------------------------------------------------
PM = .845
def oct_frieze(l):
    """under each modillion a stumpy baluster in relief, a rosette on its boss between them"""
    b = new()
    if l == 2: b.box((-.07, -.05, .05), (.07, 0, .40), "b"); b.box((PM / 2 - .06, -.05, .15), (PM / 2 + .06, 0, .28), "b"); return b.obj("of")
    b.box((-.125, -.05, .02), (.125, 0, .075), "b"); b.box((-.10, -.05, .37), (.10, 0, .42), "b"); b.lathe([(.075, .075), (.055, .13), (.045, .20), (.06, .28), (.10, .34), (.10, .37)], (12, 6)[l], (0, -.01, 0))
    for s in (1, -1): spiral_relief(b, (s * .10, .33), .055, 1.1, .03, .045, (9, 5)[l], 90, -s, -.03, False)
    b.lathe([(.0, 0), (.055, 0), (.055, .06), (.03, .075), (0, .08)][::-1], 8) if False else None; rosette(b, (PM / 2, .215), .095, .045, (6, 5)[l], -.015, l); b.ball((PM / 2, 0, .215), (.075, .03, .075), (12, 7)[l], 3); return b.obj("of", 40)
def keyscroll(l):
    """keystone of the great lunettes: four bold ribs running down in an S, 1.06 wide, 1.45 high"""
    b = new(); H = 1.45; m = (20, 9, 4)[l]; z = np.linspace(0, H, m + 1); t = z / H; y = -(.20 + .16 * np.exp(-((t - .90) / .13) ** 2) + .10 * np.exp(-((t - .10) / .12) ** 2) - .04 * np.sin(t * PI)); nx = (32, 16, 2)[l]; u = np.linspace(-1, 1, nx + 1); rib = .055 * np.abs(np.cos(u * 2 * PI + PI / 2)) ** .6 if l < 2 else 0 * u
    hw = .46 + .07 * t; b.grid(np.stack([u[:, None] * hw, y[None] - rib[:, None], z[None] + 0 * u[:, None]], 2)); 
    for s in (0, -1): X = (u[s] * hw); f = np.stack([X, y, z], 1); k = np.stack([X, 0 * y, z], 1); b.grid(np.stack([f, k], 0), flip=s == 0)
    b.grid(A([[(x * hw[-1], y[-1] - q, H) for x, q in zip(u, rib)], [(x * hw[-1], 0, H) for x in u]]).transpose(1, 0, 2)); b.grid(A([[(x * hw[0], y[0] - q, 0) for x, q in zip(u, rib)], [(x * hw[0], 0, 0) for x in u]]).transpose(1, 0, 2), flip=True); return b.obj("ks", 50)
# ---- inscriptions and the table of models ----
KINGS = [("KING'S·COLLEGE·FOUNDED·IN·THE·PROVINCE·OF·NEW·YORK", .37, 16.9, 1.44), ("BY·ROYAL·CHARTER·IN·THE·REIGN·OF·GEORGE·II", .27, 10.3, 1.06), ("PERPETUATED·AS·COLUMBIA·COLLEGE·BY·THE·PEOPLE·OF·THE·STATE·OF·NEW·YORK", .30, 18.2, .70), ("WHEN·THEY·BECAME·FREE·AND·INDEPENDENT·MAINTAINED·AND·CHERISHED·FROM·GENERATION·TO·GENERATION", .26, 22.1, .36), ("FOR·THE·ADVANCEMENT·OF·THE·PUBLIC·GOOD·AND·THE·GLORY·OF·ALMIGHTY·GOD", .26, 16.3, .03)]

three = lambda f: [f(i) for i in range(3)]
BAND = [(0, 0), (.035, .004), (.05, .03), (.05, .055), (.03, .068), (.045, .09), (.055, .13), (.085, .18), (.12, .205), (.125, .22)]; BED = [(0, 0), (.02, .0), (.05, .03), (.085, .09), (.105, .16), (.13, .22), (.175, .265), (.185, .29)]
M = {  # name: (levels of detail, switch distances, options)
    "low_column": (lambda: three(cv.column), (34, 130, 1e9), dict(ao=.8)),
    "low_leaf": (lambda: strip("leaf", 1.0, BAND, [(144, 22), (42, 9), (1, 3)], cv.leafband), (20, 62, 1e9), dict(ao=.12, ground=False, shadow=False)), "low_egg": (lambda: strip("egg", 1.0, BED, [(120, 20), (40, 9), (1, 3)], cv.bedband), (20, 62, 1e9), dict(ao=.14, ground=False, shadow=False)),
    "low_crest_a": (crest_a, (32, 140, 1e9), dict(ao=.10)), "low_crest_b": (lambda: three(crest_b), (45, 170, 1e9), dict(ao=.10)), "low_acro_a": (lambda: three(acro_a), (40, 150, 1e9), dict(ao=.15)), "low_acro_b": (lambda: three(acro_b), (45, 170, 1e9), dict(ao=.4)),
    "low_octfrieze": (lambda: three(oct_frieze), (40, 130, 1e9), dict(ao=.2, ground=False, shadow=False)), "low_key": (lambda: three(keyscroll), (40, 110, 1e9), dict(ao=.4, ground=False)), "low_console": (lambda: three(cv.console), (22, 70, 1e9), dict(ao=.4, ground=False)),
    "low_door": (lambda: three(cv.door), (30, 90, 1e9), dict(ao=.04)), "low_doorcase": (lambda: three(cv.doorcase), (30, 90, 1e9), dict(ao=.08)), "low_cresting": (lambda: three(cv.cresting), (40, 110, 1e9), dict(ao=.3)), "low_sconce": (lambda: three(cv.sconce), (26, 80, 1e9), dict(ao=.3, ground=False)), "low_urn": (lambda: three(cv.urn), (17, 55, 1e9), dict(ao=.7)),
    "low_candelabrum": (lambda: three(cv.candelabrum), (18, 60, 1e9), dict(ao=.5)), "low_wreath": (lambda: three(cv.wreath), (26, 85, 1e9), dict(ao=.15, ground=False)),
    "low_txt_attic": (lambda: [cv.text(KINGS, 2), cv.text(KINGS, 0)], (45, 190, 1e9), dict(ao=0, shadow=False)), "low_txt_frieze": (lambda: [cv.text([("·THE·LIBRARY·OF·COLUMBIA·UNIVERSITY·", .50, 14.4, 0)], r) for r in (4, 1)], (45, 400, 1e9), dict(ao=0, shadow=False)),
    "low_txt_date1": (lambda: [cv.text([("MDCCLIV", .34, 1.84, 0)], 3)], (300, 1e9, 1e9), dict(ao=0, shadow=False)), "low_txt_date2": (lambda: [cv.text([("MDCCCXCVII", .34, 2.0, 0)], 3)], (300, 1e9, 1e9), dict(ao=0, shadow=False)),
}
if __name__ == "__main__":
    want, shot = args()
    for name, (f, dist, kw) in M.items():
        if want and name not in want: continue
        reset(); L = [l if isinstance(l, list) else [l] for l in f()]; print(name); [cv.outward(l, name not in ("low_column", "low_urn", "low_candelabrum", "low_acro_a", "low_acro_b", "low_crest_a", "low_crest_b")) for l in L]; ship(name, L, dist=dist, **kw)
        if shot:
            for i, l in enumerate(L):
                for o in l: o.hide_render = i > 0
            preview(f"{shot}/{name}.png", L[0], res=(560, 420), samples=12)
