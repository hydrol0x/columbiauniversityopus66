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
def vine_sdf(g, z0, flip):
    """one repeat of the great door's frame, .345 long: broad leaf, bunches of grapes in dark holes, curling stem"""
    s = -1 if flip else 1; k = .006
    for a, l, w in ((90, .10, .032), (40, .098, .030), (140, .098, .030), (-8, .085, .028), (188, .085, .028)): d = V(math.cos(math.radians(a)), 0, math.sin(math.radians(a))); c = V(0, -.012, z0 - .06); g.tube([c, c + d * l * .55 + V(0, -.014, 0), c + d * l + V(0, .002, 0)], (.018, w, .008), k, flat=((-d[2], 0, d[0]), 1.15), sp=2); g.tube([c + V(0, -.034, 0), c + d * l * .8 + V(0, -.034, 0)], .004, .003, cut=True)
    for sx in (-1, 1):
        c = V(sx * .092, 0, z0 + .085)
        for i, (x, z) in enumerate(((0, .035), (-.022, .022), (.022, .022), (-.034, 0), (0, 0), (.034, 0), (-.02, -.022), (.02, -.022), (0, -.042))): g.ell(c + V(x, -.014, z), .0165, .003)
        g.tube([(sx * .02, -.008, z0 + .15), (sx * .055, -.016, z0 + .16), (sx * .09, -.010, z0 + .135)], (.010, .012, .008), .006, sp=2)
    g.tube([(0, -.010, z0 - .17), (s * .035, -.018, z0 - .115), (0, -.012, z0 - .06), (-s * .03, -.02, z0 + .05), (0, -.012, z0 + .175)], .011, .006, sp=3); g.ell((0, -.02, z0 + .075), (.020, .016, .030), .006)
def vines():
    g = Grid((-.165, -.075, -.183), (.165, .02, .183), .0042); vine_sdf(g, 0, False); return [[o] for o in g.mesh("vn", mat("LIMESTONE"), [2600, 620, 120])]
def long_scroll(lod):
    """console beside the great door, 1.38 high and .28 wide: shaft with rows of scales and beaded edges bending outward to a block under the cornice, roll, hanging leaf; origin at the wall under the foot"""
    b = LS(Build()); q0 = lod == 0; n = (14, 7, 3)[lod]; t = np.linspace(0, 1, n + 1); y = -.10 - .16 * smooth(t) ** 1.5; z = .52 + .70 * t; h = .115 + .025 * t
    us = (-1, -.8, -.74, .74, .8, 1) if q0 else (-1, 1); yo = (0, 0, .014, .014, 0, 0) if q0 else (0, 0); b.grid(A([[(u * hh, yy + o, zz) for u, o in zip(us, yo)] for yy, zz, hh in zip(y, z, h)]).transpose(1, 0, 2))
    for s in (-1, 1): b.grid(np.stack([A([(s * hh, .02, zz) for zz, hh in zip(z, h)]), A([(s * hh, yy, zz) for yy, zz, hh in zip(y, z, h)])], 1), flip=s < 0)
    if q0:
        for i in range(9):
            tt = (i + .5) / 9; [b.ball((u, -.092 - .16 * smooth(tt) ** 1.5 + .0, .53 + .69 * tt), (.030, .014, .034), 6, 4) for u in ((-.058, 0, .058) if i % 2 else (-.03, .03))]
        for i in range(16): tt = (i + .5) / 16; hh = .115 + .025 * tt; [b.ball((s * hh * .9, -.102 - .16 * smooth(tt) ** 1.5, .53 + .69 * tt), .010, 5, 3) for s in (-1, 1)]
    b.rect([(0, 1.22), (.012, 1.225), (.012, 1.245), (-.005, 1.25), (-.005, 1.30), (.02, 1.33), (.03, 1.335), (.03, 1.38)] if lod < 2 else [(0, 1.22), (.0, 1.30), (.03, 1.34), (.03, 1.38)], .15, .15, (0, -.13, 0)); S = (16, 9, 6)[lod]
    for zc, r, yc, hw in ((.47, .062, -.105, .145),):
        R = [(math.cos(q), math.sin(q)) for q in np.linspace(0, 2 * PI, S, endpoint=False)]; Lf = A([(-hw, yc + r * p, zc + r * q) for p, q in R]); Rt = A([(hw, yc + r * p, zc + r * q) for p, q in R]); b.grid(np.stack([Lf, Rt], 1), cu=True, flip=True); b.ngon(Lf); b.ngon(Rt, flip=True); q0 and [b.tube([(x, yc + r * 1.05 * p, zc + r * 1.05 * q) for p, q in R], .010, 5, caps=False) for x in (-.04, .04)]
    b.tube([(0, -.05, .43), (0, -.085, .33), (0, -.085, .20), (0, -.06, .10)], (.10, .085, .06, .035), (8, 6, 4)[lod], ell=.8); b.ball((0, -.055, .055), (.05, .045, .055), (10, 6, 4)[lod], (6, 4, 3)[lod])
    if q0: [b.tube([(s * x, -.10, .42), (s * x * 1.05, -.135, .32), (s * x * .55, -.115, .15)], (.022, .026, .010), 5) for s in (-1, 1) for x in (.028, .075)]
    return b.obj("lcon", 42)
