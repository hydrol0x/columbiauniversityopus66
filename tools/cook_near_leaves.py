"""Single leaves for the sprigs near the eye (src/sprigs.cpp): sixteen to a picture, drawn from outlines and veins written down here; nothing is copied from photographs.

    python3 tools/cook_near_leaves.py        # leaf39_near: colour against the leaf's own tone (half grey is 1), alpha the outline; leaf40_near_n: normal x y, roughness, and in alpha how much light the blade lets through

Every leaf hangs from the middle of its tile's lower part and points up. Simple leaves fill their tile from foot to tip; lobed ones have their foot at FOOT of the height."""
import os, sys, math
import cv2, numpy as np
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets/textures"); N, SS = 256, 4; M = N * SS; FOOT = .27
np.seterr(invalid="ignore")
def noise(cells, seed, octaves=3):
    r = np.random.default_rng(seed); o = np.zeros((M, M), np.float32); a = 1.
    for k in range(octaves): c = cells << k; o += a * cv2.resize(r.random((c + 1, c + 1)).astype(np.float32), (M, M), interpolation=cv2.INTER_CUBIC); a *= .5
    return (o - o.mean()) / o.std()
Y, X = np.mgrid[0:M, 0:M].astype(np.float32); X = (X + .5) / M * 2 - 1; Y = 1 - (Y + .5) / M      # x -1..1 across, y 0 foot .. 1 tip
def dist(mask): return cv2.distanceTransform(mask.astype(np.uint8), cv2.DIST_L2, 5) / M
def line(img, pts, w0, w1, amp=1.):
    """a vein that thins from w0 to w1 (shares of the tile)"""
    pts = np.asarray(pts, float); n = len(pts) - 1
    for k in range(n):
        t = k / max(1, n); w = max(1, int(round((w0 + (w1 - w0) * t) * M))); a, b = pts[k], pts[k + 1]; q = np.zeros_like(img); cv2.line(q, (int((a[0] + 1) / 2 * M), int((1 - a[1]) * M)), (int((b[0] + 1) / 2 * M), int((1 - b[1]) * M)), float(amp * (1 - .35 * t)), w, cv2.LINE_AA); np.maximum(img, q, out=img)
def cells(n, seed):
    """the fine net between the veins: distance to the border of a random cell"""
    r = np.random.default_rng(seed); g = int(math.sqrt(n)); p = (np.stack(np.meshgrid(np.arange(g), np.arange(g)), -1).reshape(-1, 2) + r.random((g * g, 2))) / g * M; s = 2; im = np.ones((M // s, M // s), np.uint8)
    for a in p: im[min(M // s - 1, int(a[1] / s)), min(M // s - 1, int(a[0] / s))] = 0
    d, lab = cv2.distanceTransformWithLabels(im, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); e = (np.abs(np.diff(lab, axis=0, prepend=lab[:1])) + np.abs(np.diff(lab, axis=1, prepend=lab[:, :1])) > 0).astype(np.float32); return np.clip(cv2.GaussianBlur(cv2.resize(e, (M, M)), (0, 0), 1.6) * 1.6, 0, 1)
def half(f, y0=.0, y1=1.): u = np.clip((Y - y0) / (y1 - y0), 0, 1); return np.where((Y > y0) & (Y < y1), f(u), 0)
def saw(u, n, deep, double=0.): z = (u * n) % 1; s = z ** 1.3; return 1 - deep + deep * s + (double * (((u * n * 3) % 1) - .5) if double else 0)
def simple(f, wide, teeth=0, deep=0., pairs=8, rise=.75, bend=.35, double=0., seed=1, heart=0.):
    """outline of half width f(u) * wide; pairs of side veins that rise at `rise` and bend towards the tip"""
    w = half(f, heart, .985) * wide
    if teeth: w = w * saw(np.clip(Y, 0, 1), teeth, deep, double)
    m = np.abs(X) < w
    if heart: m |= (((np.abs(X) - wide * .42) / (wide * .50)) ** 2 + ((Y - heart * 1.15) / (heart * 1.15)) ** 2 < 1) & (Y < heart * 2)
    v = np.zeros((M, M), np.float32); line(v, [(0, 0), (0, .3), (0, .6), (0, .97)], .017, .004)
    for k in range(pairs):
        a = .03 + .86 * (k + .25) / pairs
        for S in (-1, 1): pts = [(S * wide * t, a + (.02 if S > 0 else 0) + rise * wide * .5 * t * (1 + bend * t)) for t in np.linspace(0, 1.02, 7)]; line(v, pts, .0075, .0025, .80)
    return m, v
def lobes(L, base=.10, teeth=0):
    """lobes (angle, length, width, outline) round the foot, each with its own midrib"""
    m = np.zeros((M, M), bool); v = np.zeros((M, M), np.float32); px, py = X, (Y - FOOT) * 2      # in units of half a tile, so that both ways count alike
    for a, q, w, f in L:
        c, s = math.cos(a), math.sin(a); al = px * s + py * c; ac = px * c - py * s; u = np.clip(al / q, 0, 1); m |= (np.abs(ac) < w / 2 * f(np.clip(u, 1e-4, 1 - 1e-4))) & (al > 0) & (al < q); P = lambda d, e: (d * s + e * c, FOOT + (d * c - e * s) / 2); line(v, [P(t * q, 0) for t in np.linspace(0, .97, 5)], .013, .003)
        for k in range(5):
            for S in (-1, 1): d0 = q * (.16 + .15 * k); line(v, [P(d0 + t * w * .42, S * w * .5 * t) for t in np.linspace(0, .9, 4)], .006, .002, .7)
    m |= (px * px + (py - base * .3) ** 2 < base * base) & (py > -base * .8); return m, v
PLOBE = lambda u: np.sin(math.pi * np.clip(u, 0, 1) ** .62) ** .85 * (1 + .16 * np.sin(u * 2 * math.pi * 2.5 - .6))
TOOTHED = lambda u: np.interp(u, (0, .10, .34, .52, .56, .76, .80, 1), (.42, .62, .80, 1.0, .74, .66, .40, .0))      # the same for the leaves of the sprays: a lobe with two teeth to a side
OAKLOBE = lambda u: np.interp(u, (0, .30, .62, .74, .78, 1), (.62, .60, .86, 1.0, .52, .0))
NLOBE = lambda u: np.sin(math.pi * np.clip(u, 0, 1) ** .80) ** 1.05 * (1 + .10 * ((u * 9) % 1 - .5))
MLOBE = lambda u: np.sin(math.pi * np.clip(u, 0, 1) ** .66) ** .95 * (1 + .14 * ((u * 5) % 1 - .5))
POINTED = lambda u: np.sin(math.pi * u ** .74) ** .92 * (1 - .35 * np.clip(u * 4 - 3, 0, 1))
CHERRY = lambda u: np.sin(math.pi * u ** .86) ** .80 * (1 - .55 * np.clip(u * 5 - 4, 0, 1))
OVAL = lambda u: np.sin(math.pi * u ** .92) ** .62
OBOVATE = lambda u: np.sin(math.pi * u ** 1.25) ** .70
LINDEN = lambda u: np.sin(math.pi * np.clip(u * .93 + .07, 0, 1) ** .60) ** .72 * (1 - .45 * np.clip(u * 6 - 5, 0, 1))
OAK = lambda u: np.sin(math.pi * u ** .85) ** .6 * (.34 + .66 * np.abs(np.cos(3.4 * math.pi * u)) ** 1.6)
def arc(a, c, b, n=9):      # from a to b, drawn towards c
    t = np.linspace(0, 1, n)[:, None]; a, b, c = (np.array(q, float) for q in (a, b, c)); return a * (1 - t) ** 2 + 2 * c * t * (1 - t) + b * t ** 2
def sinus(a, c0, c1, b, n=17): t = np.linspace(0, 1, n)[:, None]; a, b, c0, c1 = (np.array(q, float) for q in (a, b, c0, c1)); return a * (1 - t) ** 3 + 3 * c0 * t * (1 - t) ** 2 + 3 * c1 * t * t * (1 - t) + b * t ** 3
def outline(right, k):
    """right half as pieces of (from, control, [control,] to); the left half is the same leaf a little otherwise. k: seed"""
    m = np.zeros((M, M), np.uint8); r = np.random.default_rng(k)
    for S in (-1, 1):
        a, b, c = r.uniform(.95, 1.03), r.uniform(0, 6), r.uniform(-.018, .018); P = np.concatenate([(sinus if len(q) == 4 else arc)(*q) for q in right]); y = P[:, 1] + (.014 * np.sin(P[:, 1] * 7 + b) + c) * np.abs(P[:, 0]); x = np.clip(P[:, 0] * a * (1 + .03 * np.sin(P[:, 1] * 11 + b)), 0, .985) * S
        q = np.concatenate([np.stack([x, y], 1), [(-.01 * S, y[-1]), (-.01 * S, y[0])]]); cv2.fillPoly(m, [np.stack([(q[:, 0] + 1) / 2 * M, (1 - q[:, 1]) * M], 1).round().astype(np.int32)], 1)
    return m > 0
def twigs(v, A, B, amp=.85):
    """A: main side veins as arcs; B: lesser ones, (which arc, how far along it, end)"""
    for S in (-1, 1):
        for q in A:
            if q[2][0] > .01: line(v, [(S * p[0], p[1] + (.008 if S > 0 else 0)) for p in arc(*q, 8)], .011, .003, amp)
        for k, t, e in B: a, c, b = (np.array(g, float) for g in A[k]); o = a * (1 - t) ** 2 + 2 * c * t * (1 - t) + b * t * t; e = np.array(e, float); h = c - a; m = (o + e) / 2 + h * .06; line(v, [(S * p[0], p[1] + (.008 if S > 0 else 0)) for p in arc(o, m, e, 6)], .0055, .002, .65)
def pinoak():
    """pin and red oak: lobes that point forward, each ending in a few bristles, and round bays between them that reach far in (photographs of June to August, New York)"""
    m = outline([((0, 0), (.10, .035), (.46, .035)), ((.46, .035), (.50, .085), (.68, .125)), ((.68, .125), (.50, .150), (.50, .225)), ((.50, .225), (.10, .20), (.06, .31), (.52, .300)), ((.52, .300), (.62, .330), (.84, .325)), ((.84, .325), (.80, .40), (.985, .500)), ((.985, .500), (.78, .470), (.70, .555)), ((.70, .555), (.12, .42), (.02, .57), (.40, .585)), ((.40, .585), (.46, .63), (.66, .690)), ((.66, .690), (.46, .680), (.40, .755)), ((.40, .755), (.08, .66), (.06, .79), (.26, .835)), ((.26, .835), (.14, .86), (.13, .915)), ((.13, .915), (.05, .925), (0, 1.))], 5)
    v = np.zeros((M, M), np.float32); line(v, [(0, 0), (0, .3), (0, .6), (0, .97)], .017, .005)
    A = [((0, a), (e[0] * .45, a + (e[1] - a) * .55), e) for a, e in ((.06, (.62, .122)), (.25, (.90, .465)), (.50, (.58, .665)), (.72, (.22, .82)))]
    twigs(v, A, [(0, .38, (.42, .055)), (0, .50, (.46, .195)), (1, .38, (.76, .345)), (1, .62, (.67, .53)), (2, .42, (.38, .60)), (2, .55, (.38, .735)), (1, .22, (.46, .315)), (3, .45, (.13, .90))])
    return m, v
def planeleaf(k=0):
    """London plane: three broad lobes and two small ones, a few large teeth with hollow curves between them"""
    F = lambda x, y: (x, FOOT + y / 2); q = lambda *P: tuple(F(*p) for p in P)
    m = outline([q((0, -.10), (.10, -.30), (.34, -.34)), q((.34, -.34), (.42, -.24), (.60, -.26)), q((.60, -.26), (.62, -.14), (.84, -.06)), q((.84, -.06), (.66, .00), (.74, .16)), q((.74, .16), (.80, .24), (.95, .28)), q((.95, .28), (.86, .42), (.98, .70)), q((.98, .70), (.80, .62), (.68, .74)), q((.68, .74), (.40, .60), (.44, .86)), q((.44, .86), (.40, 1.00), (.44, 1.12)), q((.44, 1.12), (.28, 1.10), (.20, 1.26)), q((.20, 1.26), (.06, 1.28), (0, 1.44))], 11 + k)
    v = np.zeros((M, M), np.float32); f = (0, FOOT); line(v, [f, (0, .55), (0, .75), (0, .97)], .014, .004)
    A = [q((0, 0), (.40, .42), (.94, .66)), q((0, 0), (.42, .06), (.78, -.07)), q((0, 0), (0, .72), (0, 1.44))]; twigs(v, A, [(k, t, F(*e)) for k, t, e in ((2, .22, (.38, .78)), (2, .42, (.39, 1.07)), (2, .66, (.18, 1.22)), (0, .30, (.72, .20)), (0, .48, (.88, .29)), (0, .70, (.90, .47)), (0, .42, (.42, .62)), (0, .62, (.66, .69)), (1, .30, (.33, -.28)), (1, .55, (.56, -.21)), (1, .50, (.68, .10)))], .8)
    return m, v
def toothed(f, wide, teeth, deep, pairs, rise, bend=.3, double=0., heart=0., lop=0., tip=.0, seed=1):
    """a blade with teeth that point forward; f: half width along the margin, double: small teeth on the back of the large ones, heart: how deep the foot is cut in, lop: how much lower one half begins, tip: share of the length that is drawn out thin"""
    m = np.zeros((M, M), np.uint8); r = np.random.default_rng(seed); at = {}
    for S in (-1, 1):
        k = wide * (1 + S * lop * .9); y0 = heart + (lop if S > 0 else 0); s = np.linspace(0, 1, 400); body = s / (1 - .62 * tip); x = np.maximum(k * f(np.clip(body, 1e-4, 1 - 1e-4)) * (body < 1), .17 * np.clip((1 - s) / max(tip, 1e-3), 0, 1) ** .8 * (s > .5)); y = y0 + s * (.985 - y0) - heart * 1.75 * np.sin(math.pi * np.clip(s / .52, 0, 1) ** .72) ** 1.15
        at[S] = (x, y); P = [(0., y0)]
        for j in range(teeth):
            a, b = (j + .10) / teeth, (j + 1.02) / teeth; i0, i1 = int(a * 399), min(399, int(b * 399)); T = np.array((x[i1] - x[i0], y[i1] - y[i0])); g = float(np.hypot(*T)) + 1e-6; N_ = np.array((T[1], -T[0])) / g; h = deep * r.uniform(.75, 1.2) * math.sin(math.pi * min(1, (j + .8) / teeth)) ** .4; n = 3 if double else 1
            P.append((x[i0], y[i0]))
            for e in range(n): t = (e + .92) / n; i = int(i0 + (i1 - i0) * t); q = h * (1 if e == n - 1 else double * (e + 1)); P.append((x[i] + N_[0] * q + T[0] / g * q * .35, y[i] + N_[1] * q + T[1] / g * q * .35)); P.append((x[min(399, i + 5)] + N_[0] * q * .15, y[min(399, i + 5)] + N_[1] * q * .15))
        P += [(0., .988), (-.01, .988), (-.01, y0)]; q = np.array(P); q[:, 0] = np.clip(q[:, 0], -.02, .985) * S; cv2.fillPoly(m, [np.stack([(q[:, 0] + 1) / 2 * M, (1 - q[:, 1]) * M], 1).round().astype(np.int32)], 1)
    v = np.zeros((M, M), np.float32); line(v, [(0, 0), (0, .3), (0, .6), (0, .97)], .017, .004)
    for S in (-1, 1):
        x, y = at[S]
        for k in range(pairs):
            a = heart + (lop if S > 0 else 0) * .7 + .01 + (.80 - heart) * ((k + .10 + (.22 if S > 0 else 0)) / pairs) ** .97; Y1 = np.maximum.accumulate(y); e = a
            E = np.linspace(a, .97, 200); X1 = np.interp(E, Y1, x); hit = np.where(a + rise * X1 * .5 * (1 - .25 * a) <= E)[0]; e = float(E[hit[0]]) if len(hit) else 1.; w = float(np.interp(e, Y1, x))      # where the rib meets the margin
            if e < .95: line(v, [(S * w * t, a + (e - a) * t * (1 - bend + bend * t)) for t in np.linspace(0, .97, 8)], .0085, .003, .85)
            if k < 1 and heart: line(v, [(S * w * t, a - .075 * math.sin(t * 2.2)) for t in np.linspace(0, .80, 6)], .0075, .0025, .75)
    return m > 0, v
def pinnate():
    m = np.zeros((M, M), bool); v = np.zeros((M, M), np.float32); line(v, [(0, 0), (0, .5), (0, .97)], .016, .007)
    for k in range(10):
        y = .10 + .082 * k; l = .80 * math.sin(math.pi * (.16 + .74 * (k + .5) / 10)) ** .7
        for S in (-1, 1): c, s = math.cos(.30), math.sin(.30); dx, dy = X * S, (Y - y - (.018 if S > 0 else 0)) * 2.6; al = dx * c + dy * s; ac = -dx * s + dy * c; u = np.clip(al / l, 0, 1); m |= (np.abs(ac) < .105 * OVAL(np.clip(u, 1e-3, .999))) & (al > .0) & (al < l); line(v, [(0, y + (.018 if S > 0 else 0)), (S * l * .9 * c, y + (.018 if S > 0 else 0) + l * .9 * s / 2.6)], .006, .003, .7)
    return m | (v > .5), v
def fan():
    r = np.hypot(X, (Y - .12) * 1.10); a = np.arctan2(X, (Y - .12) * 1.10); m = (r < .84 + .03 * np.sin(a * 17) - .30 * np.exp(-(a / .05) ** 2)) & (np.abs(a) < 1.12) & (Y > .12); v = np.zeros((M, M), np.float32)
    for k in range(27): b = (k - 13) / 13 * 1.08; line(v, [(math.sin(b) * t, .12 + math.cos(b) * t / 1.10) for t in np.linspace(.02, .84, 4)], .004, .003, .55)
    line(v, [(0, 0), (0, .13)], .018, .014); return m | (v > .7), v
P5 = lambda k=1.: [(0, 1.42 * k, .80 * k, PLOBE), (.86, 1.18 * k, .71 * k, PLOBE), (-.86, 1.18 * k, .71 * k, PLOBE), (1.85, .74 * k, .57 * k, PLOBE), (-1.85, .74 * k, .57 * k, PLOBE)]
SHAPES = [("plane", planeleaf), ("jmaple", lambda: lobes([(0, 1.42, .34, NLOBE), (.62, 1.28, .32, NLOBE), (-.62, 1.28, .32, NLOBE), (1.25, .98, .26, NLOBE), (-1.25, .98, .26, NLOBE), (2.0, .52, .16, NLOBE), (-2.0, .52, .16, NLOBE)], .10)), ("maple", lambda: lobes([(0, 1.40, .72, MLOBE), (.80, 1.12, .58, MLOBE), (-.80, 1.12, .58, MLOBE), (1.75, .60, .42, MLOBE), (-1.75, .60, .42, MLOBE)], .20)),
    ("elm", lambda: toothed(lambda u: np.sin(math.pi * u ** .80) ** .84, .90, 17, .045, 14, .95, .22, .45, 0., .055, .13, 3)), ("cherry", lambda: toothed(lambda u: np.sin(math.pi * u ** .86) ** .80, .92, 30, .036, 9, .80, .35, 0., 0., .012, .17, 2)), ("broad", lambda: simple(OVAL, .94, 26, .035, 7, .60, .5)), ("oak", pinoak), ("linden", lambda: toothed(lambda u: np.sin(math.pi * u ** .72) ** .72, .94, 26, .032, 6, .95, .22, 0., .095, .030, .13, 4)),
    ("pinnate", pinnate), ("magnolia", lambda: simple(OBOVATE, .94, 0, 0, 10, .55, .5)), ("ginkgo", fan), ("plane2", lambda: planeleaf(1)), ("cherry2", lambda: toothed(lambda u: np.sin(math.pi * u ** .86) ** .80, .92, 30, .036, 9, .80, .35, 0., 0., .012, .17, 5)), ("linden2", lambda: toothed(lambda u: np.sin(math.pi * u ** .72) ** .72, .94, 26, .032, 6, .95, .22, 0., .095, .030, .13, 7)), ("elm2", lambda: toothed(lambda u: np.sin(math.pi * u ** .80) ** .84, .90, 17, .045, 14, .95, .22, .45, 0., .055, .13, 6)), ("bark", None)]
def cook(name, make, k):
    if make is None:
        n = noise(6, 5, 4) * .5 + cv2.resize(np.random.default_rng(3).random((8, 200)).astype(np.float32), (M, M), interpolation=cv2.INTER_CUBIC) * .8 - .4; c = np.clip(1 + .22 * n, .4, 1.6)[..., None] * np.array((1.02, 1., .95)); return np.clip(c / 2, 0, 1) ** .5, np.ones((M, M)), np.full((M, M), .5), np.full((M, M), .5), np.full((M, M), .8), np.zeros((M, M))
    m, v = make(); m = m.astype(np.float32); hurt = name.endswith("2"); inside = dist(m > .5); rim = np.exp(-inside / .012); net = cells(1500, k + 40) if name != "pinnate" else np.zeros((M, M), np.float32); spot = noise(7, k + 60, 4); fine = noise(60, k + 80, 2); vs = cv2.GaussianBlur(v, (0, 0), 1.5); near = cv2.GaussianBlur(v, (0, 0), 14)
    # upper face: veins a little paler and yellower, the blade between them deeper towards the middle, mottled; margin thin
    wide = noise(3, k + 90, 2); base = 1 + .060 * spot + .035 * fine - .07 * net - .24 * np.clip(near * 2, 0, 1); c = base[..., None] * (1 + wide[..., None] * np.array((.075, .015, -.05))); c = c * (1 - vs[..., None]) + vs[..., None] * np.array((1.55, 1.38, 1.30)); c *= (1 + rim * .10)[..., None]
    thin = np.clip(1.02 - .80 * vs - .16 * net * (1 - vs) + .035 * spot + .03 * fine + .12 * rim, .05, 1.25) / 1.25; brown = np.zeros((M, M), np.float32)
    if hurt:      # a few holes with a brown edge, a dry tip, rusty spots
        r = np.random.default_rng(k * 7 + 1); ys, xs = np.where(inside > .02)
        for _ in range(7): j = r.integers(len(ys)); d = np.hypot((X - X[ys[j], xs[j]]) / 2, Y - Y[ys[j], xs[j]]) + .007 * noise(30, int(r.integers(9999)), 1) * .5; R = r.uniform(.008, .030); m = np.where(d < R, 0, m); brown = np.maximum(brown, np.exp(-np.clip(d - R, 0, 1) / .007))
        for _ in range(14): j = r.integers(len(ys)); d = np.hypot((X - X[ys[j], xs[j]]) / 2, Y - Y[ys[j], xs[j]]); brown = np.maximum(brown, .8 * (d < r.uniform(.003, .010)))
        brown = np.maximum(brown, np.clip((Y + .05 * spot - .84) / .05, 0, 1)); brown = np.maximum(brown, np.clip(rim * 1.6 - .7 + .2 * spot, 0, 1) * .5)
    else: brown = np.clip(rim * 1.1 - 1.0 + .15 * spot, 0, 1) * .6
    c = c * (1 - brown[..., None]) + brown[..., None] * np.array((2.3, 1.0, .9)) * (.8 + .2 * fine[..., None].clip(-1, 1)); thin = thin * (1 - .72 * brown)
    off = cv2.distanceTransform((v < .3).astype(np.uint8), cv2.DIST_L2, 5) / M; quilt = {'elm': 1., 'cherry': .8, 'linden': .55, 'plane': .35, 'oak': .25}.get(name.rstrip('2'), .2) * cv2.GaussianBlur(np.sqrt(np.clip(off / .028, 0, 1)), (0, 0), 7)      # the blade rises between its ribs
    h = 1.9 * quilt - .9 * vs + .35 * np.clip(near * 2, 0, 1) - .10 * net + .10 * cv2.GaussianBlur(spot, (0, 0), 6); gx, gy = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=5) / 16, cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=5) / 16; s = 2.2; nx, ny = -gx * s, gy * s; q = np.sqrt(1 + nx * nx + ny * ny); rough = np.clip(.38 + .07 * spot + .05 * wide + .10 * vs + .25 * brown, .2, .9)
    return np.clip(c / 2, 0, 1) ** .5, m, nx / q * .5 + .5, ny / q * .5 + .5, rough, thin
if __name__ == "__main__":
    C, T = np.zeros((4 * N, 4 * N, 4), np.uint8), np.zeros((4 * N, 4 * N, 4), np.uint8)
    for k, (name, make) in enumerate(SHAPES):
        c, m, nx, ny, r, t = cook(name, make, k); sm = lambda q: q.reshape(N, SS, N, SS, -1).mean((1, 3)); w = sm(m[..., None]); w1 = np.maximum(w, 1e-4); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from cook_shrub_twigs import spread as S1
        def full(q):
            p = sm(q * m[..., None]) / w1; P = [(p * w, w[..., 0])]
            while P[-1][1].shape[0] > 1: a, b = P[-1]; h = b.shape[0] // 2; P.append((a.reshape(h, 2, h, 2, -1).mean((1, 3)), b.reshape(h, 2, h, 2).mean((1, 3))))
            f = P[-1][0] / max(1e-4, float(P[-1][1].mean()))
            for a, b in P[-2::-1]: f = f.repeat(2, 0).repeat(2, 1); z = np.minimum(1, b * 4)[..., None]; f = f * (1 - z) + a / np.maximum(b, 1e-4)[..., None] * z
            return f
        a = full(c); b = full(np.dstack([nx, ny, r, t])); y, x = (k >> 2) * N, (k & 3) * N; C[y:y + N, x:x + N] = (np.clip(np.dstack([a[..., ::-1], w]), 0, 1) * 255 + .5).astype(np.uint8); T[y:y + N, x:x + N] = (np.clip(np.dstack([b[..., 2], b[..., 1], b[..., 0], b[..., 3]]), 0, 1) * 255 + .5).astype(np.uint8); print(name, round(float(w.mean()), 3), flush=True)
    cv2.imwrite(f"{OUT}/leaf39_near.png", C); cv2.imwrite(f"{OUT}/leaf40_near_n.png", T)
