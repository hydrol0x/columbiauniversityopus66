"""Carvings and ironwork of the west door of Philosophy Hall:  blender -b --python tools/blender/b_philosophy_front.py -- assets/models [names] [--shot DIR]
  phw_band, phw_band_l   right and left half of the white marble surround: a jamb with a candelabrum in low relief, over it half the arch with sunk roundels and two groups of children; origin on the wall at the middle of the arch, at the springing
  phw_key      the console at the crown: moulded cap with a palmette, fluted flanks, acanthus down the front, a bolster at its foot; origin on the wall at the middle of the arch, at the crown of the light (z = +1.63 over the springing)
  phw_strip    carved pilaster at either side of the pair of windows above; phw_mid the one between them: origin at the foot
  phw_fan      cast iron in the head of the arch: ten ribs with pairs of spirals between staves, a border of palmettes in rings, a wave scroll along the beam, two leafy heads on the reeded pilasters; origin at the springing
Measured in the winter film at 1082 s, set upright with a camera solved on ten points of the front, the jambs also in the summer film at 1746 and 1750 s. Fronts face -Y, the wall lies at y = 0."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sculptlib import *
from b_hamilton_front import crust
MB = (246, 244, 238); Y = (0, 1, 0); RO, RL = 2.25, 1.63
# ---- low relief as a height over the field: u across, v along the strip ---------------------------------------------------
def vase(u, v, pts, h, flat=4):
    z, w = zip(*pts); W = np.interp(v, z, w, left=0, right=0); q = np.abs(u) / np.maximum(W, 1e-4); return np.where(W > .001, h * np.clip(1 - q ** flat, 0, 1) ** .5, 0)
def bar(u, v, z, w, t, h, e=.004): return h * smooth((w - np.abs(u)) / e + .5) * smooth((t / 2 - np.abs(v - z)) / e + .5)
def rays(u, v, c, r0, r1, n, h, a0=0., a1=2 * PI, tip=.5):
    q = np.hypot(u - c[0], v - c[1]); a = np.mod(np.arctan2(v - c[1], u - c[0]) - a0, 2 * PI); m = a < a1 + 1e-6; w = np.abs(np.mod(a * n / (a1 if a1 < 6 else 2 * PI), 1) - .5) * 2; R = r1 * (1 - tip * w ** 2 * .4); return np.where(m & (q > r0) & (q < R), h * np.clip(1 - w ** 2, 0, 1) ** .5 * (1 - .5 * (q / r1) ** 4), 0)
def boss(u, v, c, r, sunk=.030, face=True):
    """a round hollow with a raised rim, in it a small head or flower"""
    q = np.hypot(u - c[0], v - c[1]) / r; d = -sunk * smooth((.92 - q) / .06) + .010 * np.exp(-((q - 1.02) / .07) ** 2)
    if face: d = d + (sunk + .012) * np.sqrt(np.clip(1 - (q / .55) ** 2, 0, 1)) + .010 * np.cos(6 * np.arctan2(v - c[1], u - c[0])) * np.exp(-((q - .5) / .14) ** 2)
    return d
def leafy(u, v, z0, z1, w, h, n, seed=0):
    """a stem with pairs of curled leaves that lean outwards and up"""
    L = (z1 - z0) / n; k = np.floor((v - z0) / L); t = np.mod((v - z0) / L, 1); s = np.abs(u); c = w * .10 + w * .90 * t ** .8; d = np.abs(s - c * .78); lf = np.clip(1 - (d / (w * .30 * (1.05 - .55 * t))) ** 2, 0, 1) ** .5 * (.7 + .3 * np.cos(38 * (s / w - t))); st = np.exp(-(s / (w * .11)) ** 4); return np.where((v > z0) & (v < z1), h * np.maximum(lf * (s < w), st * .8), 0)
def comb(u, v, L, low=.62):      # hollows add, reliefs take the higher; low: the relief is a flat one
    up = np.zeros(np.broadcast(u, v).shape); dn = np.zeros_like(up)
    for q in L: up = np.maximum(up, q); dn = np.minimum(dn, q)
    return np.where(dn < -.0005, dn + up, up) * low
def jamb(u, v):
    """v: height over the springing, down to -5.10; heights read at 1746 s"""
    L = [bar(u, v, -.02, .165, .010, .006), bar(u, v, -.30, .165, .010, .006), bar(np.abs(u) - .155, v, -.16, .005, .28, .006), boss(u, v, (0, -.16), .055, .0) + rays(u, v, (0, -.16), .02, .07, 6, .012)]
    L += [vase(u, v, [(-.45, .02), (-.42, .055), (-.37, .065), (-.36, .02), (-.33, .10), (-.32, .10)], .028), rays(u, v, (0, -.46), .02, .10, 9, .020, PI, PI)]
    L += [vase(u, v, [(-1.03, .035), (-1.00, .06), (-.90, .100), (-.78, .118), (-.66, .100), (-.625, .110), (-.62, .138), (-.585, .138), (-.58, .11)], .040), rays(u, v, (0, -.98), .02, .16, 9, .012, 0, PI), bar(np.abs(u) - .125, v, -.70, .009, .16, .030)]
    L += [boss(u, v, (0, -1.24), .135, .034), leafy(u, v, -1.56, -1.40, .11, .022, 1), bar(u, v, -1.60, .115, .022, .024), bar(u, v, -1.64, .080, .016, .016)]
    L += [vase(u, v, [(-1.98, .03), (-1.955, .085), (-1.93, .10), (-1.80, .125), (-1.785, .15), (-1.74, .15), (-1.735, .12)], .040), bar(np.abs(u) - .140, v, -1.85, .009, .13, .032), bar(u, v, -2.05, .135, .018, .022), rays(u, v, (0, -1.98), .02, .09, 7, .016, PI, PI)]
    L += [boss(u, v, (0, -2.27), .155, .016), leafy(u, v, -2.62, -2.44, .145, .024, 1), vase(u, v, [(-2.80, .03), (-2.76, .055), (-2.68, .06), (-2.64, .03)], .030), bar(np.abs(u) - .05, v, -2.72, .010, .10, .034)]
    L += [vase(u, v, [(-3.16, .03), (-3.12, .065), (-3.0, .10), (-2.86, .095), (-2.82, .04)], .036, 3), rays(u, v, (0, -3.10), .02, .14, 7, .010, 0, PI), bar(u, v, -3.19, .080, .018, .022), bar(u, v, -3.24, .105, .016, .016)]
    L += [boss(u, v, (0, -3.43), .155, .020), bar(u, v, -3.61, .140, .014, .018), vase(u, v, [(-3.86, .06), (-3.84, .075), (-3.80, .075), (-3.79, .07), (-3.70, .125), (-3.68, .135), (-3.655, .135)], .034), bar(np.abs(u) - .13, v, -3.74, .009, .10, .028)]
    L += [vase(u, v, [(-4.16, .035), (-4.12, .075), (-4.02, .090), (-3.93, .060), (-3.89, .045)], .030, 3), leafy(u, v, -4.14, -3.94, .09, .038, 1), vase(u, v, [(-4.37, .055), (-4.35, .075), (-4.27, .095), (-4.255, .12), (-4.22, .12)], .040), bar(np.abs(u) - .105, v, -4.31, .009, .10, .034)]
    L += [leafy(u, v, -4.52, -4.38, .10, .030, 1), vase(u, v, [(-4.93, .05), (-4.915, .085), (-4.88, .085), (-4.86, .075), (-4.70, .115), (-4.56, .13), (-4.53, .06)], .040, 3)] + [np.maximum(0, .020 * np.sqrt(np.clip(1 - ((np.abs(u) - .165) / .012) ** 2 - ((v + 4.58 + .055 * k) / .020) ** 2, 0, 1))) for k in range(7)] + [bar(u, v, -5.03, .125, .020, .024)]
    return comb(u, v, L)
def band(tris, flip=False):
    face = lambda o: .068 + (o + .15) * .0809; out = []; um = -.375      # middle of the field, from the outer edge
    def edge(o): return -.010 * np.exp(-((o + .165) / .006) ** 2) - .006 * np.exp(-((o + .600) / .005) ** 2)
    m = mat("LIMESTONE", MB); t0, t1 = tris
    G = Grid((RL - .01, -.135, -5.16), (RO - .10, .032, .01), .0056)
    def f(P): o = P[0] - RO; u = o - um; v = P[2]; j = sum(-.007 * np.exp(-((v - z) / .0045) ** 2) for z in (-.34, -1.08, -2.08, -3.62, -4.42)); return np.maximum(np.maximum(np.maximum((-P[1] - face(o) - jamb(u, v) - edge(o) - j) * .7, P[1] - .020), np.maximum(RL - P[0], P[0] - RO + .152)), -5.13 - v)
    G.apply(G.lo, G.lo + G.h * G.n, 0, f); G.f = np.maximum(G.f, (G.lo[2] + G.h * np.arange(G.n[2]))[None, None, :].astype(np.float32) - .0); G.rough(.0009, 45, 4); out.append(G.mesh("jamb", m, t0))
    G = Grid((-.01, -.150, -.01), (RO - .10, .032, RO - .10), .0056); rm = RO + um
    def a(P):
        r = np.hypot(P[0], P[2]); t = np.degrees(np.arctan2(P[2], P[0])); o = r - RO; u = o - um; v = np.radians(t) * rm; L = [boss(u, v, (0, math.radians(65.5) * rm), .130, .036), boss(u, v, (0, math.radians(30.) * rm), .150, .012), leafy(u, v, math.radians(1.5) * rm, math.radians(21) * rm, .13, .026, 4), rays(u, v, (0, math.radians(12) * rm), .03, .085, 8, .030)]
        j = sum(-.007 * np.exp(-((t - z) * PI / 180 * rm / .0045) ** 2) for z in (23., 38., 57.5, 72.)); return np.maximum(np.maximum(np.maximum((-P[1] - face(o) - comb(u, v, L) - edge(o) - j) * .7, P[1] - .020), np.maximum(RL - r, r - RO + .152)), np.maximum(-P[0], -P[2]))
    G.apply(G.lo, G.lo + G.h * G.n, 0, a)
    def child(r, t, s, up, seed):      # a chubby winged child, head up, one arm raised to a garland; s: height
        t = math.radians(t); c = V(r * math.cos(t), -face(r - RO) - .010, r * math.sin(t)); g = math.radians(up); X = V(math.cos(g), 0, math.sin(g)); Z = V(-math.sin(g), 0, math.cos(g)); q = lambda x, y, z: c + (X * x + Z * z) * s + V(0, -y * s, 0); R = np.stack([X, V(0, 1, 0), Z], 1); k = seed
        G.ell(q(.0, .12, .36), (s * .105, s * .115, s * .125), .003); G.ell(q(0, .13, .41), (s * .115, s * .10, s * .095), .006); G.ell(q(.0, .235, .345), (s * .02, s * .02, s * .025), .004)      # head, curls, nose
        for x in (-.04, .04): G.ell(q(x, .235, .375), (s * .018, s * .02, s * .012), .002, None, True)
        G.ell(q(0, .09, .10), (s * .13, s * .12, s * .17), .010, R); G.ell(q(.02 * k, .10, -.06), (s * .135, s * .12, s * .12), .010, R)
        for e in (-1, 1):
            G.tube([q(e * .10, .09, .20), q(e * .24, .12, .16 + .10 * (e == k)), q(e * .27, .12, .02 + .36 * (e == k))], [s * .075, s * .068, s * .050], .006, sp=3); G.tube([q(e * .07, .10, -.12), q(e * .15, .15, -.28), q(e * .10 + .10 * k, .08, -.45), q(e * .14 + .10 * k, .13, -.47)], [s * .105, s * .092, s * .062, s * .045], .008, sp=3)
            for i, (a, l) in enumerate(((62, .34), (38, .36), (14, .32))): b = math.radians(a); G.tube([q(e * .10, .02, .20), q(e * (.10 + l * .55 * math.cos(b)), .06, .20 + l * .55 * math.sin(b)), q(e * (.10 + l * math.cos(b)), .02, .20 + l * math.sin(b))], [s * .05, s * .085, s * .035], .003, sp=3, flat=(Y, .6))
    child(rm - .005, 78.5, .40, -8, 1); child(rm + .015, 52., .335, -26, -1); child(rm - .015, 43.5, .345, -44, 1)
    for t in (40.5, 47.5, 54.5, 75., 83.): c = V((rm - .10) * math.cos(math.radians(t)), -.052, (rm - .10) * math.sin(math.radians(t))); [G.ell(c + V(.03 * math.cos(b), -.012 * (1 + math.sin(b * 3)), .03 * math.sin(b)), .024, .004) for b in np.arange(6) * PI / 3]; G.ell(c + V(0, -.018, 0), .030, .004)      # fruit
    G.f = np.maximum(G.f, -(G.lo[0] + G.h * np.arange(G.n[0]))[:, None, None].astype(np.float32)); G.rough(.0010, 45, 7); out.append(G.mesh("arch", m, t1))
    for l in range(3):
        for o in (out[0][l], out[1][l]):
            if flip:
                me = o.data
                for q in me.vertices: q.co.x = -q.co.x
                me.flip_normals(); me.update()
    return [[out[0][l], out[1][l]] for l in range(3)]
def key(tris):
    """z = 0 at the crown of the light, y towards the street; the cap stands 0.36 m out, the bolster 0.17 m"""
    G = Grid((-.42, -.47, -.12), (.42, .02, 1.02), .0062); m = mat("LIMESTONE", MB)
    prof = lambda z: np.interp(z, [-.02, .05, .16, .30, .45, .58, .64], [.150, .165, .150, .185, .260, .305, .300]); wid = lambda z: np.interp(z, [0, .64], [.150, .205])
    def body(P):
        z = P[2]; y = -P[1]; x = np.abs(P[0]); w = wid(z); fr = prof(z); u = x / w; rib = .020 * np.cos(np.clip((z - .1) * 42, -60, 60)) * (u > .985); lip = .028 * np.exp(-((u - .88) / .10) ** 2); t = np.mod(z * 5.2, 1); ac = .040 * np.clip(1 - (u / (.30 + .42 * t)) ** 2, 0, 1) ** .5 * (1.15 - .75 * t) * (.75 + .25 * np.cos(u * 15)) - .010 * np.exp(-(u / .06) ** 2)
        return np.maximum(np.maximum((y - fr + .030 - np.maximum(lip, ac)) * .6, (x - w - .006 * np.cos(z * 95) * (y > .03) * (y < fr - .05)) * .8), np.abs(z - .31) - .33)
    G.apply(V(-.24, -.37, -.03), V(.24, .02, .65), 0, body)
    for e in (-1, 1): G.tube([(e * .165, -.04, .08), (e * .175, -.12, .17), (e * .188, -.175, .34), (e * .196, -.22, .52)], [.028, .036, .042, .034], .006, sp=4)      # rolled flank
    G.tube([(-.205, -.115, .02), (.205, -.115, .02)], .046, .006); [G.tube([(x - .012, -.115, .02), (x + .012, -.115, .02)], .058, .003) for x in (-.20, -.11, .11, .20)]; G.ell((0, -.17, -.005), (.055, .035, .05), .006)
    for a in (-50, -25, 0, 25, 50): b = math.radians(a); G.tube([(0, -.165, .02), (.05 * math.sin(b), -.175, -.03), (.10 * math.sin(b), -.14, -.02 - .075 * math.cos(b))], [.016, .020, .008], .004, sp=3)
    def capz(z): return np.interp(z, [.62, .640, .645, .675, .680, .72, .735, .74, .775, .78], [.215, .225, .240, .240, .250, .285, .295, .315, .325, .325])
    G.apply(V(-.34, -.40, .62), V(.34, .02, .785), .0, lambda P: np.maximum(np.maximum(np.abs(P[0]) - capz(P[2]), -P[1] - capz(P[2]) - .065) * .7, np.abs(P[2] - .70) - .08))
    for i in range(11): x = -.225 + .045 * i; G.box((x, -.312, .660), (.013, .010, .016), .003, .002)
    G.box((0, -.13, .80), (.26, .15, .025), .01, .004)      # crest: a shell with a scroll at either side
    for a in np.linspace(-78, 78, 11): b = math.radians(a); l = .22 - .06 * abs(a) / 72; G.tube([(0, -.21, .83), (l * .55 * math.sin(b), -.245, .83 + l * .55 * math.cos(b)), (l * math.sin(b), -.215, .83 + l * math.cos(b))], [.012, .024, .015], .003, sp=3)
    G.ell((0, -.245, .835), (.030, .026, .028), .004)
    for e in (-1, 1): s = np.linspace(0, 2.4 * PI, 14); G.tube([(e * .02, -.225, .835), (e * .12, -.225, .85)] + [(e * (.185 + (.052 - .017 * q / PI) * math.sin(q)), -.225, .868 - (.052 - .017 * q / PI) * math.cos(q)) for q in s], [.014] * 2 + [.015] * 14, .003, sp=2)
    G.f = np.maximum(G.f, (G.lo[1] + G.h * np.arange(G.n[1]))[None, :, None].astype(np.float32) - .012); G.rough(.0012, 45, 3); return G.mesh("key", m, tris)
def strip(tris, mid=False):
    H = 3.28; w = .235 if mid else .205; fw = w - .062; G = Grid((-w - .02, -.12, -.01), (w + .02, .02, H + .01), .0048); m = mat("LIMESTONE", MB)
    def rel(u, v):
        if mid:
            L = [bar(u, v, .43, .125, .26, .016), bar(u, v, .28, .150, .022, .022), bar(u, v, .585, .115, .055, .022), bar(u, v, .625, .130, .014, .028)] + [rays(u - x, v, (0, .585), .0, .020, 4, .030) for x in (-.07, 0, .07)]
            L += [vase(u, v, [(.66, .04), (.70, .075), (.80, .105), (.92, .125), (.97, .125), (.98, .08)], .034, 3), rays(u, v, (0, .70), .02, .20, 9, .012, 0, PI), bar(u, v, 1.01, .140, .020, .030), bar(u, v, 1.10, .085, .10, .024), bar(u, v, 1.17, .105, .018, .028), leafy(u, v, 1.20, 1.52, .115, .028, 1), boss(u, v, (0, 1.70), .150, .030)]
            L += [vase(u, v, [(1.95, .05), (1.99, .08), (2.08, .125), (2.12, .125), (2.13, .09)], .036), bar(u, v, 2.165, .125, .045, .024), vase(u, v, [(2.21, .06), (2.24, .07), (2.32, .085), (2.45, .07), (2.55, .045), (2.60, .035)], .034, 3), vase(u, v, [(2.62, .035), (2.66, .06), (2.70, .04), (2.76, .04), (2.79, .09), (2.84, .10), (2.93, .115), (3.01, .135), (3.055, .150), (3.09, .150), (3.095, .11)], .040, 4), bar(np.abs(u) - .148, v, 2.90, .010, .28, .024), rays(u, v, (0, 2.80), .02, .20, 9, .010, 0, PI), leafy(u, v, 3.10, 3.17, .12, .018, 1)]
        else:
            q = np.hypot(u, v - .17); L = [np.where(v > .165, .020 * np.clip(np.cos((q - .055) * 2 * PI / .045), 0, 1) * (q < .145) * (q > .03), 0), leafy(u, v, .35, 1.50, .125, .026, 4, 1), leafy(u, v, 1.90, 3.02, .125, .026, 4, 2), boss(u, v, (0, 1.70), .150, .032), vase(u, v, [(3.0, .03), (3.06, .06), (3.12, .12), (3.16, .125)], .030)]
            L += [.034 * np.sqrt(np.clip(1 - (u ** 2 + (v - z) ** 2) / .034 ** 2, 0, 1)) - .030 * np.exp(-(u ** 2 + (v - z) ** 2) / .010 ** 2) for z in (.82, 1.14, 2.28, 2.60, 2.91)]
        return comb(u, v, L)
    def f(P):
        u, v = P[0], P[2]; e = np.minimum(w - np.abs(u), np.minimum(v - (.0 if not mid else .0), H - v)); in_ = np.minimum(fw - np.abs(u), np.minimum(v - (.06 if mid else .16), H - .07 - v)); d = -.020 * smooth(in_ / .010) - .012 * smooth((in_ + .030) / .006) + .006 * np.exp(-((in_ + .014) / .006) ** 2)
        r = rel(u, v); r = np.where((np.hypot(u, v - 1.70) < .16), r + .032, r); return np.maximum((-P[1] - .050 - d - r) * .7, np.maximum(-e, P[1] - .012))
    G.apply(G.lo, G.lo + G.h * G.n, 0, f); G.rough(.0008, 45, 5); return G.mesh("strip", m, tris)
def fan(lod):
    b = Build(); b.mat(mat("PAINT", (25, 26, 29))); sg = (6, 4, 3)[lod]; n = (9, 5, 3)[lod]; y0 = .015
    at = lambda r, a: (r * math.cos(a), r * math.sin(a))
    def tube(P, r, y=-.020, s=None): b.tube([(p[0], y + y0, p[1]) for p in P], r, s or sg, caps=False)
    def curl(c, R, a0, turns, s, r, y=-.022):      # spiral from its rim at angle a0 inwards; s: sense
        k = max(4, int(n * turns * 1.6)); t = np.linspace(0, 1, k); return [(c[0] + R * (1 - .78 * q) * math.cos(a0 + s * q * turns * 2 * PI), c[1] + R * (1 - .78 * q) * math.sin(a0 + s * q * turns * 2 * PI)) for q in t]
    def leaf(p, a, l, w, y=-.030):      # flat pointed leaf with a ridge
        c, s = math.cos(a), math.sin(a); q = lambda u, v, d: (p[0] + c * u - s * v, y + y0 + d, p[1] + s * u + c * v); A_, B, C, D, M_ = q(0, 0, 0), q(l * .55, w, .012), q(l, 0, .004), q(l * .55, -w, .012), q(l * .5, 0, -.012); [b.ngon(t) for t in ((A_, D, M_), (D, C, M_), (C, B, M_), (B, A_, M_))]
    def hoop(r, t, y, a0=0., a1=PI, dep=.03):      # flat ring with a moulded face
        k = (40, 18, 9)[lod]; T = np.linspace(a0, a1, k + 1); rows = [(r - t, y + dep), (r - t, y + .006), (r - t * .75, y), (r - t * .5, y + .010), (r - t * .25, y), (r, y + .006), (r, y + dep)] if lod == 0 else [(r - t, y + dep), (r - t, y), (r, y), (r, y + dep)]
        b.grid(np.array([[(q[0] * math.cos(a), q[1] + y0, q[0] * math.sin(a)) for a in T] for q in rows]))
    hoop(1.10, .075, -.070); hoop(1.62, .060, -.060); hoop(.115, .115, -.075, dep=.07)
    if lod == 0: hoop(.165, .020, -.050)
    N = 10
    for i in range(N + 1):      # ribs; every third one a turned stave with a bulb and a flame
        a = PI * min(max(i / N, .012), .988); p = [at(r, a) for r in (.12, .60)]; tube(p, [.010, .013], -.026)
    for i in range(N):
        a = PI * (i + .5) / N; stave = i in (1, 3, 6, 8); d = PI / N
        for e in (-1, 1): tube([at(.12, a + e * d * .22), at(.55, a + e * d * .25)], [.006, .010], -.014)
        if stave:
            P = [.12, .34, .40, .44, .50, .56, .60, .64, .70, .76]; R = [.009, .014, .030, .016, .040, .034, .016, .024, .020, .004]; tube([at(r, a) for r in P] if lod < 2 else [at(.12, a), at(.5, a), at(.76, a)], R if lod < 2 else [.01, .035, .005], -.040, max(sg, 4))
        else: tube([at(.12, a), at(.66, a)], [.010, .016], -.034)
        # a tulip of two scrolls that lean away from each other, a smaller pair in their lap, a leaf between
        for e in (-1, 1):
            if lod == 2: tube(curl(at(.905, a + e * d * .25), .070, a - e * PI / 2, .9, e, .009), .010); continue
            c = at(.915, a + e * d * .255); stem = [at(.55, a + e * d * .06), at(.68, a + e * d * .05), at(.80, a + e * d * .02)]; tube(stem + curl(c, .088, a - e * PI * .62, 1.7, e, .008), np.concatenate([[.010, .011, .011], np.linspace(.011, .007, max(4, int(n * 1.7 * 1.6)))]))
            c = at(.735, a + e * d * .33); tube([at(.60, a + e * d * .12), at(.66, a + e * d * .16)] + curl(c, .054, a - e * PI * .62, 1.4, e, .006), .0075, -.016)
        if lod < 2: leaf(at(.86, a), a, .13, .022); leaf(at(.86, a), a + .5, .07, .014); leaf(at(.86, a), a - .5, .07, .014)
        if lod == 0: q = at(1.0, a + d / 2); [tube(curl(q, .024, k * PI, .8, 1, .005), .005, -.012) for k in (0, 1)]
    B = 11      # border: palmettes in open rings, small spirals in the corners between
    for i in range(B):
        a = PI * (i + .5) / B; c = at(1.335, a); R = .150; tube(curl(c, R, a - PI / 2 + PI, .0, 1, .01) if False else [(c[0] + R * math.cos(t), c[1] + R * math.sin(t)) for t in np.linspace(a + PI + .55, a + 3 * PI - .55, (16, 9, 6)[lod])], .009, -.018)
        if lod < 2:
            for j in range(7): f = (j - 3) / 3 * 1.75; leaf(at(1.275, a), a + f, .185 - .050 * abs(j - 3) / 3 * 1.2, .017, -.026)
            for e in (-1, 1): tube(curl((c[0] - R * .72 * math.cos(a) + e * -.052 * math.sin(a) * 1.4, c[1] - R * .72 * math.sin(a) + e * .052 * math.cos(a) * 1.4), .038, a + PI / 2 * e, 1.3, e, .006), .007)
        if i + 1 < B:
            g = PI * (i + 1) / B
            for r in (1.175, 1.49):
                for e in (-1, 1): tube([at(1.105 if r < 1.3 else 1.585, g)] + curl(at(r, g + e * .030), .040, g + e * PI / 2, (1.3, .9, .7)[lod], -e, .006), .0075, -.014)
    # wave scroll along the beam under the fan: between -.165 and -.06
    K = (26, 26, 13)[lod]; s = 3.16 / K
    for i in range(K):
        x = -1.58 + s * (i + .5); e = 1 if x > 0 else -1; k = (12, 6, 4)[lod]; tube([(x - e * s * .62, -.150), (x - e * s * .30, -.135)] + [(x + e * (.034 * (1 - .6 * q)) * math.cos(PI * 1.05 - q * 1.35 * 2 * PI), -.110 + .034 * (1 - .6 * q) * math.sin(PI * 1.05 - q * 1.35 * 2 * PI)) for q in np.linspace(0, 1, k)], .0065, -.062)
    for e in (-1, 1):      # heads of the reeded pilasters: two rows of leaves, spirals at the corners, a flower
        xc = e * 1.325; w = .205
        if lod == 2: continue
        for row, (z, l, m) in enumerate(((-.600, .155, 4), (-.520, .190, 3))):
            for j in range(m):
                x = xc + (j - (m - 1) / 2) * (2 * w / m); W = w / m * .86; prev = None
                for k in range(5):
                    t = k / 4; zz = z + l * math.sin(t * 1.9) / .95; yy = -.030 - .010 * row - .050 * t ** 2 * 1.3; h = W * (.62 + .5 * math.sin(t * 2.7)) * (1 if k < 4 else .45); cur = [(x - h, yy + .012 + y0, zz), (x, yy - .006 + y0, zz), (x + h, yy + .012 + y0, zz)]
                    if prev: b.ngon([prev[0], prev[1], cur[1], cur[0]]); b.ngon([prev[1], prev[2], cur[2], cur[1]]); b.ngon([cur[0], cur[1], prev[1], prev[0]]); b.ngon([cur[1], cur[2], prev[2], prev[1]])
                    prev = cur
        for q in (-1, 1): tube([(xc + q * .06, -.44), (xc + q * .11, -.37)] + curl((xc + q * (w - .035), -.375), .040, PI / 2 + q * .4, 1.3, -q, .008), .0095, -.070)
        for j in range(6): leaf((xc, -.350), j * PI / 3, .045, .014, -.075)
    return b.obj("fan", 40)
M = {"phw_band": (lambda: band(([13000, 3200, 620], [15000, 3600, 760])), (15, 45, 350), dict(ao=.35, paint=crust(.62, 1.03, .22, .06))), "phw_band_l": (lambda: band(([13000, 3200, 620], [15000, 3600, 760]), True), (15, 45, 350), dict(ao=.35, paint=crust(.62, 1.03, .22, .06))),
     "phw_key": (lambda: key([11000, 2600, 520]), (17, 50, 400), dict(ao=.4, paint=crust(.26, 1.0, .34, .10))), "phw_strip": (lambda: strip([7000, 1700, 260]), (17, 48, 260), dict(ao=.25, paint=crust(.62, 1.03, .22, .06))), "phw_mid": (lambda: strip([7500, 1800, 260], True), (17, 48, 260), dict(ao=.25, paint=crust(.62, 1.03, .22, .06))),
     "phw_fan": (lambda: [fan(i) for i in range(3)], (16, 45, 300), dict(ao=.0))}
if __name__ == "__main__":
    want, shot = args()
    for n, (f, dist, kw) in M.items():
        if want and n not in want: continue
        reset(); o = f(); ship(n, o, dist=dist, ground=False, **kw)
        if shot:
            o = [q if isinstance(q, (list, tuple)) else [q] for q in o]
            for l in o[1:]:
                for q in l: q.location.x = 1e3; q.hide_render = True
            W = [np.array([list(c) for c in q.bound_box]) for q in o[0]]; lo = np.vstack(W).min(0); hi = np.vstack(W).max(0); v = [("", lo, hi)] if n[:8] != "phw_band" else [("_a", V(lo[0], 0, 0), V(hi[0], 0, 2.1)), ("_b", V(lo[0], 0, -2.6), V(hi[0], 0, 0)), ("_c", V(lo[0], 0, -5.15), V(hi[0], 0, -2.6))]
            for s, a, e in v: c = (a + e) / 2; r = max(e[0] - a[0], (e[2] - a[2]) * 1.3); preview(f"{shot}/{n}{s}.png", o[0], cam=(c[0] - r * .3, -r * 1.5, c[2] - r * .35), look=tuple(c), res=(1000, 760), samples=10)
