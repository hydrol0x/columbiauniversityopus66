import re
p='tools/blender/b_butler_carved.py'; s=open(p).read()
def cut(a,b,new):
    global s
    i=s.index(a); j=s.index(b,i+5); s=s[:i]+new+s[j:]
cut('def col(l):','# ---- bronze lion','''def capital(b, r, zt, l):
    """drone2 at 20 s and tour at 1748 s: volutes .83 m high and .73 wide, two turns round a plain eye; a smooth cushion that sags between them; below it a fringe of leaves, a bead and a neck ring. zt: top of the abacus; returns the top of the shaft"""
    R, eye, turns, ex, yf, dep = .455, .066, 2, .66, .60, .055; n = (24, 10, 6)[l]; za = zt - .135; ez = za - R; rr = lambda t: max(eye, R * .53 ** (t / (2 * PI))); band = lambda t: rr(t) - rr(t + 2 * PI)
    prof = ([(0, 0), (0, 1), (.09, 1), (.13, .20), (.50, .28), (.90, .80), (1, .35)], [(0, 0), (0, 1), (.12, .25), (1, .8)], [(0, 0), (0, .8), (1, .6)])[l]; T = np.arange(0, 2 * PI * (turns if l < 2 else 1) + 1e-6, 2 * PI / n)
    for sy in (1, -1):
        for sx in (1, -1):
            b.at(np.diag([sx, sy, 1.])); rows = []
            for x in ((0, .30 * ex, .58 * ex, .82 * ex) if l == 0 else (0, .5 * ex) if l == 1 else (0,)): g = .17 * (1 - (x / ex) ** 2); rows.append([(x, -yf - dep * h - .02 * math.sin(f * PI) * (1 - x / ex), za - f * (band(0) + g)) for f, h in prof])
            for t in T: q = rr(t); w = band(t); u = 1 + .7 * t / (2 * PI * turns); rows.append([(ex + (q - f * w) * math.sin(t), -yf - (dep * h * u + .018 * t / (2 * PI) if h else 0), ez + (q - f * w) * math.cos(t)) for f, h in prof])
            b.grid(A(rows), flip=True); k = (14, 8, 6)[l]; e = rr(T[-1] + 2 * PI) if l < 2 else .24; y0 = -yf - (dep * 1.4 if l < 2 else .03)
            b.grid(A([[(ex + e * c * math.sin(a), y, ez + e * c * math.cos(a)) for a in 2 * PI * np.arange(k) / k] for c, y in ((1.05, -yf + .02), (1.05, y0 - .02), (.80, y0 - .038), (.02, y0 - .044))]).transpose(1, 0, 2), cu=True, flip=True)
    m = (24, 12, 6)[l]; tt = np.linspace(0, 2 * PI, m + 1)[:-1]; ys = [(-1, 1), (-.93, .97), (-.80, .81), (-.55, .61), (-.28, .52), (0, .50)] if l == 0 else [(-1, 1), (-.7, .70), (0, .50)]; ys = ys + [(-y, k) for y, k in ys[-2::-1]]      # bolsters: trumpets with a slim waist
    for sx in (1, -1):
        b.at(np.diag([sx, 1., 1.])); b.grid(A([[(ex + rr(t) * k * math.sin(t), y * yf, ez + (1 - k) * .13 + rr(t) * k * math.cos(t)) for y, k in ys] for t in tt]), cu=True)
    b.at(); ze = za - .50; hw = .15; ne = 24
    if l == 0:
        def eggs(a, rad, z): u = (a * ne / (2 * PI)) % 1 - .5; v = (z - ze) / hw; return rad + .045 * np.clip(1 - (u / .40) ** 2, 0, None) ** .5 * np.sin(np.clip(v, 0, 1) * PI * .8 + .2) - .03 * (np.abs(u) > .42)
        b.lathe([(r, ze)] + [(r * (1.0 + .20 * math.sin(v * PI / 2)), ze + hw * v) for v in (.06, .25, .5, .75, 1.)], ne * 6, mod=eggs); b.lathe([(r * 1.2, ze + hw), (r * 1.0, ze + hw + .06)], 40)
        for i in range(48): a = 2 * PI * i / 48; b.ball((r * 1.035 * math.cos(a), r * 1.035 * math.sin(a), ze - .022), (.030, .030, .024), 5, 3)
        b.lathe([(r, ze), (r, ze - .045), (r + .035, ze - .055), (r + .045, ze - .075), (r + .035, ze - .095), (r + .012, ze - .105)], 48)
    else: b.lathe([(r * .98, ze - .105), (r + .04, ze - .08), (r, ze - .04), (r * 1.02, ze), (r * 1.2, ze + hw), (r, ze + hw + .06)] if l == 1 else [(r, ze - .105), (r * 1.2, ze + hw)], (24, 10)[l - 1])
    b.box((-ex + .06, -yf * .97, za - .26), (ex - .06, yf * .97, za), skip="t"); b.rect([(-.09, za), (-.09, za + .012), (-.05, za + .040), (-.02, za + .052), (-.02, za + .062), (0, za + .066), (0, zt)] if l < 2 else [(-.08, za), (0, za + .06), (0, zt)], .78, .68, bottom=l < 2); return ze - .105
def col(l):
    b = new(); r0, r1, H = .69, .58, 11.25; pr, zb = columns.attic(r0, l); b.lathe(pr, (64, 28, 12)[l]); z1 = capital(b, r1, H, l); columns.shaft(b, r0, r1, zb, z1 + .01, True, l); return b.obj("col", 40)

''')
s=s.replace('volutes 1.92 m across, abacus 1.40 m','volutes 2.1 m across, abacus 1.56 m')
cut('def seal(tris, mid):','# ---- stone blocks at the ends of the attic','''def seal(tris, mid):
    W, H = .90, 1.42; G = Grid((-W - .03, -.13, -.03), (W + .03, .10, H + (.36 if mid else .02)), .0082); m = mat("LIMESTONE", (242, 238, 232)); G.box((0, .078, H / 2), (W, .012, H / 2), 0, 0)
    def turned(x0, zz, rs, y0=.045, flute=0, zf=(0, 0), k=.004):      # half-round turned piece
        zz, rs = A(zz, float), A(rs, float); r1 = rs.max() + .02
        def f(P):
            r = np.interp(P[2], zz, rs, left=-.05, right=-.05); d = np.hypot(P[0] - x0, P[1] - y0)
            if flute: r = r - .010 * (.5 + .5 * np.cos(np.arctan2(P[0] - x0, y0 - P[1]) * flute)) * ((P[2] > zf[0]) & (P[2] < zf[1]))
            return (d - r) * .7
        G.apply((x0 - r1, y0 - r1, zz[0] - .01), (x0 + r1, y0 + .04, zz[-1] + .01), k, f)
    def leaf(o, a, L, w, y=-.005, s=1): d = V(s * math.cos(a), 0, math.sin(a)); G.tube([V(o[0], y + .02, o[1]), V(o[0], y - .02, o[1]) + d * L * .45, V(o[0], y + .012, o[1]) + d * L], [w * .45, w, w * .12], .004, sp=4, flat=((0, 1, 0), .50)); G.tube([V(o[0], y - .012, o[1]) + d * L * .08, V(o[0], y - .045, o[1]) + d * L * .45, V(o[0], y - .004, o[1]) + d * L * .92], [.004, .0055, .003], .002, cut=True, sp=3)
    zc = .98 if mid else 1.13; x0 = .755
    for s in (1, -1):      # a torch at either edge: flame, collar, reeded bell, a scarf wound round the shaft, turned foot
        z = zc; turned(s * x0, [.03, .05, .12, .15, .16, .185, .195, .21, .48, z - .32, z - .27, z - .06, z - .055, z - .04, z + .035, z + .05, z + .06, z + .085, z + .095, z + .12, z + .13, z + .17, z + .24, z + .29], [.018, .045, .058, .060, .088, .088, .066, .080, .088, .092, .084, .112, .095, .132, .132, .10, .074, .100, .100, .066, .062, .080, .052, .008], flute=11, zf=(z - .27, z - .07))
        t = 8 * s; c = V(s * x0, .045, z - .37); G.apply((s * x0 - .15, -.09, z - .52), (s * x0 + .15, .08, z - .22), .003, lambda P: np.maximum(np.abs((P[2] - c[2]) * math.cos(math.radians(t)) + (P[0] - c[0]) * math.sin(math.radians(t))) - .085, np.hypot(P[0] - c[0], P[1] - c[1]) - .114))
        G.tube([(s * .86, .03, z - .40), (s * .885, .02, z - .56), (s * .85, .03, z - .72)], [.030, .024, .012], .004, sp=4, flat=((0, 1, 0), .5)); G.tube([(s * .66, .02, z - .33), (s * .625, .0, z - .20), (s * .635, .03, z - .05)], [.034, .028, .012], .004, sp=4, flat=((0, 1, 0), .5))
        for i in range(6): a = (12 + 13 * i) if not mid else (4 + 15 * i); g = math.radians(a); q = (.62 * math.sin(g), .72 - .62 * math.cos(g)) if not mid else (.10 + .56 * math.sin(g), .62 - .60 * math.cos(g)); leaf((s * q[0], q[1]), g + .55, .20, .030, .012, s); leaf((s * q[0], q[1]), g - .50, .19, .030, -.002, s)      # two sprays of laurel under the shield
        leaf((s * .10, .055), .10, .22, .032, -.01, s); leaf((s * .30, .06), -.05, .22, .030, 0, s)
    if mid:
        cz = .765; egg = lambda P: (np.sqrt((P[0] / (.565 * (1 - .20 * np.clip((cz - P[2]) / .75, 0, 1) ** 1.7) + 1e-9)) ** 2 + ((P[2] - cz) / .75) ** 2) - 1) * .52
        G.apply((-.60, -.12, 0), (.60, .09, 1.55), .004, lambda P: np.maximum(egg(P), np.abs(P[1] + .005) - .085)); G.apply((-.60, -.12, 0), (.60, .06, 1.55), .010, lambda P: np.maximum(egg(P) + .058, P[1] - .028 + .30 * np.clip(-egg(P) - .058, 0, .2) * .5), cut=True)      # a dished field inside a round rim
        for s in (1, -1): G.tube([(0, -.075, 1.44), (s * .11, -.085, 1.40), (s * .20, -.075, 1.42), (s * .30, -.06, 1.36), (s * .33, -.045, 1.22), (s * .24, -.03, 1.20)], [.075, .070, .050, .040, .028, .012], .008, sp=6); G.tube([(s * .03, -.07, 1.38), (s * .10, -.075, 1.28), (s * .20, -.05, 1.24)], [.060, .050, .008], .010, sp=5)
        G.tube([(0, -.07, 1.40), (0, -.065, 1.27), (0, -.03, 1.20)], [.07, .045, .006], .012, sp=4)
        G.apply((-.60, -.12, 1.42), (.60, .09, 1.80), .004, lambda P: np.maximum(np.maximum(np.abs(P[2] - (1.625 - .10 * (P[0] / .52) ** 2)) - .088, np.abs(P[0]) - .52), np.abs(P[1] + .035 - .04 * (P[0] / .5) ** 2) - .035))      # scroll with the motto
        for s in (1, -1): G.apply((s * .70 - .22, -.08, 1.28), (s * .70 + .22, .09, 1.66), .004, lambda P: np.maximum(np.maximum(np.abs(P[2] - (1.47 + .05 * (s * P[0] - .7))) - .085, np.abs(P[0] - s * .70) - .19), np.abs(P[1] - .01 - .05 * (s * P[0] - .55) ** 2 * 4) - .025))
        for i, u in enumerate((-.34, -.27, -.20, -.13, -.02, .05, .12, .19, .30)): G.tube([(u, -.075, 1.665 - .1 * (u / .52) ** 2), (u + (.02 if i % 2 else 0), -.075, 1.575 - .1 * (u / .52) ** 2)], [.0085, .0085], .002, cut=True)
        fz, k = .72, 1.0; y0 = .012; g = .45
    else:
        cz = .72; an = lambda P: np.hypot(P[0], P[2] - cz); G.apply((-.64, -.12, .06), (.64, .09, 1.40), .004, lambda P: np.maximum(an(P) - .600, np.abs(P[1] - .04) - .045)); G.apply((-.64, -.12, .06), (.64, .09, 1.40), .004, lambda P: np.maximum(np.abs(an(P) - .475) - .020, np.abs(P[1] - .02) - .060)); G.apply((-.5, -.12, .2), (.5, .03, 1.2), .006, lambda P: np.maximum(an(P) - .455, P[1] - .012), cut=True)
        for i in range(44): a = 2 * PI * i / 44; c, q = math.cos(a), math.sin(a); G.tube([(.520 * c, -.006, cz + .520 * q), ((.575 if i % 3 else .56) * c, -.006, cz + (.575 if i % 3 else .56) * q)], [.0075, .0075], .002, cut=True)
        G.box((0, .015, 1.345), (.255, .045, .062), .008, .004)
        for s in (1, -1): G.box((s * .335, .03, 1.33), (.070, .035, .070), .01, .004, rot((0, 1, 0), 8 * s)); G.box((s * .475, .035, 1.30), (.055, .03, .095), .01, .004, rot((0, 1, 0), 24 * s))
        G.tube([(-.36, .0, .40), (.36, .0, .40)], [.012, .012], .004); fz, k, y0, g = .66, .86, .012, .7
    # throned figure with raised arms, rays above her head, an open book and three children before her, all in low relief
    E = lambda x, z, rx, rz: G.ell((x, y0, fz + z), (rx, .055 * g, rz), .010)
    E(0, -.07 * k, .15 * k, .15 * k); E(0, .13 * k, .080 * k, .14 * k); E(0, .32 * k, .042 * k, .055 * k)
    for s in (1, -1):
        G.tube([(s * .07 * k, y0 - .01, fz + .20 * k), (s * .18 * k, y0 - .02, fz + .13 * k), (s * .25 * k, y0 - .01, fz + .26 * k)], [.024, .020, .013], .006, sp=5, flat=((0, 1, 0), g)); G.tube([(s * .06, y0 - .015, fz - .05), (s * .085, y0 - .03, fz - .15), (s * .075, y0 - .01, fz - .25)], [.045, .036, .026], .008, sp=5, flat=((0, 1, 0), g)); E(s * .26 * k, .30 * k, .055 * k, .035 * k); E(s * .23, -.20, .034, .080); E(s * .23, -.095, .020, .024)
        G.tube([(s * .03, y0, fz + .42 * k), (s * .11 * k, y0 - .015, fz + .46 * k), (s * .17 * k, y0, fz + .40 * k)], [.018, .022, .006], .006, sp=4, flat=((0, 1, 0), g))
    return G.mesh("seal", m, tris)

''')
cut('# ---- stone blocks at the ends of the attic','# ---- console of the entrance','''# ---- blocks at the ends of the attic (drone1 at 14 and 150 s): a plain face .93 m high under a barrel with a carved lunette, on the inner side a slope with a roll between two scrolls. y = 0 is the front, z = 0 the top of the attic cornice --------
def endshell(l, g):
    b = new(); q = (20, 10, 6)[l]; a = np.linspace(0, PI, (20, 10, 6)[l] + 1); X = lambda x0, x1: (min(g * x0, g * x1), max(g * x0, g * x1)); bxx = lambda x0, x1, y0, y1, z0, z1, k="d": b.box((X(x0, x1)[0], y0, z0), (X(x0, x1)[1], y1, z1), k); o = lambda P: P if g > 0 else P[::-1]
    bxx(-.76, .76, 0, .95, 0, .93); bxx(-1.10, -.70, .06, .90, 0, .93); bxx(.70, 1.32, .06, .90, 0, .86); b.box((-.80, -.035, .90), (.80, .97, .97), "")
    b.extrude([(.70 * math.cos(t), .97 + .70 * math.sin(t)) for t in a], .06, .95, 0)
    for r0, r1, y in ((.62, .78, -.05), (.54, .62, -.01)): b.grid(A([[(r0 * math.cos(t), .07, .97 + r0 * math.sin(t)), (r0 * math.cos(t), y, .97 + r0 * math.sin(t)), (r1 * math.cos(t), y, .97 + r1 * math.sin(t)), (r1 * math.cos(t), .95, .97 + r1 * math.sin(t))] for t in a])); b.grid(A([[(s * r0, y, .97), (s * r1, y, .97), (s * r1, .1, .97)] for s in (1,)]))
    b.ngon([(.78 * math.cos(t), .95, .97 + .78 * math.sin(t)) for t in a][::-1])
    if l < 2:
        for i in range(7): t = 24 + 132 * i / 6; k = math.radians(t); petal(b, (.10 * math.cos(k), 1.10 + .10 * math.sin(k)), t, .36, .15, .06, (6, 4)[l], .055)
        for s in (1, -1): disk(b, (s * .30, 1.10), .115, -.02, .08, q); scroll(b, (s * .30, 1.10), .105, l, s, -.02, .035)
    b.extrude(o([(g * .72, .80), (g * 2.12, .42), (g * 2.12, .66), (g * .74, 1.32)]), .12, .82, 0); b.extrude(o([(g * .72, .40), (g * 2.12, .40), (g * 2.12, .45), (g * .72, .83)]), .14, .80, 0)
    n = (9, 5, 3)[l]; u = np.linspace(0, 1, n); b.tube(np.stack([g * (.80 + 1.28 * u), np.full(n, .22), 1.32 - .60 * u], 1), .095 - .02 * u, (10, 6, 4)[l]); b.tube(np.stack([g * (.80 + 1.28 * u), np.full(n, .72), 1.32 - .60 * u], 1), .095 - .02 * u, (10, 6, 4)[l])
    for x, z, r in ((.88, 1.30, .155), (2.12, .60, .12)): disk(b, (g * x, z), r, .07, .85, q); scroll(b, (g * x, z), r * .92, l, g, .07, .035) if l < 2 else None
    return b.obj("endshell", 42)

''')
cut('def wreath(tris):','# ---- hanging drop','''def wreath(tris):      # two laurel branches tied below, 1.5 m wide, filling the height of the frieze
    G = Grid((-.80, -.13, -.02), (.80, .02, 1.0), .0080); m = mat("LIMESTONE"); K = 1.30; c = V(0, -.01, .485)
    for s in (1, -1):
        an = np.radians(np.linspace(176, 14, 22)); at = lambda a, r: c + V(s * r * K * math.sin(a), 0, r * math.cos(a)); G.tube([at(a, .37) for a in an], list(np.linspace(.070, .045, 22)), .004, flat=((0, 1, 0), .8))
        for i in range(13):
            for q in (-1, 0, 1):
                a = math.radians(172 - 12.6 * i - (5 if q else 0)); r = .37 + .052 * q; o = at(a, r) + V(0, -.050 + .016 * abs(q), 0); g = unit(at(a - .1, r) - at(a, r)); e = unit(g + q * .60 * unit(at(a, r + .1) - at(a, r))); G.tube([o, o + e * .075 + V(0, -.022, 0), o + e * .150], [.014, .036, .005], .004, sp=3, flat=((0, 1, 0), .50))
        G.tube([(s * .02, -.06, .10), (s * .16, -.075, .16), (s * .22, -.06, .06), (s * .05, -.06, .07)], [.022, .034, .028, .014], .005, sp=5, flat=((0, 1, 0), .45)); G.tube([(s * .04, -.06, .10), (s * .10, -.045, .26), (s * .05, -.03, .42)], [.026, .040, .020], .006, sp=5, flat=((0, 1, 0), .45))
    G.ell((0, -.07, .10), (.055, .045, .050), .01); return G.mesh("wreath", m, tris)

''')
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]); s=s.replace(a,b)
R('''     "butler_endshell": lambda: one("butler_endshell", [endshell(l) for l in range(3)], (40, 130, 1e9), ao=.2, ground=False),
''','''     "butler_endshell_e": lambda: one("butler_endshell_e", [endshell(l, 1) for l in range(3)], (40, 130, 1e9), ao=.2, ground=False),
     "butler_endshell_w": lambda: one("butler_endshell_w", [endshell(l, -1) for l in range(3)], (40, 130, 1e9), ao=.2, ground=False),
''')
R('k = cap / .70; w =','H = glyphs.text_mesh("H", CINZEL, 1, 1)[0][:, 1]; k = cap / (H.max() - H.min()); w =')
# swag: rings, not buttons, between the garlands
R('G.ell((s * W, -.036, .435), (.060, .012, .060), .004)','G.apply((s * W - .08, -.06, .35), (s * W + .08, .02, .52), .003, lambda P: np.maximum(np.hypot(P[0] - s * W, P[2] - .435) - .052, np.abs(P[1] + .020) - .010))')
R('G.ell((s * W, -.020, .435), (.100, .020, .100), .004)','G.apply((s * W - .12, -.05, .32), (s * W + .12, .02, .55), .003, lambda P: np.maximum(np.hypot(P[0] - s * W, P[2] - .435) - .098, np.abs(P[1] + .005) - .012))')
# palmette: nine broad lobes that close into a shell .50 m wide and .75 m high
i=s.index('    for i in range(9):                                                                                # nine lobes'); j=s.index('    for s in (-1, 1):',i)
s=s[:i]+'''    for i in range(9):                                                                                # nine hollow lobes that close into a shell
        a = math.radians(-84 + 21 * i); L = .53 - .28 * (abs(i - 4) / 4) ** 1.5; d = V(math.sin(a), 0, math.cos(a)); q = V(d[2], 0, -d[0]); o = V(0, -.10, .21); rows = []
        for u in (0, .18, .4, .6, .76, .88, .96, 1.) if l == 0 else (0, .35, .72, .92, 1.): e = max(.010, L * u * .200) if u <= .72 else L * .72 * .200 * math.sqrt(max(.0004, 1 - ((u - .72) / .285) ** 2)); P = o + d * L * u + V(0, -.05 * math.sin(u * PI * .8) - .035 * u * u - .012 * (i % 2 == 0), 0); rows.append([P - q * e, P - q * e * .62 + V(0, -.026 * u - .006, 0), P + V(0, -.034 * u - .008, 0), P + q * e * .62 + V(0, -.026 * u - .006, 0), P + q * e])
        b.grid(A(rows))
'''+s[j:]
R('b.mat(mat("VERDIGRIS", (112, 140, 130)))','b.mat(mat("VERDIGRIS", (84, 112, 104)))')
# notices behind the entrance doors: rose and white on the left, green and white on the right as one enters
R('D = mat("LIMESTONE", (176, 164, 152))','D = mat("LIMESTONE", (214, 204, 194))')
open(p,'w').write(s)
