"""Two stones of Sakura Park (src/area_sakura.cpp).   blender -b --python tools/blender/b_sakura.py -- assets/models [names] [--shot DIR]
General Daniel Butterfield by Gutzon Borglum, 1917: bronze on a rough block of Deer Isle granite, 4.67 m in all; he stands with his arms folded, in a frock coat, boots and a slouch hat.
The stone lantern given by the city of Tokyo in 1960: a six-sided lantern of the Kasuga kind, 3 m. Own modelling from the published descriptions and measures, no scan or picture used."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clothlib import *
import gents
BASE = .5
def enc(L):
    L = min(max(L / BASE, 0), 1); c = math.sqrt(L)
    for _ in range(6): f = c * c * (c * .3 + .7) - L; c -= f / max(.9 * c * c + 1.4 * c, .05)
    return int(round(min(max(c, 0), 1) * 255))
def ST(r, g, b): return mat("GRANITE_PALE", (enc(r), enc(g), enc(b)))
BR = lambda: mat("BRONZE", (74, 84, 80))
PH = 2.27                                    # top of the rock
def rock(h=.02):
    """a block split from the quarry: a dozen flat breaks with worn arrises, broader at the foot"""
    G = Grid((-.80, -.80, -.25), (.80, .80, PH + .12), h); rs = np.random.RandomState(12); pl = []
    for i in range(15): a = 2 * PI * i / 15 + rs.uniform(-.16, .16); t = rs.uniform(-.02, .15); n = unit(V(math.cos(a), math.sin(a), t)); z = rs.uniform(.3, 1.9); w = rs.uniform(-.03, .05); (abs(a - 1.5 * PI) > .95) and pl.append((n, n @ V(math.cos(a) * .56, math.sin(a) * .53, z) + w))
    for i in range(6): a = rs.uniform(0, 6.28); n = unit(V(math.cos(a), math.sin(a), rs.uniform(.6, 1.1))); pl.append((n, n @ V(math.cos(a) * .47, math.sin(a) * .45, PH - .10 * rs.uniform(.3, 1.2))))
    pl.append((V(0, -1, 0), .44))
    def fn(P):
        d = P[2] - PH
        for n, c in pl: d = np.maximum(d, P[0] * n[0] + P[1] * n[1] + P[2] * n[2] - c)
        q = 0; r2 = np.random.RandomState(5)
        for f, a in ((5, .016), (9, .012), (17, .008), (31, .005), (55, .003)): R = np.linalg.qr(r2.randn(3, 3))[0] * f; c = r2.uniform(0, 6, 3); q = q + a * np.abs(np.sin(P[0] * R[0, 0] + P[1] * R[0, 1] + P[2] * R[0, 2] + c[0] + np.sin(P[0] * R[1, 0] * .6 + P[1] * R[1, 1] * .6 + P[2] * R[1, 2] * .6 + c[1])) + .6 * np.sin(P[0] * R[2, 0] + P[1] * R[2, 1] + P[2] * R[2, 2] + c[2]))      # ridged: breaks, not waves
        face = np.exp(-((P[0] / .40) ** 4 + ((P[2] - 1.22) / .24) ** 4)) * (P[1] < 0); return np.maximum(d + q * (1 - .93 * face), P[2] - PH - .01).astype(np.float32)
    G.apply((-.8, -.8, -.25), (.8, .8, PH + .1), .001, fn); return G
def general(h=.0095):
    """2.6 m in the units of gents.py, brought to his size afterwards"""
    G = Grid((-.62, -.62, -.02), (.62, .50, 2.36), h); k = .03
    for s, hp, kn, an, toe, fr in ((-1, (-.112, .0, 1.32), (-.150, -.090, .735), (-.165, -.075, .135), (-.245, -.440, .035), (-.25, -1, 0)), (1, (.115, .02, 1.32), (.135, .010, .735), (.150, .095, .135), (.265, -.245, .035), (.32, -1, 0))):
        hp, kn, an, toe = V(*hp), V(*kn), V(*an), V(*toe); fr = unit(V(*fr)); o = V(-fr[1], fr[0], 0); G.tube([hp, lerp(hp, kn, .5), kn], [.150, .125, .100], k, sp=3); wrap(G, hp, kn, (.160, .132, .108), .010, 3.4, fr, (.6, 1.3), 5 + s, .03, .6)
        G.tube([kn + V(0, 0, .02), lerp(kn, an, .3), lerp(kn, an, .62), an + V(0, 0, .03)], [.106, .110, .092, .080], .015, sp=3); wrap(G, lerp(kn, an, .45), an, (.100, .090, .084), .009, 3., -fr, (.3, 1.3), 9 + s, .015, .8)          # boots, their tops cut higher in front
        G.tube([kn + V(0, 0, .055) + fr * .085, kn + V(0, 0, .02) + o * .108, kn + V(0, 0, -.025) - fr * .100, kn + V(0, 0, .02) - o * .108, kn + V(0, 0, .055) + fr * .085], .013, .008, sp=5)
        f = unit(V(toe[0] - an[0], toe[1] - an[1], 0)); G.tube([an + V(0, 0, .0), an + f * .10 + V(0, 0, -.045), an + f * .24 + V(0, 0, -.075), an + f * .355 + V(0, 0, -.080)], [.084, .078, .062, .044], .03, sp=3, flat=(o, 1.25)); G.tube([an - f * .085 + V(0, 0, -.118), an + f * .12 + V(0, 0, -.122), an + f * .375 + V(0, 0, -.120)], [.040, .040, .032], .008, flat=(o, 2.0)); G.box(an - f * .055 + V(0, 0, -.100), (.055, .055, .030), .02, .006, R=frame(V(0, 0, 1), o))
    coat = [(.80, 0, .045, .335, .285), (1.02, 0, .035, .312, .258), (1.30, 0, .020, .276, .212), (1.50, 0, .008, .240, .186), (1.66, .0, .0, .246, .192), (1.84, 0, .0, .268, .196), (1.99, 0, .010, .262, .165), (2.09, 0, .03, .185, .125), (2.17, 0, .040, .112, .100)]
    fo = pleats(12, lambda z: np.interp(z, [.8, 1.2, 1.46, 1.54, 2.1], [.044, .030, .008, .003, .002]), 6, .22, .8); ra = gents.rag(5, .010, 3); op = lambda z: np.interp(z, [.8, 1.1, 1.38, 1.46], [.34, .22, .03, 0.])
    cloth(G, coat, lambda th, z: fo(th, z) * np.clip(np.abs(th) / .6, .35, 1) - .030 * np.exp(-((np.abs(np.abs(th) - PI) / .05) ** 2)) * (z < 1.44) + .012 * np.exp(-((z - 1.475) / .030) ** 2) + .006 * np.sin(z * 30 + 2 * np.cos(2 * th)) * np.exp(-((z - 1.58) / .10) ** 2), lambda z: (np.where(z < 1.45, op(z), 0), np.full_like(z, 9.)), .045, ra)
    G.tube([V(0, .02, 1.3), V(0, .0, 1.55), V(0, 0, 1.9)], [.17, .15, .15], .03)
    for s in (1, -1):
        for i in range(8): z = 1.53 + .066 * i; a = .30 + .035 * i; p, ok = G.hit(V(math.sin(a) * s, -math.cos(a), z), unit(V(-math.sin(a) * s, math.cos(a), 0))); G.ell(p[0], .0155, .003)
    p = [G.hit(V(.115 - .02 * t, -1, 1.50 + .52 * t), (0, 1, 0))[0][0] for t in np.linspace(0, 1, 7)]; G.tube(p, .005, .009, cut=True, sp=2)                                                               # edge of the lap
    G.tube([V(0, .035, 2.10), V(0, .015, 2.24)], [.100, .092], .012); G.tube([(-.055, -.090, 2.13), (-.115, -.01, 2.165), (-.095, .100, 2.195), (0, .135, 2.20), (.095, .100, 2.195), (.115, -.01, 2.165), (.055, -.090, 2.13)], .020, .010, sp=4, flat=((0, 0, 1), 2.2))
    for s in (1, -1): G.box((s * .215, .010, 2.085), (.085, .046, .010), .008, .010, R=rot((0, 1, 0), s * 26)); [G.tube([(s * .30 + .030 * math.cos(a) * s, .01 + .045 * math.sin(a), 2.045), (s * .315 + .034 * math.cos(a) * s, .01 + .05 * math.sin(a), 1.995)], .010, .004) for a in np.linspace(0, 6.28, 10)[:-1]]
    # arms folded: the left forearm across below, its hand under the right arm; the right above it, the hand resting on the left sleeve
    for sh, el, wr, sd in (((.268, .015, 2.03), (.405, -.085, 1.655), (-.120, -.300, 1.680), 21), ((-.268, .015, 2.03), (-.400, -.095, 1.690), (.150, -.330, 1.790), 11)):
        sh, el, wr = V(*sh), V(*el), V(*wr); s = np.sign(sh[0]); G.tube([sh + V(-.05 * s, 0, .015), sh, lerp(sh, el, .25)], [.088, .100, .096], .06); sleeve(G, sh, el, wr, r=(.106, .102, .098, .084, .070), amp=.010, seed=sd, end=.90)
        ax = unit(wr - el); c = lerp(el, wr, .80); F = frame(ax); [G.tube([c + ax * q + F @ V(math.cos(a) * .080, math.sin(a) * .080, 0) for a in np.linspace(0, 2 * PI, 13)], .010, .008, sp=2) for q in (-.05, .06)]
        for i in range(5): b_ = V(0, 0, 1 if i % 2 else -1); G.tube([el + b_ * .05, el + ax * (.10 + .06 * i) + b_ * .085 + V(0, -.02, 0), el + ax * (.20 + .07 * i) + b_ * .055], [.005, .014, .005], .02, sp=4)
    # sword belt and its plate
    G.tube([(.243 * math.sin(a), .004 - .190 * math.cos(a), 1.470) for a in np.linspace(0, 2 * PI, 25)], .016, .006, sp=2, flat=((0, 0, 1), 1.9)); p, ok = G.hit(V(0, -1, 1.47), (0, 1, 0)); G.box(p[0], (.045, .012, .034), .006, .004)
    return G
def hands_():
    wr = V(.150, -.330, 1.790); M = Grid(wr - .27, wr + .27, .0048); hand(M, wr, (.86, .22, .05), (.05, 1, -.25), .262, (.35, .38, .42, .48), .04, (.35, .3), -1, wrist=.125, fat=1.12); return [M]
def headpiece():
    hd = V(.0, -.045, 2.262); k = .335; R = rot((0, 0, 1), 7) @ rot((1, 0, 0), 4); H = Grid(hd + V(-.27, -.32, -.14), hd + V(.27, .33, .44), .0040); head(H, R, hd, k, fem=0, age=.6, eyes=2, es=1., neck=False, deep=.014); H.local(R, hd, k); H.tube([(0, .10, .34), (0, .15, -.12)], [.185, .20], .08)
    for s in (1, -1):
        H.tube([(s * .012, -.345, .305), (s * .085, -.345, .285), (s * .165, -.285, .235), (s * .215, -.235, .190)], [.036, .046, .036, .012], .012, sp=4)                                   # the heavy moustache he wore
        for j in range(4): H.tube([(s * (.02 + .02 * j), -.385, .320 - .01 * j), (s * (.10 + .02 * j), -.375 + .015 * j, .285 - .012 * j), (s * (.17 + .012 * j), -.310 + .02 * j, .225 - .012 * j)], .0055, .010, cut=True, sp=4)
        for P in ([(s * .28, -.08, .62), (s * .30, .02, .50), (s * .27, .06, .34)], [(s * .24, .20, .60), (s * .27, .24, .40), (s * .20, .28, .24)], [(s * .12, .34, .60), (s * .14, .36, .40), (s * .10, .34, .22)]): lock(H, P, [.05, .055, .03], (0, .10, .50), n=5, k=.03, groove=.006, seed=3, wave=.05)
    # slouch hat: soft crown with a crease, brim turned down before and behind and up at the sides, a cord round it
    H.ell((0, .05, .90), (.335, .385, .235), .03); H.ell((0, .045, 1.05), (.290, .330, .150), .06); H.tube([(0, -.24, 1.20), (0, .05, 1.17), (0, .30, 1.19)], [.03, .055, .03], .07, cut=True, sp=3)
    lo, hi = hd + V(-.26, -.31, .15), hd + V(.26, .32, .42)
    def brim(P):
        x, y, z = loc(P, hd, R); x, y, z = x / k, y / k, z / k; th = np.arctan2(x, -(y - .04)); r = np.hypot(x / .92, y - .04); u = np.clip((r - .33) / .22, 0, 1.3); zb = .775 + .10 * np.sin(th) ** 2 * u - .045 * np.cos(th) ** 2 * u + .012 * np.sin(3 * th + 1); return (np.maximum(np.abs(z - zb) - .016, np.maximum(r - .575, .20 - r)) * k * .85).astype(np.float32)
    H.world(); H.apply(lo, hi, .004, brim); H.local(R, hd, k); H.tube([(.345 * math.sin(a), .045 - .395 * math.cos(a), .835) for a in np.linspace(0, 2 * PI, 25)], .020, .008, sp=2); H.world(); return H
def butterfield():
    g, h, hn, r = general(), headpiece(), hands_(), rock(); S = 2.40 / 2.64; o = [[], [], []]; GR = ST(.36, .345, .315)
    for l, q in enumerate(g.mesh("coat", BR(), [26000, 6200, 1250], lambda p: .25 + .35 * (p[:, 2] > 1.4))): o[l].append(q)
    for l, q in enumerate(h.mesh("head", BR(), [11000, 2400, 420], lambda p: .2 + .5 * (p[:, 1] < -.10))): o[l].append(q)
    for M_ in hn: [o[l].append(q) for l, q in enumerate(M_.mesh("hand", BR(), [2400, 500, 90]))]
    for l in range(3):
        for q in o[l]: q.scale = (S, S, S); q.location = (0, .02, PH - .012)
    for l in range(2): b = Build(); b.mat(BR()); b.lathe([(.40, PH - .05), (.40, PH + .012), (.375, PH + .024), (0, PH + .024)], 24, mod=lambda a, r_, z: r_ * (1 + .03 * np.sin(5 * a))); o[l].append(b.obj("base", 40))
    for l, q in enumerate(r.mesh("rock", GR, [14000, 3600, 760])): o[l].append(q)
    y = r.hit(V(0, -2, 1.27), (0, 1, 0))[0][0][1]
    for l in range(2): t = Build(); t.mat(ST(.17, .165, .155)); t.text("BUTTERFIELD", .11, (-.06, y - .001, 1.33), .008, dims=(.60, .078), res=3 - 2 * l); t.text("1831 - 1901", .08, (-.06, y - .001, 1.17), .008, dims=(.36, .056), res=3 - 2 * l); o[l].append(t.obj("txt", 30))
    bpy.context.view_layer.update(); return o, (20, 60, 1e9), dict(ao=.8, collide=True)
def hexa(b, prof): b.lathe(prof, 6, a0=PI / 6, a1=PI / 6 + 2 * PI)
def lantern():
    o = []; g = lambda k=1.: ST(.36 * k, .352 * k, .325 * k)
    for l in range(3):
        b = Build(); b.mat(g()); s = (36, 18, 8)[l]; six = PI / 3; sg = (72, 36, 8)[l]
        hexa(b, [(.66, -.25), (.66, .15), (.645, .165), (.40, .165)])
        # foot: a six-sided stone with a crown of lotus petals turned down
        hexa(b, [(.50, .16), (.50, .27), (.485, .285), (.38, .285)])
        b.lathe([(.42, .285), (.43, .31), (.415, .36), (.36, .41), (.27, .445), (.16, .455)] if l < 2 else [(.42, .285), (.16, .455)], sg, mod=(lambda a, r, z: r * (1 + .05 * np.abs(np.sin(a * 6)) * np.clip((z - .285) / .05, 0, 1) * np.clip((.46 - z) / .06, 0, 1))) if l < 2 else None)
        # post with three rings
        P = [(.165, .45)]
        for z in (.50, .98, 1.46): P += [(.165, z - .035), (.190, z - .022), (.196, z), (.190, z + .022), (.165, z + .035)] if l < 2 else []
        b.lathe(P + [(.165, 1.53)], s)
        # platform: petals upwards, six-sided slab
        b.lathe([(.16, 1.52), (.25, 1.535), (.35, 1.58), (.405, 1.635), (.41, 1.665)] if l < 2 else [(.16, 1.52), (.41, 1.665)], sg, mod=(lambda a, r, z: r * (1 + .05 * np.abs(np.sin(a * 6)) * np.clip((z - 1.53) / .06, 0, 1))) if l < 2 else None); hexa(b, [(.28, 1.655), (.46, 1.665), (.46, 1.78), (.44, 1.80), (.26, 1.80)])
        # fire box: six panels, two of them open behind bars, the others sunk, with a sun and a moon
        r = .285; y = -r * math.cos(PI / 6); hw = r * .5; z0, z1 = 1.80, 2.19; w = .095; a, c = z0 + .085, z1 - .055
        for i in range(6):
            b.at(rot((0, 0, 1), i * 60), (0, 0, 0)); F = lambda x0, x1, q0, q1, yy=y: b.ngon([(x0, yy, q0), (x1, yy, q0), (x1, yy, q1), (x0, yy, q1)]); opn = i in (0, 3)
            if l == 2: F(-hw, hw, z0, z1); (b.mat(mat("DARK", (30, 30, 30))), F(-w, w, a, c, y - .004), b.mat(g())) if opn else None; continue
            F(-hw, -w, z0, z1); F(w, hw, z0, z1); F(-w, w, z0, a); F(-w, w, c, z1); e = y + (.06 if opn else .014)
            b.ngon([(-w, y, a), (-w, e, a), (-w, e, c), (-w, y, c)]); b.ngon([(w, e, a), (w, y, a), (w, y, c), (w, e, c)]); b.ngon([(-w, y, a), (w, y, a), (w, e, a), (-w, e, a)]); b.ngon([(-w, e, c), (w, e, c), (w, y, c), (-w, y, c)])
            if opn:
                b.mat(mat("DARK", (24, 24, 24))); F(-w, w, a, c, e); b.mat(g(.85))
                if l == 0: [b.box((x - .008, y + .025, a), (x + .008, y + .042, c), skip="btd") for x in (-.045, 0, .045)]; [b.box((-w, y + .022, z - .008), (w, y + .038, z + .008), skip="blr") for z in (a + .08, a + .165)]
                b.mat(g())
            else:
                F(-w, w, a, c, e)
                if l == 0 and i in (1, 5): zc = (a + c) / 2; t = np.linspace(0, 2 * PI, 21)[:-1]; b.extrude([(.055 * math.cos(q), zc + .055 * math.sin(q)) for q in t] if i == 1 else [(.058 * math.cos(q), zc + .058 * math.sin(q)) for q in np.linspace(-2.2, 2.2, 14)] + [(-.012 + .044 * math.cos(q), zc + .047 * math.sin(q)) for q in np.linspace(2.0, -2.0, 12)], e - .010, e, .003, back=False)
        b.at()
        # roof: six ribs that end in curls, the eaves hanging a little between them; jewel on top
        nu, nv = ((10, 9), (4, 5), (2, 3))[l]; T = np.linspace(0, 1, nv + 1); zr = lambda t: 2.60 - .30 * math.sin(min(max(t, 0), 1) * PI / 2) ** .85; R1 = .60
        for i in range(6):
            a0 = PI / 6 + i * six; A0, A1 = V(math.cos(a0), math.sin(a0), 0), V(math.cos(a0 + six), math.sin(a0 + six), 0); top = []; und = []; lip = []
            for u in np.linspace(0, 1, nu + 1): d = A0 * (1 - u) + A1 * u; q = abs(2 * u - 1) ** 3; row = [d * (.10 + (R1 - .10) * t) + V(0, 0, zr(t) + .055 * q * t ** 3) for t in T]; e = row[-1]; top.append(row[::-1]); lip.append([e + V(0, 0, -.075), e]); und.append([d * .24 + V(0, 0, 2.18), e + V(0, 0, -.075)])
            b.grid(top); b.grid(lip); b.grid(und)
            if l < 2:
                rib = [A0 * (.10 + (R1 - .10) * t) + V(0, 0, zr(t) + .055 * t ** 3 + .012) for t in np.linspace(.05, 1, 8 if l == 0 else 4)]; e = rib[-1]; n = 12 if l == 0 else 5
                b.tube(rib, .026, 6 if l == 0 else 4); b.tube([e + A0 * (.055 * math.sin(q)) + V(0, 0, .055 * (1 - math.cos(q))) for q in np.linspace(0, 4.6, n)], np.linspace(.034, .018, n), 7 if l == 0 else 4)
        b.lathe([(.13, 2.565), (.145, 2.60), (.12, 2.635), (.085, 2.65), (.10, 2.675), (.135, 2.70), (.10, 2.715)] if l < 2 else [(.13, 2.565), (.12, 2.71)], s); b.lathe([(.095, 2.705), (.130, 2.74), (.142, 2.80), (.125, 2.86), (.080, 2.915), (.035, 2.955), (.0, 2.99)] if l < 2 else [(.10, 2.70), (.14, 2.80), (0, 2.99)], s)
        o.append([b.obj("lantern", 32)])
    return o, (14, 45, 1e9), dict(ao=.9, collide=True)
M = {"butterfield": butterfield, "lantern": lantern}
if __name__ == "__main__":
    want, shot = args()
    for n, f in M.items():
        if want and n not in want: continue
        reset(); lods, dist, kw = f(); ship("sakura_" + n, lods, dist=dist, **kw)
        if shot:
            for o in bpy.context.scene.objects: o.hide_render = True
            for o in lods[0]: o.hide_render = False
            C = dict(butterfield=(((-2.6, -7.5, 1.7), (0, 0, 2.4), 45), ((1.3, -4., 4.2), (0, 0, 4.0), 85), ((6, -3, 2.2), (0, 0, 2.4), 45)), lantern=(((-1.6, -5, 1.7), (0, 0, 1.4), 45), ((1.4, -2.6, 2.6), (0, 0, 2.2), 60)))[n]
            for i, c in enumerate(C): preview(f"{shot}/{n}{i}.png", lods[0], cam=c[0], look=c[1], lens=c[2], res=(700, 900), samples=12)
