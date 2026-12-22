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
        ring = [(math.cos(a), math.sin(a)) for a in np.linspace(0, 2 * PI, S, endpoint=False)]; Lf = A([(-h, yc + r * p, zc + r * q) for p, q in ring]); Rt = A([(h, yc + r * p, zc + r * q) for p, q in ring]); b.grid(np.stack([Lf, Rt], 1), cu=True, flip=True); b.ngon(Lf); b.ngon(Rt, flip=True)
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
def cap_bell(lod):
    """bell of the porch capital: double roll at the neck, a cushion flaring in two rolls to a square, thin moulded abacus; top at z = 0"""
    b = LS(Build()); S = (64, 28, 12)[lod]; an = 2 * PI * np.arange(S) / S + PI / S; b.lathe([(.445, -.60), (.455, -.565), (.485, -.555), (.492, -.535), (.482, -.518), (.468, -.514), (.488, -.505), (.492, -.49), (.482, -.475), (.455, -.47)] if lod == 0 else [(.445, -.60), (.49, -.55), (.49, -.48), (.455, -.47)], (40, 20, 12)[lod])
    sq = 1 / np.maximum(np.abs(np.cos(an)), np.abs(np.sin(an))); rows = []; T = (0, .1, .2, .3, .38, .42, .5, .6, .68, .72, .8, .9, 1.) if lod == 0 else (0, .3, .65, 1.) if lod == 1 else (0, .5, 1.)
    for t in T:
        e = smooth(t) ** 1.15; r = .455 * (1 - e) + .555 * np.minimum(sq, 1.40) * e + (.012 * (abs(math.sin(t * PI * 3)) - .5) if lod == 0 and 0 < t < 1 else 0); rows.append(np.stack([r * np.cos(an), r * np.sin(an), np.full(S, -.47 + .365 * t ** .8)], 1))
    b.grid(np.stack(rows, 1), cu=True); b.rect([(-.03, -.125), (-.005, -.12), (0, -.105), (.0, -.045), (.012, -.035), (.018, -.02), (.018, .0)] if lod < 2 else [(-.03, -.12), (0, -.11), (.018, -.02), (.018, 0)], .577, .577, bottom=True, top=True); return b.obj("bell", 40)
def cherub(g):
    """one face of the capital, looking to -Y: haloed head before the architrave, folded arms, robe drawn in to a rosette on the neck, wings of three rows of feathers, crossed discs at the corners"""
    k = .012; g.ell((0, -.645, .045), (.052, .056, .064), k); g.ell((0, -.695, .035), (.012, .014, .018), .012); g.ell((0, -.672, -.012), (.030, .026, .018), .014)      # head, nose, chin
    for s in (-1, 1):
        for a in np.linspace(.2, 2.3, 6): g.ell((s * .052 * math.sin(a), -.648 - .012 * math.cos(a), .052 + .055 * math.cos(a)), .021, .008)      # curls
        g.ell((s * .02, -.694, .047), (.010, .008, .006), .005, cut=True)
    g.box((0, -.622, .055), (.108, .012, .108), .012, .006); g.box((.10, -.62, .155), (.05, .05, .05), 0, .01, R=rot((0, 1, 0), 45), cut=True); g.box((-.10, -.62, .155), (.05, .05, .05), 0, .01, R=rot((0, 1, 0), 45), cut=True); g.box((.10, -.62, -.045), (.05, .05, .05), 0, .01, R=rot((0, 1, 0), 45), cut=True); g.box((-.10, -.62, -.045), (.05, .05, .05), 0, .01, R=rot((0, 1, 0), 45), cut=True)      # halo
    g.tube([(0, -.615, -.02), (0, -.625, -.09), (0, -.588, -.20), (0, -.535, -.32), (0, -.505, -.42)], (.045, .062, .050, .036, .024), .02, flat=((1, 0, 0), 1.25), sp=3); g.ell((0, -.505, -.455), (.034, .030, .034), .008)
    for q in range(5): a = 2 * PI * q / 5; g.ell((.026 * math.sin(a), -.522, -.455 + .026 * math.cos(a)), .013, .004)
    for s in (-1, 1):
        g.tube([(s * .058, -.62, -.06), (s * .070, -.655, -.13), (s * .012, -.668, -.115)], (.024, .022, .018), .012, sp=2)      # forearms crossed on the breast
        for x in (.012, .030): g.tube([(s * x, -.64, -.16), (s * x * .6, -.565, -.30), (s * x * .4, -.522, -.41)], .006, .004, cut=True, sp=2)      # folds
        g.tube([(s * .05, -.61, -.055), (s * .15, -.622, -.035), (s * .27, -.615, -.058), (s * .37, -.60, -.10)], (.026, .030, .026, .016), .016, sp=3)      # shoulder of the wing
        for r, (n, l0, l1, rad, y) in enumerate(((8, .30, .10, .021, -.565), (7, .20, .075, .021, -.582), (6, .11, .05, .020, -.598))):
            for i in range(n):
                t = (i + .3) / n; a = V(s * (.055 + .32 * t), y - .018 * (1 - t), -.06 - .055 * t * t); L = l0 + (l1 - l0) * t; th = .16 + .85 * t; e = a + V(s * math.sin(th) * L, .10 * L / .3 * (1 - t) * .55, -math.cos(th) * L); m = (a + e) / 2 + V(0, -.012, 0); g.tube([a, m, e], (rad * .8, rad, rad * .55), .004, flat=((s * math.cos(th), 0, math.sin(th)), 1.25), sp=2)
        c = V(s * .47, -.575, -.165); g.tube([c + V(0, .05, 0), c], .062, .01); g.ell(c + V(0, -.062, 0), (.046, .03, .046), .004, cut=True); g.box(c + V(0, -.05, 0), (.046, .012, .010), .003, .004); g.box(c + V(0, -.05, 0), (.010, .012, .046), .003, .004)
        g.tube([(s * .40, -.565, -.20), (s * .33, -.53, -.29), (s * .27, -.505, -.38)], (.010, .014, .008), .006, sp=3); g.ell((s * .335, -.545, -.285), (.030, .016, .020), .006, R=rot((0, 1, 0), s * 50))
def caps():
    g = Grid((-.60, -.74, -.52), (.60, -.44, .19), .0062); cherub(g); w = lambda P: np.clip(1 - np.linalg.norm(P - A([0, -.65, .04]), axis=1) / .2, 0, 1); f = g.mesh("ang", mat("LIMESTONE"), [5200, 1500, 260], weight=w); return [[cap_bell(l)] + turn(grids(f[l])) for l in range(3)] + []
def lamp(lod):
    """bronze candelabrum gone green, 2.70 m high: paws and a spreading square base with rams' heads and a wreathed shield, crouching beasts, a tabernacle
    with a seated figure in each niche, a stack of vases and rings, four branched globes and a larger one above"""
    b = VG(Build()); S = (24, 12, 7)[lod]; D = mat("DARK"); q0 = lod == 0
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
        b.mat(D); b.box((-.09, -.07, h0), (.09, -.06, h1), "tdbrl"); b.mat(mat("VERDIGRIS"))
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
    b.xf = None; b.ball((0, 0, 2.59), .135, *sg); return b.obj("lamp", 42)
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
def vines():
    """one repeat of the great door's jamb, .69 long: two bunches side by side under crossing stems, big leaves above and below; origin in the middle, on the face"""
    g = Grid((-.165, -.075, -.352), (.165, .03, .352), .0043); field(g, .15, .36)
    for s in (-1, 1):
        bunch(g, s * .078, -.012, .125, .16, .0175); g.tube([(-s * .03, -.012, .165), (s * .012, -.026, .115), (s * .078, -.018, .075)], (.009, .011, .009), .003, sp=3)
        vleaf(g, (s * .072, .205), 90 - s * 62, .122); vleaf(g, (s * .070, -.190), -90 + s * 48, .115); t = np.linspace(0, 1, 8); a = .6 + 4.6 * t; g.tube([(s * (.055 + .036 * (1 - .5 * q) * math.cos(e)), -.016, .312 + .030 * (1 - .5 * q) * math.sin(e)) for q, e in zip(t, a)], .0095, .003)
        g.tube([(0, -.012, -.352), (s * .03, -.022, -.315), (s * .10, -.012, -.29)], (.011, .011, .007), .004, sp=3)
    vleaf(g, (0, -.285), -90, .085, .004); g.tube([(0, -.010, .10), (0, -.018, .20), (0, -.010, .352)], .010, .005, sp=2); g.ell((0, -.02, -.115), (.024, .018, .032), .004)
    return [[o] for o in g.mesh("vn", mat("LIMESTONE"), [5200, 1300, 220])]
def vineh():
    """one repeat of the lintel over the great door, .68 long: a bunch in the middle, leaves to both sides, curls low down at the ends"""
    g = Grid((-.352, -.075, -.155), (.352, .03, .155), .0043); field(g, .36, .135); bunch(g, -.032, -.04, .11, .17, .0185); bunch(g, .045, -.03, .11, .19, .0185, -.004)
    for s in (-1, 1): vleaf(g, (s * .165, .035), 90 - s * 74, .125); vleaf(g, (s * .19, -.062), -90 + s * 80, .100, .003); g.tube([(0, -.012, .12), (s * .10, -.022, .125), (s * .345, -.012, .10)], (.010, .012, .009), .004, sp=3); g.tube([(s * .34, -.015, .02), (s * .29, -.022, .0), (s * .31, -.018, -.045), (s * .345, -.015, -.03)], .011, .003, sp=3); g.ell((s * .325, -.014, -.095), (.024, .016, .022), .003); g.ell((s * .275, -.012, -.11), (.016, .014, .016), .003)
    g.tube([(0, -.012, .125), (.004, -.03, .085), (0, -.022, .05)], (.018, .016, .010), .004, sp=2); return [[o] for o in g.mesh("vh", mat("LIMESTONE"), [5000, 1250, 210])]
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
    zc, r, yc, hw = .565, .075, -.105, .150; R = [(math.cos(q), math.sin(q)) for q in np.linspace(0, 2 * PI, S, endpoint=False)]; Lf = A([(-hw, yc + r * p, zc + r * q) for p, q in R]); Rt = A([(hw, yc + r * p, zc + r * q) for p, q in R]); b.grid(np.stack([Lf, Rt], 1), cu=True, flip=True); b.ngon(Lf); b.ngon(Rt, flip=True)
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
            for zc, rr, yc, h in ((-.315, .072, -.155, .125), (-.44, .040, -.075, .105)): Lf = A([(x - h, yc + rr * p, zc + rr * q) for p, q in R]); Rt = A([(x + h, yc + rr * p, zc + rr * q) for p, q in R]); b.grid(np.stack([Lf, Rt], 1), cu=True, flip=True); b.ngon(Lf); b.ngon(Rt, flip=True)
            b.box((x - .11, -.13, -.46), (x + .11, .02, -.24), "t"); l == 0 and [b.tube([(x + e, -.20, -.26), (x + e * 1.2, -.235, -.32), (x + e * .7, -.13, -.44)], (.02, .028, .012), 5) for e in (-.06, 0, .06)]
        r.append([b.obj("hb", 35), o[l]])
    return r
def dolphins():
    """head of the marble memorial: laurel ring between two dolphins with curled tails; 1.96 wide, .60 high, origin in the middle of the foot, on the wall"""
    g = Grid((-1.0, -.15, -.01), (1.0, .03, .64), .0066); g.local(np.eye(3), (0, 0, 0)); c = V(0, -.055, .30); a = np.linspace(0, 2 * PI, 25); g.tube([c + V(.185 * math.cos(q), 0, .20 * math.sin(q)) for q in a], .044, .006)
    for i in range(22):
        q = 2 * PI * i / 22; d = V(math.cos(q), 0, math.sin(q)); t = V(-math.sin(q), 0, math.cos(q)) * (1 if math.cos(q) > 0 else -1); p = c + V(.185 * d[0], -.03, .20 * d[2])
        for e in (-1, 1): g.tube([p, p + t * .045 + d * e * .035], (.016, .008), .003)
    for s in (-1, 1):
        g.tube([(s * .30, -.05, .16), (s * .40, -.065, .12), (s * .54, -.06, .115), (s * .68, -.05, .13), (s * .80, -.045, .11), (s * .88, -.04, .06), (s * .95, -.035, .09), (s * .92, -.03, .15)], (.085, .098, .085, .062, .044, .032, .024, .014), .02, sp=4)
        g.ell((s * .27, -.06, .20), (.085, .05, .078), .02); g.tube([(s * .24, -.07, .15), (s * .19, -.075, .11)], (.035, .018), .01); g.ell((s * .255, -.105, .225), (.018, .014, .018), .003); g.tube([(s * .22, -.095, .165), (s * .28, -.11, .15)], .008, .003, cut=True)
        for x, z, dx, dz in ((.36, .20, .05, .14), (.44, .21, .06, .11), (.33, .23, .0, .17), (.40, .09, .03, -.07)): g.tube([(s * x, -.055, z), (s * (x + dx * .6), -.06, z + dz * .6), (s * (x + dx), -.03, z + dz)], (.030, .026, .008), .008)
        for x, z, dx, dz in ((.92, .15, -.07, .06), (.92, .15, .05, .05)): g.tube([(s * x, -.03, z), (s * (x + dx), -.035, z + dz)], (.022, .010), .006)
        for k in range(5): g.tube([(s * (.44 + .06 * k), -.125 + .012 * k, .17), (s * (.42 + .06 * k), -.15 + .012 * k, .11)], .006, .003, cut=True)
        g.tube([(s * .20, -.03, .02), (s * .45, -.035, .025), (s * .72, -.03, .03)], (.03, .028, .02), .01)
    return [[o] for o in g.mesh("dl", mat("MARBLE"), [5200, 1300, 220])]
def IR(): return Build().mat(mat("IRON"))
def spiral(b, c, r, a0, turns, w, k, dirn=1, ax=((1, 0, 0), (0, 0, 1)), n=12):
    t = np.linspace(0, 1, n); u, v = V(*ax[0]), V(*ax[1]); b.tube([V(*c) + (u * math.cos(a0 + dirn * 2 * PI * turns * q) + v * math.sin(a0 + dirn * 2 * PI * turns * q)) * r * (1 - .82 * q) for q in t], w, k)
def gatepost(lod):
    """openwork iron pier of the chapel's gates on its block of exposed-pebble concrete: block .66 wide and .62 high, square cage with four spears under pointed arches and scrolls, tapering upper cage of knots, 3.0 m to the springing"""
    b = Build().mat(mat("GRANITE", (150, 142, 120))); b.box((-.33, -.33, -.3), (.33, .33, .60), "td"); b.rect([(0, .60), (-.02, .62)], .33, .33); b.mat(mat("IRON")); z0 = .62; k = (5, 4, 3)[lod]; q0 = lod == 0; W = .148
    for sx in (-1, 1):
        for sy in (-1, 1): b.box((sx * W - .017, sy * W - .017, z0), (sx * W + .017, sy * W + .017, z0 + 1.40), "d"); b.rect([(0, 1.40), (.012, 1.41), (.012, 1.43), (-.004, 1.45)] if lod < 2 else [(0, 1.40), (-.01, 1.45)], .02, .02, (sx * W, sy * W, z0)); T = .098; b.tube([(sx * .118, sy * .118, z0 + 1.34), (sx * T, sy * T, z0 + 1.80), (sx * .074, sy * .074, z0 + 2.34)], (.017, .015, .014), 4)
    for z, h, w in ((.05, .022, W), (.21, .018, W), (.80, .026, W + .008), (.98, .016, W), (1.17, .016, W), (1.33, .022, W + .012), (1.80, .032, .118), (2.33, .04, .098)): b.box((-w - .018, -w - .018, z0 + z), (w + .018, w + .018, z0 + z + h)) if (lod == 2 or w < .13) else [b.box(l, m) for l, m in (((-w, -w - .016, z0 + z), (w, -w + .016, z0 + z + h)), ((-w, w - .016, z0 + z), (w, w + .016, z0 + z + h)), ((-w - .016, -w, z0 + z), (-w + .016, w, z0 + z + h)), ((w - .016, -w, z0 + z), (w + .016, w, z0 + z + h)))]
    if lod == 2:
        for s in (-1, 1): b.box((-.06, s * W - .006, z0 + .2), (-.03, s * W + .006, z0 + 1.0)); b.box((.03, s * W - .006, z0 + .2), (.06, s * W + .006, z0 + 1.0)); b.box((s * W - .006, -.05, z0 + .2), (s * W + .006, -.02, z0 + 1.0)); b.box((s * W - .006, .02, z0 + .2), (s * W + .006, .05, z0 + 1.0))
        b.box((-.05, -.05, z0 + 1.35), (.05, .05, z0 + 2.3)); return b.obj("gp", 35)
    for f in range(4):
        b.at(rot((0, 0, 1), 90 * f)); y = -W; X = (-.092, -.031, .031, .092)
        for x in X[1:3] if lod else X: b.tube([(x * .72, y, z0 + .22), (x * .72, y, z0 + .74)], .0085, k); q0 and b.ball((x * .72, y, z0 + .75), (.016, .016, .018), 6, 4)
        for x in (-.066, 0, .066):      # pointed tracery
            b.tube([(x - .066, y, z0 + .78), (x - .050, y, z0 + .88), (x, y, z0 + .98)], .007, k); b.tube([(x + .066, y, z0 + .78), (x + .050, y, z0 + .88), (x, y, z0 + .98)], .007, k)
        for s in (-1, 1): b.tube([(s * .13, y, z0 + .99), (-s * .13, y, z0 + 1.17)], .007, k); q0 and [spiral(b, (s * .093, y - .004, z0 + z), .033, a, 1.1, .006, 4, d * s, n=10) for z, a, d in ((.27, -1.6, 1), (.45, 1.6, -1), (.64, -1.6, 1))]; q0 and b.tube([(s * .126, y, z0 + .29), (s * .112, y, z0 + .37), (s * .126, y, z0 + .44), (s * .112, y, z0 + .55), (s * .126, y, z0 + .62)], .006, 4)
        for x in (-.08, 0, .08): spiral(b, (x, y, z0 + 1.255), .036, 0, 1.0 if lod else 1.5, .007, k if lod else 4, n=6 if lod else 10); q0 and spiral(b, (x, y, z0 + .13), .034, PI, 1.3, .007, 4, n=9)
        n = 5 if q0 else 3      # knots of the upper cage: linked circles between crossing bars
        for i in range(n):
            t = (i + .5) / n; z = z0 + 1.38 + .90 * t; w = .112 - .040 * t; q0 and b.tube([(w * .62 * math.cos(a), -w - .004, z + .075 * math.sin(a)) for a in np.linspace(0, 2 * PI, 11)], .0065, 4, caps=False); b.tube([(-w * .9, -w, z - .45 / n), (w * .9, -w, z + .45 / n)], .006, 4); b.tube([(w * .9, -w, z - .45 / n), (-w * .9, -w, z + .45 / n)], .006, 4)
    b.xf = None; return b.obj("gp", 35)
def gatearch(lod, span=2.90, rise=.70):
    """overthrow of the gate: two bars .15 apart on either face with scrolls between them, two crest scrolls; origin on the ground midway between the piers, whose cages end at 2.98"""
    b = IR(); k = (5, 4, 3)[lod]; h = span / 2; z0 = 2.96; n = (22, 12, 6)[lod]
    def P(t, d): a = PI * t; e = .62; c = math.cos(a); s = math.sin(a); x = -math.copysign(abs(c) ** e, c) * (h + d); z = z0 + (rise - .075 + d) * abs(s) ** .72; return x, z
    for y in (-.055, .055):
        for d in (-.075, .075): b.tube([(P(t, d)[0], y, P(t, d)[1]) for t in .5 - .5 * np.cos(PI * np.linspace(0, 1, n + 1))], .0135, k)
    if lod < 2:
        m = 15 if lod == 0 else 9
        for i in range(m): x, z = P((i + .5) / m, 0); s = -1 if x < 0 else 1; [spiral(b, (x, y, z), .058, 1.0 + i, 1.4 if lod == 0 else .9, .0075, 4, s, n=10 if lod == 0 else 5) for y in ((-.055, .055) if lod == 0 else (0,))]
    for s in (-1, 1):
        zc = z0 + rise; b.tube(spline([(s * .92, 0, zc - .06), (s * .70, 0, zc + .06), (s * .50, 0, zc + .27), (s * .30, 0, zc + .37), (s * .17, 0, zc + .40)], (4, 3, 1)[lod]), .012, k)
        if lod < 2: q = 14 if lod == 0 else 8; spiral(b, (s * .17, 0, zc + .475), .075, -PI / 2, 1.5, .011, k, -s, n=q); spiral(b, (s * .90, 0, zc + .02), .075, -PI / 2, 1.4, .010, k, s, n=q); spiral(b, (s * .36, 0, zc + .20), .085, 0, 1.6, .010, k, s, n=q); b.tube([(s * .50, 0, zc + .02), (s * .44, 0, zc + .15), (s * .30, 0, zc + .285), (s * .16, 0, zc + .24), (s * .14, 0, zc + .09)], .010, k); b.ball((s * .155, 0, zc + .285), (.034, .02, .034), 7, 4)
    return b.obj("ga", 40)
def gateleaf(lod):
    """one leaf, 1.24 wide, hinged at x = 0 and running to +X: eleven spear bars, a rail across, a top rail rising in a curve from the hinge, a brace sweeping down to its foot"""
    b = IR(); k = (6, 4, 3)[lod]; L = 1.24; top = lambda x: 1.33 + .42 * smooth(np.array(x / .95)) ** .9; br = lambda x: .12 + 1.18 * (x / L) ** .72
    b.box((-.02, -.02, .02), (.02, .02, 1.40)); b.ball((0, 0, 1.42), (.028, .028, .03), 7, 4); b.box((L - .016, -.016, .06), (L + .016, .016, 1.90)); lod < 2 and b.box((-.06, -.014, .03), (.03, .014, .055))
    for z in (.075, 1.30): b.box((0, -.010, z - .015), (L, .010, z + .015))
    b.tube([(x, 0, float(top(x))) for x in np.linspace(.02, L, (11, 7, 4)[lod])], .013, k); b.tube([(x, -.004, br(x)) for x in np.linspace(.015, L, (12, 7, 4)[lod])], .016, k)
    for i in range(1, 11):
        x = L * i / 10.5; t = float(top(x)) + .10; b.tube([(x, 0, .07), (x, 0, t)], .0105, k)
        if lod < 2: b.lathe([(.010, t - .035), (.021, t - .025), (.021, t - .010), (.010, t), (.016, t + .03), (.012, t + .06), (0, t + .11)], k, (x, 0, 0))
    if lod == 0: b.box((.62, -.018, 1.05), (.90, -.012, 1.22))
    return b.obj("gl", 40)
LAST = []
def ship(name, f, dist, n=3, **kw): L = [[f(l)] for l in range(n)] if callable(f) else f; LAST[:] = L[0]; export(name, [], lods=L, dist=dist, collide=False, **kw)
P = {"sp_cap": lambda: ship("sp_cap", caps(), (16, 45, 600), ao=.35, ground=False), "sp_lamp": lambda: ship("sp_lamp", lamp, (12, 40, 700), ao=.25), "sp_console": lambda: ship("sp_console", scroll, (18, 50, 400), ao=.15, ground=False),
     "sp_flower": lambda: ship("sp_flower", flower, (18, 250), 2, ao=0, ground=False), "sp_vine": lambda: ship("sp_vine", vines(), (9, 26, 160), ao=.06, ground=False), "sp_vineh": lambda: ship("sp_vineh", vineh(), (9, 26, 160), ao=.06, ground=False), "sp_longscroll": lambda: ship("sp_longscroll", long_scroll, (16, 50, 400), ao=.15, ground=False), "sp_hood": lambda: ship("sp_hood", hoods(), (18, 55, 500), ao=.15, ground=False),
     "sp_shell": lambda: ship("sp_shell", shell, (30, 80, 600), ao=.2, ground=False), "sp_finial": lambda: ship("sp_finial", finial, (40, 700), 2, ao=.1, ground=False), "sp_drop": lambda: ship("sp_drop", drops(), (14, 45, 400), ao=.08, ground=False), "sp_palm": lambda: ship("sp_palm", palms(), (14, 45, 400), ao=.08, ground=False),
     "sp_winarch": lambda: ship("sp_winarch", winarch(), (18, 60, 600), ao=.1, ground=False), "sp_dolphins": lambda: ship("sp_dolphins", dolphins(), (16, 50, 400), ao=.12, ground=False), "sp_gatepost": lambda: ship("sp_gatepost", gatepost, (9, 32, 400), ao=0), "sp_gatearch": lambda: ship("sp_gatearch", gatearch, (12, 40, 400), ao=0), "sp_gateleaf": lambda: ship("sp_gateleaf", gateleaf, (10, 35, 400), ao=0)}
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
