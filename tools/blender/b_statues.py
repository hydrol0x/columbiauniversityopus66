"""The bronzes the walk passes closely:  blender -b --python tools/blender/b_statues.py -- assets/models [names] [--shot DIR]
Each figure is sculpted in a distance volume (sculptlib.Grid) laid out in metres; proportions were measured on the walking tour (structure from motion over
some hundred frames, then the surface points of tools/blender/relief/*.npz, which hold measured positions only). The colour of the metal is worked out per vertex:
dark where the cast is hollow or sheltered, pale green where rain reaches it, worn bronze on the ridges, streaks down the steep faces."""
import os, sys, struct, zlib; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sculptlib import *
import lion_hair
HERE = os.path.dirname(os.path.abspath(__file__))
GRIDS = []                                         # volumes of the model being made: the colouring reads the hollows and ridges from them

# ---- noise, relief measured in the film, colour ---------------------------------------------------------------------------------------------
def vnoise(p, f, seed=0):
    """smooth value noise 0..1 at the points p (n, 3); f: cells per metre, one number or three"""
    q = np.asarray(p, float) * np.asarray(f, float) + seed * 17.31; i = np.floor(q).astype(np.int64); t = q - i; t = t * t * (3 - 2 * t); out = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                h = ((i[:, 0] + a) * 73856093) ^ ((i[:, 1] + b) * 19349663) ^ ((i[:, 2] + c) * 83492791); h = (h ^ (h >> 13)) * 1274126177; h = ((h ^ (h >> 16)) & 0xffff) / 65535.
                out = out + h * (t[:, 0] if a else 1 - t[:, 0]) * (t[:, 1] if b else 1 - t[:, 1]) * (t[:, 2] if c else 1 - t[:, 2])
    return out
def fbm(p, f, n=3, seed=0): return sum(vnoise(p, np.asarray(f, float) * 2.1 ** k, seed + k) * .5 ** k for k in range(n)) / sum(.5 ** k for k in range(n))
def gsmooth(a, s):
    """Gaussian blur of a volume, s in samples"""
    r = int(max(1, round(3 * s))); k = np.exp(-.5 * (np.arange(-r, r + 1) / s) ** 2); k = (k / k.sum()).astype(np.float32)
    for ax in range(3):
        b = np.moveaxis(a, ax, 0); o = np.zeros_like(b)
        for j, w in enumerate(k): d = j - r; lo, hi = max(0, d), min(len(b), len(b) + d); o[lo - d:hi - d] += w * b[lo:hi] if hi > lo else 0
        a = np.moveaxis(o, 0, ax)
    return a
def redist(f, h, r=7):
    """the volume with honest distances within r samples of the surface (blends only write near themselves)"""
    d = np.where(f < 0, 0, np.minimum(np.maximum(f, 0), 1e3)).astype(np.float32)
    for _ in range(r):
        for ax in range(3): a = np.moveaxis(d, ax, 0); a[1:] = np.minimum(a[1:], a[:-1] + h); a[:-1] = np.minimum(a[:-1], a[1:] + h)
    return np.where(f < 0, f, np.maximum(d, 0))
def closed(f, h, r):
    """fills the gaps narrower than 2r: grown by r, then shrunk by the true distance. Curls laid over one another leave tunnels nobody sees, which eat the triangles"""
    e = r - f; d = np.where(e > 1.2 * h, 1e3, e).astype(np.float32); D = [(a, b, c) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1) if (a, b, c) > (0, 0, 0)]
    for _ in range(int(math.ceil(r / h)) + 3):
        for v in D:
            i = tuple(slice(max(0, k), None if k >= 0 else k) for k in v); j = tuple(slice(max(0, -k), None if k <= 0 else -k) for k in v); w = h * math.sqrt(sum(k * k for k in v)); d[i] = np.minimum(d[i], d[j] + w); d[j] = np.minimum(d[j], d[i] + w)
    return np.minimum(f, r - d)
def relief(G, pts, w=None, s=.012, lim=.07, keep=.35):
    """pulls the surface to measured points: the distances found there are spread over s metres and taken off the volume; keep: weight at which the sculpted form wins"""
    d = G.sample(pts); g = np.abs(d) < lim; p = pts[g]; d = d[g]; i = np.round((p - G.lo) / G.h).astype(int); m = ((i >= 0) & (i < G.n)).all(1); i = i[m]; d = d[m]; W = np.zeros(G.n, np.float32); D = np.zeros(G.n, np.float32); np.add.at(W, tuple(i.T), 1); np.add.at(D, tuple(i.T), d.astype(np.float32)); q = s / G.h; norm = (2 * PI) ** 1.5 * q ** 3; W = gsmooth(W, q) * norm; D = gsmooth(D, q) * norm; G.f -= D / (W + keep)
def hollow(p, e=.02):
    """-1 on sharp ridges .. +1 in deep hollows at the scale e"""
    out = np.zeros(len(p)); done = np.zeros(len(p), bool)
    for G in GRIDS:
        m = ~done & ((p > G.lo + 2 * e) & (p < G.lo + G.h * (G.n - 1) - 2 * e)).all(1); q = p[m]
        if not len(q): continue
        f0 = G.sample(q); near = np.abs(f0) < 4 * G.h; lap = sum(G.sample(q + s * e * a) for a in np.eye(3) for s in (1, -1)) / 6 - f0; j = np.nonzero(m)[0][near]; out[j] = -np.clip(lap[near] / e * 3., -1, 1); done[j] = True
    return out
def painted(f):
    """for BRONZE: metalwork() in shaders/metal.glsl takes a very strong blue for the mark of a painted patina and brings it back"""
    def g(P, N, A): c = np.clip(f(P, N, A), 0, 1); c[:, 2] = np.clip(np.maximum(c[:, 2], .69 * c[:, :2].max(1)) * 3.5 ** (1 / 2.2), 0, 1); return c
    return g
MARK = {}                                          # material tints (r, g, b) that stand for a colouring function instead of a flat tint
def mark(name, k, f): m = mat(name, (k, k, k)); MARK[k] = f; return m
A3 = lambda k: np.asarray(k if isinstance(k, tuple) else (k, k, k))
def ship2(name, lods, dist, ao=.8, collide=False, stone=1., bronze=1., soft=None, raw=None, comb=None):
    """like sculptlib.ship, with the colouring functions applied per vertex: f(P, N, A) -> sRGB 0..1; stone: how much of the corner shade stays on masonry, whose big plain faces it would smear over; soft(P) 0..1 takes some of it off elsewhere; bronze: the same for bronze (the colouring still gets all of it); raw: pieces that are no Blender objects, for each level a list of (P, N, uv, colour function of A), three rows per triangle; comb(P, N, M): texture coordinates of the objects"""
    body = b""; counts = []; rad = 0
    for l, L in enumerate(lods):
        P, N, M = mx._gather(L, 1); UV = np.zeros((len(P), 2)) if comb is None else comb(P, N, M); R = [] if raw is None else raw[l]; n0 = len(P)
        if R: P, N = (np.concatenate([a] + [r[k] for r in R]).astype(np.float32) for k, a in ((0, P), (1, N))); UV = np.concatenate([UV] + [r[2] for r in R]); M = np.concatenate([M, np.tile([[mx.IDS["BRONZE"], 0, 0, 0]], (len(P) - n0, 1)).astype(M.dtype)])
        A = mx._ao(P, N, ao, True); M = M.copy(); A = np.where(np.isin(M[:, 0], [mx.IDS[k] for k in ("LIMESTONE", "GRANITE", "PINKGRANITE", "MARBLE")]), 1 - (1 - A) * stone, A).astype(np.float32); A = A if soft is None else (1 - (1 - A) * (1 - soft(P))).astype(np.float32)
        for k, f in MARK.items():
            g = (M[:, 1:4] == A3(k)).all(1)
            if g.any(): M[g, 1:4] = np.clip(np.round(f(P[g], N[g], A[g]) * 255), 0, 255)
        for r in R: n1 = n0 + len(r[0]); M[n0:n1, 1:4] = np.clip(np.round(r[3](P[n0:n1], N[n0:n1], A[n0:n1]) * 255), 0, 255); n0 = n1
        A = np.where((M[:, 0] == mx.IDS['BRONZE']) | (M[:, 0] == mx.IDS['SASH']), 1 - (1 - A) * bronze, A).astype(np.float32); v, i = mx._pack(P, N, M, A, UV); rad = max(rad, float(np.linalg.norm(P, axis=1).max())); body += struct.pack("<ii", len(v), len(i)) + v.tobytes() + i.astype("<u4").tobytes(); counts.append(len(i) // 3)
    d = list(dist) + [1e9] * 3; raw = struct.pack("<iffffii", len(lods), rad, d[0], d[1], d[2], int(collide), 1) + struct.pack("<i", 0) + body; raw += b"\0" * (-len(raw) % 32); a = np.frombuffer(raw, np.uint8).reshape(-1, 32); dl = np.diff(a.astype(np.int16), axis=0, prepend=np.zeros((1, 32), np.int16)).astype(np.uint8); p = os.path.join(mx.OUT, name + ".mdl")
    open(p, "wb").write(struct.pack("<II", len(raw), 32) + zlib.compress(dl.T.tobytes(), 9)); print(f"MODEL {name}: {counts} tris, radius {rad:.2f}, {os.path.getsize(p) // 1024} KB", flush=True); names = open(INDEX).read().split() if os.path.exists(INDEX) else []
    if name not in names: open(INDEX, "a").write(name + "\n")
def mix(a, b, t): return a + (b - a) * (np.clip(t, 0, 1)[:, None] if np.ndim(t) else t)
def rgb(*c): return A(c, float)[None] / 255.

# ---- Scholar's Lion (Greg Wyatt, 2004) ----------------------------------------------------------------------------------------------------------
# faces -Y, left flank towards +x. Lengths in metres above a level 12 cm over the pavement (DZ); limb centres and radii fitted to the measured points
DZ = .12
LION = [
    ("tube", .10, [(-.01, -.53, 1.90, .22), (0, -.12, 2.01, .230), (0, .12, 2.04, .218), (0, .44, 2.11, .200), (0, .62, 2.11, .19)]),       # trunk
    ("ell", .12, [.01, -.58, 1.93, .29, .22, .24]), ("ell", .12, [-.05, -.78, 2.30, .40, .37, .51]), ("ell", .10, [-.08, -.57, 2.20, .35, .42, .45]),      # chest, mane, neck
    ("ell", .06, [-.075, -1.04, 2.40, .15, .19, .12]), ("tube", .05, [(-.05, -1.10, 2.41, .08), (-.085, -1.24, 2.32, .07), (-.095, -1.33, 2.29, .045)]), ("tube", .05, [(-.04, -.99, 2.17, .10), (-.07, -1.10, 2.10, .08), (-.09, -1.20, 2.09, .05)]),
    ("tube", .06, [(.16, -.62, 1.95, .16), (.215, -.68, 1.72, .115), (.215, -.70, 1.50, .086), (.212, -.73, 1.36, .070), (.21, -.74, 1.27, .074)]), ("tube", .04, [(.208, -.76, 1.255, .076), (.200, -.88, 1.235, .066)]),      # left fore leg, paw
    ("tube", .06, [(-.17, -.47, 1.92, .16), (-.20, -.29, 1.70, .112), (-.21, -.155, 1.50, .082), (-.21, -.105, 1.36, .070), (-.21, -.10, 1.27, .074)]), ("tube", .04, [(-.21, -.12, 1.255, .074), (-.21, -.25, 1.235, .064)]),
    ("tube", .08, [(.10, .46, 2.08, .19), (.15, .42, 1.86, .150), (.185, .47, 1.70, .105), (.19, .575, 1.55, .078), (.19, .57, 1.42, .066), (.195, .53, 1.28, .070)]), ("tube", .04, [(.20, .47, 1.255, .070), (.212, .31, 1.235, .064)]),     # hind legs
    ("tube", .08, [(-.12, .55, 2.05, .19), (-.15, .68, 1.86, .145), (-.16, .86, 1.72, .102), (-.17, 1.09, 1.56, .070), (-.17, 1.14, 1.42, .056), (-.17, 1.12, 1.28, .062)]), ("tube", .04, [(-.175, 1.08, 1.255, .068), (-.20, .93, 1.235, .062)]),
    ("tube", .05, [(0, .70, 2.24, .060), (0, .88, 2.345, .045), (-.01, 1.10, 2.35, .041), (-.03, 1.29, 2.21, .039), (-.08, 1.36, 1.98, .037), (-.13, 1.29, 1.78, .035), (-.155, 1.21, 1.62, .040), (-.175, 1.185, 1.48, .048), (-.18, 1.15, 1.34, .030)])]     # tail
class Vol(Grid):
    """the ellipsoid distance is an underestimate far from flat shapes; held up by the distance to their box, so that blends end inside their window"""
    def ell(s, c, r, k=.02, R=None, cut=False): c = s.tr(c); q = s.sc(); r = A(np.broadcast_to(r, (3,)), float) * q; R = s.ro(R); e = r if R is None else np.sqrt((R ** 2) @ (r ** 2)); s.apply(c - e, c + e, k * q, lambda P: np.maximum(d_ell(P, c, r, R), d_box(P, c, r, 0., R)), cut)
def relief_points(name): return np.cumsum(np.load(os.path.join(HERE, "relief", name + ".npz"))["d"].astype(np.int64), 0) / 1000.
def press(G, fn, band=.045):
    """moves the skin outwards by fn(points): fields laid out on the side view, evaluated only near the surface"""
    i = np.nonzero(np.abs(G.f) < band); P = np.stack([G.lo[a] + G.h * i[a] for a in range(3)], 1); out = np.empty(len(P), np.float32)
    for k in range(0, len(P), 400000): out[k:k + 400000] = fn(P[k:k + 400000])
    G.f[i] -= out
def streaks(p, d, f, L, seed=0, n=9):
    """noise 0..1 drawn out along the unit vectors d: averaged over a stroke 2 L long, so it looks combed"""
    s = sum(vnoise(p + d * t, f, seed) for t in np.linspace(-L, L, n)) / n; return np.clip((s - .5) * math.sqrt(n * .55) + .5, 0, 1)
def combed(S_, G, seeds, flow, rs, length, width, lift, strands=4, steps=9, k=.0025, curl=1., swirl=0):
    """locks of hair as a sculptor models them: a few wires side by side, thick in the middle, running together in a tip that stands off the body. Neighbours swing alike (one field of swirl for all)"""
    n = len(seeds); P = [seeds]; p = seeds.copy(); Lk = length * rs.uniform(.7, 1.3, n); own = rs.normal(0, .22, n); wave = 5 * vnoise(seeds, 3.1, 40 + swirl) + rs.uniform(-.5, .5, n); S = []
    for i in range(steps):
        N = S_.normal(p, .024); d = flow(p, N); d -= N * (d * N).sum(1, keepdims=True); d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6); s = np.cross(N, d); t = i / steps; a = curl * (1.5 * (vnoise(p, 5.2, 60 + swirl) - .5) + own + (.35 + .55 * t) * np.sin(wave + 5.2 * t)); d = d * np.cos(a)[:, None] + s * np.sin(a)[:, None]; S.append((N, np.cross(N, d)))
        p = p + d * (Lk / steps)[:, None]; q = S_.sample(p); N = S_.normal(p, .024); p = p - N * np.clip(q, -.02, .02)[:, None]; P.append(p)
    S.append(S[-1]); t = np.linspace(0, 1, steps + 1); prof = np.interp(t, (0, .12, .45, .8, 1), (.45, .85, 1, .72, .16)); W = width * rs.uniform(.7, 1.3, n)
    for j in range(n):
        N = A([S[i][0][j] for i in range(steps + 1)]); s = A([S[i][1][j] for i in range(steps + 1)]); C0 = A([P[i][j] for i in range(steps + 1)]); up = (lift if np.ndim(lift) == 0 else lift[j]) * rs.uniform(.55, 1.4) * np.interp(t, (0, .3, .75, 1), (-.25, .25, .9, .75)); r = W[j] / strands * 1.18; m = strands
        for q in range(m):
            u = (q - (m - 1) / 2) * 2 / m; ph = rs.uniform(0, 6.28); e = rs.uniform(.82, 1.) if q not in (m // 2,) else 1.; c = C0 + s * (u * W[j] * prof + .20 * r * np.sin(ph + 6 * t))[:, None] + N * (up + .012 * (1 - u * u) * prof + .30 * r * np.cos(ph + 5 * t))[:, None]; kk = max(4, int(round((steps + 1) * e))); G.tube(c[:kk], r * (.35 + .65 * prof[:kk]) * rs.uniform(.85, 1.15) * np.interp(np.arange(kk), (0, kk - 3, kk - 1), (1, 1, .45)), k)
HEADYAW = -15.                                     # the head looks a little to its right (film, 434 and 446 s)
def lion_head(G):
    """broad face plate, flat forehead, straight wide bridge, square muzzle with a short upper lip, small round eyes well apart, open mouth; measured on the winter film (438 to 444) and the 4K walk (434).
    H = point between the eyes, the head turned a few degrees to its right"""
    H = V(-.070, -1.19, 2.45); R = rot((0, 0, 1), HEADYAW); T = lambda *p: tuple(R @ V(*muzzle(*p)) + H)
    def e(p, r, k=.02, cut=False, rx=0., ry=0., rz=0.): G.ell(T(*p), r, k, R @ rot((0, 0, 1), rz) @ rot((0, 1, 0), ry) @ rot((1, 0, 0), rx), cut)
    def t(P, r, k=.02, cut=False, flat=None, sp=3): G.tube([T(*p) for p in P], r, k, cut, None if flat is None else (R @ V(*flat[0]), flat[1]), sp)
    def bx(p, h, rad, k=.02, cut=False, rx=0.): G.box(T(*p), h, rad, k, R @ rot((1, 0, 0), rx), cut)
    S2 = (-1, 1); X = lambda s, P: [(s * x, y, z) for x, y, z in P]
    e((0, .11, -.01), (.195, .17, .150), .05); e((0, .045, .035), (.170, .105, .088), .05); t([(0, .03, .050), (0, -.045, .014), (0, -.115, -.030), (0, -.172, -.068)], [.066, .058, .052, .046], .030, flat=((1, 0, 0), 1.50)); bx((0, -.106, -.066), (.072, .088, .040), .016, .018, rx=33)          # skull, forehead, bridge
    bx((0, -.108, -.136), (.080, .082, .044), .036, .040, rx=28)
    for s in S2:
        t(X(s, [(.044, -.052, .032), (.092, -.066, .044), (.142, -.042, .036), (.184, .016, .004)]), [.014, .022, .022, .013], .024)                     # brow
        e((s * .128, .012, -.090), (.074, .085, .110), .06); e((s * .100, -.045, -.140), (.052, .070, .056), .05); e((s * .132, .050, -.200), (.062, .085, .105), .05)          # cheek running into the muzzle, jaw
        e((s * .050, -.142, -.160), (.056, .050, .046), .022); e((s * .082, -.090, -.168), (.030, .066, .044), .030)                                       # whisker pads, flat
        t(X(s, [(.020, -.180, -.196), (.060, -.166, -.208), (.098, -.106, -.214), (.118, -.034, -.232), (.124, .018, -.268)]), [.006, .010, .012, .012, .009], .020)       # rim of the upper lip, falling over the corner of the mouth
        pass
    bx((0, -.184, -.106), (.078, .022, .031), .010, .006, rx=-22); t([(-.086, -.164, -.096), (-.062, -.188, -.080), (0, -.203, -.074), (.062, -.188, -.080), (.086, -.164, -.096)], [.007, .008, .008, .008, .007], .006); t([(0, -.206, -.120), (0, -.200, -.150)], [.017, .010], .010)     # nose leather: a wide wedge looking forward and down
    for s in S2:
        t(X(s, [(.026, -.216, -.124), (.050, -.206, -.114), (.074, -.184, -.112), (.092, -.156, -.120)]), [.0130, .0235, .0215, .0080], .003, True); t(X(s, [(.030, -.206, -.146), (.060, -.190, -.146), (.084, -.164, -.142)]), [.006, .008, .005], .006); t(X(s, [(.008, -.208, -.160), (.034, -.202, -.180), (.066, -.172, -.192)]), [.002, .003, .002], .008, True)          # nostrils, rim under them, slit of the lip
    for i in range(4): t([(-.050 + .006 * i, -.046 + .024 * i, .046 + .016 * i), (-.012, -.052 + .022 * i, .046 + .018 * i), (0, -.050 + .022 * i, .040 + .018 * i), (.012, -.052 + .022 * i, .046 + .018 * i), (.050 - .006 * i, -.046 + .024 * i, .046 + .016 * i)], [.001, .0035, .0045, .0035, .001], .012, True)          # frown over the bridge
    t([(-.086, .02, -.325), (-.078, -.066, -.335), (0, -.112, -.342), (.078, -.066, -.335), (.086, .02, -.325)], [.032, .034, .037, .034, .032], .03); e((0, -.084, -.380), (.084, .064, .046), .020); e((0, .02, -.38), (.09, .10, .055), .05)      # lower jaw, ball of the chin
    e((0, -.055, -.262), (.100, .130, .042), .010, True, rx=5); e((0, -.15, -.250), (.084, .09, .032), .012, True); e((0, .04, -.258), (.108, .08, .030), .012, True)        # the open mouth
    t([(-.108, .015, -.268), (-.094, -.058, -.298), (-.052, -.112, -.300), (0, -.128, -.292), (.052, -.112, -.300), (.094, -.058, -.298), (.108, .015, -.268)], [.011, .014, .015, .016, .015, .014, .011], .008)                 # lower lip, a rolled rim
    t([(-.080, -.076, -.330), (-.040, -.124, -.334), (0, -.138, -.332), (.040, -.124, -.334), (.080, -.076, -.330)], [.003, .005, .006, .005, .003], .012, True); e((0, -.050, -.300), (.050, .085, .020), .01, rx=8)
    for s in S2:
        t([(s * .054, -.156, -.204), (s * .056, -.162, -.230), (s * .053, -.154, -.256)], [.014, .010, .003], .005, sp=0); t([(s * .056, -.112, -.300), (s * .058, -.120, -.280), (s * .056, -.112, -.260)], [.013, .009, .003], .005, sp=0)      # canines
        e((s * .127, -.060, -.004), (.046, .032, .027), .007, True, ry=s * 14, rz=-s * 26); e((s * .128, -.040, -.002), (.0275, .0275, .0265), .002)                     # eyes: a full ball in a shallow socket
        t(X(s, [(.084, -.066, -.012), (.106, -.076, .018), (.138, -.068, .025), (.172, -.026, .004)]), [.006, .0095, .0100, .006], .004); t(X(s, [(.086, -.062, -.013), (.108, -.068, -.031), (.140, -.056, -.031), (.170, -.026, -.006)]), [.004, .0070, .0070, .004], .004); t(X(s, [(.090, -.064, -.046), (.120, -.056, -.056), (.158, -.016, -.044)]), [.002, .004, .002], .014, True)
    for i in range(6): x = .0125 * (i - 2.5); t([(x, -.184, -.206), (x * 1.1, -.180, -.224)], [.0060, .0048], .003, sp=0)                             # incisors
def muzzle(x, y, z):
    """the drawing of lion_head() fitted to the film: muzzle a quarter longer, mouth 3 cm nearer to the nose"""
    return x, y if y > -.06 else -.06 + (y + .06) * 1.27, z + .034 * float(smooth(np.float64((-.13 - z) / .05)) * (1 - .75 * smooth(np.float64((-.235 - z) / .06))))
def face_ring(P):
    """0 between the eyes, 1 where the bare face ends and the hair begins, seen from the front; and the same point in the frame of the head"""
    q = (P - V(-.070, -1.19, 2.45 + DZ)) @ rot((0, 0, 1), HEADYAW); return np.hypot(q[:, 0] / np.interp(q[:, 2], (-.38, -.33, -.27, -.12, .05), (.165, .160, .175, .185, .205)), (q[:, 2] + .105) / np.where(q[:, 2] > -.105, .250, .300)) + 1.6 * np.maximum(q[:, 1] - .06, 0) / .2 + .34 * (vnoise(q, 13., 5) - .5), q
def lion_ears(G, B, rs):
    """crown of hair as a wide arch; ears as round cups in its side, a hand above the eyes, open to the front, hair in the shell"""
    G.ell((-.055, -.90, 2.62), (.300, .230, .185), .10); G.ell((-.060, -1.02, 2.56), (.255, .110, .130), .06); [G.ell((-.055 + s * .255, -.90, 2.50), (.120, .180, .170), .08) for s in (1, -1)]
    for s, c in ((1, (.282, -.950, 2.565)), (-1, (-.412, -.925, 2.565))):
        f = lambda a, d, u: V(c[0] + s * a, c[1] + d, c[2] + u); sp_ = lambda P, r, k, cut=False: G.tube([f(*p) for p in P], r, k, cut, sp=4)
        sp_([(-.045, .03, -.02), (.0, .022, .004), (.036, .034, .016), (.060, .055, .012)], [.044, .051, .040, .015], .02); sp_([(-.006, -.034, .002), (.018, -.024, .008), (.040, .004, .012), (.050, .030, .010)], [.018, .023, .015, .004], .010, True); sp_([(-.060, -.045, .050), (-.030, -.058, .010), (.004, -.050, -.040)], [.012, .020, .010], .012)
MANE = ([1.80, 1.90, 2.0, 2.15, 2.26, 2.30, 2.42, 2.52, 2.62, 2.75, 2.92], [-.84, -.77, -.73, -.69, -.61, -.50, -.43, -.33, -.33, -.44, -.62])      # hind edge of the mane: height, y (off the 4K film, second 446)
LAT = A([(-.40, 2.10), (-.33, 2.14), (-.17, 2.225), (0, 2.265), (.14, 2.285), (.24, 2.355), (.34, 2.44)])                                          # lower edge of the plate of muscle that runs from the armpit to the hip
def flank(P):
    """what shows on the bare sides: the plate of back muscle with a hard lower edge, ribs under it, hollow flank, front edge of the thigh, shoulder"""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]; side = smooth((np.abs(x) - .07) / .08); s0 = smooth((y + .42) / .08) * smooth((.38 - y) / .08); ze = np.interp(y, LAT[:, 0], LAT[:, 1]); d = z - ze
    v = s0 * (.017 * smooth((d + .008) / .026) * np.exp(-np.maximum(d, 0) / .11) - .009 * smooth(-d / .018) * np.exp(-np.maximum(-d, 0) / .07)); u = (y - .62 * np.maximum(2.22 - z, 0) + 1.5 * np.maximum(2.02 - z, 0) ** 1.5 + .016 * np.sin(9 * z) + .012 * np.sin(23 * y + 2)) / .066; w = np.abs((u + .5) % 1 - .5) * 2
    rib = smooth(-d / .035) * smooth((z - 1.90) / .10) * smooth((y + .40) / .10) * smooth((.27 - y) / .10); v += rib * (.0085 * (1 - w ** 1.7) - .0045) * (.75 + .5 * vnoise(P, 6., 3))
    q = np.hypot((y - .325 + .25 * (z - 2.17)) / .062, (z - 2.18) / .135); v -= .012 * smooth(1.25 - q); g = np.interp(z, [1.75, 1.9, 2.0, 2.15, 2.28, 2.38, 2.44], [.37, .335, .33, .42, .485, .61, .66]); e = y - g; tz = smooth((z - 1.80) / .1) * smooth((2.43 - z) / .05); v += tz * (.012 * smooth((e + .02) / .05) * np.exp(-np.maximum(e, 0) / .08) - .009 * smooth(-e / .035) * np.exp(-np.maximum(-e, 0) / .05))
    v += .016 * np.exp(-(((y - .33) / .035) ** 2 + ((z - 2.44) / .035) ** 2)) + .012 * np.exp(-(((y - .64) / .05) ** 2 + ((z - 2.36) / .04) ** 2)); r = np.hypot((y + .590 - .12 * (z - 2.1)) / .092, (z - 2.09) / .185); v += .022 * smooth((1.15 - r) / .55)
    return v * side
SINEW = [  # ridges on the legs (raw metres): half width, height, points (y, z) on the outer side; s: which leg
    (.014, .010, [(-.74, 1.95), (-.755, 1.75), (-.76, 1.55), (-.77, 1.42)]), (.012, .009, [(-.64, 1.90), (-.675, 1.72), (-.70, 1.55), (-.71, 1.42)]), (.016, .012, [(-.60, 1.92), (-.56, 1.84), (-.60, 1.74)]),
    (.018, .012, [(.52, 2.25), (.50, 2.10), (.46, 1.92), (.44, 1.76), (.47, 1.62)]), (.014, .010, [(.66, 2.20), (.63, 2.0), (.58, 1.82), (.56, 1.66)]), (.016, .012, [(.36, 1.96), (.39, 1.84), (.435, 1.70)]), (.010, .010, [(.60, 1.62), (.565, 1.52), (.50, 1.42)]), (.009, .008, [(.52, 1.62), (.48, 1.52), (.43, 1.43)])]
def sinews(P):
    y, z = P[:, 1], P[:, 2]; v = np.zeros(len(P)); outer = smooth((P[:, 0] - .10) / .06)
    for w, h, pts in SINEW:
        q = spline(A(pts, float), 5); d = np.full(len(P), 9.); T = np.zeros(len(P)); n = len(q) - 1
        for i in range(n):
            ab = q[i + 1] - q[i]; t = np.clip(((y - q[i, 0]) * ab[0] + (z - q[i, 1]) * ab[1]) / (ab @ ab), 0, 1); e = np.hypot(y - q[i, 0] - ab[0] * t, z - q[i, 1] - ab[1] * t); m = e < d; d[m] = e[m]; T[m] = ((i + t) / n)[m]
        v = np.maximum(v, h * np.exp(-(d / w) ** 2) * np.sin(PI * np.clip(T * .9 + .05, 0, 1)) ** .5)
    return v * outer
P0 = V(-.07, -1.08, 2.36 + DZ); unit_ = lion_hair.unit
def LIONFLOW(p, N): r = unit_(p - P0); return r * .80 + V(0, .50, 0) + V(0, 0, -.85) * np.clip(1.15 - np.abs(N[:, 2:3]), .15, 1)      # away from the face, back and down
def mane_mask(p):
    y, z = p[:, 1], p[:, 2]; f = np.minimum((np.interp(z, *MANE) - y) / .05, 1) * np.where(y < -.85, np.clip((face_ring(p)[0] - 1.02) / .16, 0, 1), 1) * np.clip((z - 1.80) / .06, 0, 1); return np.clip(f, 0, 1)
MANES = []                                                                                                    # the locks of the lion in work, for relief, colour and comb
EARS = ((.290, -.945, 2.570 + DZ), (-.420, -.920, 2.570 + DZ))
def lion_mane(G):
    """raises the locks out of the volume"""
    rs = np.random.RandomState(7); B = Grid(G.lo, G.lo + G.h * (G.n - 1) - 1e-6, G.h); B.f = gsmooth(np.clip(G.f, -.12, .12), .016 / G.h); S0, _ = G.nets(max(1, round(.017 / G.h))); Rh = rot((0, 0, 1), HEADYAW); H0 = V(-.070, -1.19, 2.45 + DZ)
    for _ in range(3): S0 = S0 - B.normal(S0, .02) * B.sample(S0)[:, None]
    def seeds(a, c, j): _, i = np.unique(np.floor(a / c + .37).astype(int), axis=0, return_index=True); return a[i] + rs.uniform(-j, j, (len(i), 3))
    def flow(p, N):
        """up and over the brow, sideways and down along the cheeks, down from the jaw; further off back and down"""
        fr, u = face_ring(p); w = np.hypot(u[:, 0], u[:, 2] + .105) + 1e-6; low = np.clip(-(u[:, 2] + .02) / .15, 0, 1); o = np.stack([u[:, 0] / w * (1 - .35 * low), .40 + .20 * (1 - low), (u[:, 2] + .105) / w * (1 - low * .3) - .80 * low], 1); bd = np.stack([np.sign(u[:, 0]) * .20, .25 + 0 * w, -1 + 0 * w], 1); k = smooth((-.33 - u[:, 2]) / .08) * (u[:, 1] < .22); o = mix(o, bd, k) @ Rh.T
        return mix(unit_(o), unit_(LIONFLOW(p, N)), smooth((fr - 1.35) / .6) * (1 - k))
    m = S0[(mane_mask(S0 + V(0, .04, 0)) > .3) & (B.normal(S0, .02)[:, 2] > -.95)]; fr, u = face_ring(m); near = lambda a: np.clip((np.interp(a[:, 2], *MANE) - a[:, 1] + .02) / .36, .45, 1) * np.clip(.50 + (face_ring(a)[0] - 1.) * np.where(a[:, 2] > 2.60, 2.2, 1.1), .5, 1.1); MANES.clear()
    for c, l, w, up, sw, g in ((.066, .24, .078, .012, 0, fr > 1.0), (.088, .32, .112, .032, 0, fr > 1.08), (.140, .42, .100, .046, 2, fr > 1.20)):
        a = seeds(m[g], c, c * .3); MANES.append(lion_hair.tufts(B, a, flow, vnoise, rs, l * near(a), w * np.clip(near(a) + .1, .55, 1), up * near(a), curl=1.2 + .2 * sw, swirl=sw)); print("INFO locks", len(a))
    def lift(P):
        ear = np.minimum(*[np.linalg.norm(P - V(*e), axis=1) for e in EARS]); return (lion_hair.relief(MANES, P)[0] - .012 + .030 * (streaks(P, unit_(flow(P, B.normal(P, .03))), 7.5, .09, 21) - .55)) * mane_mask(P) * smooth((ear - .070) / .035)
    press(G, lift, .050); G.f = redist(G.f, G.h)
def whiskers(G):
    """roots of the whiskers: three rows of small bumps on each side of the muzzle, raw pieces for ship2(), three levels"""
    Rh = rot((0, 0, 1), HEADYAW); H0 = V(-.070, -1.19, 2.45 + DZ); q = np.array([muzzle(s * (.092 + .003 * i), -.158 + .020 * i + .006 * j, -.150 - .014 * j - .002 * i) for s in (1, -1) for j in range(3) for i in range(5)]) @ Rh.T + H0
    for _ in range(4): n = G.normal(q, .02); q = q - n * G.sample(q)[:, None]
    P, N = lion_hair.beads(q, G.normal(q, .02), .0040, .0024); return [[(P, N, np.zeros((len(P), 2)), painted(lambda P, N, A: mix(rgb(104, 108, 88), rgb(76, 80, 66), np.clip(-N[:, 2], 0, 1))))], [], []]
def under_jaw(B, P, c):
    """the hair of the throat, sheltered by jaw and beard, has stayed black (434 to 442 s)"""
    n = np.concatenate([B.normal(P[i:i + 200000], .07) for i in range(0, len(P), 200000)]); w = smooth((-n[:, 2] * .8 - n[:, 1] * .55 - .12) / .45) * smooth((2.16 - P[:, 2]) / .22) * (P[:, 1] < -.45); return mix(c, rgb(17, 17, 19), .82 * w)
def lock_colour(P, N, A):
    """ochre and olive on the backs of the locks, dark brown where one rises from under its neighbours and in the creases; brown, olive and grey-green locks side by side"""
    H, no, t, x, _ = lion_hair.relief(MANES, P); up = N[:, 2]; r = lambda q: np.modf(np.sin(no * 12.9898 + q) * 43758.5453)[0] % 1; n = fbm(P, 9, 3, 3); w2 = fbm(P, 3.6, 3, 14); h1 = hollow(P, .010); h2 = hollow(P, .026); b = np.clip(.60 - h1 * 1.5 - h2 * 1.0 + .22 * (t - .5) + .9 * (n - .5) + .25 * (r(1.) - .5), 0, 1)
    c = mix(rgb(56, 47, 34), rgb(160, 144, 104), b); c = mix(c, rgb(138, 108, 66), np.clip((r(2.) - .40) * 1.5, 0, .55) * b); c = mix(c, rgb(112, 128, 104), np.clip((w2 - .50) * 4, 0, .50)); c = c * (1 - .22 * np.clip(up, 0, 1))[:, None]; c = mix(c, rgb(30, 26, 20), np.clip(h1 * 1.9 + h2 * 1.5 - .08, 0, .90)); return mix(c, rgb(26, 24, 21), np.clip(.80 - A * 1.35, 0, .75))
def lion_comb(P, N, M):
    """short hair: swept back from the nose over the face, down the legs, along the flanks (furrows() in shaders/metal.glsl)"""
    UV = np.zeros((len(P), 2)); body = (M[:, 1:4] == A3(1)).all(1) & (M[:, 0] == mx.IDS["BRONZE"]); q = P.reshape(-1, 3, 3).mean(1).repeat(3, 0); body = body.reshape(-1, 3).all(1).repeat(3); z = q[:, 2] - DZ; fr, u = face_ring(q); fc = body & (fr < 1.2) & (q[:, 1] < -.95); rs = np.random.RandomState(3); mouth = fc & ((u[:, 1] > -.235) & (np.abs(u[:, 0]) < .095) & (u[:, 2] < -.165) & (u[:, 2] > -.30) | (np.abs(np.abs(u[:, 0]) - .126) < .034) & (np.abs(u[:, 2] + .004) < .026) & (u[:, 1] < -.02) | (u[:, 1] < -.215) & (np.abs(u[:, 0]) < .08) & (u[:, 2] > -.150) & (u[:, 2] < -.080)); fc = fc & ~mouth
    if fc.any(): nose = V(-.095, -1.44, 2.36 + DZ); UV[fc] = lion_hair.cells(P[fc], N[fc], lambda p, n: unit_(p - nose) + V(0, .25, 0) - n * .2, 2, .030, rs)
    mn = body & ~fc & ~mouth & (mane_mask(q) > .3)
    if mn.any():
        no = lion_hair.relief(MANES, q[mn])[1]; _, _, t, x, T = lion_hair.relief(MANES, P[mn], no); ok = no >= 0; UV[mn] = np.where(ok[:, None], np.stack([11. + t * T["L"][no] + (no % 37) * .2, .3 + x * T["W"][no] + (no % 53) * .2], 1), 0)
    b = body & ~fc & ~mouth & ~mn
    if b.any(): UV[b] = lion_hair.cells(P[b], N[b], lambda p, n: np.where((p[:, 2:3] < 1.98), V(0, .15, -1), np.where(p[:, 1:2] > .72, V(0, .8, -.1), V(0, .8, -.55))) + 0 * n, 3, .11, rs)
    return UV
def lion_volume(h=.0085, seed=4, lo=(-.68, -1.54, 1.19), hi=(.66, 1.50, 3.08)):
    G = Vol(lo, hi, h); G.local(np.eye(3), (0, 0, DZ)); rs = np.random.RandomState(seed)
    for k, b, d in LION:
        if k == "ell": G.ell(d[:3], d[3:], b)
        else: d = A(d); G.tube(d[:, :3], np.maximum(d[:, 3], .01), b, sp=4 if len(d) > 2 else 0)
    G.tube([(-.05, -.82, 2.10), (-.035, -.79, 1.90), (-.02, -.78, 1.77), (-.02, -.78, 1.70)], [.23, .20, .15, .09], .12, sp=3); G.ell((-.04, -.62, 2.12), (.335, .20, .30), .14); [G.tube([(-.05 + s * .27, -.84, 2.34), (-.045 + s * .275, -.82, 2.14), (-.04 + s * .235, -.80, 1.96), (-.03 + s * .17, -.78, 1.82)], [.13, .135, .12, .09], .13, sp=3) for s in (1, -1)]                      # the ruff goes over into the hair of the chest without a crease
    Q = relief_points("lion"); Q = Q[~((Q[:, 1] > .78) & (Q[:, 2] > 1.75))]; face = (np.abs(Q[:, 0] + .08) < .22) & (Q[:, 1] < -1.10) & (Q[:, 2] > 2.0 + DZ); leg = Q[:, 2] < 1.80 + DZ; relief(G, Q[~leg], s=.05, lim=.14, keep=.3); relief(G, Q[Q[:, 2] < 1.95 + DZ], s=.055, lim=.05, keep=2.); fur = Q[:, 1] < -.40; relief(G, Q[~face & fur & ~leg], s=.030, lim=.07, keep=.5); relief(G, Q[~fur & ~leg], s=.040, lim=.05, keep=.8)
    G.world(); zz = G.lo[2] + G.h * np.arange(G.n[2]); q = smooth((2.06 - zz) / .10)[None, None].astype(np.float32); G.f = redist(G.f, G.h); G.f = G.f + (gsmooth(np.clip(G.f, -.1, .1), .017 / G.h) - .003 - G.f) * q * (np.abs(G.f) < .09); G.f = redist(G.f, G.h)
    mane = mane_mask
    G.tube([(-.05, -.84, 2.24), (-.04, -.80, 2.05), (-.03, -.80, 1.93), (-.03, -.81, 1.85)], [.21, .18, .14, .07], .10, sp=3)          # hair of the chest hanging before the fore legs
    # bare body first, then the mane drawn in under its locks
    press(G, flank); press(G, sinews)
    man2 = lambda p: np.minimum(mane(p), mane(p + V(0, .06, 0))); press(G, lambda P: -man2(P) * (.022 + .008 * smooth((2.40 - P[:, 2]) / .3)), .07); G.f = redist(G.f, G.h)
    G.local(np.eye(3), (0, 0, DZ)); lion_head(G); lion_ears(G, G, rs); G.world(); G.f = redist(G.f, G.h); lion_mane(G)
    # paws: long, furred, four toes; heel and wrist knobs
    G.local(np.eye(3), (0, 0, DZ))
    for (cx, cy, a, wd) in ((.198, -.86, 0, 1), (-.21, -.22, -3, 1), (.212, .33, 3, .96), (-.20, .96, -4, .96)):
        R = rot((0, 0, 1), a); q = lambda *p: tuple(R @ (V(*p) * wd) + V(cx, cy, 0) + V(0, 0, 1.175))
        for i in range(4): u = i - 1.5; f = -.030 * (1.5 - abs(u)); G.tube([q(u * .034, .10, .115), q(u * .042, .02, .098), q(u * .047, -.060 + f, .066), q(u * .048, -.105 + f, .032)], [.032, .036, .037, .031], .010, sp=3); G.tube([q(u * .048, -.120 + f, .048), q(u * .048, -.142 + f, .030), q(u * .048, -.146 + f, .010)], [.010, .008, .003], .004)
        G.ell(q(0, .05, .050), (.092, .105, .062), .03, R); G.ell(q(0, -.02, .080), (.080, .085, .050), .03, R)
    for p, r in (((.205, -.672, 1.43), .018), ((-.21, -.058, 1.43), .018), ((.195, .612, 1.47), .028), ((-.17, 1.150, 1.47), .028)): G.ell(p, (r * .9, r, r * 1.6), .045)
    G.world()
    def brush(P):
        """marks of the modelling tool, combed along the hair and down the limbs"""
        N = B.normal(P, .03); d = np.where((man2(P) > .3)[:, None], LIONFLOW(P, N), np.where((P[:, 2] < 1.95)[:, None], V(0, .15, -1) + 0 * N, V(0, .8, -.55) + 0 * N)); hd = (P[:, 1] < -1.0) & (man2(P) < .3); d = np.where(hd[:, None], V(0, 1, .10) + 0 * N, d); d = d - N * (d * N).sum(1, keepdims=True); d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6); return (streaks(P, d, 46., .045, 3) - .5) * np.where(man2(P) > .3, .0045, np.where(hd, .0055, .0060)) + hd * ((fbm(P, 34, 2, 5) - .5) * .0050 + (np.abs(fbm(P, (11, 11, 34), 2, 6) - .5) - .12) * .010 * smooth((P[:, 2] - 2.42 - DZ) / .08)) + (streaks(P, d, 24., .06, 7) - .5) * np.where(P[:, 2] < 2.0, .017, .008) * (man2(P) < .3) * ~hd
    B = Grid(G.lo, G.lo + G.h * (G.n - 1) - 1e-6, G.h); B.f = gsmooth(np.clip(G.f, -.12, .12), .010 / G.h); press(G, brush, .02); G.f = redist(G.f, G.h); return G
def on_mane(P): return np.clip((np.interp(P[:, 2], *MANE) + .05 - P[:, 1]) / .05, 0, 1) * np.where(P[:, 1] < -1.02, np.clip((np.hypot(P[:, 0] + .07, (P[:, 2] - 2.48) / 1.15) - .13) / .07, 0, 1), 1)
def patina(P, N, A, dark=1., green=0.):
    """weathered bronze: grey-green where rain washes, brown-black in hollows and under ledges, rubbed ridges, streaks down steep faces"""
    up = N[:, 2]; h1 = hollow(P, .014); h2 = hollow(P, .040); n = fbm(P, 5.5, 3); v = fbm(P, (34, 34, 4.5), 2, 5); c = mix(rgb(68, 78, 72), rgb(108, 108, 86), (n - .30) * 2.6); c = mix(c, rgb(130, 120, 78), (fbm(P, 3.2, 3, 9) - .50) * 4.5); c = mix(c, rgb(88, 124, 112), green)
    c = mix(c, rgb(42, 46, 46), np.clip((v - .50) * 5, 0, .8) * (1 - np.abs(up)) * dark); c = mix(c, rgb(118, 122, 100), np.clip(up * 1.2 - .35, 0, .50) * (.5 + v)); c = mix(c, rgb(136, 138, 116), np.clip(-h1 * .7, 0, .4)); c = mix(c, rgb(26, 28, 28), np.clip(h1 * 1.2 + h2 * .8, 0, .85)); c = mix(c, rgb(38, 40, 39), np.clip(-up * 1.1 - .25, 0, .8)); return mix(c, rgb(24, 25, 25), np.clip(1.05 - A * 1.35, 0, .85))
def lift_(c): return np.clip(c, 0, 1) ** .76 * np.array([.735, .745, .645])[None]            # dark olive, more in the shadows than on the first castings: 434 to 446 s
def lion_colour(P, N, A):
    c = patina(P, N, A); m = mane_mask(P); up = N[:, 2]; h1 = hollow(P, .012); h2 = hollow(P, .030); k = fbm(P, 9, 3, 3); g = m > 0; q = np.zeros((len(P), 3)); q[g] = under_jaw(GRIDS[0], P[g], lock_colour(P[g], N[g], A[g])); c = mix(c, q, m)
    w = fbm(P, (13, 13, 5), 3, 12); w2 = fbm(P, 4.5, 3, 14); st = (1 - np.abs(up)) * np.clip(1 - h1 * 1.2, 0, 1); c = mix(c, rgb(136, 132, 84), np.clip((w - .53) * 6, 0, .44) * st * (1 - m)); c = mix(c, rgb(84, 128, 116), np.clip((w2 - .52) * 6, 0, .38) * st * (1 - m))          # it is streaked with pale olive and green
    z = P[:, 2] - DZ; fr, u = face_ring(P); f = np.clip((1.12 - fr) / .10, 0, 1) * (u[:, 1] < .16); x = np.abs(u[:, 0]); g = mix(rgb(104, 98, 72), rgb(136, 118, 80), (k - .40) * 2.6); g = mix(g, rgb(104, 118, 94), np.clip((w2 - .48) * 4, 0, .45)); g = mix(g, rgb(92, 76, 52), np.clip((fbm(P, 11, 3, 23) - .46) * 4, 0, .75) * np.clip((x - .06) / .05, 0, 1) * np.clip((u[:, 2] + .09) / .05, 0, 1)); g = mix(g, rgb(58, 58, 46), np.clip((fbm(P, 55, 2, 27) - .56) * 6, 0, .5)); g = mix(g, rgb(150, 156, 128), np.clip(up * .8 - .1, 0, .55) * np.clip((.13 - x) / .05, 0, 1))
    g = mix(g, rgb(30, 31, 28), np.clip(h1 * 1.6 + h2 * .8 - up * .30 * (up < 0), 0, .9)); g = mix(g, rgb(24, 25, 24), np.clip(1.02 - A * 1.35, 0, .85)); g = mix(g, rgb(62, 64, 54), np.clip((-.262 - u[:, 2]) / .03, 0, .75)); c = mix(c, g, f)
    nose = (u[:, 1] < -.215) & (u[:, 2] > -.150) & (u[:, 2] < -.080) & (x < .085); c = mix(c, rgb(74, 66, 48), nose * .60); nst = np.minimum(np.linalg.norm((np.abs(u) * [1, 0, 0] + u * [0, 1, 1]) - [.052, -.240, -.114], axis=1), np.linalg.norm((np.abs(u) * [1, 0, 0] + u * [0, 1, 1]) - [.076, -.214, -.112], axis=1)); c = mix(c, rgb(14, 13, 11), np.clip((.030 - nst) / .010, 0, .92) * (h1 > -.15)); mouth = (u[:, 1] < -.02) & (u[:, 2] < -.165) & (u[:, 2] > -.310) & (x < .105) & (A < .60); c = mix(c, rgb(16, 16, 16), mouth * .85)
    for s in (1, -1):                                                                                          # eyeballs: olive, a drilled ring and pupil looking ahead
        o = np.array([s * .128, -.040, -.002]); d = u - o; n_ = np.linalg.norm(d, axis=1); c = mix(c, rgb(26, 25, 20), np.clip((.050 - n_) / .012, 0, .85) * (u[:, 1] < .0) * np.clip((n_ - .029) / .003, 0, 1)); ball = n_ < .0315; g_ = unit(np.array([s * .22, -1., -.10])); w_ = np.degrees(np.arccos(np.clip((d / np.maximum(n_, 1e-6)[:, None]) @ g_, -1, 1))); c = np.where(ball[:, None], mix(mix(rgb(112, 112, 84), rgb(54, 52, 40), np.clip((30 - w_) / 5, 0, 1)), rgb(12, 12, 12), np.clip((15 - w_) / 4, 0, 1) + np.clip(1 - np.abs(w_ - 31) / 4, 0, 1) * .6), c)
    c = c * (1 + (.24 * smooth((z - 1.72) / .16) * smooth((P[:, 1] + .45) / .12) * smooth((.78 - P[:, 1]) / .12) - .07 * smooth((1.72 - z) / .16)) * (1 - np.clip(up * 1.5 - .3, 0, 1)) * (1 - m))[:, None]; return lift_(c)
def plinth_colour(P, N, A):
    up = N[:, 2]; n = fbm(P, 4, 3, 2); v = fbm(P, (26, 26, 3), 2, 8); c = mix(rgb(96, 118, 84), rgb(138, 144, 96), (n - .3) * 2.2); c = mix(c, rgb(66, 70, 50), np.clip((v - .52) * 5, 0, .8)); t = mix(rgb(84, 112, 108), rgb(118, 134, 120), (fbm(P, 9, 3, 4) - .3) * 2.2); c = mix(c, t, np.clip(up * 2 - .6, 0, 1)); c = mix(c, rgb(40, 44, 40), np.clip(hollow(P, .012) * 1.4, 0, .7)); return lift_(mix(c, rgb(30, 33, 32), np.clip(1.0 - A * 1.4, 0, .8))) * (.80 + .22 * (np.abs(up) < .5))[:, None]
def pedestal(lod):
    """pink-grey granite, half sizes .475 x 1.44, on a low rounded base, under a heavy round-nosed cap; panels a shade darker than their dressed margins"""
    b = Build(); hx, hy, y0 = .475, 1.44, .02; st = mat("PINKGRANITE", (204, 206, 172)); dk = mat("PINKGRANITE", (192, 194, 160)); seg = (9, 5, 3)[lod]
    b.mat(st).rect([(.085, -.35), (.085, .108), (.078, .120), (.062, .126), (0, .128)], hx, hy, (0, y0, 0), top=False); m = .055; z0, z1 = .128, .985            # the paving of the model lies 6.5 cm over the one measured, the step at the foot is kept clear of it
    for c, u, w in (((0, y0 - hy), (1, 0), hx), ((0, y0 + hy), (-1, 0), hx), ((hx, y0), (0, 1), hy), ((-hx, y0), (0, -1), hy)):
        q = lambda a, z: (c[0] + u[0] * a, c[1] + u[1] * a, z); X = [-w, -w + m, w - m, w]; Z = [z0, z0 + .02, z1 - m, z1]
        for i in range(3):
            for j in range(3): b.mat(dk if i == 1 and j == 1 else st); b.ngon([q(X[i], Z[j]), q(X[i + 1], Z[j]), q(X[i + 1], Z[j + 1]), q(X[i], Z[j + 1])])
    a = np.linspace(-PI / 2, PI / 2, seg); b.mat(st).rect([(0, .985), (.012, .990), (.013, 1.022), (.026, 1.034)] + [(.026 + .064 * math.cos(t), 1.105 + .071 * math.sin(t)) for t in a] + [(-.030, 1.190)], hx, hy, (0, y0, 0)); o = [b.obj("ped", 40)]
    # the lettered plaque on the north side is "lion_plaque" in src/area_plates.cpp
    return o
def scholars_lion(shot=None):
    reset(); GRIDS.clear(); MARK.clear(); G = lion_volume(float(os.environ.get("LIONH", ".0056"))); G.f = redist(G.f, G.h); y = G.lo[1] + G.h * np.arange(G.n[1]); n = int((y < -.40).sum()); c = closed(G.f[:, :n], G.h, .0065); x, y, z = np.meshgrid(*[G.lo[a] + G.h * np.arange(G.n[a]) for a in range(3)], indexing="ij", sparse=True); bare = (y[:, :n] < -1.14) & (np.abs(x + .075) < .19) & (z - DZ > 2.0); G.f[:, :n] = np.where(bare, G.f[:, :n], c); GRIDS.append(G)
    F = Vol((-.47, -1.36, 1.17), (.47, 1.44, 1.38), .011); F.box((0, .04, 1.250), (.420, 1.330, .060), .014, 0); F.rough(.0045, 22, 3, lo=(-.47, -1.36, 1.285), hi=(.47, 1.44, 1.38)); F.rough(.0018, 60, 4)
    for x, y, r in ((.198, -.80, .15), (-.21, -.17, .15), (.212, .40, .15), (-.19, 1.02, .15)): F.ell((x, y, 1.300), (r * .9, r * 1.4, .022), .05)
    F.f = redist(F.f, F.h); GRIDS.append(F); a = mark("BRONZE", 1, painted(lion_colour)); p = mark("BRONZE", 2, painted(plinth_colour))
    fur = lambda P: np.minimum(-.50 - P[:, 1], P[:, 2] - 1.93); face = lambda P: np.minimum((1.10 - face_ring(P)[0]) * .18, -1.00 - P[:, 1])      # head and mane: many small folds, the face finer than the hair
    M_ = G.coarse("mane", a, [.0094, .0168, .034], part=lambda P: np.minimum(fur(P) + .012, .012 - face(P))); H_ = G.coarse("face", a, [.0066, .013, .034], part=lambda P: face(P) + .006); L = G.mesh("lion", a, [17500, 6500, 1700], part=lambda P: .015 - fur(P)); Q = F.mesh("plinth", p, [4500, 1300, 300]); lods = []
    for i in range(3):
        g = Build(); g.mat(p).rect([(.012, 1.176), (.014, 1.200), (0, 1.206)], .42, 1.33, (0, .04, 0), top=False); lods.append([M_[i], H_[i], L[i], Q[i], g.obj("lip")] + pedestal(i))
    ship2("scholars_lion", lods, (16, 45, 160), collide=False, raw=whiskers(G), comb=lion_comb, soft=lambda P: (P[:, 2] < 1.31) * .75)
    return lods[0]
# ---- Henry Moore, Reclining Figure (1969-70), on the lawn south of Havemeyer Hall ------------------------------------------------------------------
def loft(G, z, c, r, k, lo=None, hi=None, mod=None, cut=False, power=2.):
    """solid of stacked ovals: at the heights z centres c (x, y) and half sizes r (x, y); mod(angle, t) scales the outline"""
    z = A(z, float); c = A(c, float); r = A(r, float); o = V(0, 0, 0) if G.M is None else G.M[1]; m = r.max() * 1.3; lo = V(c[:, 0].min() - m, c[:, 1].min() - m, z[0]) + o; hi = V(c[:, 0].max() + m, c[:, 1].max() + m, z[-1]) + o
    def fn(P):
        X, Y, Z = P[0] - o[0], P[1] - o[1], P[2] - o[2]; Zc = np.clip(Z, z[0], z[-1]); cx, cy = np.interp(Zc, z, c[:, 0]), np.interp(Zc, z, c[:, 1]); rx, ry = np.interp(Zc, z, r[:, 0]), np.interp(Zc, z, r[:, 1]); x, y = X - cx, Y - cy
        if mod is not None: q = mod(np.arctan2(y / ry, x / rx), (Zc - z[0]) / (z[-1] - z[0])); rx = rx * q; ry = ry * q
        d = ((np.abs(x / rx) ** power + np.abs(y / ry) ** power) ** (1 / power) - 1) * np.minimum(rx, ry); return np.maximum(d, np.maximum(z[0] - Z, Z - z[-1])).astype(np.float32)
    G.apply(lo, hi, k, fn, cut)
def bronze_dark(P, N, A):
    """waxed dark brown bronze: handled ridges rubbed golden, hollows nearly black, faint green where water stands"""
    up = N[:, 2]; h1 = hollow(P, .03); h2 = hollow(P, .08); n = fbm(P, 2.6, 4); v = fbm(P, (22, 22, 2.6), 2, 5); c = mix(rgb(68, 59, 50), rgb(108, 92, 74), (n - .32) * 2.2); c = mix(c, rgb(142, 120, 92), np.clip(-h1 * 1.0 - h2 * .6 - .05, 0, .55)); c = mix(c, rgb(60, 52, 46), np.clip((v - .52) * 5, 0, .55) * (1 - np.abs(up))); c = mix(c, rgb(128, 140, 118), np.clip(up - .55, 0, .4) * (n > .55)); return mix(c, rgb(44, 38, 34), np.clip(1.0 - A * 1.25 + h1 * .6, 0, .85))
def reclining_figure(shot=None):
    """seen from the south: pointed neck and shoulder horn at the west end, saddle, one great leg on the ground, hip and knees at the east end. 3.4 m long, 2.25 m high"""
    reset(); GRIDS.clear(); MARK.clear(); G = Vol((-1.95, -1.15, .06), (1.95, 1.15, 2.42), .021); k = .16
    G.tube([(-1.43, .0, 2.235), (-1.42, 0, 2.05), (-1.385, 0, 1.78), (-1.33, 0, 1.46), (-1.27, 0, 1.15), (-1.22, 0, .82), (-1.20, 0, .50), (-1.20, 0, .20)], [.062, .088, .140, .225, .300, .335, .280, .205], k, sp=5)                # neck and breast
    G.tube([(-1.12, -.02, 1.22), (-1.00, -.04, 1.42), (-.95, -.05, 1.55)], [.26, .115, .035], .10, sp=4); G.ell((-1.10, .38, 1.02), (.26, .30, .30), .15)                                                                                   # shoulder horn, far shoulder
    G.tube([(-1.12, 0, .98), (-.80, .02, .98), (-.50, .02, 1.00), (-.20, .0, 1.02)], [.29, .20, .235, .33], k, sp=4)                                                                                                                         # saddle
    G.tube([(-.16, -.05, .98), (-.20, -.10, .62), (-.22, -.12, .30), (-.20, -.12, .10)], [.36, .425, .37, .29], k, sp=4)                                                                                                                       # the great leg
    G.tube([(-.10, .05, 1.16), (.28, .08, 1.24), (.62, .08, 1.27), (1.02, .10, 1.17), (1.36, .16, 1.02), (1.50, .20, .88)], [.24, .255, .245, .245, .225, .16], .13, sp=4)                                                                      # hip and thigh
    G.tube([(.50, -.16, 1.10), (.72, -.46, 1.08), (.90, -.62, 1.03)], [.24, .235, .185], .10, sp=4); G.tube([(.90, -.58, 1.02), (.93, -.58, .62), (.98, -.54, .28), (1.00, -.52, .09)], [.21, .235, .215, .185], .08, sp=4)                       # near knee and shin
    G.box((.93, -.62, .55), (.19, .16, .46), .10, .12); G.tube([(1.42, .20, .92), (1.52, .30, .62), (1.44, .36, .30), (1.38, .38, .09)], [.20, .165, .175, .19], .10, sp=4)                                                                    # shin squared off, far leg
    G.tube([(1.10, .60, 1.02), (.70, .55, 1.00), (.30, .36, 1.05)], [.18, .20, .24], .14, sp=4); G.ell((.45, -.20, .40), (.26, .60, .30), .10, None, True); G.ell((1.20, -.08, .42), (.20, .42, .36), .08, None, True); G.blur(3); G.f = redist(G.f, G.h); GRIDS.append(G); a = mark("BRONZE", 1, bronze_dark)
    L = G.mesh("moore", a, [15000, 4200, 1100]); lods = []; st = mat("LIMESTONE", (222, 214, 204))
    for i in range(3):
        b = Build(); b.mat(st).rect([(0, -.30), (0, .085), (-.02, .10)], 2.10, 1.05); 
        if i < 2: b.mat(mat("GRANITE", (150, 146, 142))).box((-.55, -1.52, -.1), (.05, -1.18, .10), "d"); b.mat(mat("SASH", (62, 62, 56))).face(*[b.verts([p])  for p in ((-.50, -1.50, .105), (0, -1.50, .105), (0, -1.20, .19), (-.50, -1.20, .19))]); b.mat(mat("GRANITE", (150, 146, 142))).box((-.52, -1.22, .08), (.02, -1.18, .185))
        lods.append([L[i], b.obj("base")])
    ship2("reclining_figure", lods, (22, 60, 260), collide=True); return lods[0]

# ---- Constantin Meunier, Le Marteleur (1886) ------------------------------------------------------------------------------------------------------
def marteleur_colour(P, N, A):
    """black-brown, with runs of light verdigris where the rain goes: cap, shoulders, front of shirt and apron"""
    c = patina(P, N, A, .8, .25); n = fbm(P, 7, 3, 4); c = mix(c, rgb(58, 62, 62), .30 + .35 * n); up = N[:, 2]; c = mix(c, rgb(92, 122, 110), np.clip(up * .9 - .35 + (n - .5), 0, .45)) * .46
    v = fbm(P, (13, 13, 3.2), 3, 9); return mix(c, rgb(64, 78, 73), np.clip((v - .53) * 5 + up * .5 - .1, 0, .34) * np.clip(A * 1.6 - .5, 0, 1))
def marteleur_stone(P, N, A):
    """golden sandstone, sawn smooth: brown-black growth in clots and along the bedding that rises to the right, clean and pale towards the foot"""
    c = mix(rgb(202, 189, 152), rgb(172, 156, 116), (fbm(P, 5, 3, 1) - .34) * 3.); x, y, z = P.T; q = np.stack([(.8 * x + .35 * y + .5 * z) * 5, (.87 * z - .45 * x - .2 * y) * 30, y * 6], 1); vein = fbm(q, 1., 3, 8); clot = fbm(P, 38, 3, 6); big = fbm(P, 3.6, 3, 2)
    m = clot + .55 * (vein - .5) + .65 * (big - .5) + .16 * smooth((P[:, 2] - .34) / .25) - .07 - .10 * np.clip(-N[:, 0], 0, 1); c = mix(c, rgb(104, 86, 50), np.clip((m - .40) * 1.7, 0, .52)); c = mix(c, rgb(70, 61, 45), np.clip((m - .66) * 3., 0, .34))
    c = mix(c, rgb(100, 88, 76), np.clip((big + .5 * (clot - .5) - .47) * 6, 0, .75) * np.exp(-((P[:, 2] - .47) / .055) ** 2)); return mix(c, rgb(214, 205, 182), np.clip((.50 - P[:, 2]) * 9 - .8 * (clot - .3), 0, .85))
MARTYAW = -19.                                    # he looks south, a little to the west; the block stands square to the houses
def marteleur(shot=None):
    """the hammerman at rest (gents.hammerman) on a tan sandstone block with a swept foot, LE MARTELEUR cut in its south side"""
    import gents, mathutils
    reset(); GRIDS.clear(); MARK.clear(); Z0 = 1.366; G = Vol((-.62, -.52, -.01), (.64, .46, 1.98), .0085); G.box((0, 0, 0), (.3, .3, .004)); gents.hammerman(G); G.f = redist(G.f, G.h); G.box((0, 0, -.30), (3, 3, .30), 0, .002, cut=True); G.rough(.0018, 26, 2); G.f = redist(G.f, G.h); R = rot((0, 0, 1), MARTYAW); GRIDS.append(G)
    a = mark("SASH", 1, lambda P, N, A: marteleur_colour((P - V(0, 0, Z0)) @ R, N, A)); L = G.mesh("man", a, [24000, 6000, 1500], weight=lambda p: .2 + .5 * (p[:, 2] > 1.5)); [m.data.transform(mathutils.Matrix.Translation((0, 0, Z0)) @ mathutils.Matrix.Rotation(math.radians(MARTYAW), 4, "Z")) for m in L]; lods = []
    stone = mark("LIMESTONE", 2, marteleur_stone); let = mat("LIMESTONE", (226, 208, 164)); brz = mat("SASH", (46, 48, 46)); hx, hy = .445, .400; prof = A([(.0, 1.27), (.012, 1.0), (.024, .70), (.033, .53), (.040, .475), (.062, .42), (.102, .36), (.140, .325), (.146, .246)])[::-1]
    for i in range(3):
        b = Build(); b.mat(stone).rect([(.20, -.35), (.20, .070), (.188, .080), (.140, .110), (.110, .150), (.094, .190), (.088, .216), (.060, .220), (.060, .224), (.066, .226), (.066, .246)] if i < 2 else [(.20, -.35), (.20, .08), (.066, .246)], hx, hy, top=False); n, m = ((38, 42), (10, 12), (2, 3))[i]; zz = np.linspace(.246, 1.27, m + 1); o = np.interp(zz, prof[:, 1], prof[:, 0]) if i < 2 else np.interp(zz, (.246, .37, 1.27), (.066, .040, 0)); u = np.linspace(-1, 1, n + 1)
        for c0, c1 in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
            a_, e_ = [np.stack([c[0] * (hx + o), c[1] * (hy + o), zz], 1) for c in (c0, c1)]; b.grid(a_[None] + (e_ - a_)[None] * ((u + 1) / 2)[:, None, None])
        b.ngon([(-hx, -hy, 1.27), (hx, -hy, 1.27), (hx, hy, 1.27), (-hx, hy, 1.27)])
        if i < 2: b.mat(let); b.text("LE", .1, (-.01, -hy - .012, 1.055), .003, 1.1, (.108, .078), True, (3, 1)[i]); b.text("MARTELEUR", .1, (.0, -hy - .017, .905), .003, 1.1, (.545, .072), True, (3, 1)[i])
        b.mat(brz); p = [(-.42, -.385), (.335, -.385), (.395, -.325), (.395, .385), (-.42, .385)]; b.grid(A([[(x, y, 1.268) for x, y in p], [(x, y, 1.355) for x, y in p], [(x * .975, y * .97, 1.366) for x, y in p]]).transpose(1, 0, 2), cu=True); b.ngon([(x * .975, y * .97, 1.366) for x, y in p]); lods.append([L[i], b.obj("block", 40)])
    ship2("marteleur", lods, (16, 45, 170), collide=True); return lods[0]
# ---- Henry Moore, Three Way Piece: Points, Revson Plaza ----------------------------------------------------------------------------------------------
# x runs to the right and y away from the walker at 1148 s; outline read off that frame and scaled by the camera's distance: 2.2 m across, 2.1 m high, drum 2.23 x .87 m
def points_colour(P, N, A):
    """bright verdigris on everything the rain reaches, nearly black bronze under the overhangs"""
    up = N[:, 2]; n = fbm(P, 2.2, 4); v = fbm(P, (16, 16, 1.6), 2, 3); t = np.clip((up + .5 * (n - .5) - .02) / .40, 0, 1); g = mix(rgb(66, 116, 108), rgb(94, 146, 134), (n - .3) * 2.2); d = mix(rgb(40, 38, 40), rgb(62, 54, 51), (n - .3) * 2.); d = mix(d, rgb(66, 100, 98), np.clip((v - .56) * 5, 0, .45) * np.clip(up + .8, 0, 1)); e = np.clip((P[:, 0] + .1) / .7, 0, 1); d = mix(d, mix(rgb(40, 56, 58), rgb(60, 80, 80), (n - .3) * 2.), e * .60); c = mix(d, g, t); return mix(c, rgb(22, 21, 22), np.clip((1.05 - A * 1.5) + np.clip(-up - .15, 0, 1) * .55, 0, .88) * (1 - .15 * e))          # brown-black to the west, grey-green to the east (1138)
# outlines against the sky and the houses behind, read by eye from the 4K film: direction of view (degrees from east), distance, middle of the drum and pixels per metre (its diameter is 2.46 m), height of its top, points
POINTS = [
    (-4.8, 32.5, 456, 188, 598, [(212, 385), (215, 360), (225, 338), (250, 326), (290, 322), (330, 300), (365, 262), (400, 235), (430, 226), (470, 217), (520, 211), (553, 222), (572, 250), (578, 285), (620, 290), (655, 320), (673, 365), (672, 395), (640, 410), (610, 440), (590, 500), (560, 560), (530, 595), (485, 595), (470, 578), (440, 562), (410, 580), (385, 596), (340, 594), (322, 560), (300, 495), (270, 450), (235, 425)]),
    (37.4, 16.1, 360, 211, 500, [(195, 310), (192, 275), (198, 235), (212, 200), (232, 160), (265, 118), (310, 92), (350, 85), (410, 90), (440, 100), (447, 130), (462, 157), (500, 165), (540, 156), (590, 160), (628, 183), (648, 220), (656, 264), (640, 275), (605, 288), (572, 318), (550, 370), (535, 420), (520, 470), (507, 500), (488, 500), (462, 474), (432, 464), (400, 474), (380, 494), (345, 492), (320, 474), (305, 480), (287, 502), (268, 480), (245, 430), (215, 360)]),
    (63.8, 30.5, 364, 225, 508, [(118, 270), (124, 212), (145, 160), (175, 120), (215, 95), (260, 87), (305, 92), (335, 115), (350, 128), (372, 104), (398, 90), (430, 108), (447, 140), (500, 137), (560, 145), (608, 183), (634, 232), (600, 250), (570, 276), (553, 300), (549, 400), (556, 480), (540, 506), (470, 506), (430, 508), (390, 506), (350, 480), (328, 440), (300, 408), (286, 425), (298, 470), (296, 508), (200, 512), (165, 470), (150, 420), (135, 360)]),
    (107.6, 34.5, 290, 216, 457, [(62, 290), (62, 232), (80, 180), (110, 120), (140, 70), (165, 49), (190, 60), (220, 88), (240, 100), (300, 96), (360, 88), (430, 98), (480, 125), (520, 172), (550, 213), (571, 260), (560, 300), (530, 335), (495, 370), (470, 410), (440, 440), (410, 459), (370, 462), (332, 456), (310, 430), (295, 390), (285, 352), (262, 330), (240, 338), (200, 370), (165, 410), (140, 440), (125, 456), (105, 420), (85, 370), (68, 320)]),
    (158.6, 15.8, 400, 218, 506, [(180, 250), (190, 215), (220, 170), (260, 146), (270, 115), (300, 95), (340, 97), (385, 117), (410, 118), (440, 95), (480, 90), (515, 105), (560, 160), (610, 211), (640, 220), (665, 245), (670, 290), (667, 350), (655, 385), (620, 415), (590, 450), (560, 490), (530, 508), (500, 502), (475, 470), (463, 430), (430, 455), (395, 490), (370, 510), (340, 500), (320, 460), (300, 420), (275, 370), (250, 320), (212, 277)]),
    (172.3, 23., 351, 200, 494, [(130, 262), (135, 235), (160, 190), (200, 160), (240, 150), (253, 125), (270, 112), (320, 108), (365, 123), (385, 106), (410, 102), (440, 118), (470, 155), (500, 200), (530, 218), (575, 218), (600, 240), (611, 275), (602, 310), (580, 325), (556, 345), (550, 385), (520, 420), (490, 460), (465, 495), (430, 494), (410, 470), (385, 425), (350, 450), (310, 480), (285, 497), (270, 490), (260, 440), (245, 390), (225, 340), (190, 300), (150, 278)])]
Z0 = .92                                           # top of the drum in the model
def points_volume(h=.0145):
    """the body that fits all the outlines of the walk round it, rubbed smooth; then what no outline shows: the undercut of the flat-bottomed head, the ridge of the dome, the hollows between the three points"""
    lo, hi = (-1.45, -1.55, .84), (1.45, 1.45, 3.14); G = Vol(lo, hi, h); x, y, z = np.meshgrid(*[G.lo[a] + G.h * np.arange(G.n[a]) for a in range(3)], indexing="ij", sparse=True); G.f = np.full(tuple(G.n), -9., np.float32)
    for az, D, c, k, y0, q in POINTS:
        k = (y0 - min(p[1] for p in q)) / 1.95; a = math.radians(az); d = x * math.cos(a) + y * math.sin(a); s = 1 + d / D; u = (x * math.sin(a) - y * math.cos(a)) / s; w = (z - Z0) / s; q = spline(A([((X - c) / k, (y0 - Y) / k) for X, Y in q + q[:1]]), 3); g = .012; U = np.arange(-1.8, 1.8, g); T = np.arange(-.4, 2.6, g); uu, tt = np.meshgrid(U, T, indexing="ij"); best = np.full(uu.shape, 9.); ins = np.zeros(uu.shape, bool)
        for i in range(len(q) - 1):
            p, e = q[i], q[i + 1] - q[i]; L = max(e @ e, 1e-12); t = np.clip(((uu - p[0]) * e[0] + (tt - p[1]) * e[1]) / L, 0, 1); best = np.minimum(best, np.hypot(uu - p[0] - t * e[0], tt - p[1] - t * e[1])); cr = (p[1] > tt) != (q[i + 1][1] > tt); ins ^= cr & (uu < p[0] + e[0] * (tt - p[1]) / (e[1] if abs(e[1]) > 1e-9 else 1e-9))
        S_ = np.where(ins, -best, best).astype(np.float32); i = np.clip((u - U[0]) / g, 0, len(U) - 1.01); j = np.clip((w - T[0]) / g, 0, len(T) - 1.01); i, j = np.broadcast_arrays(i, j); i0 = i.astype(int); j0 = j.astype(int); a_ = (i - i0).astype(np.float32); b_ = (j - j0).astype(np.float32)
        v = (S_[i0, j0] * (1 - a_) + S_[i0 + 1, j0] * a_) * (1 - b_) + (S_[i0, j0 + 1] * (1 - a_) + S_[i0 + 1, j0 + 1] * a_) * b_; G.f = -smin(-G.f, -v.astype(np.float32), .05)
    M = Vol(lo, hi, h); M.local(np.eye(3), (0, 0, Z0)); t = M.tube; e = M.ell
    e((-.66, -.06, 1.34), (.50, .60, .66), .05); t([(-.64, -.05, 1.20), (-.69, -.08, .72), (-.73, -.10, .30), (-.745, -.12, .02)], [.50, .40, .22, .06], .14, sp=4)                       # the tall dome on its sharp point (west)
    e((.12, .16, 1.16), (.56, .60, .48), .16); t([(.16, .20, 1.30), (.21, .25, 1.62), (.23, .27, 1.93)], [.44, .27, .09], .12, sp=4); t([(.18, .40, 1.22), (.18, .80, 1.18), (.18, 1.06, 1.16)], [.46, .36, .30], .14, sp=4)      # body, its peak, the blunt snout to the north
    e((.52, .46, .98), (.56, .54, .44), .12); t([(.36, .30, 1.0), (.42, .42, .55), (.44, .47, .20), (.43, .48, .02)], [.46, .38, .22, .09], .14, sp=4); t([(.30, -.22, 1.10), (.44, -.36, .60), (.54, -.44, .22), (.57, -.46, .02)], [.42, .30, .18, .07], .14, sp=4)      # the bulge to the east, east and south points
    e((-.02, .06, .52), (.52, .46, .34), .16); t([(-.42, .02, .62), (.0, .10, .50), (.34, .06, .60)], [.24, .22, .24], .14, sp=4); e((-.22, -.66, 1.15), (.32, .44, .62), .08, None, True)          # hollow between dome and head: leaves the ridge of the dome sharp on that side
    C = Vol(lo, hi, h); C.local(np.eye(3), (0, 0, Z0)); C.ell((.48, -.60, 1.08), (.84, .70, .60), .02, rot((0, 0, 1), -8.)); C.box((.5, -.6, .53), (1.3, 1.3, .50), 0, .05, R=rot((1, 0, 0), -7.) @ rot((0, 1, 0), -4.), cut=True); M.f = smin(M.f - .035, C.f, .05)       # the flat-bottomed head to the south
    M.f = redist(M.f, h); G.f = redist(G.f, h); G.f = -smin(-G.f, -M.f, .05); G.f = redist(G.f, h); G.f = np.where(np.abs(G.f) < .08, gsmooth(np.clip(G.f, -.1, .1), .014 / h), G.f); return G
def three_way(shot=None):
    reset(); GRIDS.clear(); MARK.clear(); G = points_volume(); GRIDS.append(G); L = G.mesh("pts", mark("VERDIGRIS", 1, points_colour), [12000, 2800, 700]); lods = []; st = mat("LIMESTONE", (206, 202, 192))
    for i in range(3): b = Build(); b.mat(st).lathe([(1.225, -.12), (1.225, .885), (1.215, .895), (1.17, .897)], (64, 32, 16)[i]); b.mat(mat("SASH", (58, 62, 62))).lathe([(1.175, .895), (1.175, Z0 - .012), (1.165, Z0 - .005), (0, Z0)], (64, 32, 16)[i]); lods.append([L[i], b.obj("drum", 40)])
    ship2("three_way_points", lods, (22, 70, 1e9), collide=True); return lods[0]

# ---- Jacques Lipchitz, Bellerophon Taming Pegasus, over the door of the Law School ----------------------------------------------------------------------
def belle_colour(P, N, A):
    """rough dusty grey-green crust, worn through in blotches with hard ragged borders to a smooth dark purple-brown; pale rims along the edges, thin pale runs downwards, verdigris in hollows and in the grooves of
    the hanging wing (photographs of 2017 to 2019 from west, south-west and north). Creases are not black: pale tops against black hollows read as gloss"""
    up = N[:, 2]; h1 = hollow(P, .05); h2 = hollow(P, .13); deep = hollow(P, .30); g = fbm(P, 6, 2, 7); x = vnoise(P, 13, 3); y = vnoise(P, 27, 9); m = fbm(P, 2.4, 3, 21); n = fbm(P, 1.1, 3); v = fbm(P, (9, 9, .6), 2, 5); edge = np.clip(-h1 * 1.1 - h2 * .5 - .20, 0, .6)
    c = mix(rgb(70, 71, 70), rgb(93, 94, 91), (g - .3) * 1.4 + (x - .5) * .7 + (y - .5) * .8 + .30 * up); s = n * .62 + m * .38 + .13 * (g - .5) + .07 * (x - .5) + .05 * (y - .5) - .16 * edge - .07 * up; worn = np.clip((s - .485) * 45, 0, 1)
    c = mix(c, mix(rgb(59, 54, 57), rgb(75, 70, 73), (g - .3) * 1.6), worn * .94); halo = np.clip(1 - np.abs(s - .462) / .022, 0, 1)          # dust gathers along the border of a blotch
    dust = np.clip((.46 * up + 1.05 * edge * (.35 + 1.3 * np.clip(m - .25, 0, .5) * 2) + .45 * halo + .75 * (g - .5) + 1.5 * (m - .5) + .38 * (x - .5) + .38 * (y - .5) - .40) * 2.8, 0, 1) * (1 - .55 * worn); c = mix(c, rgb(141, 144, 138), dust * .85); c = mix(c, rgb(58, 60, 59), np.clip(-up * .9 - .15 + (g - .5) * .8, 0, .65))
    run = np.clip((v - .59) * 14, 0, 1) * (1 - np.abs(up)) ** 1.2; c = mix(c, rgb(126, 136, 127), run * .5); wing = np.clip(1 - np.maximum(np.abs(P[:, 0] + 1.35) / 1.0, np.abs(P[:, 2] - 2.05) / 1.0) ** 4, 0, 1) * (P[:, 1] < .5); head = np.clip(1.25 - np.linalg.norm((P - V(1.0, -1.9, 2.4)) / V(.8, 1.1, .8), axis=1), 0, 1)
    hol = np.clip(h1 * .9 + h2 * 1.0 - .10, 0, 1); c = mix(c, mix(rgb(56, 78, 71), rgb(92, 120, 108), (g - .3) * 1.8 + (x - .5) * .9), np.clip(hol * (.25 + .9 * np.clip(m - .35, 0, 1)) + wing * (.26 + .9 * hol + .9 * (m - .45) + .5 * (x - .5)) + head * (.06 + .5 * hol), 0, .75))
    coil = np.clip(1.2 - np.linalg.norm((P - V(1.15, .35, 1.25)) / V(.6, .5, .6), axis=1), 0, .55); c = mix(c, rgb(112, 105, 84), coil * np.clip((m - .42) * 5 + .5 * up, 0, 1)); return mix(c, rgb(38, 38, 38), np.clip(deep * .8 + .9 * h2 + .60 - A * .95, 0, .74))
def joined(f, d, k, r):
    """two pieces of clay put together: the smaller the blend, the deeper the crease that is left between them; r: least half width of the piece"""
    c = min(.055 * min(1., max(0., (.075 - k) / .05)), .30 * r)
    if c <= 0: return smin(f, d, k)
    return smin(f, d, k * .4) + c * np.maximum(1 - np.abs(f - d) / (1.8 * c), 0) ** 1.5
CUT = [(0, .92, .06), (57, 1.02, .02), (109, .93, .07), (178, .93, .05), (236, 1.04, .02), (293, .94, .06)]          # section of a limb, cut with the knife: direction of the face in degrees, its distance, how hollow it is
BLADE = [(0, .97, 0), (180, .97, 0), (62, .82, .02), (118, .82, .02), (242, .82, .02), (298, .82, .02)]                                               # section of a feather: thin edges, a ridge along the middle
def faces(a, b, F, turn=0.):
    """like the length of (a, b), but 1 on the faces F of a section: they meet in soft edges"""
    o = 0
    for g, d, hol in F: g = math.radians(g + turn); u = a * np.float32(math.cos(g)) + b * np.float32(math.sin(g)); v = b * np.float32(math.cos(g)) - a * np.float32(math.sin(g)); o = o + np.clip(u / np.float32(d) + (np.float32(hol) * np.maximum(u - 1.8 * v * v, 0) if hol else 0), 0, 3) ** 44
    return o ** np.float32(1 / 44)
SIDES = unit_(A([(.2, -1, .25), (-.9, -.6, .1), (.95, -.45, -.1), (-.3, -.7, .95), (.5, -.35, .95), (.1, -.75, -.9), (-.95, .3, .7), (.9, .5, .6), (-.8, -.1, -.85), (.8, -.1, -.85), (0, 1, .4), (-.7, .9, -.2), (.7, .9, -.4), (.1, .5, -1), (-.15, .35, 1)]))          # and round a swelling
def lump(G, c, r, k=.08, axis=None, cut=False):
    c, r = V(*c), V(*r); R = None if axis is None else frame(axis); e = np.full(3, r.max() * 1.1); w, X = G.win(c - e, c + e, k + 3 * G.h)
    if w is None: return
    if cut or r.min() < .17: d = d_ell(X, c, r, R).astype(np.float32)
    else:          # the swelling is cut in broad faces that meet in blunt arrises
        q = [(X[i] - np.float32(c[i])) / np.float32(r[i]) for i in range(3)]; n = sum(np.maximum(q[0] * np.float32(a) + q[1] * np.float32(b) + q[2] * np.float32(z), 0) ** 16 for a, b, z in SIDES) ** (1 / 16) * 1.03; L = np.sqrt(sum((X[i] - np.float32(c[i])) ** 2 for i in range(3))); d = np.where(n > .05, L * (1 - 1 / np.maximum(n, .05)), -r.min()).astype(np.float32)
    f = G.f[w]; G.f[w] = -smin(-f, d, k) if cut else joined(f, d, k, r.min())
def pare(G, c, n, ext, k=.12):
    """pares the surface flat round c, square to n; beyond ext the cut runs out"""
    w, X = G.win(c, c, ext * 1.7 + .05)
    if w is None: return
    d = [X[i] - np.float32(c[i]) for i in range(3)]; p = sum(d[i] * np.float32(n[i]) for i in range(3)); r = np.sqrt(d[0] ** 2 + d[1] ** 2 + d[2] ** 2); f = G.f[w]; g = (p - k * r ** 2 - 14 * np.maximum(r - 1.05 * ext, 0) ** 1.5).astype(np.float32); G.f[w] = np.where((r < ext * 1.7) & (p > -.12), np.maximum(f, g), f)
def smoothed(G, s=.06): g = Grid.__new__(Grid); g.__dict__.update(G.__dict__); g.f = gsmooth(np.clip(G.f, -.3, .3), s / G.h); return g
def swept(G, P, k=.05, up=(0, 0, 1), e=2., cut=False, cap=1., sp=5):
    """rows of P: point, half width along up, half width across: ellipsoids swept along a spline; e > 2.25 makes the section square; below that limbs are nearly square with hollow faces (CUT), e = 1: a blade (BLADE); thin ones stay round"""
    R = A(P, float); R = spline(R, sp) if len(R) > 2 else np.stack([lerp(R[0], R[1], t) for t in np.linspace(0, 1, sp + 1)]); R[:, 3:] = np.maximum(R[:, 3:], .004); p, r = R[:, :3], R[:, 3:]; m = r.max(1); w, X = G.win(p.min(0) - m.max(), p.max(0) + m.max(), k + 3 * G.h)
    if w is None: return
    D = np.full([x.stop - x.start for x in w], 10., np.float32); T = np.gradient(p, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); up = A(up, float)
    for i in range(len(p) - 1):
        j = i + 1; mm = max(m[i], m[j]); w2, X2 = G.win(np.minimum(p[i], p[j]) - mm, np.maximum(p[i], p[j]) + mm, k + 3 * G.h)
        if w2 is None: continue
        ab = p[j] - p[i]; q = [X2[c] - np.float32(p[i][c]) for c in range(3)]; t = np.clip((q[0] * ab[0] + q[1] * ab[1] + q[2] * ab[2]) / max(float(ab @ ab), 1e-9), 0, 1); q = [q[c] - t * np.float32(ab[c]) for c in range(3)]; z = unit(T[i] + T[j]); x = unit(up - z * (up @ z)); y = np.cross(z, x); d = lambda n: np.abs(q[0] * np.float32(n[0]) + q[1] * np.float32(n[1]) + q[2] * np.float32(n[2]))
        ra, rb = (r[i, c] + (r[j, c] - r[i, c]) * t for c in (0, 1)); lo = np.minimum(ra, rb)
        if e > 2.25 or m.max() < .125 or cut: n = ((d(x) / ra) ** e + (d(y) / rb) ** e + (d(z) / (lo * cap)) ** e) ** (1 / e)
        else: a, b = (sum(q[c] * np.float32(v[c]) for c in range(3)) / g for v, g in ((x, ra), (y, rb))); n = np.sqrt(faces(a, b, BLADE if e < 1.2 else CUT, 0 if e < 1.2 else 14 * math.sin(7. * p[0, 0] + 3. * p[0, 2] + .5 * i)) ** 2 + (d(z) / (lo * cap)) ** 2)
        f = np.where(n > .05, np.sqrt(q[0] ** 2 + q[1] ** 2 + q[2] ** 2) * (1 - 1 / np.maximum(n, .05)), -lo); l = tuple(slice(w2[c].start - w[c].start, w2[c].stop - w[c].start) for c in range(3)); D[l] = np.minimum(D[l], f.astype(np.float32))
    f = G.f[w]; G.f[w] = -smin(-f, D, k) if cut else joined(f, D, k, float(r.min(1).max()))
def crest(G, P, width, height):
    """a crest (height > 0) or a crease (< 0) along the points P of the surface, running out at both ends"""
    L = spline(A(P, float), 5) if len(P) > 2 else np.stack([lerp(A(P[0], float), A(P[1], float), t) for t in np.linspace(0, 1, 6)]); w, X = G.win(L.min(0), L.max(0), width)
    if w is None: return
    H = np.zeros([x.stop - x.start for x in w], np.float32); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]
    for i in range(len(L) - 1):
        w2, X2 = G.win(np.minimum(L[i], L[i + 1]), np.maximum(L[i], L[i + 1]), width)
        if w2 is None: continue
        ab = L[i + 1] - L[i]; q = [X2[c] - np.float32(L[i][c]) for c in range(3)]; t = np.clip((q[0] * ab[0] + q[1] * ab[1] + q[2] * ab[2]) / max(float(ab @ ab), 1e-9), 0, 1); d = np.sqrt(sum((q[c] - t * np.float32(ab[c])) ** 2 for c in range(3))); a = s[i] + t * (s[i + 1] - s[i]); l = tuple(slice(w2[c].start - w[c].start, w2[c].stop - w[c].start) for c in range(3)); H[l] = np.maximum(H[l], np.maximum(1 - d / width, 0) * np.minimum(1, np.minimum(a, s[-1] - a) / (.25 * s[-1]) + .15))
    G.f[w] -= (height * H * (.35 + .65 * H)).astype(np.float32)
# Measured in photographs of 2017 to 2019 from west, south-west and north, whose cameras were solved together on the window fins of the tower and on 25 points of the figure. x to the right as seen from the west,
# y away from the walk, z over the plate, metres. L: swept(points with half widths, blend, up, exponent, cut, cap, samples). E: lump(centre, half axes, blend, axis, cut). C: cut off flat (point, normal,
# extent, blend). P: pared flat (point, normal, extent). S: crest(). B: swelling (point, radius, height). T: slot (centre, half sizes)
BELLE = [  # the parts in the order they are put on
    # body
    ('E', (-1.12, -.28, 5.28), (.77, .72, .62), .05), ('L', ((-.45, -.14, 5.36, .5, .6), (-.05, -.13, 5.36, .58, .68), (.42, -.1, 5.3, .56, .69)), .062, (0, 0, 1), 2, False, .8), ('P', (-.956, -.72, 4.911), (.087, -.569, -.817), .55), ('P', (.077, -.609, 4.969), (-.2, -.899, -.389), .55),
    ('L', ((-.126, .128, 5.977, .13, .16), (.365, -.232, 5.585, .17, .2), (.695, -.606, 5.095, .16, .22), (.559, -.552, 4.852, .14, .2), (.237, -.315, 4.76, .07, .14)), .05, (0, -1, 0), 2, False, 1, 8), ('E', (-.62, .05, 4.7), (.75, .45, .38), .12), ('E', (.9, .3, 4.55), (.95, .95, .92), .12),
    ('E', (1.45, .3, 4.55), (.6, .7, .8), .12), ('E', (1.2, .3, 3.5), (.8, .92, 1.2), .12), ('E', (1.15, .35, 2.5), (.68, .75, .8), .12), ('E', (-.8, .45, 4.45), (1, .85, .7), .12), ('E', (-.1, .3, 3.9), (1, .85, .8), .12), ('E', (-1.3, -.22, 4.32), (.72, .68, .64), .12), ('E', (-1.5, .75, 4.05), (.75, .55, .45), .12),
    ('L', ((-2, .05, 4.12, .36, .5), (-1, .1, 4.2, .5, .7)), .12), ('E', (0, .5, 3.05), (.75, .65, .75), .12), ('L', ((-.6, .25, 3.4, .4, .45), (-.45, .55, 2.7, .35, .4), (-.1, .75, 2.2, .3, .38)), .12, (1, 0, 0)),
    # folds of the belly and breast: three long muscles
    ('L', ((-.42, -.8, 3.3, .27, .3), (.059, -.784, 3.187, .35, .36), (.5, -.797, 3.518, .38, .38), (.62, -.56, 4.12, .36, .36), (1, -.4, 4.45, .24, .32)), .02, (-.5, 0, 1), 2, False, 1, 8),
    ('L', ((-.71, -.5, 4.374, .16, .22), (-.453, -.52, 4.438, .25, .27), (-.12, -.52, 4.408, .27, .28), (.212, -.48, 4.425, .17, .22)), .015, (0, 0, 1), 1.8, False, 1, 8), ('L', ((-.18, -.6, 3.8, .1, .2), (.06, -.68, 4.04, .19, .23), (.34, -.63, 4.33, .2, .23), (.58, -.5, 4.54, .12, .2)), .012, (-.6, 0, 1), 1.8, False, 1, 8),
    # wing raised
    ('E', (1.27, .33, 6.57), (.41, .39, .46), .08), ('L', ((1.15, .36, 6.85, .35, .33), (.93, .44, 7.35, .31, .29), (.78, .54, 7.85, .28, .25), (.58, .67, 8.48, .16, .18)), .1, (1, 0, 0), 1.7, False, 1, 8), ('P', (1.19, .12, 6.602), (-.446, -.793, -.416), .4), ('P', (.981, .297, 7.445), (-.299, -.876, -.378), .24),
    ('L', ((1.42, -.42, 4.42, .12, .12), (1.32, -.24, 4.75, .3, .24), (1.24, -.06, 5.2, .33, .28), (1.14, .17, 5.75, .27, .26), (1.2, .26, 6.2, .23, .26)), .02, (1, 0, 0), 1.55, False, 1, 8),
    ('L', ((.46, -.45, 4.62, .03, .08), (.62, -.36, 4.88, .21, .18), (.76, -.22, 5.25, .29, .24), (.82, .02, 5.8, .27, .24)), .015, (1, 0, 0), 1.6, False, 1, 8), ('L', ((.95, .46, 6.2, .15, .4), (.48, .56, 6.75, .13, .5), (.18, .66, 7.15, .08, .4)), .09, (0, 1, 0)),
    ('L', ((.85, .12, 5.85, .34, .24), (.35, .26, 6.05, .26, .22), (-.1, .38, 6.22, .16, .2)), .08),
    # long blades: tips free, each running down into the root
    ('L', ((.5, .5, 6.7, .12, .24), (.28, .6, 7.1, .19, .28), (.07, .68, 7.75, .235, .31), (0, .75, 8.28, .205, .24), (-.02, .76, 8.46, .14, .17)), .012, (1, 0, 0), 1, False, 1, 8), ('L', ((.64, .55, 7.1, .1, .2), (.42, .68, 7.85, .11, .22), (.33, .76, 8.24, .09, .15)), .012, (1, 0, 0), 1, False, 1, 8),
    ('L', ((.76, .55, 7.3, .07, .2), (.58, .67, 7.95, .08, .18), (.5, .72, 8.18, .06, .12)), .01, (1, 0, 0), 1), ('L', ((.42, .34, 6.1, .13, .2), (.14, .48, 6.65, .18, .24), (-.12, .6, 7.2, .2, .26), (-.27, .68, 7.6, .18, .21)), .012, (1, 0, .3), 1, False, 1, 8),
    ('L', ((.34, .3, 6.02, .12, .18), (0, .42, 6.48, .17, .2), (-.34, .55, 7, .18, .21), (-.52, .64, 7.3, .155, .18)), .012, (1, 0, .4), 1, False, 1, 8), ('L', ((.3, .24, 5.98, .12, .18), (0, .34, 6.2, .18, .2), (-.5, .52, 6.62, .17, .2), (-.8, .64, 6.96, .14, .16)), .012, (1, 0, 1), 1, False, 1, 8),
    ('L', ((.78, .306, 6.522, .2, .22), (.641, .316, 7.067, .23, .22), (.502, .346, 7.407, .21, .18)), .012, (1, 0, .1), 1, False, 1, 8), ('L', ((.337, .343, 6.504, .18, .21), (.14, .42, 7.023, .215, .2), (-.021, .488, 7.363, .19, .17)), .012, (1, 0, .3), 1, False, 1, 8),
    ('L', ((1.026, .342, 5.645, .17, .18), (.915, .224, 6.05, .27, .25), (.752, .211, 6.48, .29, .25), (.617, .289, 6.773, .24, .22)), .012, (1, 0, .1), 1, False, 1, 8),
    ('L', ((.765, .194, 5.802, .14, .18), (.553, .144, 6.136, .24, .23), (.33, .036, 6.31, .23, .22), (.193, .113, 6.509, .18, .18)), .012, (1, 0, .4), 1, False, 1, 8), ('S', ((.006, .523, 8.271), (.087, .478, 7.994), (.195, .464, 7.71), (.301, .477, 7.444)), .1, -.17),
    # tail
    ('L', ((-1.25, -.22, 5.66, .28, .36), (-1.65, -.22, 5.95, .28, .35), (-2.05, -.28, 6.18, .34, .42), (-2.38, -.35, 6.28, .36, .44)), .05, (.5, 0, 1), 2, False, 1, 8),
    ('L', ((-1.9, -.22, 6.25, .18, .24), (-2.14, -.22, 6.6, .21, .26), (-2.32, -.26, 6.98, .16, .22), (-2.39, -.32, 7.44, .02, .02)), .08, (1, 0, 0), 1.7, False, 1, 8), ('L', ((-1.95, -.62, 6.12, .2, .22), (-2.28, -.82, 6.42, .18, .2), (-2.47, -.86, 6.68, .11, .13), (-2.51, -.82, 6.87, .02, .02)), .08, (1, 0, 0), 1.7, False, 1, 8),
    ('L', ((-2.36, -.5, 6.05, .24, .25), (-2.72, -.6, 6.32, .19, .22), (-2.94, -.58, 6.58, .12, .15), (-3.03, -.55, 6.8, .02, .02)), .08, (1, 0, 0), 1.7, False, 1, 8), ('L', ((-2.36, .02, 6.08, .22, .22), (-2.72, .08, 6.32, .18, .21), (-2.95, .06, 6.55, .11, .14), (-3.04, .05, 6.75, .02, .02)), .08, (1, 0, 0), 1.7, False, 1, 8),
    ('S', ((-2.575, -.627, 6.458), (-2.224, -.763, 6.056), (-1.939, -.564, 5.863)), .18, -.09), ('S', ((-2.425, -.619, 6.525), (-2.427, -.744, 6.218), (-2.454, -.691, 5.91)), .12, -.08),
    # hind leg to the west: one long muscle with an arris along it
    ('L', ((-4.23, -1.33, 3.47, .5, .42), (-3.98, -1.2, 3.58, .45, .39), (-3.74, -1.08, 3.69, .28, .29)), .03, (.38, .25, .92), 2.3), ('C', (-4.24, -1.36, 3.49), (-.92, -.05, .39), 1.1, .02),
    ('L', ((-3.86, -1.12, 3.64, .3, .31), (-3.55, -1.02, 3.78, .28, .31), (-3.2, -.97, 3.85, .36, .37), (-2.88, -.99, 3.94, .33, .32), (-2.48, -1.07, 4.1, .24, .24), (-2.05, -1.1, 4.22, .175, .2), (-1.65, -1.04, 4.13, .25, .27), (-1.27, -.92, 4.27, .355, .36), (-1, -.82, 4.38, .28, .3)), .09, (-.2, 0, 1), 1.6, False, 1, 8),
    ('L', ((-3, -.88, 4.05, .2, .24), (-2.78, -.88, 4.45, .21, .24), (-2.6, -.88, 4.72, .33, .35)), .06, (1, 0, 0), 1.9, False, 1, 8), ('L', ((-2.55, -.86, 4.78, .26, .28), (-2, -.7, 4.66, .14, .2), (-1.35, -.35, 4.78, .2, .25)), .09, (0, 0, 1), 1.8, False, 1, 8),
    # hind leg to the east
    ('L', ((-4.78, .45, 3.98, .56, .47), (-4.45, .45, 4.05, .5, .43), (-4.1, .45, 4.15, .3, .32)), .03, (.38, .2, .92), 2.3), ('C', (-4.76, .45, 3.98), (-.92, .05, .39), 1.1, .02), ('E', (-3.674, .45, 4.592), (.21, .26, .22), .12),
    ('L', ((-4.2, .45, 4.12, .32, .34), (-3.8, .5, 4.22, .31, .34), (-3.35, .6, 4.32, .34, .37), (-2.8, .8, 4.6, .38, .42), (-2.12, .85, 5.12, .33, .43), (-1.72, .74, 5.76, .36, .45), (-1.1, .5, 5.5, .38, .4)), .09, (0, 0, 1), 1.8, False, 1, 8), ('E', (-2.853, .7, 4.924), (.24, .3, .25), .14),
    ('L', ((-2.829, .65, 4.669, .28, .3), (-2.085, .8, 4.955, .4, .36), (-1.514, .7, 5.235, .45, .4)), .12), ('L', ((-2.5, .9, 4.85, .35, .35), (-2.35, 1.42, 5, .1, .1)), .1), ('L', ((-2.8, .75, 4.4, .36, .36), (-2.2, .9, 4.15, .4, .4), (-2, 1.33, 3.92, .14, .14)), .1),
    # forelegs
    ('L', ((1.75, -.35, 2.22, .36, .38), (2.1, -.35, 2.02, .32, .35), (2.5, -.33, 1.95, .27, .3), (2.92, -.25, 2.05, .27, .29), (3.15, -.15, 1.78, .23, .26), (3.38, 0, 1.52, .24, .27), (3.62, .1, 1.46, .2, .26)), .03, (0, 0, 1), 1.6, False, 1, 8),
    ('L', ((2, -.38, 2.8, .24, .26), (2.5, -.3, 2.64, .16, .2), (3.03, -.15, 2.7, .19, .21), (3.28, -.07, 2.32, .17, .19), (3.56, .05, 1.7, .16, .19)), .02, (0, 0, 1), 1.6, False, 1, 8),
    ('L', ((3.5, .08, 1.66, .22, .23), (3.64, .13, 1.48, .27, .27), (3.8, .18, 1.32, .39, .33), (3.94, .21, 1.17, .54, .39), (4.02, .22, 1.05, .62, .43), (4.03, .22, .8, .64, .44)), .09, (1, .05, 0), 2.3, False, .22, 12), ('C', (4.3, .22, 1.31), (.617, 0, .787), .52, .04), ('C', (4.02, .22, 1), (-.03, -.06, -1), 1, .02),
    ('L', ((1.95, .6, 3.45, .4, .44), (2.55, .83, 3.6, .31, .33), (2.98, 1, 3.68, .3, .32), (3.26, 1.02, 3.34, .25, .27), (3.66, 1.12, 3.06, .2, .25)), .03, (0, 0, 1), 1.6, False, 1, 8),
    ('L', ((2, .65, 3.05, .32, .34), (2.7, .97, 2.95, .23, .27), (3.32, 1.18, 2.9, .2, .26), (3.66, 1.16, 3, .17, .22)), .03, (0, 0, 1), 1.6, False, 1, 8), ('L', ((2.55, .85, 3.3, .4, .14), (3.05, 1, 3.3, .42, .14), (3.35, 1.08, 3.12, .25, .14)), .09),
    ('L', ((3.6, 1.13, 3.16, .22, .24), (3.8, 1.27, 3.04, .28, .29), (4.03, 1.43, 2.92, .38, .33), (4.24, 1.57, 2.8, .49, .37), (4.33, 1.63, 2.68, .53, .39), (4.33, 1.63, 2.42, .54, .4)), .09, (.955, .28, 0), 2.3, False, .22, 12), ('C', (4.52, 1.68, 2.99), (.545, .126, .829), .5, .04),
    ('C', (4.33, 1.62, 2.66), (-.03, -.05, -1), 1, .02),
    # neck, breast, mane
    ('L', ((1.35, -.05, 4.6, .42, .5), (1.46, -.3, 3.9, .5, .48), (1.56, -.45, 3.3, .44, .45), (1.63, -.42, 2.9, .41, .42), (1.68, -.4, 2.45, .4, .42), (1.5, -.35, 1.98, .3, .36), (1.15, -.7, 1.9, .24, .26), (.98, -1.1, 2.05, .22, .24)), .09, (1, 0, 0), 2, False, 1, 8),
    ('L', ((1.6, -.7, 3.05, .14, .15), (1.72, -.72, 2.74, .25, .19), (1.78, -.7, 2.36, .31, .2), (1.77, -.64, 2.02, .26, .17)), .012, (.9, .42, 0), 2.6, False, 1, 8),
    ('L', ((1.144, -.665, 4.279, .072, .24), (1.284, -.725, 4.369, .12, .28), (1.494, -.735, 4.399, .134, .3), (1.774, -.625, 4.329, .084, .24)), .01, (0, 0, 1), 1.9, False, 1, 8),
    ('L', ((1.138, -.617, 3.998, .108, .24), (1.278, -.677, 4.088, .18, .28), (1.488, -.687, 4.118, .202, .3), (1.768, -.577, 4.048, .126, .24)), .01, (0, 0, 1), 1.9, False, 1, 8),
    ('L', ((1.187, -.708, 3.639, .12, .24), (1.327, -.768, 3.729, .2, .28), (1.537, -.778, 3.759, .224, .3), (1.817, -.668, 3.689, .14, .24)), .01, (0, 0, 1), 1.9, False, 1, 8),
    ('L', ((1.146, -.666, 3.284, .12, .24), (1.286, -.726, 3.374, .2, .28), (1.496, -.736, 3.404, .224, .3), (1.776, -.626, 3.334, .14, .24)), .01, (0, 0, 1), 1.9, False, 1, 8),
    ('L', ((1.66, -.28, 4.52, .16, .2), (1.92, -.45, 4.52, .2, .23), (2.18, -.54, 4.3, .15, .21), (2.4, -.6, 4.3, .1, .14), (2.56, -.63, 4.56, .02, .03)), .012, (0, 0, 1), 1.7, False, 1, 8),
    ('L', ((1.68, -.38, 4.14, .12, .2), (1.95, -.55, 4.14, .13, .2), (2.18, -.62, 4, .09, .15), (2.3, -.64, 4.02, .03, .05)), .012, (0, 0, 1), 1.7, False, 1, 8),
    ('L', ((1.68, -.43, 3.84, .15, .2), (1.98, -.62, 3.8, .17, .23), (2.25, -.69, 3.67, .14, .21), (2.5, -.72, 3.82, .1, .14), (2.58, -.73, 4.16, .02, .03)), .012, (0, 0, 1), 1.7, False, 1, 8),
    ('L', ((1.72, -.53, 3.42, .13, .2), (2, -.72, 3.38, .14, .2), (2.22, -.75, 3.2, .09, .14), (2.34, -.76, 3.22, .03, .05)), .012, (0, 0, 1), 1.7, False, 1, 8),
    ('L', ((1.72, -.58, 3.02, .15, .2), (2, -.8, 2.94, .18, .23), (2.3, -.91, 2.7, .15, .22), (2.62, -.98, 2.8, .12, .15), (2.88, -1, 3.16, .02, .03)), .012, (0, 0, 1), 1.7, False, 1, 8),
    # head
    ('E', (1.2, -1.42, 2.4), (.33, .38, .32), .08), ('L', ((1.13, -1.72, 2.58, .2, .21), (1.15, -1.97, 2.72, .17, .18), (1.17, -2.22, 2.86, .19, .245), (1.18, -2.56, 3.07, .19, .26)), .08, (-.746, -.368, -.555), 2.2, False, 1, 8),
    ('L', ((1.205, -1.683, 2.636, .09, .05), (1.297, -2.157, 2.954, .08, .045), (1.307, -2.497, 3.164, .07, .05)), .03, (-.746, -.368, -.555), 1.8, False, 1, 8),
    ('L', ((1.1, -1.5, 2.4, .3, .28), (1, -1.75, 2.4, .2, .24), (.87, -2.05, 2.38, .16, .25), (.72, -2.4, 2.35, .155, .25), (.58, -2.66, 2.38, .12, .18)), .06, (0, 0, 1), 2, False, 1, 8),
    ('L', ((.63, -2.48, 2.31, .12, .19), (.8, -2.12, 2.22, .19, .26), (.98, -1.76, 2.18, .22, .27), (1.1, -1.48, 2.22, .2, .26)), .1, (0, 0, 1), 1.8, False, 1, 8), ('L', ((.956, -1.895, 2.497, .13, .1), (1.043, -2.283, 2.766, .18, .172), (1.035, -2.583, 2.937, .18, .185)), .012, (-.746, -.368, -.555), 2.5, True, 1, 8),
    ('E', (1.213, -2.48, 3.243), (.1, .1, .1), .08), ('E', (1.247, -2.535, 3.305), (.055, .055, .055), .012, None, True), ('E', (1.373, -2.564, 3.084), (.1, .1, .1), .08), ('E', (1.407, -2.618, 3.146), (.055, .055, .055), .012, None, True), ('E', (.911, -1.529, 2.38), (.33, .42, .31), .12),
    ('E', (.98, -1.92, 2.3), (.27, .34, .21), .12), ('L', ((1.105, -1.821, 2.608, .1, .1), (1.083, -1.956, 2.656, .11, .105), (1.109, -2.294, 2.838, .1, .115), (1.1, -2.511, 2.964, .095, .105), (1.105, -2.588, 3.009, .07, .07)), .008, (-.746, -.368, -.555), 2.6, False, 1, 8),
    ('L', ((.985, -1.987, 2.574, .035, .055), (1.012, -2.342, 2.766, .035, .068), (1.013, -2.536, 2.89, .03, .06)), .02, (-.746, -.368, -.555), 2, True, 1, 8), ('L', ((.978, -1.995, 2.705, .034, .026), (.943, -2.013, 2.678, .03, .02)), .006, (.051, -.863, .503), 3, False, .5, 2),
    ('L', ((1.095, -2.056, 2.588, .034, .026), (1.06, -2.074, 2.562, .03, .02)), .006, (.051, -.863, .503), 3, False, .5, 2), ('L', ((.978, -2.079, 2.751, .034, .026), (.942, -2.096, 2.724, .03, .02)), .006, (.051, -.863, .503), 3, False, .5, 2),
    ('L', ((1.097, -2.141, 2.632, .034, .026), (1.061, -2.159, 2.605, .03, .02)), .006, (.051, -.863, .503), 3, False, .5, 2), ('L', ((.986, -2.158, 2.803, .034, .026), (.95, -2.176, 2.777, .03, .02)), .006, (.051, -.863, .503), 3, False, .5, 2),
    ('L', ((1.108, -2.222, 2.682, .034, .026), (1.072, -2.24, 2.655, .03, .02)), .006, (.051, -.863, .503), 3, False, .5, 2), ('L', ((.985, -2.242, 2.849, .034, .026), (.949, -2.26, 2.823, .03, .02)), .006, (.051, -.863, .503), 3, False, .5, 2),
    ('L', ((1.11, -2.307, 2.725, .034, .026), (1.074, -2.325, 2.698, .03, .02)), .006, (.051, -.863, .503), 3, False, .5, 2), ('L', ((.993, -2.321, 2.902, .034, .026), (.957, -2.339, 2.876, .03, .02)), .006, (.051, -.863, .503), 3, False, .5, 2),
    ('L', ((1.12, -2.388, 2.775, .034, .026), (1.084, -2.406, 2.748, .03, .02)), .006, (.051, -.863, .503), 3, False, .5, 2), ('L', ((.992, -2.405, 2.948, .034, .026), (.956, -2.423, 2.922, .03, .02)), .006, (.051, -.863, .503), 3, False, .5, 2),
    ('L', ((1.122, -2.473, 2.818, .034, .026), (1.086, -2.491, 2.792, .03, .02)), .006, (.051, -.863, .503), 3, False, .5, 2), ('L', ((1, -2.485, 3.001, .034, .026), (.964, -2.502, 2.974, .03, .02)), .006, (.051, -.863, .503), 3, False, .5, 2),
    ('L', ((1.133, -2.554, 2.868, .034, .026), (1.097, -2.572, 2.842, .03, .02)), .006, (.051, -.863, .503), 3, False, .5, 2), ('L', ((.591, -2.699, 2.413, .05, .06), (.778, -2.55, 2.4, .065, .08), (1.042, -2.333, 2.336, .05, .06)), .012, (0, 0, 1), 2, False, 1, 8),
    ('L', ((.672, -2.632, 2.558, .05, .07), (.883, -2.497, 2.533, .075, .09), (1.051, -2.331, 2.454, .05, .06)), .01, (0, 0, 1), 2, False, 1, 8), ('E', (1.189, -1.916, 2.4), (.21, .13, .13), .012, None, True), ('E', (1.095, -1.455, 2.347), (.21, .18, .17), .05),
    ('L', ((1.079, -1.684, 2.39, .05, .06), (1.093, -1.875, 2.496, .055, .06), (1.24, -1.88, 2.609, .065, .07), (1.403, -1.867, 2.537, .07, .07), (1.507, -1.777, 2.385, .05, .06)), .015, (0, 0, 1), 2, False, 1, 8), ('E', (1.291, -1.815, 2.46), (.088, .088, .088), .008),
    ('L', ((1.516, -1.291, 2.664, .08, .12), (1.662, -1.374, 2.624, .13, .08), (1.877, -1.451, 2.59, .02, .02)), .012, (0, 0, 1), 1.8, False, 1, 8), ('L', ((1.598, -1.378, 2.605, .035, .05), (1.727, -1.429, 2.589, .045, .05), (1.805, -1.429, 2.598, .015, .02)), .008, (0, 0, 1), 2, True),
    ('L', ((1.27, -1.227, 2.245, .08, .1), (1.415, -1.161, 2.258, .13, .13), (1.519, -1.068, 2.282, .05, .06)), .012, (0, 0, 1), 1.8, False, 1, 8), ('L', ((.995, -1.498, 1.968, .09, .1), (1.19, -1.281, 1.982, .16, .15), (1.373, -1.007, 2.055, .13, .14), (1.446, -.889, 2.052, .07, .08)), .012, (0, 0, 1), 1.9, False, 1, 8),
    ('L', ((.561, -1.228, 2.796, .04, .07), (.558, -1.191, 2.588, .08, .12), (.608, -1.258, 2.377, .07, .1)), .03, (1, 0, 0), 1.8, False, 1, 8), ('E', (.858, -1.488, 1.992), (.1, .12, .1), .06),
    ('L', ((.593, -1.22, 2.83, .05, .08), (.613, -1.22, 2.73, .105, .17), (.643, -1.22, 2.62, .06, .09)), .012, (1, -.6, 0), 1.8, False, 1, 8), ('L', ((.61, -1.16, 2.507, .05, .08), (.63, -1.16, 2.407, .105, .17), (.66, -1.16, 2.297, .06, .09)), .012, (1, -.6, 0), 1.8, False, 1, 8),
    ('L', ((.802, -1.12, 2.267, .05, .08), (.822, -1.12, 2.167, .105, .17), (.852, -1.12, 2.057, .06, .09)), .012, (1, -.6, 0), 1.8, False, 1, 8), ('L', ((.881, -1.12, 2.846, .08, .1), (.941, -1.06, 2.558, .1, .12), (1.132, -1, 2.287, .1, .12), (.98, -1, 2.02, .14, .14)), .03, (0, 0, 1), 2, False, 1, 8),
    ('L', ((.596, -1.1, 2.967, .07, .09), (.718, -1.22, 3.112, .13, .17), (.879, -1.3, 3.045, .08, .11)), .012, (0, -.5, 1), 1.8, False, 1, 8), ('L', ((.527, -.878, 3.472, .062, .096), (.756, -.921, 3.307, .131, .176), (1.058, -.986, 3.066, .119, .176), (1.28, -1.052, 2.874, .062, .128)), .01, (1, 0, 0), 1.6, False, 1, 8),
    ('L', ((.719, -1.006, 3.619, .037, .096), (.743, -.913, 3.497, .125, .176), (.841, -.866, 3.346, .112, .176)), .01, (1, 0, 0), 1.6, False, 1, 8), ('L', ((1.11, -1.01, 3.567, .037, .096), (1.057, -.931, 3.414, .125, .176), (1.067, -.88, 3.197, .112, .176)), .01, (1, 0, 0), 1.6, False, 1, 8),
    ('L', ((1.364, -1.118, 3.177, .037, .096), (1.389, -.986, 3.095, .125, .176), (1.426, -.904, 2.908, .112, .176)), .01, (1, 0, 0), 1.6, False, 1, 8), ('E', (.968, -1.48, 2.729), (.22, .25, .24), .08), ('E', (.821, -1.629, 2.879), (.1, .1, .085), .012, None, True), ('E', (.849, -1.601, 2.887), (.066, .066, .055), .008),
    ('L', ((1.298, -1.32, 3.071, .09, .08), (1.427, -1.3, 3.238, .08, .05), (1.535, -1.28, 3.37, .02, .02)), .02),
    # second wing, hanging: the cap with its brim, two lappets, the long outer feather, four fingers, knobs at their root
    ('E', (-.76, -1.2, 3.34), (.51, .48, .36), .03), ('T', (-.98, -1.35, 2.97), (.42, .45, .07)), ('L', ((-.6, -1.42, 3.2, .27, .2), (-.58, -1.48, 2.95, .21, .18), (-.6, -1.48, 2.72, .16, .13)), .04, (1, 0, 0), 2, False, 1, 8),
    ('L', ((-.35, -1.25, 3.05, .17, .2), (-.3, -1.25, 2.8, .14, .17), (-.3, -1.22, 2.58, .08, .11)), .04, (1, 0, 0), 2, False, 1, 8),
    ('L', ((-.995, -1.305, 2.96, .27, .33), (-1.192, -1.351, 2.685, .285, .35), (-1.3, -1.33, 2.52, .235, .32), (-1.62, -1.34, 2.08, .255, .335), (-1.9, -1.34, 1.7, .27, .34), (-2.1, -1.33, 1.45, .24, .31)), .02, (1, 0, 1), 2.2, False, 1, 8),
    ('L', ((-.8, -.95, 2.9, .18, .22), (-1.22, -.95, 2.15, .225, .25), (-1.72, -.95, 1.35, .21, .22)), .012, (1, 0, 1), 1, False, 1, 8), ('L', ((-.7, -.6, 2.9, .18, .22), (-1.05, -.58, 2.05, .225, .25), (-1.48, -.58, 1.32, .21, .22)), .012, (1, 0, 1), 1, False, 1, 8),
    ('L', ((-.6, -.18, 2.9, .18, .22), (-.9, -.16, 2.15, .225, .25), (-1.28, -.12, 1.48, .21, .22)), .012, (1, 0, 1), 1, False, 1, 8), ('L', ((-.55, .22, 2.9, .18, .22), (-.8, .22, 2.4, .225, .25), (-1.1, .22, 1.85, .21, .22)), .012, (1, 0, 1), 1, False, 1, 8),
    ('L', ((-.6, -.5, 3.3, .45, .7), (-.55, -.3, 2.8, .28, .6)), .09, (1, 0, 0)), ('L', ((-.929, -1.107, 2.663, .12, .18), (-1.049, -1.157, 2.443, .2, .24), (-1.149, -1.107, 2.283, .12, .17)), .035, (1, 0, 0), 2, False, 1, 8),
    ('L', ((-.764, -.82, 2.604, .12, .18), (-.884, -.87, 2.384, .2, .24), (-.984, -.82, 2.224, .12, .17)), .035, (1, 0, 0), 2, False, 1, 8), ('E', (-.561, -.798, 2.758), (.18, .24, .18), .03),
    # the man: trunk and arm are one bent form
    ('L', ((-.42, 0, 1.15, .38, .4), (-.52, -.02, 1.7, .3, .38), (-.58, -.12, 2.1, .32, .4), (-.5, -.38, 2.27, .27, .32)), .09, (1, 0, 0), 2.2, False, 1, 8),
    ('L', ((-.62, -.35, 2.18, .27, .28), (-.36, -.68, 2.24, .255, .27), (.02, -.92, 2.15, .205, .23), (.36, -1.06, 2.05, .205, .21), (.62, -1.11, 1.95, .255, .2)), .07, (0, 0, 1), 2.2, False, 1, 8),
    ('L', ((.563, -1.265, 1.814, .235, .17), (.661, -1.256, 1.768, .3, .18), (.759, -1.248, 1.722, .315, .19), (1.007, -1.136, 1.668, .27, .16)), .05, (.1, 0, 1), 2.5, False, .5, 8),
    ('L', ((.713, -1.476, 1.791, .012, .05), (.784, -1.444, 1.776, .028, .09), (.921, -1.352, 1.757, .03, .1), (1.046, -1.207, 1.763, .026, .13)), .008, (.1, 0, 1), 2, True, 1, 6),
    ('L', ((.749, -1.46, 1.629, .012, .05), (.82, -1.428, 1.613, .028, .09), (.957, -1.336, 1.595, .03, .1), (1.064, -1.199, 1.604, .026, .13)), .008, (.1, 0, 1), 2, True, 1, 6),
    ('L', ((.775, -1.448, 1.478, .012, .05), (.847, -1.415, 1.463, .028, .09), (.984, -1.324, 1.444, .03, .1), (1.01, -1.223, 1.471, .026, .13)), .008, (.1, 0, 1), 2, True, 1, 6), ('L', ((-.38, -.08, 1.12, .36, .38), (.08, -.24, 1.13, .3, .32), (.42, -.32, 1.06, .25, .27)), .07, (0, 0, 1), 2, False, 1, 8),
    ('L', ((.4, -.32, 1.06, .24, .26), (.46, -.34, .84, .245, .25), (.5, -.32, .62, .185, .21), (.56, -.31, .42, .2, .22), (.64, -.33, .22, .135, .16), (.7, -.35, .1, .16, .19)), .04, (1, 0, 0), 1.7, False, 1, 8), ('L', ((.7, -.35, .14, .14, .18), (1, -.38, .09, .09, .17)), .06), ('E', (.38, -.02, .6), (.18, .22, .26), .1),
    ('E', (1.08, -.52, .06), (.075, .04, .055), .01), ('E', (1.06, -.445, .06), (.075, .04, .055), .01), ('E', (1.04, -.37, .06), (.075, .04, .055), .01), ('E', (1.02, -.295, .06), (.075, .04, .055), .01), ('E', (1, -.22, .06), (.075, .04, .055), .01),
    ('L', ((-.42, .12, 1.05, .28, .3), (-.52, .25, .78, .215, .25), (-.55, .25, .56, .265, .28), (-.47, .25, .34, .2, .23), (-.44, .22, .15, .175, .21), (-.42, .2, 0, .225, .27)), .06, (1, 0, 0), 2, False, 1, 8), ('L', ((-.2, .2, 1.72, .18, .2), (.5, .12, 1.7, .17, .2), (1.05, .3, 1.84, .15, .24)), .09),
    # coiled tail
    ('L', ((.682, .32, .985, .321, .24), (.747, .32, .617, .321, .24)), .012, (.985, 0, .174), 2.8, False, .45, 2), ('L', ((.516, .32, 1.148, .244, .21), (.557, .32, 1.26, .244, .21)), .012, (-.94, 0, .342), 2.8, False, .45, 2),
    ('L', ((.574, .32, 1.382, .244, .21), (.653, .32, 1.471, .244, .21)), .012, (-.743, 0, .669), 2.8, False, .45, 2), ('L', ((.767, .32, 1.499, .218, .21), (1.007, .32, 1.559, .218, .21)), .012, (-.242, 0, .97), 2.8, False, .45, 2),
    ('L', ((1.201, .3, 1.457, .205, .21), (1.379, .3, 1.318, .205, .21)), .012, (.616, 0, .788), 2.8, False, .45, 2), ('L', ((1.345, .29, 1.123, .231, .21), (1.359, .29, 1.044, .231, .21)), .012, (.985, 0, .174), 2.8, False, .45, 2),
    ('L', ((1.353, .28, .853, .231, .21), (1.359, .28, .786, .231, .21)), .012, (.996, 0, .087), 2.8, False, .45, 2), ('L', ((1.294, .27, .616, .224, .21), (1.277, .27, .551, .224, .21)), .012, (.97, 0, -.242), 2.8, False, .45, 2),
    ('L', ((1.243, .25, .39, .256, .24), (1.17, .25, .253, .256, .24)), .012, (.883, 0, -.469), 2.8, False, .45, 2),
    ('L', ((.744, .3, .829, .12, .14), (.565, .3, 1.166, .12, .14), (.658, .3, 1.398, .12, .14), (.931, .3, 1.501, .12, .14), (1.274, .3, 1.351, .12, .14), (1.331, .3, 1.091, .12, .14), (1.342, .3, .828, .12, .14), (1.265, .3, .596, .12, .14), (1.173, .3, .355, .12, .14)), .012, (0, 1, 0), 2, False, 1, 3),
    ('E', (1.34, .36, 1.7), (.115, .11, .072), .012), ('E', (1.36, .36, 1.845), (.115, .11, .072), .012), ('E', (1.38, .36, 1.99), (.115, .11, .072), .012), ('E', (1.4, .36, 2.135), (.115, .11, .072), .012), ('E', (1.42, .36, 2.28), (.115, .11, .072), .012),
    ('S', ((.554, .095, .822), (.803, .081, .704), (.976, .137, .79), (1.02, .337, .915)), .05, -.05), ('S', ((.646, .09, .581), (.855, .091, .593), (.99, .244, .582)), .05, -.03),
    # knots, tendons and hollows of the legs (photographs from the south-west and west)
    ('B', (-1.725, -1.231, 3.973), .3, -.1), ('B', (-2.24, -.982, 4.583), .2, .05), ('S', ((-3.067, -1.283, 3.826), (-2.688, -1.291, 4.055), (-2.316, -1.252, 4.314), (-2.191, -1.002, 4.564)), .1, .055), ('S', ((-3.022, -1.165, 3.562), (-2.62, -1.223, 3.784), (-2.317, -1.241, 3.984)), .12, -.07),
    ('S', ((-1.429, -1.309, 4.221), (-1.287, -1.242, 4.155), (-1.274, -1.087, 3.956)), .16, -.06), ('B', (-3.835, -1.579, 3.428), .24, -.05), ('S', ((-3.537, -1.338, 3.853), (-3.147, -1.29, 3.824)), .12, .04), ('S', ((-4.19, -1.757, 3.437), (-4.37, -1.599, 3.126), (-4.861, .12, 3.533)), .1, .035),
    ('B', (-2.521, -1.157, 4.571), .16, -.08), ('S', ((-3.117, -1.323, 3.906), (-2.861, -1.221, 4.211), (-2.651, -1.127, 4.514)), .09, .04), ('S', ((3.115, .708, 3.757), (3.2, .861, 3.87), (3.367, 1.004, 3.608), (3.706, .903, 3.2)), .12, -.07), ('S', ((4.122, 1.143, 2.784), (4.418, 1.24, 2.721), (4.699, 1.483, 2.656)), .1, .045),
    ('S', ((4.146, 1.12, 3.075), (4.074, 1.085, 2.882), (4.091, 1.19, 2.7)), .1, -.05), ('S', ((2.763, -.341, 2.513), (3.147, -.304, 2.62), (2.857, .735, 2.968), (3.529, -.064, 2.22)), .1, .045), ('S', ((2.38, .553, 2.805), (3.284, -.259, 2.369), (3.465, -.191, 2.168)), .09, -.05),
    ('S', ((2.739, -.585, 1.999), (3.108, -.486, 2.103), (3.323, -.152, 2.031), (3.576, -.115, 1.754)), .11, .045), ('B', (3.665, -.176, 1.511), .16, -.06), ('S', ((3.938, -.149, 1.334), (4.231, -.188, 1.032), (4.388, .353, .981)), .1, .04), ('S', ((-.279, -.988, 2.123), (.151, -1.193, 2.076), (.523, -1.261, 1.94)), .1, .035),
    ('B', (-.23, -.933, 1.996), .16, -.04), ('S', ((-.12, -.46, 1.329), (.265, -.538, 1.241), (.519, -.531, 1.036), (.725, .08, .805)), .1, .045), ('S', ((.061, -.512, .997), (.316, -.542, .777), (.468, -.495, .485)), .1, -.05),
    ('S', ((-1.459, -1.037, 5.262), (-1.081, -1.043, 5.126), (-.713, -.902, 5.025), (-.479, -.512, 4.962)), .17, .05), ('S', ((-.24, -.763, 5.305), (.141, -.763, 5.326), (.444, -.693, 5.183)), .17, .045), ('B', (3.53, -.229, 1.576), .17, .05), ('B', (3.226, -.297, 2.526), .16, .045), ('B', (-3.101, -1.275, 4.083), .13, .05),
    ('B', (3.242, -.242, 1.44), .14, .045), ('S', ((3.661, -.118, 1.658), (3.721, -.135, 1.41), (3.611, -.102, 1.252)), .09, -.05),
    # large planes of the limbs
    ('P', (-3.878, -1.486, 3.275), (.653, -.691, -.31), .42), ('P', (.154, -1.118, 3.257), (-.1, -.978, -.183), .42), ('P', (3.876, -.124, 1.133), (-.256, -.958, -.132), .34),]
def belle_volume(h=.020):
    G = Vol((-5.4, -3.1, -.10), (5.2, 2.35, 8.95), h)
    for o, *a in BELLE:
        if o == "L": swept(G, *a)
        elif o == "E": lump(G, *a)
        elif o == "C": n = unit(a[1]); G.box(V(*a[0]) + n * .4, (a[2], a[2], .4), .01, a[3], frame(n), True)
        elif o == "P": pare(G, V(*a[0]), unit(a[1]), a[2])
        elif o == "S": crest(G, *a)
        elif o == "B": w, X = G.win(A(a[0]), A(a[0]), a[1]); G.f[w] -= (a[2] * np.maximum(1 - sum((X[i] - np.float32(a[0][i])) ** 2 for i in range(3)) / a[1] ** 2, 0) ** 2).astype(np.float32)
        elif o == "T": G.box(V(*a[0]), a[1], .03, .02, None, True)
    G.f = redist(G.f, G.h)
    for lo, hi, q in (((.3, -3., 1.7), (1.8, -1., 3.6), .026), ((-1.1, 0, 5.9), (1.6, 1.2, 8.7), .020)): w, _ = G.win(lo, hi, 0); G.f[w] = closed(G.f[w], G.h, q)          # the narrow gaps of mouth, mane and feathers
    for o, *a in BELLE:          # the soles stay one flat
        if o == "C": n = unit(a[1]); w, X = G.win(A(a[0]), A(a[0]), a[2]); e = sum((X[i] - np.float32(a[0][i])) * np.float32(n[i]) for i in range(3)); G.f[w] = np.where(e < .3, np.maximum(G.f[w], e + .012), G.f[w])
    G.f = redist(G.f, G.h); hewn(G); return G
def hewn(G):
    """the skin as the tool left it: shallow facets of a hand's breadth and less, irregular in size, with small pits between them"""
    i = np.nonzero(np.abs(G.f) < .06); p = np.stack([G.lo[c] + G.h * i[c] for c in range(3)], 1); p = p + .05 * np.stack([vnoise(p, 5., 51 + c) - .5 for c in range(3)], 1); a, b = vnoise(p, 9., 61), vnoise(p, (13., 13., 9.), 67); k = np.clip((vnoise(p, 2.1, 71) - .25) * 2.2, .25, 1)
    G.f[i] += (k * (.010 * np.abs(a - .5) - .0025 + .005 * np.abs(b - .5) - .001 + .012 * np.clip(vnoise(p, 17., 73) - .74, 0, 1))).astype(np.float32)
def skin(P):
    """true relief of the metal in metres: tool marks, pits of 3 to 8 mm, a coarse grain"""
    q = P + .03 * np.stack([vnoise(P, 11., 81 + c) - .5 for c in range(3)], 1); k = .45 + .9 * np.clip((vnoise(P, 3., 71) - .3) * 2, 0, 1); a, b = vnoise(q, (15., 15., 11.), 83), vnoise(q, 24., 87)
    return k * (-.014 * np.abs(a - .5) + .003 - .009 * np.clip(b - .60, 0, 1) / .4 - .004 * np.abs(vnoise(P, 38., 91) - .5))
def evened(G, o, m, long):
    """the decimated mesh with its long edges halved, so that the colour, which sits at the corners, finds corners on the flats too; long(P): greatest length of an edge at P"""
    me = o.data; P = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", P); P = P.reshape(-1, 3).astype(float); T = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", T); T = T.reshape(-1, 3).astype(np.int64)
    for _ in range(6):
        E = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1); U, inv = np.unique(E, axis=0, return_inverse=True); inv = inv.reshape(-1); M = P[U].mean(1); L = np.linalg.norm(P[U[:, 0]] - P[U[:, 1]], axis=1) / long(M); most = np.maximum.reduceat(L[inv.reshape(3, -1).T].ravel(), np.arange(0, 3 * len(T), 3)); cut = np.zeros(len(U), bool); e = inv.reshape(3, -1).T; k = L[e].argmax(1); cut[e[np.arange(len(T)), k][most > 1]] = True          # of each triangle the longest side
        if not cut.any(): break
        new = np.full(len(U), -1); new[cut] = len(P) + np.arange(cut.sum()); q = M[cut]; d = np.clip(G.sample(q), -.025, .025); P = np.concatenate([P, q - G.normal(q) * d[:, None]]); n = new[e]; out = []
        for a, b, c, x, y, z in np.concatenate([T, n], 1).tolist():
            p = [v for v in (a, x, b, y, c, z) if v >= 0]
            if len(p) == 3: out.append(p)
            elif len(p) == 6: out += [(a, x, z), (x, b, y), (z, y, c), (x, y, z)]
            else: i = next(i for i, v in enumerate(p) if v in (x, y, z) and v >= 0); p = p[i:] + p[:i]; out += [(p[0], p[t], p[t + 1]) for t in range(1, len(p) - 1)]
        T = np.array(out, np.int64)
    bpy.data.objects.remove(o); N = G.normal(P, 1.1 * G.h); f = np.clip(.75 - N[:, 1], 0, 1); e = .009; g = np.stack([skin(P + e * d) - skin(P - e * d) for d in np.eye(3)], 1) / (2 * e); g -= N * (g * N).sum(1, keepdims=True); M = N - g * f[:, None]          # what nobody sees from the plaza stays smooth
    return mesh_obj("bel_0", P + N * (skin(P) * f)[:, None], T, m, normals=M / np.linalg.norm(M, axis=1, keepdims=True))
def crusted(f):
    """the figure over the Law School wears a dull mineral crust, no wax: a rough material without metal takes the colours; its sheet is darker than white, hence the factor"""
    return lambda P, N, A: np.clip(f(P, N, A) * 1.75, 0, 1)
def bellerophon(shot=None):
    reset(); GRIDS.clear(); MARK.clear(); G = belle_volume(); GRIDS.append(G); m = mark("CONCRETE", 1, crusted(belle_colour))
    def near(P): return np.max([np.clip((1.3 - np.sqrt((((P - A(c)) / A(r)) ** 2).sum(1))) * 1.6, 0, 1) for c, r in (((.95, -1.95, 2.55), (.75, 1.05, .8)), ((.75, -1.15, 1.85), (.5, .4, .4)), ((-1.35, -1.0, 2.3), (1., .75, 1.2)), ((.7, -.2, .5), (.8, .5, .7)), ((4.0, .2, 1.2), (.7, .6, .5)))], axis=0)          # head, fist, hanging wing, legs and coil, near hoof
    def fine(P): N = G.normal(P, .05); return np.where(N[:, 1] < .45, .100 - .046 * near(P), .40)
    L = G.mesh("bel", m, [78000], weight=lambda P: near(P) * .15)
    g = Grid.__new__(Grid); g.lo = G.lo; g.M = None; g.f = gsmooth(np.clip(G.f, -.4, .4), .8)[::2, ::2, ::2]; g.h = 2 * G.h; g.n = np.array(g.f.shape); g.f = closed(g.f, g.h, .03); L += g.mesh("bel", m, [17500, 2200])          # the far levels from a coarser volume without the small crevices, which the decimation cannot close
    L[0] = evened(G, L[0], m, fine)
    ship2("bellerophon", [[o] for o in L], (34, 110, 1e9), soft=lambda P: np.full(len(P), .85)); return L[0]

# ---- Rodin, The Thinker (this cast 1930), before Philosophy Hall -----------------------------------------------------------------------------------
def thinker_colour(P, N, A):
    """black-brown bronze, greenish grey where the rain runs over head, shoulders and knees, rubbed brown on the shins and the hanging hand (alumni film, 2:36 to 3:02)"""
    up = N[:, 2]; h1 = hollow(P, .016); h2 = hollow(P, .05); n = fbm(P, 3.4, 4); v = fbm(P, (30, 30, 3.4), 2, 5); c = mix(rgb(58, 60, 56), rgb(84, 84, 74), (n - .32) * 2.2); c = mix(c, rgb(96, 108, 100), np.clip(up * .9 - .15 + (v - .5) * 1.6, 0, .62)); c = mix(c, rgb(112, 98, 76), np.clip(-h1 * .9 - h2 * .5 - .08, 0, .45)); c = mix(c, rgb(38, 38, 36), np.clip((v - .53) * 6, 0, .6) * (1 - np.abs(up)))
    rock = np.clip((P[:, 1] - .02) / .1, 0, 1) * (P[:, 2] < THZ + .86) + (P[:, 2] < THZ + .20); c = mix(c, mix(rgb(52, 58, 54), rgb(88, 98, 88), (fbm(P, 7, 3, 8) - .3) * 2.2), np.clip(rock, 0, 1) * .8); return mix(c, rgb(24, 25, 25), np.clip(1.05 - A * 1.3 + h1 * .7, 0, .85))
THZ = 1.39
TH = dict(pel=(-.03, .165, 1.00), che=(-.035, .000, 1.375), nec=(-.02, -.150, 1.585), shL=(.222, -.150, 1.520), shR=(-.262, -.270, 1.435), hipL=(.095, .06, .945), hipR=(-.170, .12, .940), knL=(.085, -.500, .915), knR=(-.338, -.485, .885), anL=(.115, -.120, .420), anR=(-.250, -.150, .385),
          toL=(.030, -.350, .205), toR=(-.240, -.335, .150), elR=(-.040, -.385, 1.105), wrR=(.055, -.525, 1.350), elL=(.288, -.262, 1.150), wrL=(.085, -.555, 1.010))          # joints, solved from five views of the alumni film; metres above the granite, facing -y
def thinker_volume(h=.0085):
    from figurelib import torso, limb, leg, arm, foot, hand, head, SOFT
    G = Vol((-.66, -.86, -.02), (.66, .98, 1.94), h); SOFT[0] = .50; J = {k: V(*v) for k, v in TH.items()}; pel, che, nec, shL, shR, hipL, hipR, knL, knR, anL, anR, elR, wrR, elL, wrL = [J[k] for k in ("pel", "che", "nec", "shL", "shR", "hipL", "hipR", "knL", "knR", "anL", "anR", "elR", "wrR", "elL", "wrL")]
    # rock: flat seat, steep back that flares into a wide foot, a cloth thrown over it, ledge under the feet
    G.box((-.02, .20, .42), (.27, .23, .43), .07, .05, R=rot((0, 0, 1), -6) @ rot((1, 0, 0), 7)); G.box((.0, .36, .30), (.29, .20, .34), .08, .08, R=rot((1, 0, 0), 16)); G.ell((.02, .02, .02), (.40, .44, .11), .08); G.ell((.02, .32, .03), (.40, .36, .16), .10); G.box((.03, -.08, .10), (.19, .22, .12), .06, .08); G.ell((-.19, -.27, .05), (.16, .20, .10), .06); G.ell((.07, -.20, .13), (.14, .16, .07), .05)
    rs = np.random.RandomState(11)
    for i in range(15): a = rs.uniform(-.15, 1.15) * PI; e = rs.uniform(-.15, .35); d = unit(V(math.cos(a), math.sin(a), e)); c = V(0, .24, rs.uniform(.15, .65)); r = rs.uniform(.30, .36) + .10 * max(0, .45 - c[2]); G.box(c + d * (r + .30), (.30, .5, .5), 0, .035, R=frame(V(0, 0, 1), d), cut=True)          # hewn faces
    G.f = redist(G.f, G.h); G.rough(.010, 6, 3, hi=(.66, .98, .92), lo=(-.66, -.86, 0)); G.f = redist(G.f, G.h); press(G, lambda P: (P[:, 2] < .92) * (.014 * (1 - 2.2 * np.abs(2 * fbm(P, (7, 7, 5), 2, 41) - 1)) + .008 * (1 - 2.2 * np.abs(2 * fbm(P, (19, 19, 14), 2, 43) - 1))), .05); G.f = redist(G.f, G.h); G.box((0, 0, -.06), (2, 2, .06), 0, .004, cut=True)
    # trunk: massive, sunk forward and turned to his left thigh, the back one great arch
    torso(G, pel, che, nec, shL, shR, hipL, hipR, (.12, -.80, -.60), 1.35); G.tube([(-.07, .255, .97), (-.075, .285, 1.14), (-.07, .215, 1.36), (-.050, .085, 1.51), (-.030, -.03, 1.595), (-.020, -.14, 1.650), (-.010, -.26, 1.730), (-.008, -.33, 1.765)], [.140, .130, .134, .134, .128, .116, .108, .095], .10, flat=((1, -.45, 0), 1.25), sp=3); G.ell((-.03, .06, 1.17), (.185, .150, .17), .08); G.ell((-.15, .06, 1.11), (.10, .13, .13), .06)
    lat = unit(V(.92, -.36, .08))
    for s, sh in ((1, shL), (-1, shR)):
        o = lambda a, y, z: V(-.060, y - .045, z) + lat * (s * a)
        G.tube([o(.055, .420, 1.04), o(.062, .435, 1.18), o(.066, .350, 1.40), o(.064, .200, 1.57)], [.032, .044, .044, .032], .028, sp=3); G.ell(o(.165, .205, 1.475), (.085, .060, .120), .050, rot((1, 0, 0), 38)); G.ell(o(.195, .185, 1.335), (.075, .062, .080), .070); G.tube([o(.04, .0, 1.69), o(.12, -.02, 1.645), sh + V(0, .05, .035)], [.050, .055, .045], .070, sp=3)                     # long back muscles, shoulder blade, trapezius
        G.tube([sh + V(-s * .03, .085, -.06), o(.205, .205, 1.29), o(.185, .265, 1.14), o(.13, .315, 1.00)], [.050, .050, .042, .024], .080, sp=3); da = unit((elL if s > 0 else elR) - sh); G.ell(sh + V(s * .010, -.006, .000) + da * .035, (.096, .102, .135), .045, frame(-da))          # broad back, deltoid
        for i in range(4): z = 1.15 + .052 * i; G.ell(o(.176, (.075 if s < 0 else .13) - .03 * i, z), (.024, .056, .017), .035, rot((1, 0, 0), 28))                                                            # ribs and serratus in the flank
        G.ell(sh * .45 + V(-.01, -.070, .735), (.110, .060, .090), .025, rot((1, 0, 0), 30))                                                                                                                             # breast
    G.tube([(-.02, .445, 1.02), (-.02, .455, 1.18), (-.02, .365, 1.42), (-.02, .20, 1.60), (-.02, .07, 1.71)], [.010, .014, .014, .012, .008], .028, True, sp=3)                                                          # furrow of the spine
    for i in range(3): G.tube([(-.17, .05 - .030 * i, 1.05 + .055 * i), (-.02, -.03 - .032 * i, 1.03 + .055 * i), (.13, .03 - .030 * i, 1.05 + .055 * i)], [.018, .028, .018], .028, sp=3)                                     # folds of the belly
    G.f = redist(G.f, G.h); leg(G, hipL, knL, anL, (0, -.35, 1), 1.10); leg(G, hipR, knR, anR, (0, -.4, 1), 1.10)
    for kn, an, s in ((knL, anL, 1), (knR, anR, -1)):
        d = unit(an - kn); f = unit(V(0, -1, .15) - d * (V(0, -1, .15) @ d)); lt = np.cross(d, f); G.ell(kn + f * .040 + V(0, 0, .014), (.050, .036, .054), .018); G.tube([kn + d * .06 + f * .035, kn + d * .25 + f * .045, an - d * .05 + f * .028], [.026, .022, .016], .015)                                             # knee-cap, edge of the shin
        for q, m in ((1, 1.), (-1, .9)): G.tube([kn - f * .045 + lt * q * .030 + d * .03, kn - f * .058 + lt * q * .034 + d * .20, kn - f * .036 + lt * q * .022 + d * .40], [.034, .046 * m, .020], .030, sp=3); G.tube([kn - f * .02 + lt * q * .050 - d * .02, kn + f * .03 + lt * q * .046 + d * .05], [.024, .018], .02)       # calf, sinews of the knee
    foot(G, anL, J["toL"], .355, 1); foot(G, anR, J["toR"], .355, -1)
    for an, s in ((anL, 1), (anR, -1)): G.tube([an + V(0, .02, .12), an + V(0, .055, .02), an + V(0, .065, -.055)], [.024, .022, .040], .025, sp=3)                                                                            # tendon, heel
    G.f = redist(G.f, G.h); arm(G, shR, elR, wrR, 1.45, inner=(.55, -.55, .6)); arm(G, shL, elL, wrL, 1.38, inner=(-.3, -.6, .6))
    for sh, el, wr in ((shR, elR, wrR), (shL, elL, wrL)):
        d = unit(el - sh); u = unit(wr - el); n = unit(np.cross(d, u)); G.tube([el, lerp(el, wr, .30), lerp(el, wr, .65), wr], [.054, .066, .055, .044], .03); G.ell(el - u * .030 + d * .015, (.036, .036, .040), .02); G.tube([el + n * .035 - d * .05, el + u * .08 + n * .038, el + u * .20 + n * .016], [.030, .038, .018], .018, sp=3); G.tube([el - n * .030, el + u * .10 - n * .036, el + u * .22 - n * .014], [.030, .034, .016], .018, sp=3)
    G.f = redist(G.f, G.h); G.f = G.f + (gsmooth(np.clip(G.f, -.1, .1), .007 / G.h) - G.f) * (np.abs(G.f) < .06); G.f = redist(G.f, G.h); G.rough(.0016, 11, 3); press(G, lambda P: (fbm(P, 21, 2, 47) - .5) * .009, .03); G.f = redist(G.f, G.h)          # Rodin's skin is never smooth: thumbed lumps all over
    SOFT[0] = 1.; G.tube([(-.02, -.04, 1.60), (-.015, -.17, 1.655), (-.010, -.26, 1.70)], [.130, .118, .108], .06, sp=3); [G.tube([(-.02 + s * .15, -.03, 1.60), (-.015 + s * .088, -.14, 1.650), (-.010 + s * .080, -.25, 1.70)], [.045, .052, .045], .035, sp=3) for s in (1, -1)]                                       # bull neck
    return G, (nec, wrR, wrL)
def thinker_hands(h=.0048):
    from figurelib import hand
    wrR, wrL = V(*TH["wrR"]), V(*TH["wrL"]); M1 = Vol(wrR - .27, wrR + .27, h); hand(M1, wrR, (-.30, -.20, .93), (-.52, .84, .05), .300, (.95, 1.0, 1.05, 1.1), .02, (.25, .6), -1, wrist=.115, fat=1.48); M2 = Vol(wrL - .28, wrL + .28, h); hand(M2, wrL, (-.62, -.40, -.68), (-.28, .62, -.45), .305, (.25, .32, .38, .48), .06, (.3, .25), 1, wrist=.115, fat=1.18); return M1, M2
def thinker_head(h=.0040):
    from figurelib import head
    hd = V(-.005, -.432, 1.503); Rh = rot((0, 0, 1), 7) @ rot((0, 1, 0), 3) @ rot((1, 0, 0), 36); k = .345; H = Vol(hd + V(-.24, -.40, -.15), hd + V(.24, .36, .42), h); head(H, Rh, hd, k, fem=0, age=1., eyes=1, es=.95, bl=.045, deep=.025, neck=False, jaw=1.08); H.local(Rh, hd, k)
    for s in (1, -1): H.tube([(s * .02, -.350, .565), (s * .10, -.366, .575), (s * .19, -.314, .560), (s * .245, -.21, .52)], [.022, .034, .031, .016], .02, sp=3); H.tube([(s * .035, -.350, .635), (s * .12, -.335, .650), (s * .20, -.27, .635)], [.008, .013, .008], .02, sp=3)                          # knotted brow
    H.ell((0, .07, .700), (.322, .402, .312), .015); H.tube([(.29, -.02, .60), (.250, -.17, .645), (.15, -.292, .680), (0, -.338, .690), (-.15, -.292, .680), (-.250, -.17, .645), (-.29, -.02, .60)], [.030, .034, .036, .036, .036, .034, .030], .020, sp=3)                                     # short hair lying on the skull like a cap, its edge low over the forehead
    H.tube([(.29, -.02, .66), (.335, .0, .56), (.345, .06, .44), (.31, .13, .36)], [.040, .055, .055, .035], .03, sp=3); H.ell((0, .15, .58), (.312, .335, .30), .03)                                                                                       # locks over the ears
    rs = np.random.RandomState(7)
    for i in range(130):
        a = rs.uniform(-PI, PI); e = rs.uniform(-.45, 1.45); d = V(math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)); p = V(0, .07, .70) + d * V(.324, .404, .314)
        if p[1] < -.10 and p[2] < .71 or p[1] < .10 and p[2] < .60 or p[2] < .36: continue
        f = V(d[0] * .3, 0, 0) + (V(0, -1, .25) if p[1] < .05 else V(0, .5, -1)); f -= d * (f @ d); f = unit(f); H.tube([p - f * .070, p - d * .003, p + f * .08], [.009, .015, .006], .018, sp=3)
    H.tube([(0, .12, .30), (0, .22, .05), (0, .34, -.15)], [.27, .30, .32], .06); H.world(); return H, hd
def thinker(shot=None):
    """heroic seated nude, 1.86 m with its rock (Musee Rodin gives 1.89 x .98 x 1.40 for the large model), on a plain granite block"""
    from figurelib import hand
    reset(); GRIDS.clear(); MARK.clear(); G, (nec, wrR, wrL) = thinker_volume(.0075); H, hd = thinker_head(); a = mark("BRONZE", 1, painted(lambda P, N, A: thinker_colour(P, N, A) * V(.58, .66, .66))); o = [[], [], []]
    M1, M2 = thinker_hands()
    for g, n, q, w in ((G, "body", [27000, 7000, 1500], None), (H, "head", [6500, 1500, 300], lambda p: .2 + .4 * (p[:, 1] < hd[1] + .10)), (M1, "hr", [2600, 600, 120], None), (M2, "hl", [2600, 600, 120], None)):
        g.rough(.0016, 40, 5); g.f = redist(g.f, g.h); [o[i].append(m) for i, m in enumerate(g.mesh(n, a, q, weight=w) if w else g.mesh(n, a, q))]
    import mathutils; [m.data.transform(mathutils.Matrix.Translation((0, 0, THZ))) for l in o for m in l]; GRIDS.append(H); GRIDS.append(G)
    for g in GRIDS: g.lo = g.lo + V(0, 0, THZ)
    st = mat("GRANITE", (160, 158, 144))                # coarse pale grey granite, stained; darker than the wall behind it in the film (928 s)
    for i in range(3): b = Build(); b.mat(st).rect([(.215, -.55), (.215, -.040), (.205, -.030), (.115, .012), (.115, .042), (.100, .050), (.100, .080), (.080, .090), (.066, .112), (.040, .132), (.030, .150), (.026, .30), (.004, 1.297), (-.001, 1.300), (-.001, 1.304), (.003, 1.307), (.001, 1.378), (-.011, 1.39)][:: 1 if i < 2 else 17], .47, .67, (0, .06, 0)); o[i].append(b.obj("block", 40))
    ship2("thinker", o, (18, 55, 220), collide=True, stone=.3); return o[0]
# ---- Hamilton (W. O. Partridge, 1908) and Jefferson (the same, 1914): the figures come from statues.py, here they get their weathering ----------------
def weathered(dark, mid, high, brown, k=1.):
    """high on what stands out or faces the sky, brown to black in the folds, runs of rain between"""
    def f(P, N, A):
        up = N[:, 2]; h1 = hollow(P, .014); h2 = hollow(P, .040); n = fbm(P, 3.3, 4); v = fbm(P, (34, 34, 3.2), 2, 5); g = fbm(P, 24, 2, 9); c = mix(rgb(*dark), rgb(*mid), (n - .30) * 2.4); r = np.clip((-h1 * 1.5 - h2 * .9 + np.clip(up, -.3, 1) * .55 + (v - .5) * 1.3 + (g - .5) * .6 + .02) * k, 0, 1); c = mix(c, rgb(*high), r * .9)
        c = mix(c, rgb(*brown), np.clip(h1 * 1.6 + h2 * 1.0 + .85 - A * 1.15, 0, .95)); return mix(c, rgb(14, 14, 15), np.clip(.80 - A * 1.5, 0, .8))
    return f
def stained(P, N, A):
    """buff limestone, greyer where the rain runs, pale green under the bronze: on the slope of the cap and in a few runs below it"""
    n = fbm(P, 2.6, 4, 2); v = fbm(P, (9, 9, .8), 3, 5); up = N[:, 2]; c = mix(rgb(255, 236, 212), rgb(240, 220, 198), (n - .36) * 3); cap = np.clip((P[:, 2] - 1.38) / .03, 0, 1); c = mix(c, rgb(196, 212, 200), cap * np.clip(.25 + (v - .4) * 3, 0, .8)); c = mix(c, rgb(190, 206, 192), (1 - cap) * np.clip((v - .60) * 5, 0, .5) * (P[:, 2] < 1.3)); c = mix(c, rgb(206, 178, 150), np.clip((fbm(P, 3.7, 3, 8) - .55) * 4, 0, .5) * (P[:, 2] > 1.19) * (P[:, 2] < 1.33)); s = fbm(P, (15, 15, 1.1), 3, 12); z = P[:, 2]
    c = mix(c, rgb(150, 132, 114), np.clip((s - .54) * 4., 0, .34) * np.clip((z - .35) / .6, 0, 1) * (1 - cap) * (1 - np.abs(up))); c = mix(c, rgb(128, 112, 96), np.clip((1.20 - A) * 1.0 - .55, 0, .30) * (1 - cap)); c = mix(c, rgb(120, 104, 88), np.clip((fbm(P, 11, 3, 5) - .60) * 4, 0, .30) * (1 - cap)); c = mix(c, rgb(112, 100, 86), np.clip(up, 0, 1) * (1 - cap) * .4)      # soot under the cap and in the mouldings, brown runs down the die, dirt on every ledge (tour 1374)
    return mix(c, rgb(146, 130, 112), np.clip((.26 - z) * 3 + (n - .5) * 1.4, 0, .55))
def gentleman_(who, colour):
    import statues as st, sculptlib
    reset(); GRIDS.clear(); MARK.clear(); reg = []
    class Kept(sculptlib.Grid):
        def __init__(s, *a, **q): super().__init__(*a, **q); reg.append(s)
    st.Grid = Kept; S = st.statue_on_block(who); P0 = reg[0].nets(2)[0]; o = [o for o in S.l[0] if o.name.startswith("coat")][0]; dz = min(v.co.z for v in o.data.vertices) - P0[:, 2].min(); print("figure lifted", round(float(dz), 3))
    for g in reg: g.world(); g.f = redist(g.f, g.h); g.lo = g.lo + V(0, 0, dz); GRIDS.append(g)
    MARK[(246, 240, 230)] = lambda P, N, A: stained(P, N, A)
    MARK[st.BLACKENED if who == "jefferson" else st.DARK] = colour; ship2(who, S.l, (26, 80, 1e9), stone=.5); return S.l[0]
def jefferson(shot=None): return gentleman_("jefferson", painted(weathered((32, 33, 34), (43, 46, 48), (76, 90, 94), (42, 33, 29), .8)))
def hamilton(shot=None): return gentleman_("hamilton", painted(weathered((31, 32, 32), (41, 43, 44), (72, 80, 80), (28, 26, 24), .8)))
# ---- George Grey Barnard, The Great God Pan (1899), on the lawn west of Low ------------------------------------------------------------------------
PZ = .82                                           # top of the bronze plinth above the gravel; the knee stands 1.96 m high in the lidar and in the picture
def pan_volume(h=.009):
    """stretched out on a rock on his left side, head to the viewer's right, right knee drawn up, left leg hanging over the end, a reed pipe at his lips"""
    from figurelib import torso, leg, arm, foot, SOFT
    G = Vol((-1.80, -.62, .42), (1.62, .56, 2.06), h); SOFT[0] = .55; J = {k: V(*v) for k, v in dict(pel=(-.15, .02, 1.300), che=(.36, .02, 1.405), nec=(.64, -.02, 1.500), shL=(.80, -.19, 1.265), shR=(.44, .10, 1.605), hipL=(-.22, -.10, 1.245), hipR=(-.24, .12, 1.365), knL=(-1.135, -.17, 1.320), anL=(-1.520, -.12, .800), knR=(-.905, .10, 1.920), anR=(-.735, .17, 1.180), elL=(1.345, -.12, 1.245), wrL=(1.02, .02, 1.480), elR=(-.085, -.11, 1.590), wrR=(.245, -.245, 1.615)).items()}; g = lambda *k: [J[a] for a in k]
    G.tube([(-1.17, .02, .98), (-.90, .04, 1.03), (-.30, .03, .98), (.30, .03, .97), (.90, .02, 1.02), (1.14, .02, 1.02)], [.17, .20, .17, .17, .20, .16], .10, flat=((0, 1, 0), 2.2)); G.box((-.02, .0, .84), (1.30, .42, .06), .05, .05); G.ell((-1.00, .0, 1.12), (.24, .28, .13), .08); G.ell((1.08, .02, 1.08), (.24, .28, .11), .08); G.ell((-.62, .16, 1.05), (.30, .24, .17), .08)
    rs = np.random.RandomState(5)
    for x in np.linspace(-1.13, 1.10, 9): [G.ell((x + rs.uniform(-.06, .06), s * .27, .93), (.24, .15, rs.uniform(.11, .17)), .08, rot((0, 1, 0), rs.uniform(-20, 20))) for s in (1, -1)]
    G.box((-.01, .01, .93), (1.14, .37, .14), .05, .06); G.f = redist(G.f, G.h); G.rough(.016, 5, 3); G.f = redist(G.f, G.h)
    # the rock: hacked with the modelling tool, sharp crests between shallow gouges
    gouge = lambda P: (.030 * (1 - 2.4 * np.abs(2 * fbm(P + V(.31, 0, .55) * P[:, :1] * .5, (5.5, 5.5, 9.), 2, 31) - 1)) + .015 * (1 - 2.2 * np.abs(2 * fbm(P, (15, 15, 24), 2, 37) - 1)) + (streaks(P, np.tile(unit(V(.55, 0, .83)), (len(P), 1)), 24, .06, 33) - .5) * .020); press(G, gouge, .05); G.f = redist(G.f, G.h); G.box((0, 0, PZ - .25), (3, 3, .25), 0, .004, cut=True); G.f = redist(G.f, G.h)
    torso(G, *g("pel", "che", "nec", "shL", "shR", "hipL", "hipR"), (-.05, -.84, .54), 1.15); G.ell((.28, -.02, 1.33), (.30, .20, .19), .10); G.tube([(.60, .02, 1.50), (.70, -.02, 1.58), (.735, -.03, 1.66)], [.14, .13, .12], .08)
    leg(G, *g("hipL", "knL", "anL"), (-.3, -.35, 1), 1.1); leg(G, *g("hipR", "knR", "anR"), (-.8, -.1, .8), 1.1)
    for a, b, c, w in (("hipL", "knL", "anL", (.165, .160, .128, .098)), ("hipR", "knR", "anR", (.150, .165, .140, .102))): a, b, c = g(a, b, c); G.tube([a, lerp(a, b, .3), lerp(a, b, .7), b], w, .05); u = V(.03, .02, -.03); G.tube([b, lerp(b, c, .28) + u, lerp(b, c, .65) + u * .5, c], (.085, .100, .068, .050), .05)
    G.tube([(-.06, -.27, 1.20), (-.17, -.22, 1.33), (-.25, -.08, 1.45)], [.008, .014, .008], .035, True, sp=3); G.tube([(.02, -.20, 1.18), (.12, -.21, 1.30), (.20, -.13, 1.44)], [.008, .012, .008], .06, sp=3); G.ell((.32, -.17, 1.42), (.13, .06, .11), .05, rot((1, 0, 0), 25)); G.ell((.40, -.05, 1.54), (.12, .09, .08), .05)          # groin, lower edge of the ribs, breast
    for kn, an, f in ((J["knL"], J["anL"], V(-.8, -.1, .6)), (J["knR"], J["anR"], V(-.9, 0, .5))): G.ell(kn + f * .04, (.060, .058, .060), .03); d = unit(an - kn); G.tube([kn + d * .08 + f * .045, kn + d * .30 + f * .045, an - d * .06 + f * .030], [.028, .024, .018], .02)
    foot(G, J["anL"], (-1.585, -.17, .46), .37, 1, up=(-.80, 0, .60)); foot(G, J["anR"], (-.98, .16, 1.02), .40, -1)
    arm(G, *g("shL", "elL", "wrL"), 1.15, inner=(-.5, .2, .8)); arm(G, *g("shR", "elR", "wrR"), 1.15, inner=(.8, -.4, .2)); [G.tube([a, lerp(a, b, .3), lerp(a, b, .7), b], r, .03) for a, b, r in ((J["elL"], J["wrL"], [.066, .076, .058, .046]), (J["elR"], J["wrR"], [.066, .074, .058, .046]), (J["shL"], J["elL"], [.10, .098, .085, .070]), (J["shR"], J["elR"], [.10, .098, .085, .070]))]
    G.f = redist(G.f, G.h); lo = smooth((1.10 - (G.lo[2] + G.h * np.arange(G.n[2]))) / .08)[None, None].astype(np.float32); G.f = G.f + (gsmooth(np.clip(G.f, -.1, .1), .008 / G.h) - G.f) * (np.abs(G.f) < .06) * (1 - lo * .9); SOFT[0] = 1.; G.f = redist(G.f, G.h); G.rough(.0035, 13, 3); return G
def pan_head(h=.0052):
    """broad laughing face bent over the pipe, flat nose, goat's ears, stub horns in a crown of rolled locks, the beard running down over the breast in long wet strands"""
    from figurelib import head
    hd = V(.690, -.155, 1.520); Rh = rot((0, 1, 0), 9) @ rot((0, 0, 1), -24) @ rot((1, 0, 0), 27); k = .385; H = Vol(V(.22, -.56, .98), V(1.10, .30, 2.10), h); head(H, Rh, hd, k, fem=0, age=1., eyes=1, es=.95, bl=.03, deep=.015, neck=False, ears=False, jaw=1.12); H.local(Rh, hd, k); rs = np.random.RandomState(3)
    H.ell((0, -.395, .355), (.075, .050, .038), .03); [H.tube([(s * .03, -.350, .640), (s * .12, -.340, .665), (s * .20, -.27, .640)], [.010, .018, .010], .03, sp=3) for s in (1, -1)]                               # broad nose, wrinkled forehead
    for s, pts in ((-1, [(.27, .02, .56), (.42, -.03, .60), (.60, -.02, .54), (.78, .0, .43)]), (1, [(.27, .04, .56), (.36, .02, .72), (.43, .04, .92), (.47, .05, 1.12)])): P = [(s * x, y, z) for x, y, z in pts]; fl = (0, 0, 1) if s < 0 else (1, .2, 0); H.tube(P, [.050, .085, .072, .012], .02, flat=(fl, 1.7) if s < 0 else ((0, 1, 0), 1.4), sp=4); H.tube([(x + (0 if s < 0 else -.055), y - .070, z + (0 if s < 0 else 0)) for x, y, z in P], [.018, .045, .036, .004], .012, True, sp=4)
    def lock(p, q, n, r, sw, k_=.012):
        p, q = V(*p), V(*q); a = q - p; ln = np.linalg.norm(a); u = unit(np.cross(a, rs.randn(3))); v = np.cross(unit(a), u); t = np.linspace(0, 1, n); ph = rs.uniform(0, 6.28); w = rs.uniform(1.6, 3.0); P = [p + a * x + (u * math.sin(ph + w * 3.1 * x) + v * math.cos(ph + w * 3.1 * x)) * sw * (.3 + .7 * x) for x in t]; H.tube(P, [r * (.7 + .5 * math.sin(3.14 * min(1, x * 1.15 + .1))) * (1 - .75 * max(0, x - .6) / .4) for x in t], k_, sp=3)
    for i in range(150):                                                                                                                                                                                                    # hair
        a = rs.uniform(-PI, PI); e = rs.uniform(-.35, 1.45); d = V(math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)); p = V(0, .08, .66) + d * V(.300, .380, .335)
        if p[1] < -.12 and p[2] < .84 or p[1] < .12 and p[2] < .50: continue
        f = V(d[0] * .6, 0, .8) + rs.randn(3) * .35; q = p + d * rs.uniform(.05, .11) + (f - d * (f @ d)) * .18; lock(p - d * .02, q, 7, .027, .045, .009)
    for s in (1, -1):
        c = V(s * .115, -.235, .955); H.tube([c + V(.055 * math.cos(q) * (1 - q / 16), -.045 - .004 * q, .055 * math.sin(q) * (1 - q / 16)) for q in np.linspace(0, 9, 14)], np.linspace(.034, .018, 14), .008, sp=3); H.tube([c + V(0, .10, -.10), c + V(0, .0, 0)], [.06, .05], .03)                          # two rolled locks over the forehead, where the horns are
        for i in range(24): z = rs.uniform(.05, .62); lock((s * .275, rs.uniform(-.08, .12), z + .05), (s * rs.uniform(.33, .42), rs.uniform(-.10, .12), z - .16), 7, .032, .050, .011)                                    # whiskers
        for i in range(9): lock((s * rs.uniform(.02, .06), -.385, .275), (s * rs.uniform(.20, .32), rs.uniform(-.36, -.25), rs.uniform(-.10, .12)), 8, .026, .035, .010)                                                        # moustache
    H.world(); T = lambda x, y, z: (x, y, z)
    H.tube([(.70, -.22, 1.53), (.665, -.26, 1.40), (.660, -.275, 1.25), (.670, -.28, 1.12)], [.080, .085, .070, .025], .04, flat=((1, 0, 0), 1.5), sp=3)
    for i in range(170):                                                                                                                                                                                                   # beard, wet curls spreading over the breast, gathered in two tails
        s = -1 if i % 2 else 1; x0 = .700 + rs.uniform(-.09, .10); long = i % 5 == 0; zs = rs.uniform(1.30, 1.56); y0 = -.315 + (1.56 - zs) * -.10 + .35 * (x0 - .69) ** 2 * 10; xe = .665 + s * (rs.uniform(.02, .08) if long else rs.uniform(.02, .19)); ze = rs.uniform(1.03, 1.12) if long else zs - rs.uniform(.12, .26); lock((x0, y0, zs), (xe, -.35 + 3.2 * (xe - .67) ** 2 + rs.uniform(-.02, .01), ze), 11, rs.uniform(.011, .018), rs.uniform(.014, .034), .007)
    H.tube([(.30, -.360, 1.475), (.50, -.352, 1.488), (.72, -.335, 1.500)], [.0135, .0135, .0135], .002); [H.ell((x, -.374, 1.480 + (x - .3) * .06), (.006, .006, .006), .002, None, True) for x in np.linspace(.34, .62, 6)]                    # reed pipe
    H.f = redist(H.f, H.h); return H
def pan_hands(h=.0055):
    from figurelib import hand
    wR, wL = V(.245, -.245, 1.600), V(1.02, .02, 1.480); A1 = Vol(wR - .32, wR + .32, h); hand(A1, wR, (.52, -.28, -.80), (-.38, .70, -.55), .345, (.12, .15, .20, .26), .10, (.4, .3), -1, wrist=.12, fat=1.18); A2 = Vol(wL - .32, wL + .32, h); hand(A2, wL, (-.80, -.45, -.40), (-.10, -.50, -.85), .32, (.75, .9, 1.0, 1.0), .05, (.4, .4), 1, wrist=.12, fat=1.15); return A1, A2
def pan_mask(h=.006):
    M = Vol((-.16, -.14, -.16), (.16, .04, .16), h); rs = np.random.RandomState(2)
    for r0, n, w in ((.108, 15, .021), (.088, 13, .020)):
        for i in range(n): a = 2 * PI * (i + rs.uniform(-.2, .2)) / n; d = V(math.sin(a), 0, math.cos(a)); M.tube([d * r0 * .55 + V(0, -.030, 0), d * r0 * .82 + V(0, -.045, 0), d * r0 * 1.02 + V(.020 * math.cos(a), -.020, -.020 * math.sin(a))], [w, w * 1.05, w * .85], .008, sp=3)
    M.ell((0, -.03, .0), (.072, .050, .078), .02); M.ell((0, -.070, -.024), (.036, .040, .030), .02); M.ell((0, -.098, -.006), (.018, .016, .012), .008); M.tube([(-.028, -.080, -.044), (0, -.096, -.040), (.028, -.080, -.044)], [.006, .012, .006], .006, True)
    for s in (1, -1): M.tube([(s * .012, -.074, .020), (s * .034, -.080, .030), (s * .052, -.062, .024)], [.010, .013, .008], .008); M.ell((s * .029, -.074, .012), (.012, .012, .008), .006, None, True); M.ell((s * .055, -.045, .066), (.018, .014, .022), .01)
    M.f = redist(M.f, M.h); return M
PAN = painted(weathered((30, 40, 37), (40, 57, 51), (92, 122, 110), (26, 27, 24)))
def great_pan(shot=None):
    reset(); GRIDS.clear(); MARK.clear(); G = pan_volume(.0088); H = pan_head(); R, L_ = pan_hands(); a = mark("BRONZE", 1, PAN); o = [[], [], []]
    for g, n, q in ((H, "head", [21000, 5000, 900]), (G, "body", [25000, 6500, 1500]), (R, "hr", [2600, 700, 120]), (L_, "hl", [2200, 600, 120])): GRIDS.append(g); [o[i].append(m) for i, m in enumerate(g.mesh(n, a, q))]
    M = pan_mask(); MM = M.mesh("mask", a, [2200, 500, 90]); st = mat("PINKGRANITE", (138, 116, 94)); import bpy, mathutils
    for i in range(3):
        for x in (-.93, 0, .93): c = MM[i].copy(); c.data = MM[i].data.copy(); c.data.transform(mathutils.Matrix.Translation((x, -.575, .435))); bpy.context.scene.collection.objects.link(c); o[i].append(c)
        bpy.context.scene.collection.objects.unlink(MM[i])
        b = Build(); b.mat(st).rect([(.0, -.3), (.0, .705), (-.006, .711)], 1.45, .575); b.mat(a).rect([(-.040, .711), (-.040, .800), (-.030, .806), (-.030, .815), (-.036, .820)], 1.45, .575)
        if i == 0:                                                                                                                                                                                                        # running scroll along the plinth
            for q, w, y in (((1, 0), 1.41, -.535), ((-1, 0), 1.41, .535), ((0, 1), .535, 1.41), ((0, -1), .535, -1.41)):
                n = int(2 * w / .088); 
                for j in range(n): c = (-w + (j + .5) * 2 * w / n); f = lambda u, z, d=.004: (q[0] * u + (0 if q[0] else y + (d if y > 0 else -d)), q[1] * u + ((y + (d if y > 0 else -d)) if q[0] else 0), z); b.tube([f(c + .031 * math.cos(t), .755 + .029 * math.sin(t)) for t in np.linspace(0, 2 * PI, 9)], .0062, 4, caps=False)
        o[i].append(b.obj("base", 40))
    ship2("great_pan", o, (20, 60, 260), collide=True, stone=.4); return o[0]
ALL = {"scholars_lion": scholars_lion, "reclining_figure": reclining_figure, "marteleur": marteleur, "three_way_points": three_way, "bellerophon": bellerophon, "thinker": thinker, "jefferson": jefferson, "hamilton": hamilton, "great_pan": great_pan}
if __name__ == "__main__" and "--" in sys.argv:
    names, shot = args()
    for n in names or ALL: o = ALL[n](shot); shot and mx.preview(os.path.join(shot, n + '.png'), o, res=(700, 700), samples=16)
