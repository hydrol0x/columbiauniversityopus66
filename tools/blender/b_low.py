"""Carved parts of Low Memorial Library, sized from the 1900s glass negatives and the first floor plan (Library of Congress) and checked against the walk-through video:
   blender -b --python tools/blender/b_low.py -- assets/models [names] [--shot DIR]
Wall pieces have their back plane at y = 0, face -Y and sit on z = 0 unless noted. Strips repeat along X with the pitch given in M."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.environ["ONLY"] = "-"
from sculptlib import *
import ornaments as orn, columns as col, bpy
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
def egg(u, v, p=1 / 6, h=.026):
    """egg and dart"""
    q = (u / p) % 1 - .5; e = np.sqrt(np.clip(1 - (q / .30) ** 2 - ((v - .52) / .47) ** 2, 0, None)); d = np.exp(-((np.abs(q) - .5) / .07) ** 2) * .55 * (v < .9) * (v > .1); return h * (e + d - .55) * (v > .02) * (v < .98)
def leaf(u, v, p=.2, h=.020):
    """water leaf: pointed tongues with a rib, darts between"""
    q = np.abs((u / p) % 1 - .5) * 2; w = np.clip(1 - v, 0, 1) ** .55 * .92; e = np.clip(1 - (q / np.maximum(w, .02)) ** 2, 0, 1) ** .5; return h * (e - .5 + .5 * np.exp(-(q / .12) ** 2) * (v < .85)) * (v > .02) * (v < .98)
def anthemion(u, v, p=.71, h=.045):
    """palmettes alternating with closed lotus buds, on the big cyma of the portico"""
    x = ((u / p) % 1 - .5) * p; z = v * .47; r = np.hypot(x, z - .07); a = np.arctan2(x, z - .07); k = np.clip(np.round(a / .40), -4, 4); d = np.abs(a - k * .40) * r; L = .36 - .035 * np.abs(k); w = .012 + .11 * r * np.clip((L - r) / .10, 0, 1) ** .6; f = np.clip(1 - (d / np.maximum(w, .004)) ** 2, 0, 1) ** .5 * (r < L) * (r > .035) * (np.abs(a) < 1.85)
    y = np.minimum(np.abs(x - p / 2), np.abs(x + p / 2)); b = .085 * np.sin(np.clip(z / .45, 0, 1) * PI * .80 + .30); g = np.clip(1 - (y / np.maximum(b, .01)) ** 2, 0, 1) ** .5 * (1 - .55 * np.exp(-((y - b * .45) / .010) ** 2)); s = np.hypot(np.abs(x) - .185, z - .075); c = np.exp(-((s - .042) / .012) ** 2) + np.exp(-(s / .016) ** 2); return h * (np.maximum(np.maximum(f, g), c) - .40) * (v > .02) * (v < .98)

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
LC = 3.15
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
                for x, z, r, g, ph in ((.50, .30, .20, 1, 200), (.93, .30, .20, -1, 160), (1.24, .33, .13, 1, 200)): spiral_relief(b, (s * x, z), r, 1.5, .060, .058, n, 90 + s * (ph - 90), s * g, -.01, l == 0)
                b.tube(spline([(s * .30, -.03, .12), (s * .55, -.045, .07), (s * .74, -.045, .30), (s * .93, -.045, .53), (s * 1.12, -.04, .36), (s * 1.30, -.03, .10)], (4, 2)[l]), .026, (6, 4)[l], False)
                for x, z, a, L in ((.36, .50, 60, .20), (.72, .50, 120, .18), (.72, .12, -60, .17), (1.10, .10, 200, .18), (1.10, .52, 40, .17), (.95, .28, 80, .13), (.52, .28, 100, .13)): lobe(b, (s * x, z), a if s > 0 else 180 - a, L, .11, .05, 25 * s, (5, 3)[l], -.01)
            rosette(b, (h, .31), .235, .055, (9, 6)[l], -.012, l)
        # shell over the head, small palmette over the rosette
        palmette(b, (0, .72), .30, .05, -.09, l, 7, 190) if l < 2 else b.extrude([(-.27, .72), (.27, .72), (.20, .96), (0, 1.03), (-.20, .96)], -.09, .05); palmette(b, (h, .73), .19, .035, -.04, l, 5, 190) if l < 2 else b.extrude([(h - .17, .73), (h + .17, .73), (h, .93)], -.04, .06)
        o = heads[l]; q = bpy.data.objects.new("lh", o.data); bpy.context.scene.collection.objects.link(q); q.location = (0, -.03, .36); out.append([b.obj("ca", 40), q])
    for o in heads: bpy.data.objects.remove(o)
    bpy.context.view_layer.update(); return out
PB = 1.68
def crest_b(l):
    """cresting of the octagon: running scrolls cut free against the sky, a palmette in the middle, a bud at the right end"""
    b = new(); h = PB / 2; top = [(x, .30 + .05 * math.cos(abs(x) / h * 3 * PI)) for x in np.linspace(h, -h, (13, 7, 3)[l])]; b.extrude([(-h, 0), (h, 0)] + top, -.02, .07)
    for s in (1, -1):
        if l < 2:
            for x, z, r, g in ((.30, .20, .15, -1), (.66, .20, .13, 1)): spiral_relief(b, (s * x, z), r, 1.3, .055, .050, (14, 7)[l], 90, s * g, -.02, l == 0)
            b.tube(spline([(s * .06, -.04, .07), (s * .22, -.05, .34), (s * .46, -.05, .12), (s * .60, -.05, .34), (s * .80, -.04, .10)], (4, 2)[l]), .026, (6, 4)[l], False); lobe(b, (s * .46, .28), 90 - 20 * s, .17, .09, .04, 0, 4, -.02)
    if l < 2: palmette(b, (0, .17), .50, .055, -.03, l, 9, 210); b.lathe([(.055, .28), (.07, .34), (.045, .40), (.07, .46), (.055, .53), (.0, .60)], (8, 5)[l], (h, .02, 0))
    else: b.extrude([(-.26, .25), (.26, .25), (.30, .50), (.16, .67), (0, .72), (-.16, .67), (-.30, .50)], -.03, .05); b.box((h - .05, -.02, .25), (h + .05, .06, .56))
    return b.obj("cb", 40)
def acro_a(l):
    """corner of the lower roofs: an upright leaf that curls over outward"""
    b = new(); w = .27; n = (18, 9, 5)[l]; pts = [(.06, 0), (.0, .30), (.02, .60)]; c = (-.10, .78); r = .19; pts += [(c[0] + r * (1 - .55 * t) * math.cos(g), c[1] + r * (1 - .55 * t) * math.sin(g)) for t, g in zip(np.linspace(0, 1, n), np.linspace(-.2, 2 * PI * (1.15 if l < 2 else .7), n))]
    P = A(pts); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); nr = np.stack([-d[:, 1], d[:, 0]], 1); xs = [(-1, 0), (-.72, .02), (-.36, -.012), (0, .02), (.36, -.012), (.72, .02), (1, 0)] if l == 0 else [(-1, 0), (0, .015), (1, 0)] if l == 1 else [(-1, 0), (1, 0)]
    F = A([[(x * w, p[0] + q[0] * (o + .035), p[1] + q[1] * (o + .035)) for x, o in xs] for p, q in zip(P, nr)]); K = A([[(x * w, p[0] - q[0] * .035, p[1] - q[1] * .035) for x, o in xs] for p, q in zip(P, nr)]); b.grid(F, flip=True); b.grid(K)
    for j in (0, -1): b.grid(np.stack([F[:, j], K[:, j]], 1), flip=j == 0)
    b.box((-w, .0, 0), (w, .30, .60)); return b.obj("aa", 45)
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
def console(l):
    """window hood bracket, 1.32 high, with a drop below"""
    o = bracket(l, .29, (.16, 1.09), .155, (.355, .20), .085, 1.32, .45, .05, LIME, 14, True, True, .10); import mathutils; o.data.transform(mathutils.Matrix.Translation((0, -.45, 0))); b = new()
    if l < 2:
        for i, (r, z) in enumerate([(.07, .09), (.055, .02), (.035, -.05)]): b.ball((0, -.05, z), (r, .055, r * .85), (9, 6)[l], (5, 3)[l])
    else: b.box((-.05, -.08, -.05), (.05, 0, .12), "b")
    return [o, b.obj("dr", 40)]

# ---- portico: column, door, grille, sconce -------------------------------------------------------------------------------------------------
def door(l):
    """bronze doors in their frame: two leaves with tall panes above a transom bar, the inner pair of glazed doors below. Origin: middle of the threshold, wall opening 2.8 x 6.5, glass plane y = 0"""
    br = (150, 128, 104); b = new("BRONZE", br); W, H, zt = 1.40, 6.50, 2.92
    for s in (1, -1): x0, x1 = (W - .10, W) if s > 0 else (-W, -W + .10); b.box((x0, -.16, 0), (x1, .10, H), "bd")
    b.box((-W, -.16, H - .10), (W, .10, H), "b"); b.box((-W, -.20, zt), (W, .10, zt + .17)); b.box((-W, -.14, zt + .17), (W, .10, zt + .26)); b.box((-W, -.14, H - .98), (W, .08, H - .80)); 
    if l < 2: b.box((-W + .16, -.10, H - .74), (W - .16, .0, H - .18)); b.box((-W + .24, -.13, H - .66), (W - .24, .0, H - .26))
    def panel(x0, x1, z0, z1, y, d=.03):
        if l < 2: b.grid(A([[(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [(x0 + .05, y - d, z0 + .05), (x1 - .05, y - d, z0 + .05), (x1 - .05, y - d, z1 - .05), (x0 + .05, y - d, z1 - .05)], [(x0 + .09, y - d, z0 + .09), (x1 - .09, y - d, z0 + .09), (x1 - .09, y - d, z1 - .09), (x0 + .09, y - d, z1 - .09)], [(x0 + .11, y, z0 + .11), (x1 - .11, y, z0 + .11), (x1 - .11, y, z1 - .11), (x0 + .11, y, z1 - .11)]]), cv=True, flip=True)
    z0, z1 = zt + .26, H - .98
    for s in (1, -1):
        a, c = (.02, W - .10) if s > 0 else (-W + .10, -.02); b.box((a, -.05, z0), (a + .20, .05, z1), "b"); b.box((c - .20, -.05, z0), (c, .05, z1), "b"); b.box((a, -.05, z0), (c, .05, z0 + .16), "b"); b.box((a, -.05, z0 + .62), (c, .05, z0 + .82), "b"); b.box((a, -.05, z1 - .20), (c, .05, z1), "b"); b.box((a + .2, -.01, z0 + .16), (c - .2, .05, z0 + .62), "b"); panel(a + .22, c - .22, z0 + .18, z0 + .60, -.01); panel(a + .16, c - .16, z0 + .78, z1 - .16, -.05, .02)
        b.box((a, .0, 0), (a + .10, .08, zt), "b"); b.box((c - .10, .0, 0), (c, .08, zt), "b"); b.box((a, .0, 0), (c, .08, .32), "b"); b.box((a, .0, zt - .12), (c, .08, zt), "b"); b.box((a, .02, 1.02), (c, .07, 1.08), "b")
        if l == 0: b.tube([(a + (.05 if s > 0 else c - a - .05), -.06, .85), (a + (.05 if s > 0 else c - a - .05), -.06, 1.35)], .014, 6)
        b.mat(mat("GLASS")); b.ngon([(a, .03, z0 + .8), (c, .03, z0 + .8), (c, .03, z1), (a, .03, z1)]); b.ngon([(a, .06, .3), (c, .06, .3), (c, .06, zt), (a, .06, zt)]); b.mat(mat("BRONZE", br))
    return b.obj("door", 30)
def doorcase(l):
    """marble architrave with rosettes, plain frieze, dentils and a hood on side consoles. Same origin as the door, wall plane y = 0"""
    b = new(); W, H = 1.40, 6.50; pr = [(0, .30), (0, -.06), (.10, -.06), (.12, -.09), (.34, -.09), (.36, -.13), (.44, -.15), (.44, 0)] if l < 2 else [(0, .1), (0, -.07), (.44, -.15), (.44, 0)]
    for s in (1, -1): b.grid(A([[(s * (W + d), y, 0), (s * (W + d), y, H + d)] for d, y in pr]), flip=s < 0)
    b.grid(A([[(-(W + d), y, H + d), (W + d, y, H + d)] for d, y in pr]), flip=True)
    if l < 2:
        for x in (-1.06, -.36, .36, 1.06): rosette(b, (x, H + .22), .10, .035, (8, 5)[l], -.102, l)
        for s in (1, -1):
            for i in range(8): rosette(b, (s * (W + .22), .55 + i * .78), .10, .035, (8, 5)[l], -.102, l)
    for s in (1, -1): b.box((s * 1.98 - .14, -.07, 0), (s * 1.98 + .14, 0, H + .55), "b")
    b.box((-2.14, -.08, H + .44), (2.14, 0, H + 1.22), "b"); h0 = H + 1.22
    hood = [(.0, 0), (.04, .0), (.06, .04), (.06, .10), (.12, .11), (.12, .24), (.16, .26), (.30, .30), (.46, .31), (.46, .47), (.48, .48), (.54, .60), (.56, .66), (.56, .70), (0, .76)] if l < 2 else [(0, 0), (.12, .11), (.12, .24), (.46, .31), (.56, .66), (.56, .70), (0, .76)]; R = [[(-2.12 - o, 0, h0 + z), (-2.12 - o, -.08 - o, h0 + z), (2.12 + o, -.08 - o, h0 + z), (2.12 + o, 0, h0 + z)] for o, z in hood]; b.grid(A(R).transpose(1, 0, 2))
    if l < 2:
        for i in range((36, 18)[l]): n = (36, 18)[l]; x = lerp(-2.12, 2.12, (i + .5) / n); b.box((x - 1.2 / n, -.25, h0 + .125), (x + 1.2 / n, -.16, h0 + .235), "b")
    out = [b.obj("dc", 35)]
    for s in (1, -1):
        for o in console(l): o.location = (s * 1.98, -.07, H - .12); out.append(o)
    bpy.context.view_layer.update(); return out
def grille(l):
    """bronze lattice above the hood with the stone scroll and palmette that stands before it. Origin: foot of the opening, 3.0 x 1.35"""
    b = new("BRONZE", (120, 104, 88)); W, H = 1.50, 1.35
    if l < 2:
        for i in range(7): x = -W + i * .5; b.box((x - .018, -.02, 0), (x + .018, .02, H), "b")
        for z in (0, .45, .9, H): b.box((-W, -.02, z - .018), (W, .02, z + .018), "b")
        for i in range(6):
            for j in range(3):
                x, z = -W + i * .5, j * .45
                for a, c in (((x, z), (x + .5, z + .45)), ((x + .5, z), (x, z + .45))): d = unit(V(c[0] - a[0], 0, c[1] - a[1])); n = V(-d[2], 0, d[0]) * .012; p, q = V(a[0], -.01, a[1]), V(c[0], -.01, c[1]); b.ngon([p - n, q - n, q + n, p + n] if d[0] > 0 else [p + n, q + n, q - n, p - n][::-1][::-1])
    b.mat(mat("DARK")); b.ngon([(-W, .05, 0), (W, .05, 0), (W, .05, H), (-W, .05, H)]); b.mat(mat(LIME)); pts = [(-1.25, 0), (1.25, 0), (1.22, .22), (1.05, .34), (.80, .34), (.62, .46), (.35, .46), (0, .50)]; b.extrude(pts + [(-x, z) for x, z in pts[-2:1:-1]], -.30, -.16)
    if l < 2:
        for s in (1, -1): spiral_relief(b, (s * .33, .25), .20, 1.4, .07, .05, (16, 8)[l], 90, -s, -.30, l == 0); spiral_relief(b, (s * .95, .19), .15, 1.4, .06, .05, (14, 7)[l], 90, s, -.30, l == 0); b.tube(spline([(s * .50, -.31, .12), (s * .66, -.33, .30), (s * .84, -.31, .34)], 3), .03, 5, False)
        palmette(b, (0, .38), .42, .05, -.29, l, 9, 210)
    return b.obj("gr", 35)
def sconce(l):
    """bronze scroll bracket with a white globe; origin on the wall at the foot of the bracket"""
    b = new("BRONZE", (150, 150, 120)); k = (4, 2, 1)[l]; s = (8, 6, 4)[l]; b.box((-.07, -.04, .05), (.07, .01, .62), "b"); b.tube(spline([(0, -.02, .16), (0, -.22, .06), (0, -.46, .12), (0, -.56, .34), (0, -.52, .52)], k), .036, s)
    if l < 2: b.tube(spline([(0, -.02, .52), (0, -.20, .42), (0, -.30, .22), (0, -.20, .14), (0, -.15, .24)], k), .024, s); [lobe(b, (0, .10 + .0 * i), 90 + 40 * i, .26, .10, .05, 0, 4, -.045) for i in (-1, 0, 1)]
    b.lathe([(.03, .48), (.10, .54), (.14, .58), (.12, .62), (.09, .64)], (14, 8, 6)[l], (0, -.52, 0)); b.mat(mat("GLOBE")); b.ball((0, -.52, .80), .185, (18, 12, 8)[l], (10, 6, 4)[l], -.9); return b.obj("sc", 45)

# ---- terrace urns ----------------------------------------------------------------------------------------------------------------------------
def urn(l):
    """2.06 high, 1.88 across the lip: gadrooned bowl, bell body with bronze swags, bronze handles rising from horned heads"""
    st = mat(LIME); gr = mat("VERDIGRIS", (150, 176, 164)); dk = mat("VERDIGRIS", (96, 106, 96)); b = Build(); b.mat(st); seg = (56, 30, 14)[l]; ng = 28; c = slice(None, None, (1, 1, 2)[l])
    b.lathe([(.66, 0), (.67, .03), (.655, .075), (.60, .10), (.575, .115), (.55, .13), (.50, .165), (.41, .22), (.32, .29), (.255, .38), (.225, .46), (.215, .505), (.25, .525), (.285, .56), (.29, .595), (.265, .625), (.225, .64), (.215, .67), (.235, .705), (.25, .72)][c], seg)
    g = [(.24, .72), (.38, .755), (.51, .83), (.60, .93), (.648, 1.04), (.655, 1.12), (.635, 1.18), (.60, 1.205)][c]; nn = (ng * 5, ng * 2, 14)[l]; b.lathe(g, nn, mod=(lambda a, r, z: r * (1 - .075 * (1 - np.sqrt(np.abs(np.cos(a * ng / 2)) + .02)) * 1.3 * (z < 1.2) * smooth((z - .72) / .06))) if l == 0 else (lambda a, r, z: r * (1 - .035 * (np.cos(a * ng) < 0) * (z < 1.19) * (z > .74))) if l == 1 else None)
    b.lathe([(.60, 1.205), (.625, 1.215), (.63, 1.24), (.60, 1.255), (.565, 1.265), (.555, 1.30), (.553, 1.45), (.565, 1.60), (.60, 1.74), (.66, 1.86), (.75, 1.95), (.84, 1.99)][c], seg)
    lip = [(.84, 1.99), (.90, 1.995), (.935, 2.015), (.935, 2.045), (.90, 2.06), (.84, 2.05), (.72, 1.95), (.60, 1.78)]; b.lathe(lip, (128, 48, 14)[l], mod=(lambda a, r, z: r * (1 + .018 * (np.sqrt(np.abs(np.cos(a * 24))) - .6) * (r > .86))) if l == 0 else None); b.mat(mat(LIME, (110, 100, 88))); b.lathe([(.62, 1.80), (0, 1.78)], max(seg // 2, 10)); out = [b.obj("urn", 40)]
    gt, ht = ((700, 1100), (170, 300), (40, 60))[l]; o = orn.garland(dk, gt, 2 * PI / 8, .60, 1.80, .15)
    for i in range(8): q = bpy.data.objects.new("g", o.data); bpy.context.scene.collection.objects.link(q); q.rotation_euler[2] = 2 * PI * i / 8; out.append(q)
    bpy.data.objects.remove(o); hd = orn.horned_head(gr, ht); hb = Build(); hb.mat(gr); k = (5, 3, 1)[l]
    for s in (1, -1): hb.tube(spline([(.05, s * .10, .04), (.15, s * .15, .18), (.17, s * .17, .34), (.10, s * .16, .47), (.0, s * .13, .52)], k), .030, (9, 6, 4)[l])
    hb.tube(spline([(.10, -.16, .47), (.17, -.08, .44), (.19, 0, .43), (.17, .08, .44), (.10, .16, .47)], k), .026, (8, 5, 4)[l]); hh = hb.obj("hn", 60)
    for i in range(2):
        for d in (hd.data, hh.data): q = bpy.data.objects.new("h", d); bpy.context.scene.collection.objects.link(q); q.rotation_euler[2] = PI * i; q.location = ((.60 if i == 0 else -.60), 0, 1.10); out.append(q)
    bpy.data.objects.remove(hd); bpy.data.objects.remove(hh); bpy.context.view_layer.update(); return out

# ---- inscriptions: cut letters read as thin darker shapes, so only their faces are kept -------------------------------------------------------
def text(lines, res):
    """lines [(string, cap height, total width, height above the origin)] centred on x = 0"""
    f = bpy.data.fonts.load(os.path.join(mx.ROOT, "tools/fonts/Cinzel-SemiBold.ttf")); b = new()
    for s, cap, wide, zc in lines:
        c = bpy.data.curves.new("t", "FONT"); c.font = f; c.body = s; c.size = 1; c.offset = -.006; c.resolution_u = res; o = bpy.data.objects.new("t", c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); P = A([v.co for v in me.vertices]); lo, hi = P.min(0), P.max(0); x = (P[:, 0] - (lo[0] + hi[0]) / 2) * wide / (hi - lo)[0]; z = P[:, 1] / .70 * cap - cap / 2 + zc
        k = b.verts(np.stack([x, 0 * x, z], 1)); [b.face(*[k + i for i in p.vertices]) for p in me.polygons]; bpy.data.objects.remove(o)
    return b.obj("txt", 30)
KINGS = [("· KING’S · COLLEGE · FOUNDED · IN · THE · PROVINCE · OF · NEW · YORK ·", .39, 16.9, 1.40), ("· BY · ROYAL · CHARTER · IN · THE · REIGN · OF · GEORGE · II ·", .28, 10.3, .93), ("· PERPETUATED · AS · COLUMBIA · COLLEGE · BY · THE · PEOPLE · OF · THE · STATE · OF · NEW · YORK ·", .32, 18.2, .50), ("· WHEN · THEY · BECAME · FREE · AND · INDEPENDENT – MAINTAINED · AND · CHERISHED · FROM · GENERATION · TO · GENERATION ·", .27, 22.1, .06), ("· FOR · THE · ADVANCEMENT · OF · THE · PUBLIC · GOOD · AND · THE · GLORY · OF · ALMIGHTY · GOD ·", .27, 16.3, -.36)]

three = lambda f: [f(i) for i in range(3)]
EGG = [(0, 0), (.02, 0), (.045, .02), (.075, .06), (.092, .11), (.098, .155), (.098, .19)]; LEAF = [(0, 0), (.02, .01), (.04, .06), (.055, .11), (.085, .15), (.09, .17)]; CYMA = [(0, 0), (.035, .012), (.055, .05), (.058, .11), (.075, .19), (.115, .27), (.155, .33), (.175, .385), (.175, .41)]
M = {  # name: (levels of detail, switch distances, options)
    "low_column": (lambda: [col.column("low_column", "ionic", 10.77, .60, .52, True, LIME, LIME, lod=i) for i in range(3)], (34, 130, 1e9), dict(ao=.8)),
    "low_egg": (lambda: strip("egg", 1.0, EGG, [(66, 6), (24, 3), (1, 2)], egg), (24, 60, 1e9), dict(ao=.12, ground=False, shadow=False)),
    "low_leaf": (lambda: strip("leaf", 1.0, LEAF, [(60, 6), (20, 3), (1, 2)], leaf), (24, 60, 1e9), dict(ao=.12, ground=False, shadow=False)),
    "low_cyma": (lambda: strip("cyma", 1.42, CYMA, [(116, 17), (44, 8), (1, 3)], anthemion), (27, 85, 1e9), dict(ao=.2, ground=False, shadow=False)),
    "low_crest_a": (crest_a, (32, 140, 1e9), dict(ao=.5)), "low_crest_b": (lambda: three(crest_b), (45, 170, 1e9), dict(ao=.4)), "low_acro_a": (lambda: three(acro_a), (40, 150, 1e9), dict(ao=.5)), "low_acro_b": (lambda: three(acro_b), (45, 170, 1e9), dict(ao=.4)),
    "low_octfrieze": (lambda: three(oct_frieze), (40, 130, 1e9), dict(ao=.2, ground=False, shadow=False)), "low_key": (lambda: three(keyscroll), (40, 110, 1e9), dict(ao=.4, ground=False)), "low_console": (lambda: three(console), (22, 70, 1e9), dict(ao=.4, ground=False)),
    "low_door": (lambda: three(door), (30, 90, 1e9), dict(ao=.3)), "low_doorcase": (lambda: three(doorcase), (30, 90, 1e9), dict(ao=.4)), "low_grille": (lambda: three(grille), (40, 110, 1e9), dict(ao=.3, ground=False)), "low_sconce": (lambda: three(sconce), (26, 80, 1e9), dict(ao=.3, ground=False)), "low_urn": (lambda: three(urn), (17, 55, 1e9), dict(ao=.7)),
    "low_txt_attic": (lambda: [text(KINGS, 2), text(KINGS, 0)], (45, 190, 1e9), dict(ao=0, shadow=False)), "low_txt_frieze": (lambda: [text([("THE · LIBRARY · OF · COLUMBIA · UNIVERSITY", .50, 14.1, 0)], r) for r in (4, 1)], (45, 400, 1e9), dict(ao=0, shadow=False)),
    "low_txt_date1": (lambda: [text([("MDCCLIV", .34, 1.84, 0)], 3)], (300, 1e9, 1e9), dict(ao=0, shadow=False)), "low_txt_date2": (lambda: [text([("MDCCCXCVII", .34, 2.0, 0)], 3)], (300, 1e9, 1e9), dict(ao=0, shadow=False)),
}
if __name__ == "__main__":
    want, shot = args()
    for name, (f, dist, kw) in M.items():
        if want and name not in want: continue
        reset(); L = [l if isinstance(l, list) else [l] for l in f()]; ship(name, L, dist=dist, **kw)
        if shot:
            for i, l in enumerate(L):
                for o in l: o.hide_render = i > 0
            preview(f"{shot}/{name}.png", L[0], res=(560, 420), samples=12)
