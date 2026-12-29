"""Carvings on the south front of Hamilton Hall:  blender -b --python tools/blender/b_hamilton_front.py -- assets/models [names] [--shot DIR]
  ham_shaft    base and fluted shaft of the four giant columns, without its head; stands on the block at z = 0, 9.17 m
  ham_cap      their Ionic heads: abacus, two spirals a side, three eggs between leaves, bolsters clad in leaves with a belt; origin under the beam, on the axis
  ham_mask, ham_mask_l   the bearded head in profile in a C-shaped scroll, at the inner end of either side panel of the name band; looks to +X, the other to -X; origin on the face at the foot of the band, at its inner edge
  ham_roundel  ringed disc with a rose between four sprays of leaf over each outer column; origin at its middle
  ham_rose     the rose at either end of the name
  ham_leaves   .74 m of the row of lilies and palmettes over the name band; ham_eggs .84 m of the egg-and-dart above it: origin at the left end, foot, on the face
  ham_crest2   pierced scrolls and palmette on the tablets over the narrow windows
  ham_seal_l, ham_seal_r   the college's seals over the side doors: lettered ring, beaded edge, enthroned figure with three children, a torch at either side, scrolls above the coping
  ham_seal_m   the oval over the middle door in its pointed frame with book, roundels and palmette, a torch at either side
Measured in the winter film at 1352, 1354 and 1334 s, set upright with a camera solved again on thirteen points of the front. Fronts face -Y, the wall lies at y = 0."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sculptlib import *
import columns
from b_pulitzer_front import leaf, drum, volute, noise
LS = (232, 228, 222); Y = (0, 1, 0)
def spiral(G, cx, cz, R, y0, dep, s, turns=2.6, eye=.17, back=.03, k=.003):
    """a disc with a spiral fillet that runs in from the top, away from the middle on side s, over a hollow channel, to a round eye"""
    e = R * eye
    def f(P):
        x, z = (P[0] - cx) * s, P[2] - cz; q = np.hypot(x, z); t = np.mod(np.arctan2(x, z), 2 * PI); rr = lambda a: (R - e) * np.clip(1 - a / (2 * PI * turns), 0, 1) ** 1.25 + e; h = np.zeros_like(q); inside = q < rr(t)
        for i in range(int(turns) + 1): a, b = rr(t + 2 * PI * i), rr(t + 2 * PI * (i + 1)); w = (q <= a) & (q > b); u = (a - q) / np.maximum(a - b, 1e-5); h = np.where(w, np.where(u < .24, 1, .15 + .85 * np.clip((u - .55) / .45, 0, 1) ** 2 * .5), h)
        h = np.where(q < e * 1.15, 1.25 * np.sqrt(np.clip(1 - (q / (e * 1.2)) ** 2, 0, 1)) + .1, h); return np.maximum(np.maximum((q - rr(t)) * .9, y0 - dep * h - P[1]) * .6, P[1] - y0 - back)
    G.apply(V(cx - R, y0 - dep * 1.5, cz - R), V(cx + R, y0 + back, cz + R), k, f)
def cap(tris):
    G = Grid((-.90, -.72, -.86), (.90, .72, .005), .0088); m = mat("LIMESTONE", LS); r = .505; ax, ay = .640, .60
    G.box((0, 0, -.022), (ax, ay, .022), .003, 0)                                      # abacus: fillet, hollow, bead
    G.apply(V(-ax, -ay, -.15), V(ax, ay, -.04), .003, lambda P: np.maximum(np.maximum(np.abs(P[0]) - ax + .012 + .050 * smooth((-.045 - P[2]) / .085), np.abs(P[1]) - ay + .012 + .050 * smooth((-.045 - P[2]) / .085)) * .8, np.abs(P[2] + .09) - .055))
    G.box((0, 0, -.142), (ax - .035, ay - .035, .010), .009, 0); G.box((0, 0, -.235), (.55, .575, .095), .0, 0); G.box((0, 0, -.35), (.42, .42, .13), 0, 0)
    cx, cz, R = .562, -.455, .285
    for sy in (1, -1):      # the band that joins the spirals sags a little in the middle; a fillet above and below
        def band(P): z1 = -.170 - .018 * (1 - np.clip(np.abs(P[0]) / cx, 0, 1) ** 2); u = (z1 - P[2]) / .125; h = np.where(u < .22, 1, np.where(u > .86, .9, .2)); return np.maximum(np.maximum(np.maximum(P[2] - z1, z1 - .125 - P[2]), np.abs(P[0]) - cx), (sy * P[1] - .585 - .028 * h) * .7)
        G.apply(V(-cx, min(0, sy * .62), -.32), V(cx, max(0, sy * .62), -.17), .003, band)
    for sx in (1, -1):
        for sy in (1, -1):
            if sy > 0: spiral(G, sx * cx, cz, R, -.585, .030, sx)
            else:
                f0 = G.f.copy(); H = Grid(G.lo, G.lo + G.h * (G.n - 1) - 1e-6, G.h); spiral(H, sx * cx, cz, R, -.585, .030, sx); q = H.f[:, ::-1]; n = min(q.shape[1], G.f.shape[1]); G.f[:, :n] = np.minimum(f0[:, :n], q[:, :n])      # the back is the front mirrored (the box is symmetrical)
        def bol(P):      # bolster: swells to either face, clad in overlapping leaves, a belt of three cords round its waist
            y = np.abs(P[1]) / .585; w = np.clip((y - .16) / .84, 0, 1); rr = R * (.70 + .25 * w ** 1.6); x, z = P[0] - sx * cx, P[2] - cz - .02 * (1 - w); q = np.hypot(x, z); a = np.arctan2(z, x); n = 7; row = np.floor(w * 2.2); u = np.abs(np.mod(a * n / (2 * PI) + .5 * np.mod(row, 2), 1) - .5) * 2; v = np.mod(w * 2.2, 1); lf = .034 * (1 - u ** 2) * (1 - .85 * v) - .020 * np.exp(-(u / .12) ** 2) * (v < .85) - .010 * np.exp(-((u - .55) / .10) ** 2) - .010; belt = .030 * np.maximum(np.exp(-((y) / .055) ** 4), .75 * np.exp(-((y - .12) / .03) ** 4)) - .010
            return np.maximum((q - rr - np.where(y < .17, belt, lf)) * .7, np.abs(P[1]) - .580)
        G.apply(V(sx * cx - R, -.585, cz - R), V(sx * cx + R, .585, cz + R), .004, bol)
    ze = -.52; ne = 24      # echinus with eggs in shells and darts, a cord of beads under it
    def ech(P):
        q = np.hypot(P[0], P[1]); a = np.arctan2(P[0], -P[1]); v = np.clip((P[2] - ze) / .20, 0, 1); rr = r + .015 + .135 * np.sin(v * PI / 2); u = np.mod(a * ne / (2 * PI) + .5, 1) - .5; egg = np.sqrt(np.clip(1 - (u / (.24 + .07 * v)) ** 2 - ((v - .70) / .66) ** 2, 0, 1)); sh = np.exp(-((np.abs(u) - .335 - .05 * v) / .035) ** 2); dart = np.exp(-((np.abs(u) - .5) / .035) ** 2) * (v < .9)
        return np.maximum((q - rr - .056 * egg - .034 * sh - .030 * dart + .018) * .55, np.abs(P[2] - ze - .10) - .10)
    G.apply(V(-.75, -.75, ze), V(.75, .75, ze + .21), .004, ech)
    G.apply(V(-.6, -.6, ze - .08), V(.6, .6, ze + .02), .003, lambda P: np.hypot(np.hypot(P[0], P[1]) - r - .005, P[2] - ze + .030) - .032 - .003 * np.cos(np.arctan2(P[0], P[1]) * 40))
    G.apply(V(-.55, -.55, -.64), V(.55, .55, ze), .01, lambda P: np.maximum(np.hypot(P[0], P[1]) - r + .012, np.abs(P[2] + .58) - .06))
    for sx in (1, -1):
        for sy in (1, -1):      # half palmettes that spring from the inner turn of the spirals over the corner eggs
            for a, l in ((-88, .20), (-64, .235), (-41, .25), (-20, .235), (0, .20)): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); o = V(sx * .325, -sy * .600, -.312); l *= .78; G.tube([o, o + V(-sx * c * l * .5, -sy * .030, s * l * .5), o + V(-sx * c * l, -sy * .006, s * l)], [.013, .024, .006], .004, sp=4, flat=(Y, .7))
            G.ell((sx * .345, -sy * .612, -.318), (.030, .024, .030), .006)
    G.rough(.0011, 55, 3); return G.mesh("cap", m, tris)
def shaft(lod):
    b = Build(); b.mat(mat("LIMESTONE", LS)); r0, r1 = .560, .505; pr, zb = columns.attic(r0, lod); b.lathe([(r, z) for r, z in pr], (72, 32, 14)[lod]); columns.shaft(b, r0, r1, zb, 9.17, True, lod); return b.obj("shaft", 40)
def rust(P, N, ao):
    """ochre rain runs over broad sides of the shaft, strongest in the flutes, a little different from flute to flute, the darkest brown towards the head; the fillets take half of it (winter film 1352 s)"""
    t = np.degrees(np.arctan2(P[:, 1], P[:, 0])) / 15.; i = np.mod(np.round(t), 24).astype(int); z = P[:, 2]; r = np.hypot(P[:, 0], P[:, 1]); R = .560 - .055 * np.clip(((z - .3) / 8.87 - .25) / .75, 0, 1) ** 1.55; d = np.clip((R - r) / .016, 0, 1) * ((z > .42) & (z < 9.1))
    g = np.random.RandomState(11); a, b, h, q = g.uniform(.15, 1., 24), g.uniform(0, 1, 24), g.uniform(0, 6, 24), g.uniform(0, 1, 24); ring = lambda v, w: sum(np.roll(v, j) * x for j, x in zip(range(-3, 4), w)) / sum(w); B = lambda v: np.interp(np.mod(t, 24), np.arange(25), np.append(v, v[0])); wide = .5 + .5 * np.sin(np.radians(t * 15) * 2 + .6); a = B(ring(a, (0, .2, .7, 1, .7, .2, 0))) * .75 + B(a) * .20 + .30 * wide; e = .30 + .70 * d; e = e * ((z > .42) & (z < 9.1)); k = np.clip(a, 0, 1) * (.80 + .20 * np.sin(z * .9 + 2 * np.sin(np.radians(t * 15)))) * e; o = np.clip(B(ring((b > .80) * 1., (.3, .7, 1, 1, 1, .7, .3))) * 2.2, 0, 1) * e * (.12 + .50 * np.clip((z - 2) / 7, 0, 1) ** 1.5); f = (.10 * np.sin(z * 1.7 + 3 * h[i]) + .06) * (1 - d) * (z > .42)
    c = 1 - k[:, None] * (1 - A([.90, .775, .575])); c = c * (1 - o[:, None] * (1 - A([.66, .56, .46]))); c = c * (1 - np.clip(f, 0, 1)[:, None] * A([.6, 1., 1.6])); low = np.clip((.42 - z) / .1, 0, 1)[:, None]; return c * (1 - low * (.5 + .5 * np.sin(t * 2.3 + 1) * np.sin(t * .9))[:, None] * A([.05, .10, .20]))
def curls(G, pts, r, k=.004, y=-.05):
    for i, (x, z, t, s) in enumerate(pts): a = np.linspace(0, 1, 7) * t; q = r * (1 - .10 * a); G.tube([(x + s * b * math.sin(g), y - .010 * math.sin(g), z - b * math.cos(g)) for b, g in zip(q, a)], [.019, .020, .020, .018, .016, .013, .008], k, sp=3, flat=(Y, 1.1))
def mask(tris, flip=False):
    G = Grid((-.03, -.20, -.02), (.86, .03, .92), .0062); m = mat("LIMESTONE", LS)
    way = spline(A([(.445, .800), (.415, .862), (.330, .880), (.235, .850), (.150, .775), (.080, .650), (.045, .500), (.050, .350), (.095, .205), (.175, .085), (.260, .030)], float), 8)      # the C scroll: a broad band with a rolled edge
    for off, rad, yy in ((0, .042, -.050), (-.030, .013, -.105), (.030, .011, -.100)): t = np.gradient(way, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; w = way + np.stack([t[:, 1], -t[:, 0]], 1) * off; G.tube([(x, yy, z) for x, z in w[::3]], [rad] * len(w[::3]), .006, flat=(Y, 1.5))
    volute(G, .345, .795, .068, -.110, 1.3, 1, PI); G.ell((.300, -.035, .420), (.235, .065, .360), .02)      # the ground of the head
    e = lambda c, r, k=.02, a=0, cut=False: G.ell(c, r, k, rot(Y, a), cut)
    e((.300, -.075, .540), (.170, .075, .165), .03); e((.385, -.085, .610), (.105, .070, .085), .03); e((.350, -.080, .430), (.130, .070, .140), .03); e((.300, -.070, .280), (.130, .078, .160), .03, 18); e((.395, -.070, .290), (.085, .065, .085), .03)      # skull, brow, cheek, jaw with the beard
    G.tube([(.420, -.100, .600), (.462, -.108, .545), (.512, -.112, .470), (.530, -.105, .435), (.498, -.098, .408), (.455, -.095, .412)], [.026, .024, .027, .030, .026, .018], .012, sp=4)      # nose
    e((.475, -.125, .425), (.030, .022, .020), .008); G.tube([(.455, -.128, .592), (.405, -.146, .628), (.340, -.142, .622), (.285, -.128, .590)], [.012, .020, .018, .010], .010, sp=4)      # nostril, brow ridge
    e((.400, -.150, .562), (.052, .022, .026), .006, -8, True); e((.398, -.128, .556), (.036, .022, .019), .004, -8); G.tube([(.362, -.142, .548), (.400, -.150, .541), (.438, -.142, .550)], [.004, .006, .004], .003, sp=3)      # eye under a heavy lid
    G.tube([(.455, -.106, .385), (.420, -.140, .368), (.370, -.140, .330), (.345, -.122, .270)], [.016, .024, .022, .010], .008, sp=4); G.tube([(.475, -.098, .345), (.440, -.112, .338), (.410, -.112, .325)], [.013, .013, .008], .006, sp=3); G.tube([(.488, -.100, .366), (.440, -.128, .356), (.410, -.128, .346)], [.004, .006, .003], .002, cut=True, sp=3)      # moustache, lips
    G.tube([(.330, -.110, .470), (.300, -.130, .505), (.255, -.120, .500), (.245, -.110, .455), (.275, -.115, .425)], [.012, .013, .014, .013, .012], .005, sp=4)      # ear
    G.tube([(.470, -.110, .690), (.380, -.148, .705), (.280, -.140, .690), (.180, -.110, .630)], [.026, .030, .028, .018], .008, sp=4, flat=(Y, .9)); G.tube([(.480, -.095, .780), (.420, -.120, .790), (.330, -.118, .765), (.250, -.105, .720)], [.050, .052, .045, .020], .012, sp=4)      # the rolled cloth over his forehead
    def locks(P):      # hair and beard: thick wavy locks that part under the nose, run down the jaw and end in curls
        x, z = P[0], P[2]; u, w = (x - .300) / .200, (z - .300) / .260; beard = np.maximum(np.sqrt(((x - .345) / .165) ** 2 + ((z - .235) / .205) ** 2) - 1, .0 - 1) * .165; side = (np.sqrt(((x - .215) / .062) ** 2 + ((z - .470) / .240) ** 2) - 1) * .062; d = np.minimum(beard, side); mouth = np.hypot((x - .470) / 1.6, z - .372) - .030; cheek = .345 + .20 * (x - .345) - z; d = np.maximum(np.maximum(np.where(x > .262, np.maximum(d, -cheek), d), -mouth), .035 - z)
        flow = x + .55 * (x - .33) * (z - .30) + .013 * np.sin(z * 62 + 9 * np.floor((x + .55 * (x - .33) * (z - .30)) / .036)); t = np.mod(flow / .036, 1) - .5; h = .088 * np.sqrt(np.clip(1 - (np.clip(d + .165, 0, .165) / .165) ** 4, 0, 1)) + .026 * np.sqrt(np.clip(1 - (2 * t) ** 2, 0, 1)) + .005 * np.sin(z * 124)
        return np.maximum(d * .8, (-P[1] - .040 - h) * .5)
    G.apply(V(.08, -.20, .03), V(.56, .02, .72), .006, locks)
    curls(G, [(.250, .075, 4.4, 1), (.320, .060, 4.4, -1), (.395, .085, 4.6, 1), (.200, .150, 4.4, -1), (.170, .260, 4.2, 1), (.160, .360, 4.2, -1), (.470, .165, 4.4, 1)], .030, .006, -.110)
    for a, l in ((2, .27), (18, .25), (38, .20), (62, .17), (90, .13)): leaf(G, (.440, .055), a, l, .085, .040, -.050)      # the leaf that curls out below his beard
    volute(G, .530, .090, .058, -.115, 1.2, -1, PI / 2); G.rough(.0010, 60, 2)
    if flip: G.f = G.f[::-1].copy(); G.lo = V(-(G.lo[0] + G.h * (G.n[0] - 1)), G.lo[1], G.lo[2])
    return G.mesh("mask", m, tris)
def rose(G, x, z, r, y, n=5):
    for i in range(n):
        for q, w, l in ((.60, .36, .048), (.33, .25, .066)): a = 2 * PI * (i + (.5 if q < .5 else 0)) / n + PI / 2; c = V(x + r * q * math.cos(a), y - l * r / .115, z + r * q * math.sin(a)); G.ell(c, (r * w, .020 * r / .115, r * w), .003); G.ell(c - V(0, .016 * r / .115, 0), (r * w * .55, .012 * r / .115, r * w * .55), .004, None, True)
    G.ell((x, y - .075 * r / .115, z), (r * .17, r * .14, r * .17), .003); drum(G, x, z, r * .72, y - .035 * r / .115, .01, .004)
def ringed(R, w, h, cx=0., cz=0., y=0.): return lambda P: np.maximum(np.hypot(np.hypot(P[0] - cx, P[2] - cz) - R, (P[1] - y) * w / h) - w, P[1] - y - .01) * .8
def roundel(tris):
    G = Grid((-.50, -.13, -.43), (.50, .02, .43), .0062); m = mat("LIMESTONE", LS); G.box((0, .005, 0), (.475, .014, .405), .003, 0); drum(G, 0, 0, .335, -.030, .01, .004); b = V(-.36, -.12, -.36), V(.36, .02, .36)
    G.apply(*b, .003, ringed(.318, .024, .072)); G.apply(*b, .003, ringed(.278, .010, .040, y=-.022)); drum(G, 0, 0, .130, -.044, .0, .004); rose(G, 0, 0, .118, -.040, 6)
    for sx in (1, -1):
        for sz in (1, -1):      # a spray in each corner: a cabbage-like bunch at the head, leaves that follow the ring at the foot
            if sz > 0:
                for a, l, w in ((200, .13, .085), (235, .14, .09), (268, .15, .09), (300, .13, .08), (160, .09, .07)): leaf(G, (sx * .395, .375), a if sx > 0 else 180 - a, l, w, .055, -.020)
                G.ell((sx * .395, -.055, .355), (.045, .035, .035), .008)
                for i in range(5): z = .22 - .075 * i; x = .345 + .045 * (1 - math.cos((i - 2) * .5)) + .045; leaf(G, (sx * x, z + .03), (-96 + 14 * (i % 2)) if sx > 0 else 180 - (-96 + 14 * (i % 2)), .125, .062, .034, -.014); leaf(G, (sx * (x + .035), z), (-60) if sx > 0 else 240, .080, .045, .026, -.008)
            else:
                for a, l, w in ((150, .20, .075), (128, .17, .07), (100, .17, .07), (78, .12, .06), (172, .16, .055)): leaf(G, (sx * .430, -.375), a if sx > 0 else 180 - a, l, w, .042, -.014)
    G.rough(.0008, 60, 7); return G.mesh("roundel", m, tris)
def rosette(tris): G = Grid((-.13, -.10, -.13), (.13, .02, .13), .0036); m = mat("LIMESTONE", LS); rose(G, 0, 0, .112, 0, 6); return G.mesh("rose", m, tris)
def leaves(tris):
    G = Grid((-.01, -.055, -.005), (.75, .025, .235), .0040); m = mat("LIMESTONE", LS); 
    for x, kind in ((.185, 0), (.555, 1)):
        if kind:      # palmette hanging its lobes over two curls
            for a, l in ((90, .085), (62, .080), (118, .080), (34, .072), (146, .072)): leaf(G, (x, .120), a, l, .040, .024, -.006)
            for s in (1, -1): G.tube([(x, -.012, .125), (x + s * .055, -.018, .135), (x + s * .088, -.016, .090), (x + s * .078, -.014, .030), (x + s * .045, -.012, .018), (x + s * .040, -.010, .050)], [.010, .013, .013, .011, .009, .006], .003, sp=4); leaf(G, (x, .115), 270 + s * 26, .100, .042, .022, -.004)
        else:      # lily: a cup with two lips that roll out and three stamens
            for s in (1, -1): G.tube([(x + s * .012, -.010, .012), (x + s * .030, -.020, .080), (x + s * .055, -.024, .150), (x + s * .098, -.020, .178), (x + s * .118, -.014, .150)], [.012, .017, .016, .011, .008], .004, sp=4); G.ell((x + s * .112, -.014, .146), (.013, .012, .013), .003)
            for a, l in ((90, .105), (72, .095), (108, .095)): leaf(G, (x, .085), a, l, .030, .020, -.008)
            G.tube([(x, -.014, .010), (x, -.024, .060), (x, -.018, .110)], [.018, .030, .016], .006, sp=3)
    return G.mesh("leaves", m, tris)
def eggs(tris):
    G = Grid((-.005, -.185, -.005), (.845, .02, .140), .0048); m = mat("LIMESTONE", LS); n = 4; p = .21; H = .135
    def f(P): v = np.clip(P[2] / H, 0, 1); u = np.mod(P[0] / p, 1) - .5; face = .015 + .100 * np.sin(v * PI / 2); egg = np.sqrt(np.clip(1 - (u / (.27 + .05 * v)) ** 2 - ((v - .62) / .60) ** 2, 0, 1)); sh = np.exp(-((np.abs(u) - .365 - .03 * v) / .028) ** 2); d = np.exp(-((np.abs(u) - .5) / (.012 + .030 * v)) ** 2); return np.maximum((-P[1] - face - .046 * egg - .022 * sh - .022 * d + .018) * .6, np.maximum(np.abs(P[2] - H / 2) - H / 2, P[1] - .012))
    G.apply(V(0, -.18, 0), V(n * p, .012, H), 0, f); G.f = np.maximum(G.f, np.abs(G.lo[0] + G.h * np.arange(G.n[0]) - n * p / 2)[:, None, None].astype(np.float32) - n * p / 2); return G.mesh("eggs", m, tris)
def crest(tris):
    G = Grid((-1.08, -.13, -.01), (1.08, .03, .62), .0062); m = mat("LIMESTONE", LS); way = spline(A([(1.02, .125), (.985, .175), (.93, .150), (.90, .105), (.80, .085), (.62, .115), (.44, .170), (.28, .205), (.14, .195), (.055, .150)], float), 8)
    for s in (1, -1):
        G.tube([(s * x, -.030, z) for x, z in way[::3]], list(np.interp(np.arange(0, len(way), 3), [0, len(way) * .5, len(way)], [.017, .024, .026])), .004, flat=(Y, 1.7)); drum(G, s * .985, .120, .040, -.085, .01, .006); G.ell((s * .985, -.085, .120), (.018, .014, .018), .004); G.tube([(s * .985, -.03, .02), (s * .985, -.03, .11)], [.022, .026], .006, flat=(Y, 1.6))
        volute(G, s * .165, .105, .078, -.070, 1.3, s, 0.); G.tube([(s * .235, -.040, .060), (s * .33, -.045, .035), (s * .44, -.042, .070), (s * .47, -.040, .120), (s * .42, -.040, .140), (s * .385, -.040, .110)], [.018, .018, .017, .015, .012, .008], .004, sp=4)
        G.tube([(s * .46, -.040, .060), (s * .56, -.044, .025), (s * .67, -.040, .045), (s * .69, -.038, .080), (s * .655, -.036, .088)], [.015, .015, .014, .012, .008], .004, sp=4)
        for x, z, a, l in ((.29, .06, 58, .12), (.29, .06, 20, .13), (.52, .05, 62, .09), (.52, .05, 150, .09), (.72, .02, 20, .15), (.72, .02, 46, .08), (.37, .02, 118, .10)): leaf(G, (s * x, z), a if s > 0 else 180 - a, l, .040, .028, -.022)
    G.box((0, -.03, .008), (1.02, .06, .010), .003, .002)
    for i in range(9): a = 90 + (i - 4) * 23.; l = .36 - .034 * abs(i - 4) - .012 * max(0, abs(i - 4) - 2); r = math.radians(a); bend = -.18 * (i - 4); p = [V(0, -.030, .215), V(math.cos(r) * l * .45, -.052, .215 + math.sin(r) * l * .45), V(math.cos(r + bend * .5) * l * .82, -.055, .215 + math.sin(r + bend * .5) * l * .82), V(math.cos(r + bend) * l, -.034, .215 + math.sin(r + bend) * l)]; G.tube(p, [.014, .026, .033, .016], .003, sp=5, flat=(Y, .55)); G.tube([q + V(0, -.020, 0) for q in p[:3]] + [p[3] + V(0, -.012, 0)], [.005, .010, .013, .005], .003, cut=True, sp=5)      # the shell-like palmette: nine hollowed lobes
    G.ell((0, -.050, .205), (.060, .040, .045), .008); G.rough(.0008, 60, 1); return G.mesh("crest", m, tris)
def torch(G, s, x, z0, z1, y=0.):
    """a torch in half relief: acorn foot, plate, fluted shaft with a broad ribbon wound round it, a collar, a flaring cup, leaves of flame"""
    L = z1 - z0; zz = z0 + L * A([0, .02, .05, .085, .10, .125, .135, .16, .19, .62, .625, .64, .655, .66, .68, .74, .785, .79, .81, .815]); rs = A([.010, .034, .042, .034, .030, .084, .084, .036, .044, .062, .072, .074, .072, .056, .056, .070, .094, .100, .100, .0]) * .92
    def f(P): a = np.arctan2(P[0] - s * x, y - P[1]); r = np.interp(P[2], zz, rs, left=-.05, right=-.05); r = r - .007 * (.5 + .5 * np.cos(a * 12)) * ((P[2] > zz[8]) & (P[2] < zz[9])) - .010 * (.5 + .5 * np.cos(a * 8)) * ((P[2] > zz[14]) & (P[2] < zz[16])); return (np.hypot(P[0] - s * x, P[1] - y) - r) * .7
    G.apply(V(s * x - .11, y - .11, z0 - .01), V(s * x + .11, .02, zz[-1] + .01), .003, f); top = zz[-1] - .012
    for i, (a, l, w) in enumerate(((90, .165, .062), (68, .150, .058), (112, .150, .058), (44, .125, .052), (136, .125, .052), (80, .105, .050), (103, .105, .050), (20, .095, .045), (160, .095, .045))): leaf(G, (s * x + .055 * math.cos(math.radians(a)), top), a, l, w, .040, y - .030 - .020 * (i in (5, 6)), .8)
    q = z0 + L * .44; tilt = math.radians(24) * s      # the ribbon: once round the shaft, its end flying down on the outer side
    G.apply(V(s * x - .10, y - .10, q - .12), V(s * x + .10, .0, q + .12), .002, lambda P: np.maximum(np.abs((P[2] - q) * math.cos(tilt) + (P[0] - s * x) * math.sin(tilt)) - .034, np.hypot(P[0] - s * x, P[1] - y) - .064))
    G.tube([(s * (x + .058), y - .012, q - .035), (s * (x + .100), y - .024, q - .090), (s * (x + .070), y - .016, q - .150), (s * (x + .100), y - .012, q - .210)], [.018, .026, .022, .008], .003, sp=5, flat=(Y, .5))
def alma(G, z, k, y=0.):
    """the throned figure of the college seal with three children at her knees, in low relief; z: the seat, k: size (1 = .56 m tall)"""
    E = lambda x, h, rx, ry, rz, a=0, e=.008: G.ell((x * k, y, z + h * k), (rx * k, ry * k, rz * k), e * k, rot(Y, a)); T = lambda p, r, fl=.8, e=.006, cut=False: G.tube([(x * k, y - d * k, z + h * k) for x, h, d in p], [q * k for q in r], e * k, cut=cut, sp=4, flat=(Y, fl))
    for s in (1, -1): T([(s * .115, .05, .0), (s * .125, .20, .002), (s * .130, .34, .002)], [.016, .016, .018]); T([(s * .035, .365, .0), (s * .095, .385, .0), (s * .150, .345, .0)], [.030, .034, .022], .5)      # high-backed throne with rounded wings
    E(0, .350, .062, .012, .062); E(0, .330, .035, .046, .046); E(0, .345, .042, .034, .046); E(0, .260, .022, .032, .034)      # disc behind her head, face, hair, neck
    E(0, .185, .076, .050, .080, e=.02); G.apply(V(-.14 * k, y - .10 * k, z - .23 * k), V(.14 * k, y + .01, z + .16 * k), .02 * k, lambda P: (np.sqrt((P[0] / (.072 + .045 * np.clip((.10 - (P[2] - z) / k) / .30, 0, 1))) ** 2 + ((P[1] - y) / .066) ** 2) - k) * .055)      # bodice; the long robe falls straight to the step
    for i in range(8): x = -.095 + .027 * i; T([(x * .55, .10, .056), (x * .85, -.05, .066), (x * 1.08, -.215, .056)], [.004, .007, .008], .9, .004, True)
    T([(-.060, .02, .066), (0, -.030, .076), (.062, .015, .066)], [.012, .016, .012]); T([(-.066, .06, .06), (.010, .015, .074), (.075, .055, .06)], [.010, .013, .010])      # the cloak over her knees
    for s in (1, -1): T([(s * .070, .225, .022), (s * .120, .165, .044), (s * .178, .195, .042), (s * .215, .250, .030)], [.028, .027, .021, .013]); E(s * .222, .268, .018, .024, .018); T([(s * .105, .175, .030), (s * .145, .105, .036), (s * .135, .03, .028)], [.022, .026, .012])      # arms held out with hanging sleeves
    G.box((.262 * k, y - .014 * k, z + .295 * k), (.048 * k, .018 * k, .034 * k), .004, .004, rot(Y, -10))      # the open book
    for x, h, q, u in ((-.200, -.120, 1.05, -1), (.185, -.140, .95, 1), (.275, -.135, 1.0, -1)):      # children: head, body, legs, one arm up
        e = lambda dx, dh, rx, ry, rz, a=0: E(x + dx * q, h + dh * q, rx * q, ry * q, rz * q, a, .010); e(0, .135, .026, .038, .029); e(0, .100, .014, .024, .014); e(0, .055, .036, .040, .046); e(0, .005, .030, .038, .032); e(-.015, -.045, .016, .032, .052, 6); e(.017, -.045, .016, .032, .052, -8); T([(x + .024 * u * q, h + .080 * q, .02), (x + .062 * u * q, h + .115 * q, .030), (x + .060 * u * q, h + .165 * q, .024)], [.012, .011, .009]); T([(x - .026 * u * q, h + .080 * q, .02), (x - .046 * u * q, h + .035 * q, .034), (x - .030 * u * q, h + .005 * q, .040)], [.012, .011, .009])
    G.box((0, y, z - .235 * k), (.33 * k, .036 * k, .014 * k), .003, .003); G.box((0, y, z - .275 * k), (.27 * k, .022 * k, .026 * k), .002, .002)
def rays(G, x, z, r0, r1, n, a0, a1, y):
    for i in range(n): a = math.radians(a0 + (a1 - a0) * i / (n - 1)); q = r1 * (1 if i % 2 else .80); G.tube([(x + r0 * math.cos(a), y, z + r0 * math.sin(a)), (x + q * math.cos(a), y, z + q * math.sin(a))], [.0055, .0022], .001, sp=2)
def letters_on(b, txt, cap, way, y, depth=.004, wide=1.):
    """capitals set along a line: way(t) -> (x, z, angle of the foot line in degrees), t in metres from its middle"""
    adv = {" ": .42, "·": .42, "I": .46, "M": 1.04, "N": .92, "O": .98, "G": .92, "C": .86, "V": .84, "A": .86, "R": .78, "L": .66, "E": .64, "S": .62, "T": .76, "B": .70, "D": .92, "U": .88, "P": .72, "&": .95, "1": .46, "2": .70}; w = [adv.get(c, .8) * cap * 1.12 * wide for c in txt]; t = -sum(w) / 2
    for c, k in zip(txt, w):
        x, z, a = way(t + k / 2); t += k
        if c == " ": continue
        b.at(rot(Y, -a), (x, y(x, z) if callable(y) else y, z)); d = {"·": (.16, .16), "I": (.13, 1.), "M": (.92, 1.), "O": (.88, 1.), "N": (.76, 1.), "G": (.80, 1.), "C": (.74, 1.), "V": (.76, 1.), "A": (.76, 1.), "R": (.64, 1.), "L": (.54, 1.), "E": (.50, 1.), "S": (.48, 1.), "T": (.66, 1.), "B": (.56, 1.), "D": (.78, 1.), "U": (.72, 1.), "P": (.56, 1.), "&": (.80, 1.), "1": (.22, 1.), "2": (.52, 1.)}[c]; b.text(c, 1, (0, 0, 0), depth, 1., (d[0] * cap, d[1] * cap), res=1)
    b.at()
def bbox(G): return G.lo + .02, G.lo + G.h * (G.n - 1) - .02
def seal(tris, top, foot):
    G = Grid((-.68, -.17, -.52), (.68, .03, 1.16), .0066); m = mat("LIMESTONE", LS); b = V(-.47, -.12, -.47), V(.47, .02, .47)
    drum(G, 0, 0, .432, -.026, .01, .003); G.apply(*b, .002, ringed(.420, .020, .062)); G.apply(*b, .002, ringed(.330, .010, .040, y=-.010)); drum(G, 0, 0, .322, -.09, -.004, .003, True)
    G.apply(*b, .002, lambda P: np.hypot(np.hypot(P[0], P[2]) - .454, P[1] + .016) - .0145 - .0045 * np.cos(np.arctan2(P[0], P[2]) * 84))      # the cord of beads round it
    alma(G, -.045, .86, .000); rays(G, 0, .335, .030, .070, 15, -165, -15, -.026); G.ell((0, -.024, .345), (.075, .012, .034), .010); G.ell((-.075, -.022, .335), (.045, .010, .022), .010); G.ell((.075, -.022, .335), (.045, .010, .022), .010)      # the name in its cloud
    for s in (1, -1):
        torch(G, s, .545, -.46, .50); G.tube([(s * .02, -.018, -.485), (s * .22, -.018, -.470), (s * .40, -.018, -.385), (s * .455, -.018, -.265)], [.010, .010, .008, .005], .003, sp=5)
        for x, z, a in ((.08, -.483, 14), (.17, -.478, 28), (.26, -.455, 38), (.34, -.420, 52), (.41, -.365, 66)):
            for da in (24, -22): g = a + da; leaf(G, (s * x, z), g if s > 0 else 180 - g, .115, .042, .024, -.008)
    # in the band of the coping a tablet like an unrolled paper in three folds; above it a plinth and two scrolls that carry a crown with orb and cross
    fold = lambda x: .012 * (np.abs(x) < .21) + .010 * np.where(np.abs(x) > .21, np.cos((np.abs(x) - .21) * 14), 0) + .004 * np.sin(x * 47)
    G.apply(V(-.64, -.15, .46), V(.64, .02, .70), .002, lambda P: np.maximum(np.maximum(np.abs(P[2] - .578) - .072 - .005 * np.sin(P[0] * 21) - .004 * np.sin(P[0] * 53) + .010 * (np.abs(np.abs(P[0]) - .215) < .008), np.abs(P[0]) - .612 - .008 * np.sin(P[2] * 60)), np.abs(P[1] + .055) - .040 - fold(P[0])) * .8)
    for i in range(15): x = -.54 + .077 * i; G.tube([(x, -.112 - .5 * fold(np.float64(x)), .545), (x + .010 * (i % 3 - 1), -.112 - .5 * fold(np.float64(x)), .610)], [.004, .004], .001, cut=True) if abs(abs(x) - .215) > .03 else None      # its worn writing
    G.box((0, -.055, .716), (.625, .060, .020), .004, .003)
    way = spline(A([(.115, .960), (.170, .935), (.260, .875), (.370, .790), (.480, .752), (.560, .765)], float), 8); f = lambda x: np.interp(x, way[:, 0], way[:, 1])
    G.apply(V(-.56, -.07, .72), V(.56, -.0, .98), .003, lambda P: np.maximum(np.maximum((P[2] - f(np.abs(P[0]))) * .8, .72 - P[2]), np.maximum(np.abs(P[1] + .035) - .025, np.abs(P[0]) - .55)))      # a thin web behind the scrolls
    for s in (1, -1):
        G.tube([(s * x, -.060, z - .010) for x, z in way[::4]], [.024] * len(way[::4]), .004, flat=(Y, 1.9)); volute(G, s * .180, .832, .088, -.105, 1.3, s, PI / 2); volute(G, s * .590, .778, .044, -.105, 1.0, -s, -PI / 2)
        for x, z, a, l in ((.265, .80, -8, .16), (.290, .77, 6, .20)): leaf(G, (s * x, z), a if s > 0 else 180 - a, l, .040, .022, -.062)
        G.tube([(s * .045, -.070, .760), (s * .085, -.085, .850), (s * .128, -.080, .935), (s * .115, -.070, .990), (s * .065, -.060, .985), (s * .020, -.055, .955)], [.017, .020, .022, .022, .018, .012], .004, sp=5, flat=(Y, 1.2))      # the side straps, bowed out at the top
        G.tube([(s * .115, -.040, .760), (s * .150, -.045, .860), (s * .155, -.045, .945), (s * .110, -.045, .985)], [.012, .016, .018, .014], .004, sp=4)
    G.apply(V(-.07, -.13, .74), V(.07, -.03, 1.03), .004, lambda P: np.maximum(np.maximum((np.abs(P[0]) - np.interp(P[2], [.76, 1.00], [.024, .046])) * .95, np.abs(P[2] - .885) - .135), np.abs(P[1] + .085) - .024))      # the middle strap widens upward like a keystone
    G.box((0, -.062, .755), (.130, .040, .030), .008, .004)
    for x in (-.095, 0, .095): G.ell((x, -.112, .768), (.017, .017, .017), .002)
    G.ell((0, -.075, 1.055), (.032, .032, .032), .004); G.box((0, -.075, 1.100), (.017, .017, .045), .003, .003); G.box((0, -.075, 1.075), (.055, .016, .018), .003, .003)
    G.rough(.0007, 60, 9); L = G.mesh("seal", m, tris); t = Build(); t.mat(m); R = .366; arc = lambda c, r, up: (lambda t: (r * math.sin(math.radians(c) + t / r), r * math.cos(math.radians(c) + t / r), -c - math.degrees(t / r)))
    letters_on(t, top, .050, arc(-72, R, 1), -.028); letters_on(t, foot, .050, arc(98, R, 1), -.028); return [[L[0], t.obj("words")], [L[1]], [L[2]]]
def oval(tris):
    """origin on the wall at the middle of the oval opening: a thick shield that stands out before the cap of the wall by D, its field a little domed, a sloping band with the large letters round it; the torches stay on the wall (winter film 1332, 1348)"""
    D = .115; G = Grid((-.68, -.21 - D, -.70), (.68, .03, 1.02), .0070); m = mat("LIMESTONE", LS); rx, rz = .345, .525; b = bbox(G); el = lambda P, a, c: (np.sqrt((P[0] / a) ** 2 + (P[2] / c) ** 2) - 1) * a * c / np.sqrt((c * P[0] / np.maximum(np.hypot(P[0], P[2]), 1e-4)) ** 2 * 1. + (a * P[2] / np.maximum(np.hypot(P[0], P[2]), 1e-4)) ** 2) * .85
    edge = lambda P: np.where(P[2] < 0, el(P, .440, .625), np.hypot(np.abs(P[0]) + .20, np.maximum(P[2] - .21, 0)) - .640); frame_ = lambda P: np.maximum(edge(P), np.abs(P[1] + .035 + D / 2) - .045 - D / 2)      # half an oval below, a pointed arch above
    G.apply(*b, .004, frame_); G.apply(*b, .003, lambda P: np.hypot(edge(P) + .020, P[1] + .080 + D) - .022); G.apply(*b, .003, lambda P: np.hypot(edge(P) + .008, P[1] + .045 + D) - .010, cut=True); deep = lambda P: D + .020 + .020 * np.clip(1 - (P[0] / .275) ** 2 - (P[2] / .455) ** 2, 0, 1) + .044 * np.clip((el(P, rx, rz) + .070) / .070, 0, 1); floor = lambda P: P[1] + deep(P); G.apply(*b, .003, lambda P: np.maximum(el(P, rx, rz), floor(P)), cut=True); G.apply(*b, .002, lambda P: np.hypot(el(P, rx + .014, rz + .014), (P[1] + .078 + D) * .8) - .016)
    G.apply(*b, .002, lambda P: np.maximum(np.abs(el(P, rx - .072, rz - .072)) - .004, np.abs(P[1] + .024 + D) - .010))
    alma(G, -.095, .86, -.041 - D); G.ell((0, -.074 - D, .205), (.029, .026, .036), .006); rays(G, 0, .385, .030, .130, 13, -172, -8, -.032 - D); G.ell((0, -.026 - D, .385), (.050, .012, .022), .003); G.tube([(-.215, -.030 - D, -.255), (-.10, -.038 - D, -.232), (.03, -.040 - D, -.222), (.13, -.037 - D, -.228), (.225, -.030 - D, -.215)], [.013, .015, .016, .015, .013], .004, sp=4); rays(G, .180, -.200, .030, .062, 7, 0, 180, -.034 - D);
    # the head of the frame: an open book between two scrolls, a roundel with a cross on either side, leaves down the shoulders, a palmette on the point
    G.box((0, -.085 - D, .675), (.108, .020, .085), .008, .006); [G.tube([(x, y - D, .592), (x, y - D, .758)], [.031, .031], .003, flat=(Y, 1.2)) for x, y in ((-.084, -.098), (-.029, -.112), (.029, -.112), (.084, -.098))]
    for s in (1, -1):
        volute(G, s * .150, .728, .025, -.130 - D, 1.1, s, 0.); volute(G, s * .150, .590, .028, -.125 - D, 1.1, -s, 0.); G.tube([(s * .128, -.105 - D, .735), (s * .132, -.105 - D, .68), (s * .138, -.105 - D, .620)], [.013, .015, .013], .004, sp=4)
        drum(G, s * .215, .650, .052, -.105 - D, -.05 - D, .004); drum(G, s * .215, .650, .040, -.12 - D, -.092 - D, .002, True); G.tube([(s * .215 - .036, -.098 - D, .650), (s * .215 + .036, -.098 - D, .650)], [.008] * 2, .002); G.tube([(s * .215, -.098 - D, .614), (s * .215, -.098 - D, .686)], [.008] * 2, .002)
        for x, z, a, l in ((.27, .59, -62, .13), (.285, .56, -95, .13), (.33, .47, -72, .14), (.37, .36, -80, .14), (.30, .50, -112, .10)): leaf(G, (s * (x - .022), z - .010), a if s > 0 else 180 - a, l * .92, .052, .030, -.080 - D)
        torch(G, s, .545, -.565, .40)
        for x, z, a in ((.33, -.545, 40), (.41, -.465, 56), (.46, -.370, 72)):
            for da in (24, -22): g = a + da; leaf(G, (s * x, z), g if s > 0 else 180 - g, .110, .038, .022, -.004)
    for i in range(5): a = 90 + (i - 2) * 38.; leaf(G, (0, .800), a, .150 - .012 * abs(i - 2), .058, .034, -.050 - D * .8)
    G.ell((0, -.075 - D * .8, .812), (.030, .026, .022), .004); G.rough(.0008, 55, 6); L = G.mesh("oval", m, tris); t = Build(); t.mat(m); 
    def way(c, rx, rz):      # along an oval, clockwise from the top
        th = np.linspace(0, 2 * PI, 721); q = np.stack([rx * np.sin(th), rz * np.cos(th)], 1); W = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
        def f(u): v = (W[-1] * c + u) % W[-1]; i = min(int(np.searchsorted(W, v, side="right")) - 1, 719); g = q[i + 1] - q[i]; return q[i][0], q[i][1], math.degrees(math.atan2(g[1], g[0]))
        return f
    on = lambda up: lambda x, z: -float(deep([np.array(x), 0, np.array(z)])) - up      # letters lie on the curved field
    letters_on(t, "IN·LUMINE·TUO", .034, way(.862, .245, .425), on(.008)); letters_on(t, "VIDEBIMUS·LUMEN", .034, way(.152, .245, .425), on(.008))
    for x, c in (("EBORACI", .800), ("IN·AMERICA", .175), ("SIGILLVM", .375), ("COLLEGII", .490), ("NOVI", .610)): letters_on(t, x, .046, way(c, .300, .480), on(.010))
    for x, z, h in (("I·PET·II·1·2", -.318, .034), ("&C", -.375, .034)): letters_on(t, x, h, lambda u, z=z: (u, z, 0.), on(.008))
    return [[L[0], t.obj("words")], [L[1]], [L[2]]]
def crust(k0, k1, hollow=.35, up=.12):
    """black crust in the hollows and on undersides, paler where rain runs over; k0, k1: how dark the deepest and the freest places are"""
    def f(P, N, ao): a = np.asarray(ao, float).reshape(-1) if np.ndim(ao) else np.ones(len(P)); n = noise(P, 7.); k = k0 + (k1 - k0) * np.clip((a - hollow) / (1 - hollow), 0, 1) ** 1.3 * (.80 + .35 * n) + up * np.clip(N[:, 2], 0, 1) - .10 * np.clip(-N[:, 2], 0, 1); return np.clip(k, .16, 1.05)[:, None] * A([1., .985, .96])
    return f
M = {"ham_cap": (lambda: cap([15000, 3600, 800]), (17, 55, 400), dict(ao=.8, paint=crust(.24, .80, .30, .20))), "ham_shaft": (lambda: [shaft(i) for i in range(3)], (33, 113, 1e9), dict(ao=.8, paint=rust)),
     "ham_mask": (lambda: mask([9000, 2200, 420]), (17, 50, 400), dict(ao=.3, paint=crust(.30, .62))), "ham_mask_l": (lambda: mask([9000, 2200, 420], True), (17, 50, 400), dict(ao=.3, paint=crust(.30, .62))), "ham_roundel": (lambda: roundel([8000, 1900, 380]), (17, 50, 400), dict(ao=.3, paint=None)), "ham_rose": (lambda: rosette([1200, 350, 60]), (13, 34, 200), dict(ao=.4)),
     "ham_leaves": (lambda: leaves([2400, 600, 90]), (15, 40, 200), dict(ao=.5)), "ham_eggs": (lambda: eggs([1800, 460, 80]), (15, 40, 200), dict(ao=.7)), "ham_crest2": (lambda: crest([9000, 2100, 420]), (16, 45, 300), dict(ao=.6)),
     "ham_seal_l": (lambda: seal([15000, 3600, 700], "IN AMERICA", "SIGILLVM · COLLEGII · REGALIS"), (15, 45, 350), dict(ao=.45, paint=crust(.50, 1.05))), "ham_seal_r": (lambda: seal([15000, 3600, 700], "NOVI   EBORACI", "SIGILLVM · COLLEGII · COLVMBIAE"), (15, 45, 350), dict(ao=.45, paint=crust(.50, 1.05))), "ham_seal_m": (lambda: oval([16000, 3900, 800]), (15, 45, 350), dict(ao=.45, paint=None))}
def leafy(P, N, ao): q = np.hypot(P[:, 0], P[:, 2]); c = crust(.26, .50)(P, N, ao); return np.where((q < .33)[:, None], np.where((q < .125)[:, None], c * 1.1, A([.95, .93, .90])), np.where((np.abs(P[:, 1] + .009) < .004)[:, None], c * 1.35, c))
def ovaled(P, N, ao):
    q = np.sqrt((P[:, 0] / .345) ** 2 + (P[:, 2] / .525) ** 2); g = np.sqrt((P[:, 0] / .275) ** 2 + (P[:, 2] / .455) ** 2); c = crust(.40, .75)(P, N, ao); n = noise(P, 9.)[:, None]
    field = crust(.62, 1.05)(P, N, ao) * A([1., .955, .86]); band = crust(.30, .62)(P, N, ao) * (.72 + .5 * n); t = np.clip((g - .97) / .06, 0, 1)[:, None]      # the pale field, yellowed; soot lies in the sloping band
    return np.where((q < 1.)[:, None], field * (1 - t) + band * t, np.where((np.abs(P[:, 0]) > .455)[:, None], crust(.50, 1.05)(P, N, ao) * .85, c))
M["ham_roundel"][2]["paint"] = leafy; M["ham_seal_m"][2]["paint"] = ovaled
if __name__ == "__main__":
    want, shot = args()
    for n, (f, dist, kw) in M.items():
        if want and n not in want: continue
        reset(); o = f(); ship(n, o, dist=dist, ground=False, **kw)
        if shot:
            o = [q if isinstance(q, (list, tuple)) else [q] for q in o]
            for l in o[1:]:
                for q in l: q.location.x = 1e3; q.hide_render = True
            if n == "ham_cap": preview(f"{shot}/{n}.png", o[0], cam=(.35, -3.6, -4.2), look=(0, 0, -.40), res=(1100, 800), samples=12); continue
            lo = A([list(c) for c in o[0][0].bound_box]).min(0); hi = A([list(c) for c in o[0][0].bound_box]).max(0); c = (lo + hi) / 2; r = max(hi[0] - lo[0], (hi[2] - lo[2]) * 1.3); preview(f"{shot}/{n}.png", o[0], cam=(c[0], -r * 1.5, c[2] - r * .55), look=tuple(c), res=(1000, 760), samples=12)
