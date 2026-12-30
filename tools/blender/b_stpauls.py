"""Carved and cast parts of St Paul's Chapel after the walk-through (324, 860, 892, 894, 900, 936, 968 seconds): block capitals with winged
cherub heads, the verdigris candelabra of the porch, door hoods, scrolls and rosettes, the shell roundels of the apse, the gable cross.
   blender -b --python tools/blender/b_stpauls.py -- assets/models [names] [--shot DIR]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sculptlib import *
LS = lambda b: b.mat(mat("LIMESTONE")); VG = lambda b: b.mat(mat("VERDIGRIS"))
def scroll(lod):
    """console .9 high and .2 wide: S-curve with a volute at the head and a smaller one at the foot; origin at the wall under the foot"""
    b = LS(Build()); n = (20, 10, 5)[lod]; t = np.linspace(0, 1, n + 1); y = .05 + .19 * smooth(t) ** 1.6 + .03 * np.sin(t * PI * 2); hw = .085 + .02 * t; m = 5 if lod == 0 else 3; us = np.linspace(-1, 1, m); rows = [[(u * h, -yy - (.012 * math.cos(u * PI) if lod == 0 else 0), .05 + .82 * tt) for u in us] for yy, tt, h in zip(y, t, hw)]
    b.grid(A(rows).transpose(1, 0, 2)); [b.grid(np.stack([A([(s * h, .02, .05 + .82 * q) for q, h in zip(t, hw)]), A([(s * h, -yy, .05 + .82 * q) for yy, q, h in zip(y, t, hw)])], 1), flip=s < 0) for s in (1, -1)]
    S = (16, 9, 6)[lod]
    for zc, r, yc, h in ((.80, .095, -.19, .125), (.09, .06, -.07, .10)):
        ring = [(math.cos(a), math.sin(a)) for a in np.linspace(0, 2 * PI, S, endpoint=False)]; Lf = A([(-h, yc + r * p, zc + r * q) for p, q in ring]); Rt = A([(h, yc + r * p, zc + r * q) for p, q in ring]); b.grid(np.stack([Lf, Rt], 1), cu=True); b.ngon(Lf, flip=True); b.ngon(Rt)
        if lod == 0: [b.ball((s * h, yc, zc), (.02, r * .4, r * .4), 8, 5) for s in (-1, 1)]
    b.box((-.125, -.30, .885), (.125, .02, .92), "b"); return b.obj("con", 42)
def flower(lod):
    """five-petalled rosette, 0.24 across; origin on the wall"""
    b = LS(Build()); n = 6
    if lod == 0:
        for k in range(n): a = 2 * PI * k / n + .3; b.at(rot((0, 1, 0), math.degrees(a))); b.ball((0, -.012, .072), (.036, .028, .046), 8, 5)
        b.xf = None; b.ball((0, -.03, 0), (.032, .024, .032), 8, 5)
    else: b.ngon([(.115 * math.cos(a), -.018, .115 * math.sin(a)) for a in np.linspace(0, 2 * PI, 7)[:6]]); b.ball((0, -.018, 0), (.05, .02, .05), 5, 3)
    return b.obj("fl", 50)
def shell(lod):
    """stone roundel of the apse, 1.46 across: a dish with upright flutes in a round frame, deepest under the top; origin at the wall"""
    b = LS(Build()); S = (48, 24, 14)[lod]; an = np.linspace(0, 2 * PI, S, endpoint=False); pr = [(.75, .02), (.75, -.09), (.72, -.125), (.66, -.125), (.63, -.10), (.62, -.04), (.61, .01)]; b.grid(A([[(r * math.cos(a), y, r * math.sin(a)) for r, y in pr] for a in an]), cu=True, flip=True)
    n, m = ((40, 12), (20, 6), (10, 4))[lod]; R = .625; rows = []
    for x in np.linspace(-R * .998, R * .998, n + 1):
        h = math.sqrt(R * R - x * x); f = abs(math.cos(x / .25 * PI)); rows.append([(x, -.025 - .045 * f * (1 - .75 * smooth((z / R + 1) / 2) ** 2) + .018 * smooth((z / R + 1) / 2), z) for z in np.linspace(-h, h, m + 1)])
    b.grid(A(rows)); return b.obj("shell", 60)
def finial(lod):
    """stone cross of the west gable, .92 high, arms flaring at their ends"""
    b = LS(Build()); hw = lambda t: .085 + .055 * t ** 2; q = []; c = .50
    arms = ((0, 1, .40), (-1, 0, .40), (0, -1, .50), (1, 0, .40)); P = []
    for dx, dz, L in arms: n = V(-dz, dx); d = V(dx, dz); [P.append(V(0, c) + d * (.09 + (L - .09) * t) - n * hw(t) * 1.) for t in ()]; P += [V(0, c) + d * .09 - n * .085, V(0, c) + d * L * .7 - n * hw(.7), V(0, c) + d * L - n * hw(1.1), V(0, c) + d * L + n * hw(1.1), V(0, c) + d * L * .7 + n * hw(.7), V(0, c) + d * .09 + n * .085]
    P = A(P); ar = np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]); P = P if ar > 0 else P[::-1]; b.extrude([tuple(p) for p in P], -.09, .09, .02 if lod == 0 else 0); return b.obj("fin", 35)
def grids(o): return o if isinstance(o, list) else [o]
def turn(objs, n=4):
    """copies of the objects turned about the vertical axis by quarter turns"""
    out = []
    for k in range(n):
        for o in objs:
            c = o.copy(); bpy.context.scene.collection.objects.link(c); c.rotation_euler = (0, 0, 2 * PI * k / n); out.append(c)
    for o in objs: bpy.data.objects.remove(o)
    bpy.context.view_layer.update(); return out
def bell_r(an, z):
    """radius of the bell at the angle an and height z: round at the neck, run into a square block with nearly sharp corners"""
    q = np.clip((z + .47) / .365 / .6, 0, 1); e = (q * q * (3 - 2 * q)) ** .9; return .455 * (1 - e) + .562 * np.minimum(1 / np.maximum(np.abs(np.cos(an)), np.abs(np.sin(an))), 1.385) * e
def bell_y(x, z):
    """front (-y) surface of the bell at x, z"""
    y = np.full(np.broadcast(x, z).shape, .5)
    for _ in range(14): y = .5 * y + .5 * np.sqrt(np.maximum(bell_r(np.arctan2(y, x), z) ** 2 - x * x, .02))
    return -y
def cap_bell(lod):
    """bell of the porch capital: double roll at the neck, a cushion flaring in two rolls to a square, thin moulded abacus; top at z = 0"""
    b = LS(Build()); S = (64, 28, 12)[lod]; an = 2 * PI * np.arange(S) / S + PI / S; b.lathe([(.445, -.60), (.455, -.565), (.485, -.555), (.492, -.535), (.482, -.518), (.468, -.514), (.488, -.505), (.492, -.49), (.482, -.475), (.455, -.47)] if lod == 0 else [(.445, -.60), (.49, -.55), (.49, -.48), (.455, -.47)], (40, 20, 12)[lod])
    rows = []; T = (0, .06, .12, .18, .24, .30, .36, .42, .48, .54, .60, 1.) if lod == 0 else (0, .15, .30, .45, .60, 1.) if lod == 1 else (0, .35, .60, 1.)
    for q in T: z = -.47 + .365 * q; r = bell_r(an, z) + (.010 * (abs(math.sin(q / .6 * PI * 2.5)) - .5) if lod == 0 and 0 < q < .59 else 0); rows.append(np.stack([r * np.cos(an), r * np.sin(an), np.full(S, z)], 1))
    b.grid(np.stack(rows, 1), cu=True); b.rect([(-.03, -.125), (-.005, -.12), (0, -.105), (.0, -.045), (.012, -.035), (.018, -.02), (.018, .0)] if lod < 2 else [(-.03, -.12), (0, -.11), (.018, -.02), (.018, 0)], .577, .577, bottom=True, top=True); return b.obj("bell", 40)
def on_bell(x, z): return float(bell_y(A([float(x)]), A([float(z)]))[0])
def drum_y(g, c, r, h, k=.004, cut=False):
    """flat disc with its axis along y, half thickness h"""
    c = A(c, float); e = A([r, h, r]); g.apply(c - e, c + e, k, lambda P: np.maximum(np.sqrt((P[0] - c[0]) ** 2 + (P[2] - c[2]) ** 2) - r, np.abs(P[1] - c[1]) - h), cut)
def wing(g, s):
    """a wing in low relief on the bell: three rows of small feathers by the body like shingles, then long smooth flight feathers towards the corner"""
    ox, oz = .040, -.080; TH = (-.10, .06, .25, .5, .8, 1.1, 1.40, 1.52); LL = (.30, .385, .360, .325, .300, .295, .315, .28)
    def fn(P):
        X, Y, Z = P[0] * s, P[1], P[2]; sf = bell_y(X, Z)
        dx, dz = X - ox, oz - Z; ro = np.sqrt(dx * dx + dz * dz); th = np.arctan2(dz, dx); L = np.interp(th, TH, LL); u = ro / L
        h = .026 - .010 * np.clip(u, 0, 1); ph = (th * 9 / 1.5 + .06 * np.sin(u * 3)) % 1; v = 2 * ph - 1; edge = 1 - .025 * v * v; h = h + .0035 * (1 - np.abs(v) ** 3) * np.clip((u - .3) * 4, 0, 1)
        for r0, r1, n, a, o in ((.115, .215, 11, .013, 0.), (.070, .155, 9, .016, .5), (.020, .100, 7, .017, .2)):
            f = th * n / 1.5 + o; v2 = 2 * (f % 1) - 1; end = r1 - .024 * v2 * v2 + .006 * np.sin(np.floor(f) * 2.4); w = np.clip((ro - r0) / (r1 - r0), 0, 1); h = np.where(ro < end, np.maximum(h, .022 + a * (.35 + .65 * w) * (1 - .55 * v2 * v2) + (r1 < .2) * .004 + (r1 < .12) * .004), h)
        out = np.maximum(np.maximum((u - edge) * L, (TH[0] - th) * ro), (th - TH[-1]) * ro); return np.maximum(np.maximum((sf - h) - Y, Y - sf - .03) * .8, out)
    lo, hi = sorted((s * .02, s * .45)); g.apply(A([lo, -.62, -.42]), A([hi, -.34, -.05]), .003, fn)
def cherub(g):
    """the front of the capital, looking to -Y: a curly head before a notched halo above the abacus, a slender robe drawn in to a rosette on the neck, two wings lying on the bell, feathery by the body and smooth
    towards the corners, crossed discs sunk in the corners with a stem trailing from each"""
    k = .010; hz = .030; drum_y(g, (0, -.612, hz + .012), .112, .012, .003); drum_y(g, (0, -.627, hz + .012), .094, .006, .003, cut=True)
    for q in range(16): a = 2 * PI * (q + .5) / 16; g.box((.103 * math.sin(a), -.626, hz + .012 + .103 * math.cos(a)), (.0055, .008, .009), .001, .002, R=rot((0, 1, 0), math.degrees(a)), cut=True)
    g.ell((0, -.655, hz - .004), (.060, .062, .074), k); g.ell((0, -.716, hz - .014), (.011, .013, .016), .008); g.ell((0, -.698, hz - .056), (.032, .028, .020), .012); [g.ell((s * .029, -.699, hz - .030), (.024, .020, .022), .012) for s in (-1, 1)]; g.ell((0, -.716, hz - .038), (.016, .008, .005), .003, cut=True)
    for s in (-1, 1):
        g.ell((s * .023, -.717, hz + .004), (.013, .010, .008), .004, cut=True); g.ell((s * .023, -.707, hz + .003), (.008, .006, .005), .002)
        for r, (n, R, y, b) in enumerate(((5, .062, -.700, .021), (6, .074, -.668, .021))):
            for q in range(n): a = (q + .5 * (1 - r) + .1) * (2.0 if r else 1.45) / n; c = V(s * R * math.sin(a), y + .012 * a, hz + .010 + R * math.cos(a) * 1.0); g.ell(c, b, .004); g.ell(c + V(0, -b, 0), (.006, .008, .006), .002, cut=True)
    P = lambda x, z, o: V(x, on_bell(x, z) - o, z)
    for s in (-1, 1): wing(g, s)
    g.tube([(0, -.632, -.050), P(0, -.12, .045), P(0, -.24, .034), P(0, -.36, .026), P(0, -.45, .022)], (.032, .040, .032, .024, .018), .006, flat=((1, 0, 0), 1.15), sp=3); g.ell(P(0, -.485, .026), (.042, .022, .042), .004)
    for q in range(6): a = 2 * PI * q / 6; g.ell(P(.026 * math.sin(a), -.485 + .026 * math.cos(a), .046), (.013, .009, .013), .002)
    g.ell(P(0, -.485, .050), .009, .002)
    for s in (-1, 1):
        for x in (.007, .021): g.tube([P(s * x, -.13, .088), P(s * x * .8, -.28, .066), P(s * x * .6, -.43, .042)], .0045, .003, cut=True, sp=2)
        g.tube([V(s * .030, -.632, -.058), P(s * .10, -.096, .036), P(s * .22, -.104, .032), P(s * .36, -.112, .018), P(s * .42, -.118, .006)], (.026, .024, .018, .012, .008), .006, sp=3)      # leading edge
        c = V(s * .478, -.560, -.182); drum_y(g, c, .066, .012, .003); drum_y(g, c + V(0, -.012, 0), .052, .010, .002, cut=True)
        for d in ((1, 0, 0), (0, 0, 1)): D = V(*d); g.tube([c + V(0, -.004, 0) - D * .012, c + V(0, -.004, 0) + D * .044], (.008, .015), .002); g.tube([c + V(0, -.004, 0) + D * .012, c + V(0, -.004, 0) - D * .044], (.008, .015), .002)
        g.tube([V(s * .428, -.562, -.205), P(s * .375, -.25, .012), P(s * .345, -.33, .010), P(s * .31, -.40, .008)], (.012, .010, .008, .005), .004, sp=3); [g.ell(P(s * x, z, .010), (.024, .010, .013), .003, R=rot((0, 1, 0), s * 50)) for x, z in ((.400, -.262),)]
def caps():
    g = Grid((-.60, -.78, -.55), (.60, -.30, .19), .0042); cherub(g); w = lambda P: np.clip(1 - np.linalg.norm(P - A([0, -.68, .04]), axis=1) / .16, 0, 1); f = g.mesh("ang", mat("LIMESTONE"), [15000, 3000, 420], weight=w); return [[cap_bell(l)] + turn(grids(f[l]), 2) for l in range(3)] + []
def lamp(lod):
    """bronze candelabrum gone green, 2.70 m high: paws and a spreading square base with rams' heads and a wreathed shield, crouching beasts, a tabernacle
    with a seated figure in each niche, a stack of vases and rings, four branched globes and a larger one above"""
    GREEN = mat("VERDIGRIS", (186, 224, 214)); b = Build(); b.mat(GREEN); S = (24, 12, 7)[lod]; D = mat("DARK"); q0 = lod == 0
    base = [(.50, 0), (.50, .035), (.455, .06), (.435, .10), (.38, .16), (.325, .24), (.29, .33), (.30, .42), (.355, .455), (.355, .485), (.335, .50)]
    def sq(prof, n=0):
        R = A([[(r, -r, z), (r, r, z), (-r, r, z), (-r, -r, z)] for r, z in prof], float)
        for i in range(4): b.grid(np.stack([R[:, i], R[:, (i + 1) % 4]]))
        b.ngon(R[-1])
    sq(base if lod < 2 else base[::3] + [base[-1]]); sq([(.19, .50), (.19, .53), (.155, .56), (.145, .62), (.175, .66), (.20, .67), (.205, .70), (.19, .715)] if q0 else [(.19, .50), (.15, .60), (.20, .69), (.19, .715)])
    # tabernacle: four corner posts, dark niches, entablature with a row of small blocks and scrolls at the corners
    h0, h1 = .715, 1.16
    for sx in (-1, 1):
        for sy in (-1, 1): b.box((sx * .158 - .038, sy * .158 - .038, h0), (sx * .158 + .038, sy * .158 + .038, h1), "td"); q0 and [b.box((sx * .158 - .043, sy * .158 - .043, z), (sx * .158 + .043, sy * .158 + .043, z + .02)) for z in (h0, h1 - .035)]
    for k in range(4):
        b.at(rot((0, 0, 1), 90 * k)); n = (12, 6, 3)[lod]; r = .088; zs = 1.03; an = np.linspace(PI, 0, n + 1); arc = [(r * math.cos(a), zs + r * math.sin(a)) for a in an]
        for i in range(n): (x0, z0), (x1, z1) = arc[i], arc[i + 1]; b.ngon([(x0, -.185, z0), (x1, -.185, z1), (x1, -.185, h1), (x0, -.185, h1)]); b.ngon([(x1, -.185, z1), (x0, -.185, z0), (x0, -.06, z0), (x1, -.06, z1)])
        for s in (-1, 1): b.box((min(s * .088, s * .122), -.185, h0), (max(s * .088, s * .122), -.06, h1), "tdb")
        b.mat(D); b.box((-.09, -.07, h0), (.09, -.06, h1), "tdbrl"); b.mat(GREEN)
        if lod < 2:      # the seated elder: head with a long beard, shoulders, knees under a robe, one hand raised
            m = (8, 5) if q0 else (6, 4); b.ball((0, -.128, 1.045), (.024, .026, .031), *m); b.ball((0, -.145, 1.00), (.016, .014, .036), *m); b.ball((0, -.115, .945), (.052, .036, .062), *m); b.ball((0, -.128, .88), (.062, .05, .035), *m)
            for s in (-1, 1): b.tube([(s * .032, -.12, .885), (s * .040, -.178, .872), (s * .036, -.182, .80), (s * .034, -.188, .725)], (.030, .034, .028, .024), 6 if q0 else 4); b.tube([(s * .05, -.115, .97), (s * .062, -.15, .92), (s * .022, -.172, .925 + .06 * (s > 0))], (.018, .017, .011), 5 if q0 else 4)
        if q0:
            b.tube([(r * 1.12 * math.cos(a), -.188, zs + r * 1.12 * math.sin(a)) for a in np.linspace(PI, 0, 14)], .010, 5)
            for z in np.arange(.76, 1.12, .045): [b.ball((s * .158, -.198, z), (.020, .010, .016), 6, 3) for s in (-1, 1)]
            for x in np.linspace(-.18, .18, 11): b.box((x - .009, -.222, 1.18), (x + .009, -.20, 1.202))
        for z, y, w, h in ((.60, -.17, .07, .035),): b.ball((0, y, z), (w, .02, h), 8, 5) if lod < 2 else None
        # shield in a wreath on the splayed base, swags to the corners
        if lod < 2:
            C = V(0, -.345, .29); tl = rot((1, 0, 0), -26); W = [C + tl @ V(.115 * math.cos(a), -.012, .125 * math.sin(a)) for a in np.linspace(0, 2 * PI, 17 if q0 else 9)]; b.tube(W, .024 if q0 else .026, 6 if q0 else 4, caps=False); q0 and [b.ball(w, .029, 6, 4) for w in W[::1]]
            P = [C + tl @ V(x, -.02, z) for x, z in ((0, -.075), (.055, -.04), (.055, .045), (0, .075), (-.055, .045), (-.055, -.04))]; b.ngon(P); q0 and b.ball(C + tl @ V(0, -.02, 0), (.022, .012, .036), 7, 4)
            for s in (-1, 1): b.tube(spline([(s * .13, -.36, .33), (s * .20, -.415, .22), (s * .30, -.415, .20), (s * .37, -.41, .12)], 3), .017, 5 if q0 else 3)
        # corners: ram's head with curled horns, paw, crouching beast on the platform
        b.at(rot((0, 0, 1), 45 + 90 * k)); m = (9, 6) if q0 else (6, 4) if lod == 1 else (4, 3); b.tube([(0, -.42, .43), (0, -.475, .37), (0, -.515, .30)], (.055, .045, .026), (8, 5, 4)[lod]); b.ball((0, -.62, .035), (.075, .085, .042), *m)
        if lod < 2:
            for s in (-1, 1): a = np.linspace(.4, 5.4, 12 if q0 else 7); b.tube([(s * (.058 + .012 * t), -.445 - .052 * math.cos(q) * (1 - t * .45), .395 + .052 * math.sin(q) * (1 - t * .45)) for q, t in zip(a, np.linspace(0, 1, len(a)))], np.linspace(.024, .010, len(a)), 6 if q0 else 4); b.tube([(s * .03, -.56, .05), (s * .035, -.60, .16), (s * .02, -.50, .27)], (.035, .024, .02), 5 if q0 else 4)
        b.tube([(0, -.24, .56), (0, -.33, .56), (0, -.40, .535)], (.050, .058, .040), (8, 5, 4)[lod], ell=.95); b.ball((0, -.425, .575), (.036, .048, .036), *m); b.tube([(0, -.30, .56), (0, -.27, .66), (0, -.255, .74)], (.042, .038, .045), (7, 5, 4)[lod]); b.ball((0, -.262, .775), (.040, .040, .045), *m)
        if q0: [b.tube([(s * .035, -.36, .555), (s * .045, -.43, .52), (s * .04, -.475, .512)], (.020, .017, .014), 5) for s in (-1, 1)]; b.ball((0, -.225, 1.20), (.035, .04, .035), 7, 4); [b.tube([(0, -.235, .82), (0, -.265, .90), (0, -.24, 1.0), (0, -.232, 1.10)], (.022, .030, .024, .014), 6)]
    b.xf = None; sq([(.20, h1), (.215, h1 + .012), (.215, h1 + .022), (.20, h1 + .024), (.20, h1 + .045), (.232, h1 + .055), (.24, h1 + .075), (.225, h1 + .085)] if q0 else [(.20, h1), (.235, h1 + .06), (.225, h1 + .085)])
    # shaft: scaled dome, then vases and rings
    pr = [(.215, 1.245), (.215, 1.265), (.20, 1.285), (.175, 1.33), (.135, 1.375), (.125, 1.385), (.14, 1.392), (.14, 1.41), (.115, 1.42), (.112, 1.45), (.13, 1.47), (.168, 1.50), (.176, 1.53), (.168, 1.55), (.13, 1.575), (.095, 1.585), (.09, 1.60), (.10, 1.625), (.145, 1.66), (.152, 1.68), (.16, 1.685), (.16, 1.70), (.145, 1.71), (.12, 1.725), (.10, 1.76), (.082, 1.785), (.09, 1.80), (.112, 1.83), (.118, 1.88), (.108, 1.925), (.105, 1.94), (.112, 1.95), (.085, 1.965), (.075, 1.985), (.088, 2.0), (.088, 2.015), (.072, 2.03), (.07, 2.06), (.082, 2.075), (.082, 2.09), (.072, 2.105), (.068, 2.16), (.078, 2.175), (.066, 2.19), (.062, 2.23), (.07, 2.25), (.105, 2.29), (.112, 2.31), (.105, 2.325), (.06, 2.33), (.045, 2.35), (.04, 2.42), (.055, 2.45), (.075, 2.47), (.05, 2.48), (0, 2.48)]
    b.lathe(pr if q0 else pr[::2] + [pr[-1]] if lod == 1 else pr[::5] + [pr[-1]], S)
    if q0:
        for z, r, n, rr in ((1.53, .172, 10, .022), (1.68, .150, 14, .016), (1.88, .115, 8, .022), (1.40, .138, 20, .008), (2.01, .088, 12, .009), (2.30, .110, 12, .012)): [b.ball((r * math.cos(a), r * math.sin(a), z), (rr, rr, rr * 1.3), 6, 4) for a in np.linspace(0, 2 * PI, n, endpoint=False)]
        for j in range(4): [b.ball(((.212 - .022 * j) * math.cos(a + j * .16), (.212 - .022 * j) * math.sin(a + j * .16), 1.268 + .029 * j), (.024, .024, .018), 5, 3) for a in np.linspace(0, 2 * PI, 18, endpoint=False)]
    for k in range(4):
        b.at(rot((0, 0, 1), 45 + 90 * k))
        if lod < 2: b.tube(spline([(0, -.085, 2.25), (0, -.15, 2.265), (0, -.19, 2.30), (0, -.20, 2.345)], 3), .017, 6 if q0 else 4); b.lathe([(.018, 2.33), (.045, 2.345), (.055, 2.365), (.05, 2.38), (0, 2.38)], (12, 7)[lod], (0, -.20, 0)); q0 and b.tube([(0, -.10, 2.23), (0, -.14, 2.205), (0, -.175, 2.225), (0, -.165, 2.25)], (.016, .014, .012, .008), 5)
    b.mat(mat("GLOBE")); sg = ((16, 10), (9, 6), (6, 4))[lod]; r = .105
    for k in range(4): b.at(rot((0, 0, 1), 45 + 90 * k)); b.ball((0, -.20, 2.47), r, *sg)
    b.xf = None; b.ball((0, 0, 2.59), .135, *sg); o = b.obj("lamp", 42)
    for v in o.data.vertices:      # slimmer than first drawn, the shaft most of all (measured at second 896)
        z = v.co.z; k = float(np.interp(z, (0, .04, .062, .30, .44, .56, .72, 1.25, 2.20, 2.32), (.82, .82, .70, .70, .76, .74, .66, .66, .64, .93))); v.co.x *= k; v.co.y *= k; v.co.z = z * .935 if z < 2.33 else z - 2.33 * .065
    return o
def vleaf(g, c, th, r, y=0.):
    """five-lobed vine leaf lying on the field: middle c, tip towards the angle th, drilled holes between the lobes, cut veins"""
    c = V(c[0], y, c[1]); D = lambda q: V(math.cos(math.radians(q)), 0, math.sin(math.radians(q))); g.ell(c + V(0, -.008, 0), (r * .50, .012, r * .50), .006)
    for a, l in ((0, 1.), (52, .88), (-52, .88), (112, .66), (-112, .66)): d = D(th + a); g.tube([c + V(0, -.012, 0), c + d * r * l * .55 + V(0, -.021, 0), c + d * r * l + V(0, -.010, 0)], (r * .17, r * .22, r * .035), .0035, flat=((-d[2], 0, d[0]), 1.45), sp=2)
    for a, l in ((0, 1.), (52, .88), (-52, .88)): d = D(th + a); g.tube([c + V(0, -.034, 0), c + d * r * l * .85 + V(0, -.026, 0)], .0055, .002, cut=True)
    for a, l in ((26, .74), (-26, .74), (82, .62), (-82, .62)): g.ell(c + D(th + a) * r * l + V(0, -.012, 0), (.0085, .034, .0085), .003, cut=True)
def bunch(g, x, z, w, h, r, y=0.):
    """hanging bunch of grapes w by h, berries of radius r standing free of each other"""
    n = int(round(h / (r * 1.75)))
    for j in range(n):
        t = j / max(n - 1, 1); hw = w / 2 * (1 - .62 * t ** 1.3); m = max(1, int(round(2 * hw / (r * 2.0)))); 
        for i in range(m): u = 0 if m == 1 else -1 + 2 * i / (m - 1); g.ell((x + u * (hw - r), y - .020 - .012 * (1 - u * u), z + h / 2 - r - j * (h - 2 * r) / max(n - 1, 1)), r, .0015)
def field(g, w, h):      # worn low ground between the leaves
    g.box((0, .016, 0), (w, .012, h), .004, .004)
def h_leaf(X, Z, c, th, r, h=.034, asp=1., lobes=((0, 1., .52), (62, .90, .46), (-62, .90, .46), (128, .66, .50), (-128, .66, .50))):
    """height of a vine leaf over the field: toothed lobes with blunt tips, pillowed between sunk veins, edge falling sheer to the ground, a drilled eye in every bay between two lobes"""
    x, z = (X - c[0]) / asp, Z - c[1]; ro = np.sqrt(x * x + z * z); a = np.degrees(np.arctan2(z, x)) - th; R = np.full_like(ro, .64 * r); G = np.zeros_like(ro)
    for q, l, w in lobes:
        d = (a - q + 180) % 360 - 180; b = np.radians(d) / w; R = np.maximum(R, r * l * np.clip(1 - .55 * np.abs(b) ** 2.2, 0, 1)); s = np.abs(ro * np.sin(np.radians(d))); on = (np.abs(d) < 60) & (ro < r * l * .86); G = np.where(on, np.maximum(G, np.exp(-(s / .0032) ** 2)), G)
    R = R * (1 + .045 * np.sin(np.radians(a) * 21)); u = ro / R; H = h * (1 - .30 * u ** 2) + .006 * np.sin(np.clip(u, 0, 1) * PI) - .0075 * G * (1 - .5 * u); H = np.where(u < 1, H, -.02)
    q = sorted(l[0] for l in lobes)
    for k in range(len(q) - 1): m = math.radians((q[k] + q[k + 1]) / 2 + th); e = r * .50; H = np.where((x - e * math.cos(m)) ** 2 + (z - e * math.sin(m)) ** 2 < .0088 ** 2, -.02, H)
    return H
def h_bunch(X, Z, x, z, nx, nz, r=.0165, h=.024, lean=0.):
    """berries in staggered rows, deep dark gaps between them"""
    H = np.full(np.broadcast(X, Z).shape, -.02)
    for j in range(nz):
        m = nx - (j % 2) - (1 if j == nz - 1 else 0)
        for i in range(m): cx = x + (i - (m - 1) / 2) * r * 2.05 + lean * (j - nz / 2) * r; cz = z + ((nz - 1) / 2 - j) * r * 1.85; d2 = (X - cx) ** 2 + (Z - cz) ** 2; H = np.maximum(H, np.where(d2 < r * r, h + np.sqrt(np.maximum(r * r - d2, 0)) - r * .35, -.02))
    return H
def h_stem(X, Z, pts, r, h=.026):
    H = np.full(np.broadcast(X, Z).shape, -.02); c = spline(A([(p[0], 0, p[1]) for p in pts], float), 4)
    for a, b in zip(c[:-1], c[1:]): dx, dz = b[0] - a[0], b[2] - a[2]; L = max(dx * dx + dz * dz, 1e-9); q = np.clip(((X - a[0]) * dx + (Z - a[2]) * dz) / L, 0, 1); d2 = (X - a[0] - q * dx) ** 2 + (Z - a[2] - q * dz) ** 2; H = np.maximum(H, np.where(d2 < r * r, h - r + np.sqrt(np.maximum(r * r - d2, 0)), -.02))
    return H
def h_curl(X, Z, c, r, s, a0=0.): return h_stem(X, Z, [(c[0] + s * r * (1 - .75 * q) * math.cos(a0 + 5.6 * q), c[1] + r * (1 - .75 * q) * math.sin(a0 + 5.6 * q)) for q in np.linspace(0, 1, 7)], .0085, .026)
def relief(w, h, fn, name, tri):
    """a slab whose face stands fn(x, z) in front of the plane y = 0"""
    g = Grid((-w - .012, -.064, -h - .012), (w + .012, .030, h + .012), .0030); field(g, w, h)
    def D(P): X, Z = P[0], P[2]; H = np.minimum(fn(X, Z), .055); return np.maximum(np.maximum((-H - P[1]) * .45, P[1] - .01), np.maximum(np.abs(X) - w, np.abs(Z) - h))
    g.apply(A([-w, -.060, -h]), A([w, .01, h]), .0, D); return [[o] for o in g.mesh(name, mat("LIMESTONE"), tri)]
def vines():
    """one repeat of the great door's jamb, .69 long: two flat bunches side by side with a stem between, crossing shoots above them, broad leaves that fill the width above and below, curls at the edges; origin in the middle"""
    def fn(X, Z):
        S = np.abs(X); H = np.maximum(h_bunch(S, Z, .084, .0, 4, 4), h_stem(X, Z, [(0, .10), (.004, .03), (-.003, -.06)], .015)); H = np.maximum(H, h_stem(S, Z, [(.0, .070), (.045, .105), (.105, .150)], .0095)); H = np.maximum(H, h_stem(S, Z, [(.012, .055), (.05, .075), (.13, .098)], .0075, .022))
        H = np.maximum(H, h_leaf(X, Z, (0, -.165), -90, .150, .036, 1.02)); H = np.maximum(H, h_leaf(X, Z, (0, .235), -90, .150, .036, 1.04)); H = np.maximum(H, h_curl(S, Z, (.118, -.262), .030, 1, .6)); H = np.maximum(H, h_leaf(S, Z, (.100, -.318), -60, .062, .028)); H = np.maximum(H, h_leaf(S, Z, (.122, .118), 20, .040, .026)); H = np.maximum(H, h_leaf(S, Z, (.108, .272), 50, .072, .026)); H = np.maximum(H, h_leaf(S, Z, (.116, -.098), 160, .052, .024)); H = np.maximum(H, h_stem(S, Z, [(.02, .335), (.07, .335), (.14, .32)], .008)); return np.maximum(H, h_leaf(X, Z, (0, -.325), 90, .055, .030))
    return relief(.15, .345, fn, "vn", [11000, 2200, 260])
def vineh():
    """one repeat of the lintel over the great door, .68 long: a bunch in two halves in the middle, a broad leaf to either side, low leaves and a boss at the ends"""
    def fn(X, Z):
        S = np.abs(X); H = np.maximum(h_bunch(X, Z, .0, -.068, 4, 4), h_bunch(X, Z, .004, .058, 3, 4)); H = np.maximum(H, h_stem(X, Z, [(-.055, -.002), (0, .006), (.055, -.002)], .012, .030)); H = np.maximum(H, h_leaf(S, Z, (.172, .030), 0, .125, .036, .94)); H = np.maximum(H, h_leaf(S, Z, (.120, -.088), 200, .062, .028))
        H = np.maximum(H, h_leaf(S, Z, (.250, -.092), -30, .066, .030)); H = np.maximum(H, h_stem(S, Z, [(.05, .105), (.15, .118), (.34, .105)], .009)); H = np.maximum(H, h_curl(S, Z, (.310, .060), .030, 1, 2.)); H = np.maximum(H, h_leaf(X, Z, (.34, -.05), 90, .085, .030)); H = np.maximum(H, h_leaf(S, Z, (.078, .070), 100, .058, .024)); return np.maximum(H, h_leaf(X, Z, (-.34, -.05), 90, .085, .030))
    return relief(.34, .135, fn, "vh", [11000, 2200, 260])
def long_scroll(lod):
    """console beside the great door, 1.78 high and .28 wide: a shaft with rows of scales between beaded edges bending outward to a block under the cornice, a roll under it, and a leaf hanging from the roll with its tip curled up; origin at the wall under the foot"""
    b = LS(Build()); q0 = lod == 0; n = (16, 8, 4)[lod]; t = np.linspace(0, 1, n + 1); Y = lambda q: -.115 - .165 * smooth(q) ** 1.6; Z0, Z1 = .63, 1.52; z = Z0 + (Z1 - Z0) * t; H = lambda q: .116 + .022 * q; y, h = Y(t), H(t)
    us = (-1, -.80, -.74, .74, .80, 1) if lod < 2 else (-1, 1); yo = (0, 0, .016, .016, 0, 0) if lod < 2 else (0, 0); b.grid(A([[(u * hh, yy + o, zz) for u, o in zip(us, yo)] for yy, zz, hh in zip(y, z, h)]).transpose(1, 0, 2))
    for s in (-1, 1): b.grid(np.stack([A([(s * hh, .02, zz) for zz, hh in zip(z, h)]), A([(s * hh, yy, zz) for yy, zz, hh in zip(y, z, h)])], 1), flip=s < 0)
    if q0:
        for i in range(12):
            q = (i + .5) / 12; [b.ball((u, Y(q) + .010, Z0 + .01 + .87 * q), (.030, .014, .036), 6, 4) for u in ((-.058, 0, .058) if i % 2 else (-.03, .03))]
        for i in range(22): q = (i + .5) / 22; [b.ball((s * H(q) * .9, Y(q) - .001, Z0 + .01 + .87 * q), .010, 5, 3) for s in (-1, 1)]
    b.rect([(0, 1.50), (.012, 1.505), (.012, 1.53), (-.006, 1.54), (-.006, 1.62), (.004, 1.635), (.022, 1.665), (.034, 1.70), (.036, 1.735), (.044, 1.74), (.044, 1.78)] if lod < 2 else [(0, 1.50), (0, 1.63), (.04, 1.72), (.04, 1.78)], .142, .15, (0, -.135, 0)); S = (18, 10, 6)[lod]
    zc, r, yc, hw = .565, .075, -.105, .150; R = [(math.cos(q), math.sin(q)) for q in np.linspace(0, 2 * PI, S, endpoint=False)]; Lf = A([(-hw, yc + r * p, zc + r * q) for p, q in R]); Rt = A([(hw, yc + r * p, zc + r * q) for p, q in R]); b.grid(np.stack([Lf, Rt], 1), cu=True); b.ngon(Lf, flip=True); b.ngon(Rt)
    if q0:
        [b.tube([(x, yc + r * 1.04 * p, zc + r * 1.04 * q) for p, q in R], .010, 5, caps=False) for x in (-.05, .05)]
        for s in (-1, 1): b.tube([(s * (hw + .004), yc + (.058 - .0042 * k) * math.cos(k * .62), zc + (.058 - .0042 * k) * math.sin(k * .62)) for k in range(13)], .007, 5)      # the volute seen from the side
    b.tube([(0, -.05, .53), (0, -.092, .43), (0, -.096, .28), (0, -.075, .15), (0, -.062, .09)], (.112, .104, .088, .060, .050), (10, 6, 4)[lod], ell=.62)
    b.ball((0, -.075, .060), (.062, .050, .058), (12, 6, 4)[lod], (8, 4, 3)[lod])
    if q0:
        [b.tube([(s * x, -.105, .50), (s * x * 1.08, -.150, .40), (s * x * .85, -.152, .26), (s * x * .5, -.128, .13)], (.020, .026, .022, .012), 6) for s in (-1, 1) for x in (.034, .088)]; b.tube([(0, -.115, .50), (0, -.162, .38), (0, -.160, .24), (0, -.132, .12)], (.014, .018, .015, .010), 6)
        [b.ball((s * .036, -.108, .052), (.022, .020, .030), 6, 4) for s in (-1, 1)]; b.ball((0, -.118, .052), (.016, .016, .032), 6, 4)
    return b.obj("lcon", 42)
def drops():
    """a metre of the fruit hanging on the mullions of the great windows: two bunches, pears and grapes over leaves, tied to a cord; origin in the middle, on the face"""
    g = Grid((-.17, -.13, -.545), (.17, .03, .545), .0055); rs = np.random.RandomState(4); g.tube([(0, -.012, -.54), (0, -.012, .54)], .012, .004)
    for q, z0 in enumerate((-.27, .27)):
        for s in (-1, 1):
            for a, l in ((35, .13), (-20, .14), (-60, .15), (75, .12)): d = V(s * math.cos(math.radians(a)), 0, math.sin(math.radians(a))); c = V(0, -.02, z0 + .02); g.tube([c, c + d * l * .6 + V(0, -.018, 0), c + d * l], (.018, .034, .008), .006, flat=((-d[2], 0, d[0]), 1.2), sp=2)
        F = ((0, .115, .034), (-.045, .085, .036), (.045, .08, .038), (0, .045, .045), (-.062, .03, .040), (.064, .022, .040), (-.026, -.02, .044), (.032, -.03, .042), (-.055, -.055, .032), (.004, -.075, .038), (.05, -.085, .028), (-.022, -.115, .030), (.018, -.145, .024))
        for x, z, r in F: g.ell((x if q else -x, -.035 - .5 * (.064 - abs(x)), z0 + z + rs.uniform(-.008, .008)), (r, r, r * rs.uniform(.95, 1.25)), .004)
        g.tube([(0, -.02, z0 + .15), (0, -.03, z0 + .175), (0, -.02, z0 + .20)], (.022, .03, .018), .006); g.tube([(0, -.02, z0 - .16), (0, -.026, z0 - .19), (0, -.015, z0 - .23)], (.018, .024, .010), .006)
    return [[o] for o in g.mesh("dr", mat("LIMESTONE"), [3400, 760, 130])]
def palms():
    """head of the same cord: ribbon with two rolls and a shell-shaped leaf, .56 high; origin in the middle, on the face"""
    g = Grid((-.18, -.11, -.29), (.18, .03, .29), .0055)
    for s in (-1, 1): t = np.linspace(0, 1, 10); a = 1.2 - 5.2 * t; r = .060 * (1 - .6 * t); g.tube([(s * (.085 + rr * math.cos(q)), -.03, .19 + rr * math.sin(q)) for q, rr in zip(a, r)], .018, .006); g.tube([(0, -.03, .12), (s * .07, -.045, .05), (s * .12, -.03, -.05), (s * .10, -.03, -.13)], (.025, .030, .024, .014), .008, sp=3)
    g.box((0, -.02, .235), (.15, .03, .022), .008, .006)
    for a in np.linspace(-62, 62, 7): d = V(math.sin(math.radians(a)), 0, -math.cos(math.radians(a))); g.tube([(0, -.03, .10), V(0, -.052, .10) + d * .13, V(0, -.03, .10) + d * .23], (.014, .025, .010), .004, sp=2)
    g.ell((0, -.05, .11), (.035, .028, .035), .008); g.ell((0, -.03, -.20), (.028, .026, .04), .006); g.tube([(0, -.015, -.29), (0, -.015, -.18)], .012, .004); return [[o] for o in g.mesh("pl", mat("LIMESTONE"), [2200, 520, 90])]
def scrollwork(g, r0, r1, n, y, ends=.0, leaf=1.):
    """vine scrolls round a half circle between the radii r0 and r1: n rolls each side of the crown, every one round a flower"""
    rm = (r0 + r1) / 2; w = (r1 - r0) / 2; P = lambda th, d: V((rm + d) * math.cos(th), 0, (rm + d) * math.sin(th)); L = (PI / 2 - ends) / n
    for s in (-1, 1):
        for i in range(n):
            tc = PI / 2 - s * L * (i + .5); up = 1 if i % 2 else -1; c = P(tc, 0); tg = V(-math.sin(tc), 0, math.cos(tc)); no = V(math.cos(tc), 0, math.sin(tc)); t = np.linspace(0, 1, 13); a = -PI * .75 + t * 2 * PI * 1.15; r = w * (.92 - .50 * t)
            g.tube([c + V(0, y - .012, 0) + (tg * math.cos(q) * s + no * math.sin(q) * up) * rr for q, rr in zip(a, r)], np.linspace(.020, .013, 13) * (w / .16), .006)
            for q in range(5): a = 2 * PI * q / 5; g.ell(c + V(0, y - .018, 0) + (tg * math.cos(a) + no * math.sin(a)) * w * .22, (w * .15, .016, w * .15), .004)
            g.ell(c + V(0, y - .03, 0), w * .10, .003)
            for e, u in ((-1, .8), (1, .8), (1, -.8), (-1, -.8)): q = c + tg * e * w * .95 + no * u * w; g.tube([q + V(0, y, 0), q + V(0, y - .02, 0) - tg * e * w * .30 - no * u * w * .10], (w * .10, w * .16 * leaf), .005, flat=(no, 1.3))
def winarch():
    """carved arch in the head of the great windows, 1.27 to 1.62 from the centre; origin at the centre, face at y = 0"""
    g = Grid((-1.64, -.075, -.03), (1.64, .02, 1.64), .0078); scrollwork(g, 1.30, 1.57, 5, 0); o = g.mesh("wa", mat("LIMESTONE"), [9000, 2400, 420]); r = []
    for l in range(3):
        b = LS(Build()); S = (40, 20, 10)[l]; an = np.linspace(0, PI, S + 1); pr = [(1.27, .27), (1.27, -.03), (1.28, -.04), (1.30, -.04), (1.305, 0), (1.565, 0), (1.57, -.04), (1.60, -.045), (1.62, -.03), (1.62, .27)]; b.grid(A([[(q * math.cos(a), y, q * math.sin(a)) for q, y in pr] for a in an]), flip=True); r.append([b.obj("wb", 35), o[l]])
    return r
def hoods():
    """stone hood of a side door: archivolt with vine scrolls round a smooth tympanum, on two corniced imposts over brackets with a leaf; origin at the springing"""
    g = Grid((-1.06, -.22, -.01), (1.06, -.05, 1.08), .0066); scrollwork(g, .80, .965, 7, -.125, .02); o = g.mesh("hd", mat("LIMESTONE"), [6500, 1700, 300]); r = []
    for l in range(3):
        b = LS(Build()); S = (32, 16, 8)[l]; an = np.linspace(0, PI, S + 1); pr = [(.71, .05), (.71, -.07), (.725, -.085), (.75, -.085), (.77, -.11), (.795, -.135), (.80, -.12), (.97, -.12), (.975, -.15), (1.0, -.165), (1.035, -.165), (1.045, -.15), (1.045, .02)]; b.grid(A([[(q * math.cos(a), y, q * math.sin(a)) for q, y in pr] for a in an]), flip=True); b.ngon([(.73 * math.cos(a), -.02, .73 * math.sin(a)) for a in an] , flip=False)
        for s in (-1, 1):
            x = s * .885; b.rect([(0, -.20), (.01, -.19), (.012, -.15), (.035, -.11), (.05, -.09), (.055, -.05), (.075, -.035), (.075, 0)] if l < 2 else [(0, -.20), (.05, -.09), (.075, 0)], .155, .135, (x, -.115, 0)); b.box((x - .15, -.235, -.24), (x + .15, .02, -.20)); n = (12, 7, 4)[l]; R = [(math.cos(q), math.sin(q)) for q in np.linspace(0, 2 * PI, n, endpoint=False)]
            for zc, rr, yc, h in ((-.315, .072, -.155, .125), (-.44, .040, -.075, .105)): Lf = A([(x - h, yc + rr * p, zc + rr * q) for p, q in R]); Rt = A([(x + h, yc + rr * p, zc + rr * q) for p, q in R]); b.grid(np.stack([Lf, Rt], 1), cu=True); b.ngon(Lf, flip=True); b.ngon(Rt)
            b.box((x - .11, -.13, -.46), (x + .11, .02, -.24), "t"); l == 0 and [b.tube([(x + e, -.20, -.26), (x + e * 1.2, -.235, -.32), (x + e * .7, -.13, -.44)], (.02, .028, .012), 5) for e in (-.06, 0, .06)]
        r.append([b.obj("hb", 35), o[l]])
    return r
def dolphins():
    """head of the marble memorial: laurel ring between two dolphins with curled tails; 1.96 wide, .60 high, origin in the middle of the foot, on the wall"""
    g = Grid((-1.0, -.15, -.01), (1.0, .03, .64), .0066); g.local(np.eye(3), (0, 0, 0)); c = V(0, -.055, .30); a = np.linspace(0, 2 * PI, 25); g.tube([c + V(.175 * math.cos(q), 0, .180 * math.sin(q)) for q in a], .052, .006)
    for i in range(22):
        q = 2 * PI * i / 22; d = V(math.cos(q), 0, math.sin(q)); t = V(-math.sin(q), 0, math.cos(q)) * (1 if math.cos(q) > 0 else -1); p = c + V(.165 * d[0], -.045, .175 * d[2])
        for e in (-1, 1): g.tube([p, p + t * .045 + d * e * .035], (.016, .008), .003)
    for s in (-1, 1):
        g.tube([(s * .93, -.045, .10), (s * .885, -.055, .045), (s * .81, -.065, .06), (s * .70, -.080, .115), (s * .58, -.090, .12), (s * .46, -.095, .17), (s * .42, -.095, .28), (s * .49, -.085, .37), (s * .58, -.075, .38), (s * .62, -.065, .31), (s * .56, -.060, .26)], (.034, .040, .052, .080, .098, .098, .086, .070, .055, .042, .026), .016, sp=4)
        g.ell((s * .93, -.05, .13), (.042, .035, .040), .012); g.ell((s * .29, -.075, .14), (.10, .06, .075), .02); g.tube([(s * .38, -.08, .10), (s * .28, -.085, .07), (s * .20, -.08, .06)], (.05, .042, .026), .012)
        for x, z, dx, dz in ((.40, .36, -.07, .16), (.47, .43, .02, .14), (.56, .43, .09, .10), (.33, .22, -.05, .12), (.66, .19, .07, .10), (.75, .13, .06, .09)): g.tube([(s * x, -.075, z), (s * (x + dx * .6), -.08, z + dz * .6), (s * (x + dx), -.045, z + dz)], (.036, .032, .012), .010)
        for q in range(6): a = -2.2 + .55 * q; g.tube([(s * (.55 + .10 * math.cos(a)), -.150, .25 + .13 * math.sin(a)), (s * (.55 + .19 * math.cos(a)), -.120, .25 + .21 * math.sin(a))], .008, .004, cut=True)
        g.tube([(s * .20, -.03, .02), (s * .45, -.035, .02), (s * .80, -.03, .02)], (.035, .032, .026), .01)
    return [[o] for o in g.mesh("dl", mat("MARBLE"), [5200, 1300, 220])]
def IR(): return Build().mat(mat("IRON", (138, 141, 150)))
def spiral(b, c, r, a0, turns, w, k, dirn=1, ax=((1, 0, 0), (0, 0, 1)), n=12):
    t = np.linspace(0, 1, n); u, v = V(*ax[0]), V(*ax[1]); b.tube([V(*c) + (u * math.cos(a0 + dirn * 2 * PI * turns * q) + v * math.sin(a0 + dirn * 2 * PI * turns * q)) * r * (1 - .82 * q) for q in t], w, k)
def gatepost(lod):
    """openwork iron pier of the chapel's gates on its block of exposed-pebble concrete: block .62 wide and .62 high, square cage with four spears under pointed arches and scrolls, tapering upper cage of knots, 3.0 m to the springing"""
    b = Build().mat(mat("GRANITE", (116, 108, 90))); b.box((-.31, -.31, -.3), (.31, .31, .60), "td"); b.rect([(0, .60), (-.02, .62)], .31, .31); b.mat(mat("IRON", (138, 141, 150))); z0 = .62; k = (5, 4, 3)[lod]; q0 = lod == 0; W = .148
    for sx in (-1, 1):
        for sy in (-1, 1): b.box((sx * W - .021, sy * W - .021, z0), (sx * W + .021, sy * W + .021, z0 + 1.40), "d"); b.rect([(0, 1.40), (.012, 1.41), (.012, 1.43), (-.004, 1.45)] if lod < 2 else [(0, 1.40), (-.01, 1.45)], .02, .02, (sx * W, sy * W, z0)); T = .098; b.tube([(sx * .118, sy * .118, z0 + 1.34), (sx * T, sy * T, z0 + 1.80), (sx * .074, sy * .074, z0 + 2.34)], (.024, .022, .019), 4)
    for z, h, w in ((.05, .022, W), (.21, .018, W), (.80, .026, W + .008), (.98, .016, W), (1.17, .016, W), (1.33, .022, W + .012), (1.80, .032, .118), (2.33, .013, .082)): b.box((-w - .018, -w - .018, z0 + z), (w + .018, w + .018, z0 + z + h)) if (lod == 2 or w < .13) else [b.box(l, m) for l, m in (((-w, -w - .016, z0 + z), (w, -w + .016, z0 + z + h)), ((-w, w - .016, z0 + z), (w, w + .016, z0 + z + h)), ((-w - .016, -w, z0 + z), (-w + .016, w, z0 + z + h)), ((w - .016, -w, z0 + z), (w + .016, w, z0 + z + h)))]
    if lod == 2:
        for s in (-1, 1): b.box((-.06, s * W - .006, z0 + .2), (-.03, s * W + .006, z0 + 1.0)); b.box((.03, s * W - .006, z0 + .2), (.06, s * W + .006, z0 + 1.0)); b.box((s * W - .006, -.05, z0 + .2), (s * W + .006, -.02, z0 + 1.0)); b.box((s * W - .006, .02, z0 + .2), (s * W + .006, .05, z0 + 1.0))
        b.box((-.05, -.05, z0 + 1.35), (.05, .05, z0 + 2.3)); return b.obj("gp", 35)
    for f in range(4):
        b.at(rot((0, 0, 1), 90 * f)); y = -W; X = (-.092, -.031, .031, .092)
        for x in X[1:3] if lod else X: b.tube([(x * .72, y, z0 + .22), (x * .72, y, z0 + .74)], .013, k); q0 and b.ball((x * .72, y, z0 + .75), (.016, .016, .018), 6, 4)
        for x in (-.066, 0, .066):      # pointed tracery
            b.tube([(x - .066, y, z0 + .78), (x - .050, y, z0 + .88), (x, y, z0 + .98)], .011, k); b.tube([(x + .066, y, z0 + .78), (x + .050, y, z0 + .88), (x, y, z0 + .98)], .011, k)
        for s in (-1, 1): b.tube([(s * .13, y, z0 + .99), (-s * .13, y, z0 + 1.17)], .011, k); q0 and [spiral(b, (s * .093, y - .004, z0 + z), .033, a, 1.1, .010, 4, d * s, n=10) for z, a, d in ((.27, -1.6, 1), (.45, 1.6, -1), (.64, -1.6, 1))]; q0 and b.tube([(s * .126, y, z0 + .29), (s * .112, y, z0 + .37), (s * .126, y, z0 + .44), (s * .112, y, z0 + .55), (s * .126, y, z0 + .62)], .010, 4)
        for x in (-.08, 0, .08): spiral(b, (x, y, z0 + 1.255), 0.036, 0, 1.0 if lod else 1.5, .011, k if lod else 4, n=6 if lod else 10); q0 and spiral(b, (x, y, z0 + .13), .034, PI, 1.3, .011, 4, n=9)
        n = 5 if q0 else 3      # knots of the upper cage: linked circles between crossing bars
        for i in range(n):
            t = (i + .5) / n; z = z0 + 1.38 + .90 * t; w = .112 - .040 * t; q0 and b.tube([(w * .62 * math.cos(a), -w - .004, z + .075 * math.sin(a)) for a in np.linspace(0, 2 * PI, 11)], .011, 4, caps=False); b.tube([(-w * .9, -w, z - .45 / n), (w * .9, -w, z + .45 / n)], .010, 4); b.tube([(w * .9, -w, z - .45 / n), (-w * .9, -w, z + .45 / n)], .010, 4)
    b.xf = None; return b.obj("gp", 35)
OUTER = [(1.500, 2.90), (1.495, 3.10), (1.472, 3.22), (1.412, 3.33), (1.31, 3.43), (1.15, 3.525), (.90, 3.60), (.50, 3.655), (0, 3.685)]      # the two bars of the arch, triangulated from
INNER = [(1.345, 2.90), (1.340, 3.08), (1.312, 3.18), (1.24, 3.28), (1.10, 3.375), (.85, 3.475), (.50, 3.562), (.25, 3.602), (0, 3.618)]      # feb21 886 and tour 864: .15 apart on the piers, .07 at the crown
def along(q, n):
    """a smooth line through the points q, cut into n equal lengths"""
    r = A([(x, 0, z) for x, z in q]); r = A(spline([tuple(v) for v in r], 8)); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(r, axis=0), axis=1))]; t = np.linspace(0, d[-1], n); return np.stack([np.interp(t, d, r[:, k]) for k in range(3)], 1)
def gatearch(lod):
    """overthrow of the gate: one flat arch of two bars in the plane of the gate, a running band of C-scrolls between them, each springing from one bar and curling up against the other; a knot of four curls at the crown between
    two flaring stays; on top two large scrolls that rise from a curl on the bar and turn down and in; two spears either side fill the gap to the hinges. Origin on the ground midway between the piers (feb21 884 to 890, tour 858 to 864)"""
    b = IR(); k = (6, 4, 3)[lod]; N = (34, 16, 7)[lod]; m = (18, 9, 5)[lod]
    for s in (-1, 1):
        F = V(s, 1, 1); O, I = along(OUTER, 161), along(INNER, 161); pick = np.linspace(0, 160, N).astype(int); b.tube([tuple(q * F) for q in O[pick]], .0205, k); b.tube([tuple(q * F) for q in I[pick]], .0190, k)
        def at(t, u): i = min(160, max(0, int(round(t * 160)))); return (O[i] * (1 + u) + I[i] * (1 - u)) / 2      # u = 1 on the outer bar, -1 on the inner one
        def curl(c, r, a0, turns, w, dirn, stem=()):      # a bar that comes along the points of stem and rolls up round c
            t = np.linspace(0, 1, m); q = [V(c[0] + r * (1 - .80 * g ** .85) * math.cos(a0 + dirn * 2 * PI * turns * g), 0, c[2] + r * (1 - .80 * g ** .85) * math.sin(a0 + dirn * 2 * PI * turns * g)) for g in t]
            pts = [V(*p) for p in stem]; pts = [V(*p) for p in spline([tuple(p) for p in pts + q[:1]], (5, 3, 2)[lod])][:-1] if pts else []; b.tube([tuple(p * F) for p in pts + q], np.r_[np.full(len(pts), w), np.linspace(w, w * .85, m)], 4 if lod else 5)
            if lod == 0: b.ball(tuple(q[-1] * F), (w * 1.9, w * 1.5, w * 1.9), 6, 4)
        if lod < 2:
            n = 9
            for i in range(n):      # the running band, from the pier to the knot
                t0, t1 = .055 + .80 * i / n, .055 + .80 * (i + 1) / n; u = -1 if i % 2 else 1; tc = t0 + (t1 - t0) * .70; c = at(tc, -u * .22); w = np.linalg.norm(at(tc, 1) - at(tc, -1)); r = w * .33; fw = at(tc + .02, 0) - at(tc - .02, 0); no = at(tc, 1) - at(tc, -1)
                a = math.atan2(no[2] * u, no[0] * u); cr = fw[0] * no[2] - fw[2] * no[0]; d = -u if cr > 0 else u      # it arrives over the back of the curl and rolls on towards the other bar
                curl(c, r, a, 1.35, .0105, d, [at(t0 - .012, u * .94), at(t0 + (tc - t0) * .45, u * .72)])
            for z in (3.02, 3.13): curl((1.375 + (.004 if z > 3.1 else 0), 0, z - .06), .026, 0, 1.2, .009, 1); curl((1.462, 0, z - .06), .026, PI, 1.2, .009, -1)
            b.tube([(s * 1.335, 0, 2.965), (s * 1.505, 0, 2.965)], .012, 4)
            for zc, sg in ((3.752, 1), (3.548, -1)): curl((.053, 0, zc), .046, -sg * PI / 2 + .3, 1.35, .013, sg, [(.40, 0, 3.645 - .004 * sg), (.20, 0, zc - sg * .052)])      # four curls of the knot
            for sg in (1, -1): b.tube([(0, 0, 3.652 + sg * .012), (s * .24, 0, 3.652 + sg * .020), (s * .47, 0, 3.63 + sg * .034)], .010, 4)
            curl((.245, 0, 3.530), .036, PI / 2, 1.25, .010, 1, [(.06, 0, 3.60), (.16, 0, 3.572)]); curl((.47, 0, 3.718), .028, -PI / 2, 1.1, .010, 1); b.lathe([(.030, 3.600), (.048, 3.622), (.048, 3.680), (.030, 3.702)], k + 2, (s * .03, 0, 0))
        curl((.845, 0, 3.708), .060, -PI / 2 - .5, 1.40, .0150, -1, [(.66, 0, 3.680), (.735, 0, 3.655)] if lod < 2 else [(.70, 0, 3.66)])      # curl at the foot of the crest scroll
        curl((.372, 0, 3.800), .108, -PI / 2, 1.45, .0150, -1, [(.70, 0, 3.668), (.60, 0, 3.780), (.48, 0, 3.915), (.365, 0, 3.975), (.250, 0, 3.965), (.180, 0, 3.890), (.185, 0, 3.780), (.265, 0, 3.700)])
        if lod < 2: curl((.215, 0, 4.075), .046, -PI / 2, 1.35, .0125, 1, [(.42, 0, 3.965), (.32, 0, 4.005)]); b.tube([(s * .245, 0, 4.022), (s * .185, 0, 3.985), (s * .165, 0, 3.90)], .012, 4); b.tube([(s * .30, 0, 4.005), (s * .215, 0, 3.96)], .010, 4); curl((.158, 0, 3.985), .024, 0, 1.0, .010, 1)
        # the fixed piece between pier and hinge: a rail and two pointed bars, on the side the leaves are hung (y = -.45)
        e0, e1 = V(s * 1.285, -.16, 0), V(s * 1.085, -.44, 0)
        for z in (.18, 1.66): b.tube([e0 + V(0, 0, z), e1 + V(0, 0, z)], .015, 4)
        for g, h in ((.36, 1.90), (.70, 1.85)): q = e0 * (1 - g) + e1 * g; b.tube([q + V(0, 0, .09), q + V(0, 0, h - .13), q + V(0, 0, h)], (.0115, .0115, .002), 4)
    if lod < 2:      # the one dark plate, on the west leaf as it stands open
        f = lambda t, z: (-1.35 + .289 * t + .026, .54 - .957 * t + .008, z); Q = A([[f(t, z) for z in (1.27, 1.415)] for t in (.33, .60)]); b.grid(Q); b.grid(Q - V(.007, .002, 0), flip=True)
    return b.obj("ga", 40)
def gateleaf(lod):
    """one leaf, 1.02 wide: x = 0 is its free edge, the highest, x = 1.02 the hinge. Spear bars between two stiles, a top rail that falls in an arc to the latch rail at the hinge, a brace sweeping from the free edge down to the foot of the hinge (feb21 884 to 890 shut, tour 858 to 864 open)"""
    b = IR(); k = (6, 4, 3)[lod]; L = 1.02; top = lambda x: 1.60 + .29 * math.sqrt(max(0, 1 - (x / L) ** 2)); br = lambda x: .06 + 1.47 * (1 - (x / L) ** .62)
    b.box((-.022, -.022, .02), (.022, .022, 1.915)); b.box((L - .019, -.019, .05), (L + .019, .019, 1.61))
    for z in (.075, 1.59): b.box((0, -.013, z - .019), (L, .013, z + .019))
    b.tube([(L * math.sin(a), 0, 1.60 + .29 * math.cos(a)) for a in np.linspace(.03, PI / 2, (13, 8, 4)[lod])], .017, k); b.tube([(x, -.004, br(x)) for x in np.linspace(.004, L - .01, (12, 7, 4)[lod])], .019, k)
    for i in range(1, 10):
        x = L * i / 10 if i < 10 else L; t = top(x) + .07; b.tube([(x, 0, .07), (x, 0, t)], .0125, k)
        if lod < 2: b.lathe([(.012, t - .035), (.023, t - .025), (.023, t - .010), (.012, t), (.018, t + .025), (.013, t + .05), (0, t + .09)], k, (x, 0, 0))
    if lod == 0: b.tube([(-.05, -.03, 1.545), (.30, -.03, 1.545)], .017, 7); b.ball((.30, -.03, 1.545), (.024,) * 3, 7, 4); [b.box((x - .02, -.034, 1.50), (x + .02, .012, 1.575)) for x in (.03, .20)]
    return b.obj("gl", 40)
def bracket(lod):
    """long fluted bracket of the marble memorials: a shaft that swells out under the shelf, a ball and a drop at its foot; .80 high, .19 wide, origin at the wall under the drop"""
    b = Build().mat(mat("MARBLE")); m = (13, 7, 3)[lod]; n = (10, 6, 3)[lod]; hw = .078; rows = []
    for q in np.linspace(0, 1, n):
        z = .27 + .53 * q; y = .075 + .115 * smooth(q) ** 1.5; w = hw * (.86 + .22 * q); rows.append([(u * w, -y + ((.010 * abs(math.sin(u * PI * 1.5))) if lod == 0 else 0), z) for u in np.linspace(-1, 1, m)])
    R = A(rows); b.grid(R.transpose(1, 0, 2), cu=False); [b.grid(np.stack([A([(s * abs(r[0][0]), .02, r[0][2]) for r in rows]), A([(s * abs(r[0][0]), r[0][1], r[0][2]) for r in rows])], 1), flip=s < 0) for s in (1, -1)]
    b.box((-.10, -.215, .775), (.10, .02, .80)); b.ball((0, -.075, .225), (.080, .082, .062), (12, 8, 5)[lod], (7, 5, 3)[lod]); b.lathe([(.050, .18), (.058, .15), (.052, .10), (.030, .045), (.012, .01), (0, 0)], (10, 7, 4)[lod], (0, -.055, 0)); b.box((-.045, -.06, .03), (.045, .02, .24)); return b.obj("bk", 42)
LAST = []
def ship(name, f, dist, n=3, **kw): L = [[f(l)] for l in range(n)] if callable(f) else f; LAST[:] = L[0]; export(name, [], lods=L, dist=dist, collide=False, **kw)
P = {"sp_cap": lambda: ship("sp_cap", caps(), (16, 45, 600), ao=.22, ground=False), "sp_lamp": lambda: ship("sp_lamp", lamp, (12, 40, 700), ao=.25), "sp_console": lambda: ship("sp_console", scroll, (18, 50, 400), ao=.15, ground=False),
     "sp_flower": lambda: ship("sp_flower", flower, (18, 250), 2, ao=0, ground=False), "sp_vine": lambda: ship("sp_vine", vines(), (9, 26, 160), ao=.06, ground=False), "sp_vineh": lambda: ship("sp_vineh", vineh(), (9, 26, 160), ao=.06, ground=False), "sp_longscroll": lambda: ship("sp_longscroll", long_scroll, (16, 50, 400), ao=.15, ground=False), "sp_hood": lambda: ship("sp_hood", hoods(), (18, 55, 500), ao=.15, ground=False),
     "sp_shell": lambda: ship("sp_shell", shell, (30, 80, 600), ao=.2, ground=False), "sp_finial": lambda: ship("sp_finial", finial, (40, 700), 2, ao=.1, ground=False), "sp_drop": lambda: ship("sp_drop", drops(), (14, 45, 400), ao=.08, ground=False), "sp_palm": lambda: ship("sp_palm", palms(), (14, 45, 400), ao=.08, ground=False),
     "sp_winarch": lambda: ship("sp_winarch", winarch(), (18, 60, 600), ao=.1, ground=False), "sp_dolphins": lambda: ship("sp_dolphins", dolphins(), (16, 50, 400), ao=.12, ground=False), "sp_bracket": lambda: ship("sp_bracket", bracket, (16, 45, 400), ao=.18, ground=False), "sp_gatepost": lambda: ship("sp_gatepost", gatepost, (9, 32, 400), ao=0), "sp_gatearch": lambda: ship("sp_gatearch", gatearch, (12, 40, 400), ao=0), "sp_gateleaf": lambda: ship("sp_gateleaf", gateleaf, (10, 35, 400), ao=0)}
if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []; shot = a[a.index("--shot") + 1] if "--shot" in a else None; want = [q for q in a[1:] if not q.startswith("--") and q != shot]
    for n, f in P.items():
        if want and n not in want: continue
        reset(); f()
        if shot:
            o = [q for q in bpy.context.scene.objects if q.type == "MESH"]
            for q in o:
                if q not in LAST: q.location.x = 1e3; q.hide_render = True
            preview(f"{shot}/{n}.png", LAST, res=(620, 560), samples=10)
