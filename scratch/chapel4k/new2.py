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
