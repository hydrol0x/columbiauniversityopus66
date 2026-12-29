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
def smooth01(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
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
    """tones in large patches, none finer than a hand's breadth, so that the figure reads from sixty metres: dark brown-green on the whole, upper and outer faces and edges dusty and lighter, undersides and
    hollows dark, pale streaks where rain runs down, purple-brown on worn swellings, verdigris in the hanging wing (photographs of 2017 to 2019 from west, south-west and north)"""
    up = N[:, 2]; h2 = hollow(P, .13); deep = hollow(P, .30); g = vnoise(P, 3.4, 7); m = fbm(P, 1.5, 2, 21); n = fbm(P, 1.0, 2); v = vnoise(P, (5.5, 5.5, .5), 5); west = np.clip(-.35 * N[:, 0] - .75 * N[:, 1], -1, 1)
    t = .55 + .62 * up + .18 * west - .85 * np.clip(deep, -.12, 1) + .40 * np.clip(-h2, 0, .5) - 1.9 * np.clip(.82 - A, 0, 1) + .75 * (m - .5) + .25 * (g - .5)
    c = np.stack([np.interp(t, (-.25, .15, .55, .95, 1.4), k) for k in ((26, 43, 68, 97, 130), (27, 45, 69, 98, 132), (26, 43, 66, 94, 126))], 1) / 255.
    worn = np.clip((n * .7 + m * .3 - .10 * up + .06 * (g - .5) - .50) * 14, 0, 1) * np.clip(t * 2, 0, 1); c = mix(c, c * np.array([1.01, .945, .985])[None] * .88, worn); c = mix(c, rgb(114, 119, 111), np.clip((v - .62) * 7, 0, 1) * (1 - np.abs(up)) ** .8 * np.clip(t * 1.2 - .1, 0, 1) * .55)
    wing = np.clip(1 - np.maximum(np.abs(P[:, 0] + 1.40) / 1.0, np.abs(P[:, 2] - 2.05) / 1.0) ** 4, 0, 1) * (P[:, 1] < .5); c = mix(c, c * np.array([.86, 1.07, 1.02])[None], np.clip(wing * (.28 + .9 * (m - .4)) + .25 * np.clip(deep + h2, 0, 1), 0, .8))
    coil = np.clip(1.2 - np.linalg.norm((P - V(1.15, .35, 1.25)) / V(.6, .5, .6), axis=1), 0, .35); c = mix(c, c * np.array([1.06, 1.01, .90])[None], coil)
    q = P - V(1.09, -2.23, 2.72); mouth = np.clip(1.35 - np.linalg.norm(np.stack([q[:, 0] / .15, (q[:, 1] * -.83 + q[:, 2] * .55) / .42, (q[:, 1] * .55 + q[:, 2] * .83) / .13], 1), axis=1), 0, 1); return mix(c, rgb(17, 18, 17), mouth * .9)          # the open mouth is a black hole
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
    ('E', (-1.089, -.286, 5.319), (.77, .72, .62), .05), ('L', ((-.539, -.084, 5.475, .5, .6), (-.089, -.054, 5.324, .58, .68), (.415, -.055, 5.269, .56, .69)), .062, (0, 0, 1), 2, False, .8), ('P', (-.93, -.718, 4.96), (.087, -.569, -.817), .55), ('P', (.064, -.578, 4.957), (-.2, -.899, -.389), .55),
    ('L', ((-.177, .218, 5.926, .13, .16), (.345, -.129, 5.477, .17, .2), (.684, -.578, 5.083, .16, .22), (.558, -.544, 4.849, .14, .2), (.235, -.307, 4.755, .07, .14)), .05, (0, -1, 0), 2, False, 1, 8), ('E', (-.623, .051, 4.714), (.75, .45, .38), .12), ('E', (.913, .307, 4.581), (.95, .95, .92), .12),
    ('E', (1.432, .36, 4.605), (.6, .7, .8), .12), ('E', (1.233, .325, 3.497), (.8, .92, 1.2), .12), ('E', (1.156, .301, 2.731), (.66, .62, .62), .12), ('E', (-.82, .461, 4.502), (1, .85, .7), .12), ('E', (-.097, .147, 3.948), (1, .75, .78), .12), ('E', (-1.314, -.238, 4.356), (.72, .68, .64), .12),
    ('E', (-1.568, .851, 4.067), (.75, .55, .45), .12), ('L', ((-2.001, .052, 4.123, .36, .5), (-1.029, .114, 4.267, .5, .7)), .12), ('E', (.075, .231, 3.125), (.72, .52, .68), .12), ('L', ((-.25, .343, 2.612, .24, .26), (.41, .416, 2.582, .22, .3), (1.246, .366, 2.396, .24, .32)), .1),
    ('L', ((-.066, .16, 2.12, .17, .18), (-.256, .545, 2.437, .17, .2), (-.34, .992, 2.533, .18, .2)), .09, (1, 0, 0)), ('E', (.741, -.345, 1.752), (.17, .42, .2), .09), ('L', ((.868, -.394, 1.95, .19, .22), (1.242, -.397, 1.922, .22, .26), (1.618, -.301, 2.01, .22, .26)), .09),
    ('L', ((.799, .8, 2.402, .2, .24), (1.553, .717, 2.456, .24, .3)), .09), ('L', ((-.469, -.051, 3.43, .38, .42), (-.375, .06, 2.995, .3, .34), (-.153, .244, 2.673, .22, .26)), .12, (1, 0, 0)),
    # folds of the belly and breast: three long muscles
    ('L', ((-.418, -.801, 3.302, .27, .3), (.06, -.784, 3.187, .35, .36), (.5, -.797, 3.519, .38, .38), (.622, -.561, 4.117, .36, .36), (1.026, -.396, 4.441, .24, .32)), .02, (-.5, 0, 1), 2, False, 1, 8),
    ('L', ((-.716, -.508, 4.388, .16, .22), (-.456, -.523, 4.445, .25, .27), (-.121, -.52, 4.409, .27, .28), (.212, -.479, 4.424, .17, .22)), .015, (0, 0, 1), 1.8, False, 1, 8),
    ('L', ((-.179, -.601, 3.8, .1, .2), (.06, -.68, 4.04, .19, .23), (.34, -.63, 4.33, .2, .23), (.585, -.503, 4.543, .12, .2)), .012, (-.6, 0, 1), 1.8, False, 1, 8),
    # wing raised
    ('E', (1.354, .291, 6.534), (.42, .39, .46), .08), ('L', ((1.223, .443, 6.927, .35, .33), (.93, .536, 7.42, .31, .29), (.761, .585, 8.007, .28, .25), (.654, .602, 8.472, .16, .18)), .1, (1, 0, 0), 1.7, False, 1, 8), ('P', (1.285, .251, 6.571), (-.446, -.793, -.416), .4), ('P', (.953, .414, 7.509), (-.299, -.876, -.378), .24),
    ('L', ((1.485, -.376, 4.305, .12, .12), (1.377, -.111, 4.845, .3, .24), (1.172, .138, 5.395, .33, .28), (1.105, .325, 5.824, .27, .26), (1.272, .382, 6.195, .23, .26)), .02, (1, 0, 0), 1.55, False, 1, 8),
    ('L', ((.462, -.449, 4.621, .03, .08), (.627, -.356, 4.891, .21, .18), (.74, -.153, 5.261, .29, .24), (.785, .156, 5.78, .27, .24)), .015, (1, 0, 0), 1.6, False, 1, 8), ('L', ((1.057, .51, 6.216, .15, .4), (.499, .583, 6.769, .13, .5), (.11, .754, 7.39, .08, .4)), .09, (0, 1, 0)),
    ('L', ((.84, .237, 5.851, .34, .24), (.352, .299, 6.018, .26, .22), (-.184, .459, 6.154, .16, .2)), .08),
    # long blades: tips free, each running down into the root
    ('L', ((.524, .523, 6.712, .12, .24), (.255, .66, 7.248, .19, .28), (.068, .87, 8.301, .235, .31), (.023, .834, 8.469, .2, .24), (-.047, .839, 8.501, .14, .17)), .012, (1, 0, 0), 1, False, 1, 8), ('L', ((.68, .597, 7.164, .1, .2), (.554, .661, 8.259, .11, .22), (.484, .663, 8.48, .09, .15)), .012, (1, 0, 0), 1, False, 1, 8),
    ('L', ((.776, .627, 7.374, .07, .2), (.671, .642, 8.253, .08, .18), (.624, .648, 8.418, .06, .12)), .01, (1, 0, 0), 1), ('L', ((.43, .387, 6.083, .13, .2), (.105, .57, 6.693, .17, .24), (-.336, .886, 7.723, .2, .26), (-.395, 1.077, 8.033, .165, .2)), .012, (1, 0, .3), 1, False, 1, 8),
    ('L', ((.341, .335, 5.992, .12, .18), (-.114, .52, 6.528, .16, .2), (-.537, .744, 7.379, .175, .21), (-.647, .829, 7.602, .15, .18)), .012, (1, 0, .4), 1, False, 1, 8),
    ('L', ((.298, .283, 5.941, .12, .18), (-.092, .432, 6.183, .17, .2), (-.753, .65, 6.857, .16, .2), (-.881, .705, 7.133, .14, .16)), .012, (1, 0, 1), 1, False, 1, 8), ('L', ((.866, .373, 6.517, .2, .22), (.68, .36, 7.123, .23, .22), (.501, .425, 7.526, .21, .18)), .012, (1, 0, .1), 1, False, 1, 8),
    ('L', ((.344, .373, 6.499, .18, .21), (.112, .485, 7.179, .215, .2), (-.16, .671, 7.78, .19, .17)), .012, (1, 0, .3), 1, False, 1, 8), ('L', ((1, .387, 5.766, .17, .18), (.988, .328, 6.05, .27, .25), (.834, .282, 6.469, .29, .25), (.661, .322, 6.793, .24, .22)), .012, (1, 0, .1), 1, False, 1, 8),
    ('L', ((.754, .269, 5.816, .14, .18), (.572, .199, 6.107, .24, .23), (.335, .089, 6.26, .23, .22), (.192, .158, 6.491, .18, .18)), .012, (1, 0, .4), 1, False, 1, 8), ('S', ((.107, .493, 8.411), (.271, .46, 8.313), (.295, .516, 8.133), (.294, .57, 7.733)), .1, -.17),
    # tail
    ('L', ((-1.173, -.2, 5.726, .28, .36), (-1.565, -.018, 5.881, .28, .35), (-2.07, -.202, 6.229, .34, .42), (-2.469, -.515, 6.374, .36, .44)), .05, (.5, 0, 1), 2, False, 1, 8),
    ('L', ((-1.727, -.014, 6.376, .18, .24), (-2.181, -.318, 6.665, .21, .26), (-2.429, -.311, 7.051, .16, .22), (-2.319, -.345, 7.454, .02, .02)), .08, (1, 0, 0), 1.7, False, 1, 8),
    ('L', ((-1.928, -.61, 6.148, .2, .22), (-2.28, -.87, 6.496, .18, .2), (-2.441, -.828, 6.66, .11, .13), (-2.473, -.776, 6.838, .02, .02)), .08, (1, 0, 0), 1.7, False, 1, 8),
    ('L', ((-2.44, -.604, 6.081, .24, .25), (-2.756, -.65, 6.316, .19, .22), (-2.905, -.575, 6.568, .12, .15), (-2.968, -.51, 6.82, .02, .02)), .08, (1, 0, 0), 1.7, False, 1, 8),
    ('L', ((-2.531, -.057, 6.227, .22, .22), (-2.864, -.104, 6.347, .18, .21), (-2.99, -.092, 6.532, .11, .14), (-3.029, -.042, 6.766, .02, .02)), .08, (1, 0, 0), 1.7, False, 1, 8), ('S', ((-2.599, -.685, 6.463), (-2.246, -.822, 6.103), (-1.905, -.514, 5.659)), .18, -.09),
    ('S', ((-2.455, -.706, 6.556), (-2.453, -.804, 6.255), (-2.489, -.747, 5.918)), .12, -.08),
    # hind leg to the west: one long muscle with an arris along it
    ('L', ((-4.238, -1.25, 3.431, .5, .42), (-3.856, -1.111, 3.555, .45, .39), (-3.571, -.993, 3.626, .28, .29)), .03, (.38, .25, .92), 2.3), ('C', (-4.262, -1.25, 3.467), (-.92, -.05, .39), 1.1, .02),
    ('L', ((-3.697, -1.036, 3.592, .3, .31), (-3.403, -.961, 3.716, .28, .31), (-3.141, -.982, 3.828, .36, .37), (-2.873, -1.005, 3.95, .33, .32), (-2.475, -1.037, 4.095, .24, .24), (-2.059, -1.09, 4.227, .175, .2), (-1.673, -1.066, 4.166, .25, .27), (-1.293, -.971, 4.346, .355, .36), (-1.016, -.861, 4.442, .28, .3)), .09, (-.2, 0, 1), 1.6, False, 1, 8),
    ('L', ((-2.988, -.88, 4.069, .2, .24), (-2.766, -.78, 4.444, .21, .24), (-2.547, -.772, 4.689, .33, .35)), .06, (1, 0, 0), 1.9, False, 1, 8), ('L', ((-2.477, -.755, 4.746, .26, .28), (-1.944, -.674, 4.656, .14, .2), (-1.293, -.369, 4.817, .2, .25)), .09, (0, 0, 1), 1.8, False, 1, 8),
    # hind leg to the east
    ('L', ((-4.832, .365, 3.941, .56, .47), (-4.649, .433, 4.016, .5, .43), (-4.267, .414, 4.056, .3, .32)), .03, (.38, .2, .92), 2.3), ('C', (-4.819, .367, 3.94), (-.92, .05, .39), 1.1, .02), ('E', (-3.598, .355, 4.552), (.21, .26, .22), .12),
    ('L', ((-4.412, .432, 4.054, .32, .34), (-3.779, .41, 4.092, .31, .34), (-3.266, .457, 4.258, .34, .37), (-2.771, .721, 4.556, .38, .42), (-2.034, .858, 5.17, .33, .43), (-1.585, .809, 5.847, .36, .45), (-1.104, .521, 5.54, .38, .4)), .09, (0, 0, 1), 1.8, False, 1, 8), ('E', (-2.84, .677, 4.959), (.24, .3, .25), .14),
    ('L', ((-2.809, .596, 4.652, .28, .3), (-2.043, .806, 4.995, .4, .36), (-1.472, .712, 5.235, .45, .4)), .12), ('L', ((-2.487, .882, 4.895, .35, .35), (-2.35, 1.419, 5.036, .1, .1)), .1), ('L', ((-2.759, .64, 4.317, .36, .36), (-2.091, .929, 4.068, .4, .4), (-1.944, 1.417, 3.786, .14, .14)), .1),
    # forelegs
    ('L', ((1.801, -.368, 2.266, .36, .38), (2.24, -.245, 2.162, .32, .35), (2.64, -.166, 1.991, .27, .3), (3.057, -.058, 2.132, .27, .29), (3.229, .087, 1.867, .23, .26), (3.369, .132, 1.614, .24, .27), (3.719, .177, 1.587, .2, .26)), .03, (0, 0, 1), 1.6, False, 1, 8),
    ('L', ((3.568, .223, 1.742, .22, .23), (3.769, .216, 1.615, .27, .27), (3.941, .257, 1.427, .39, .33), (4.02, .275, 1.188, .54, .39), (4.073, .264, 1.004, .59, .43), (4.076, .24, .753, .61, .44)), .09, (1, .05, 0), 2.3, False, .22, 12), ('C', (4.306, .258, 1.261), (.617, 0, .787), .74, .05),
    ('C', (4.054, .259, .959), (-.03, -.06, -1), 1, .02), ('L', ((2.012, -.364, 2.852, .26, .24), (2.479, -.199, 2.695, .2, .16), (3.043, .038, 2.677, .21, .19), (3.413, .064, 2.292, .19, .17), (3.549, .206, 1.795, .18, .16), (3.642, .207, 1.626, .14, .12)), .05, (0, 1, 0), 1.6, False, 1, 8),
    ('L', ((2.146, .681, 3.586, .4, .44), (2.683, .981, 3.598, .3, .33), (3.08, 1.138, 3.861, .3, .32), (3.334, 1.16, 3.576, .24, .27), (3.559, 1.228, 2.959, .27, .29), (3.828, 1.172, 3.154, .21, .25)), .03, (0, 0, 1), 1.6, False, 1, 8),
    ('L', ((2.044, .634, 3.026, .36, .38), (2.559, .962, 3.009, .3, .31), (3.019, 1.154, 3.302, .23, .26)), .03, (0, 0, 1), 1.6, False, 1, 8),
    ('L', ((3.738, 1.161, 3.299, .22, .24), (3.958, 1.332, 3.07, .28, .29), (4.135, 1.519, 2.87, .38, .33), (4.264, 1.615, 2.759, .49, .37), (4.332, 1.641, 2.662, .53, .39), (4.357, 1.632, 2.4, .54, .4)), .09, (.955, .28, 0), 2.3, False, .22, 12), ('C', (4.4, 1.665, 3.034), (.545, .126, .829), .5, .04),
    ('C', (4.331, 1.633, 2.646), (-.03, -.05, -1), 1, .02),
    # neck, breast, mane
    ('L', ((1.379, .061, 4.653, .42, .5), (1.532, -.28, 3.819, .5, .48), (1.598, -.436, 3.279, .44, .45), (1.641, -.428, 2.903, .41, .42), (1.706, -.428, 2.454, .4, .42), (1.527, -.416, 2.126, .3, .36), (1.139, -.742, 1.987, .24, .26), (.965, -1.089, 2.091, .22, .24)), .09, (1, 0, 0), 2, False, 1, 8),
    ('L', ((1.622, -.695, 3.054, .14, .15), (1.728, -.719, 2.758, .25, .19), (1.805, -.693, 2.398, .31, .2), (1.832, -.621, 2.125, .26, .17)), .012, (.9, .42, 0), 2.6, False, 1, 8),
    ('L', ((1.172, -.667, 4.226, .072, .24), (1.328, -.728, 4.28, .12, .28), (1.572, -.743, 4.255, .134, .3), (1.913, -.637, 4.152, .084, .24)), .01, (0, 0, 1), 1.9, False, 1, 8),
    ('L', ((1.16, -.618, 3.964, .108, .24), (1.319, -.678, 4.018, .18, .28), (1.576, -.686, 3.981, .202, .3), (1.945, -.568, 3.857, .126, .24)), .01, (0, 0, 1), 1.9, False, 1, 8),
    ('L', ((1.205, -.705, 3.619, .12, .24), (1.364, -.757, 3.68, .2, .28), (1.626, -.743, 3.645, .224, .3), (2.004, -.587, 3.565, .14, .24)), .01, (0, 0, 1), 1.9, False, 1, 8),
    ('L', ((1.152, -.666, 3.281, .12, .24), (1.303, -.721, 3.361, .2, .28), (1.541, -.716, 3.365, .224, .3), (1.869, -.576, 3.317, .14, .24)), .01, (0, 0, 1), 1.9, False, 1, 8),
    ('L', ((1.727, -.154, 4.442, .16, .2), (2.032, -.421, 4.365, .2, .23), (2.295, -.536, 4.16, .17, .22), (2.475, -.557, 4.129, .12, .16), (2.635, -.494, 4.394, .02, .03)), .012, (0, 0, 1), 1.7, False, 1, 8),
    ('L', ((1.811, -.378, 3.991, .12, .2), (2.121, -.557, 3.99, .13, .2), (2.328, -.594, 3.915, .09, .15), (2.394, -.613, 3.967, .03, .05)), .012, (0, 0, 1), 1.7, False, 1, 8),
    ('L', ((1.826, -.402, 3.708, .15, .2), (2.204, -.537, 3.655, .18, .23), (2.463, -.595, 3.622, .17, .22), (2.652, -.648, 3.71, .12, .16), (2.699, -.612, 3.92, .02, .03)), .012, (0, 0, 1), 1.7, False, 1, 8),
    ('L', ((1.816, -.484, 3.379, .13, .2), (2.154, -.618, 3.414, .14, .2), (2.329, -.641, 3.352, .09, .14), (2.452, -.646, 3.398, .03, .05)), .012, (0, 0, 1), 1.7, False, 1, 8),
    ('L', ((1.746, -.573, 3.036, .15, .2), (2.018, -.763, 3.019, .18, .23), (2.244, -.826, 2.834, .15, .22), (2.569, -.857, 2.946, .12, .15), (2.896, -.775, 3.257, .02, .03)), .012, (0, 0, 1), 1.7, False, 1, 8),
    # head
    ('E', (1.18, -1.406, 2.435), (.33, .38, .32), .08), ('L', ((1.104, -1.711, 2.665, .2, .21), (1.147, -1.988, 2.803, .17, .18), (1.189, -2.249, 2.889, .19, .245), (1.167, -2.551, 3.095, .19, .26)), .08, (-.746, -.368, -.555), 2.2, False, 1, 8),
    ('L', ((1.181, -1.676, 2.722, .09, .05), (1.323, -2.196, 2.987, .08, .045), (1.304, -2.5, 3.189, .07, .05)), .03, (-.746, -.368, -.555), 1.8, False, 1, 8),
    ('L', ((1.078, -1.484, 2.443, .3, .28), (.973, -1.732, 2.458, .2, .24), (.848, -2.035, 2.421, .16, .25), (.706, -2.386, 2.357, .155, .25), (.571, -2.65, 2.38, .12, .18)), .06, (0, 0, 1), 2, False, 1, 8),
    ('L', ((.617, -2.467, 2.316, .12, .19), (.775, -2.097, 2.245, .19, .26), (.953, -1.735, 2.217, .22, .27), (1.078, -1.462, 2.257, .2, .26)), .1, (0, 0, 1), 1.8, False, 1, 8), ('L', ((.932, -1.885, 2.571, .13, .1), (1.053, -2.3, 2.788, .18, .172), (1.021, -2.57, 2.952, .18, .185)), .012, (-.746, -.368, -.555), 2.5, True, 1, 8),
    ('E', (1.226, -2.506, 3.286), (.1, .1, .1), .08), ('E', (1.255, -2.555, 3.346), (.055, .055, .055), .012, None, True), ('E', (1.348, -2.536, 3.09), (.1, .1, .1), .08), ('E', (1.376, -2.586, 3.16), (.055, .055, .055), .012, None, True), ('E', (.891, -1.513, 2.419), (.33, .42, .31), .12),
    ('E', (.954, -1.898, 2.338), (.27, .34, .21), .12), ('L', ((1.082, -1.818, 2.7, .1, .1), (1.072, -1.965, 2.743, .11, .105), (1.122, -2.314, 2.858, .1, .115), (1.093, -2.507, 2.98, .095, .105), (1.088, -2.574, 3.031, .07, .07)), .008, (-.746, -.368, -.555), 2.6, False, 1, 8),
    ('L', ((.969, -1.988, 2.65, .035, .055), (1.019, -2.353, 2.78, .035, .068), (1.005, -2.529, 2.901, .03, .06)), .02, (-.746, -.368, -.555), 2, True, 1, 8), ('L', ((.967, -2.009, 2.81, .034, .026), (.932, -2.025, 2.776, .03, .02)), .006, (.051, -.863, .503), 3, False, .5, 2),
    ('L', ((1.092, -2.063, 2.63, .034, .026), (1.055, -2.078, 2.602, .03, .02)), .006, (.051, -.863, .503), 3, False, .5, 2), ('L', ((.978, -2.103, 2.844, .034, .026), (.941, -2.117, 2.811, .03, .02)), .006, (.051, -.863, .503), 3, False, .5, 2),
    ('L', ((1.101, -2.153, 2.657, .034, .026), (1.062, -2.167, 2.629, .03, .02)), .006, (.051, -.863, .503), 3, False, .5, 2), ('L', ((.996, -2.189, 2.88, .034, .026), (.958, -2.204, 2.849, .03, .02)), .006, (.051, -.863, .503), 3, False, .5, 2),
    ('L', ((1.117, -2.234, 2.69, .034, .026), (1.078, -2.249, 2.662, .03, .02)), .006, (.051, -.863, .503), 3, False, .5, 2), ('L', ((1.001, -2.276, 2.909, .034, .026), (.963, -2.29, 2.879, .03, .02)), .006, (.051, -.863, .503), 3, False, .5, 2),
    ('L', ((1.117, -2.314, 2.719, .034, .026), (1.078, -2.328, 2.691, .03, .02)), .006, (.051, -.863, .503), 3, False, .5, 2), ('L', ((1.01, -2.353, 2.949, .034, .026), (.973, -2.368, 2.92, .03, .02)), .006, (.051, -.863, .503), 3, False, .5, 2),
    ('L', ((1.121, -2.386, 2.761, .034, .026), (1.083, -2.401, 2.733, .03, .02)), .006, (.051, -.863, .503), 3, False, .5, 2), ('L', ((1.007, -2.432, 2.987, .034, .026), (.969, -2.447, 2.957, .03, .02)), .006, (.051, -.863, .503), 3, False, .5, 2),
    ('L', ((1.112, -2.457, 2.803, .034, .026), (1.074, -2.473, 2.776, .03, .02)), .006, (.051, -.863, .503), 3, False, .5, 2), ('L', ((1.009, -2.505, 3.037, .034, .026), (.972, -2.519, 3.007, .03, .02)), .006, (.051, -.863, .503), 3, False, .5, 2),
    ('L', ((1.11, -2.525, 2.859, .034, .026), (1.073, -2.541, 2.832, .03, .02)), .006, (.051, -.863, .503), 3, False, .5, 2), ('L', ((.583, -2.689, 2.412, .05, .06), (.766, -2.533, 2.392, .065, .08), (1.029, -2.313, 2.316, .05, .06)), .012, (0, 0, 1), 2, False, 1, 8),
    ('L', ((.667, -2.625, 2.555, .05, .07), (.873, -2.482, 2.518, .075, .09), (1.044, -2.317, 2.43, .05, .06)), .01, (0, 0, 1), 2, False, 1, 8), ('E', (1.175, -1.906, 2.425), (.21, .13, .13), .012, None, True), ('E', (1.075, -1.439, 2.384), (.21, .18, .17), .05),
    ('L', ((1.052, -1.666, 2.443, .05, .06), (1.073, -1.867, 2.558, .055, .06), (1.233, -1.886, 2.665, .065, .07), (1.408, -1.875, 2.546, .07, .07), (1.503, -1.772, 2.386, .05, .06)), .015, (0, 0, 1), 2, False, 1, 8), ('E', (1.279, -1.809, 2.491), (.088, .088, .088), .008),
    ('L', ((1.335, -1.305, 2.591, .1, .13), (1.507, -1.268, 2.701, .1, .13), (1.65, -1.364, 2.649, .13, .08), (1.862, -1.436, 2.616, .02, .02)), .012, (0, 0, 1), 1.8, False, 1, 8), ('L', ((1.585, -1.368, 2.631, .035, .05), (1.714, -1.417, 2.613, .045, .05), (1.792, -1.416, 2.623, .015, .02)), .008, (0, 0, 1), 2, True),
    ('L', ((1.256, -1.219, 2.274, .08, .1), (1.405, -1.155, 2.284, .13, .13), (1.514, -1.064, 2.306, .05, .06)), .012, (0, 0, 1), 1.8, False, 1, 8), ('L', ((.972, -1.476, 2.02, .09, .1), (1.169, -1.27, 2.041, .16, .15), (1.364, -1.013, 2.107, .13, .14), (1.444, -.9, 2.109, .07, .08)), .012, (0, 0, 1), 1.9, False, 1, 8),
    ('L', ((.556, -1.224, 2.808, .04, .07), (.553, -1.182, 2.586, .08, .12), (.602, -1.241, 2.368, .07, .1)), .03, (1, 0, 0), 1.8, False, 1, 8), ('E', (.841, -1.464, 2.032), (.1, .12, .1), .06),
    ('L', ((.588, -1.217, 2.844, .05, .08), (.607, -1.215, 2.741, .105, .17), (.637, -1.213, 2.627, .06, .09)), .012, (1, -.6, 0), 1.8, False, 1, 8), ('L', ((.605, -1.148, 2.501, .05, .08), (.625, -1.144, 2.395, .105, .17), (.655, -1.139, 2.282, .06, .09)), .012, (1, -.6, 0), 1.8, False, 1, 8),
    ('L', ((.794, -1.104, 2.266, .05, .08), (.813, -1.101, 2.173, .105, .17), (.84, -1.1, 2.079, .06, .09)), .012, (1, -.6, 0), 1.8, False, 1, 8), ('L', ((.876, -1.118, 2.863, .08, .1), (.936, -1.056, 2.565, .1, .12), (1.124, -1.002, 2.31, .1, .12), (.966, -.996, 2.065, .14, .14)), .03, (0, 0, 1), 2, False, 1, 8),
    ('L', ((.593, -1.098, 2.976, .07, .09), (.711, -1.218, 3.136, .13, .17), (.866, -1.297, 3.09, .08, .11)), .012, (0, -.5, 1), 1.8, False, 1, 8), ('L', ((.527, -.878, 3.473, .062, .096), (.755, -.921, 3.31, .131, .176), (1.057, -.985, 3.075, .119, .176), (1.279, -1.051, 2.888, .062, .128)), .01, (1, 0, 0), 1.6, False, 1, 8),
    ('L', ((.719, -1.006, 3.62, .037, .096), (.743, -.913, 3.498, .125, .176), (.842, -.866, 3.348, .112, .176)), .01, (1, 0, 0), 1.6, False, 1, 8), ('L', ((1.116, -1.009, 3.563, .037, .096), (1.061, -.931, 3.414, .125, .176), (1.069, -.88, 3.2, .112, .176)), .01, (1, 0, 0), 1.6, False, 1, 8),
    ('L', ((1.369, -1.116, 3.188, .037, .096), (1.398, -.984, 3.101, .125, .176), (1.431, -.903, 2.917, .112, .176)), .01, (1, 0, 0), 1.6, False, 1, 8), ('E', (.944, -1.471, 2.807), (.22, .25, .24), .08), ('E', (.794, -1.626, 2.993), (.1, .1, .085), .012, None, True), ('E', (.821, -1.597, 2.999), (.066, .066, .055), .008),
    ('L', ((1.288, -1.318, 3.116, .09, .08), (1.428, -1.299, 3.261, .08, .05), (1.55, -1.273, 3.369, .02, .02)), .02),
    # second wing, hanging: the cap with its brim, two lappets, the long outer feather, four fingers, knobs at their root
    ('E', (-.757, -1.198, 3.342), (.51, .48, .36), .03), ('T', (-.975, -1.352, 2.985), (.42, .45, .07)), ('L', ((-.598, -1.419, 3.202, .27, .2), (-.58, -1.481, 2.953, .21, .18), (-.605, -1.487, 2.727, .16, .13)), .04, (1, 0, 0), 2, False, 1, 8),
    ('L', ((-.35, -1.25, 3.051, .17, .2), (-.3, -1.25, 2.8, .14, .17), (-.299, -1.219, 2.578, .08, .11)), .04, (1, 0, 0), 2, False, 1, 8),
    ('L', ((-.991, -1.308, 2.975, .27, .33), (-1.223, -1.387, 2.724, .285, .35), (-1.358, -1.381, 2.557, .235, .32), (-1.72, -1.3, 2.021, .255, .335), (-1.97, -1.259, 1.512, .27, .34), (-2.05, -1.298, 1.322, .24, .31)), .02, (1, 0, 1), 2.2, False, 1, 8),
    ('L', ((-.801, -.951, 2.906, .18, .22), (-1.273, -.943, 2.1, .225, .25), (-1.747, -1.007, 1.253, .21, .22)), .012, (1, 0, 1), 1, False, 1, 8), ('L', ((-.702, -.6, 2.917, .18, .22), (-1.124, -.493, 1.897, .225, .25), (-1.507, -.635, 1.257, .21, .22)), .012, (1, 0, 1), 1, False, 1, 8),
    ('L', ((-.573, -.222, 2.972, .18, .22), (-.989, -.131, 2.037, .225, .25), (-1.295, -.136, 1.488, .21, .22)), .012, (1, 0, 1), 1, False, 1, 8), ('L', ((-.457, .098, 3.014, .18, .22), (-.844, .191, 2.48, .225, .25), (-1.14, .116, 1.855, .21, .22)), .012, (1, 0, 1), 1, False, 1, 8),
    ('L', ((-.588, -.516, 3.312, .45, .7), (-.537, -.31, 2.851, .28, .6)), .09, (1, 0, 0)), ('L', ((-.942, -1.121, 2.677, .12, .18), (-1.087, -1.187, 2.46, .2, .24), (-1.198, -1.131, 2.282, .12, .17)), .035, (1, 0, 0), 2, False, 1, 8),
    ('L', ((-.767, -.819, 2.606, .12, .18), (-.897, -.87, 2.374, .2, .24), (-1.01, -.805, 2.184, .12, .17)), .035, (1, 0, 0), 2, False, 1, 8), ('E', (-.558, -.796, 2.762), (.18, .24, .18), .03),
    # the man: trunk and arm are one bent form
    ('L', ((-.246, .234, 1.269, .42, .4), (-.405, .085, 1.612, .35, .38), (-.448, -.088, 2.022, .34, .4), (-.347, -.361, 2.236, .27, .32)), .09, (1, 0, 0), 2.2, False, 1, 8),
    ('L', ((-.525, -.319, 2.104, .27, .28), (-.249, -.668, 2.212, .255, .27), (.082, -.892, 2.097, .205, .23), (.385, -1.015, 1.988, .205, .21), (.622, -1.069, 1.936, .255, .2)), .07, (0, 0, 1), 2.2, False, 1, 8),
    ('L', ((.562, -1.222, 1.817, .235, .17), (.652, -1.216, 1.799, .3, .18), (.741, -1.214, 1.782, .315, .19), (.975, -1.123, 1.775, .27, .16)), .05, (.1, 0, 1), 2.5, False, .5, 8),
    ('L', ((.702, -1.447, 1.834, .012, .05), (.768, -1.416, 1.833, .028, .09), (.896, -1.329, 1.839, .03, .1), (1.017, -1.194, 1.858, .026, .13)), .008, (.1, 0, 1), 2, True, 1, 6),
    ('L', ((.734, -1.434, 1.696, .012, .05), (.8, -1.403, 1.695, .028, .09), (.928, -1.317, 1.7, .03, .1), (1.03, -1.188, 1.72, .026, .13)), .008, (.1, 0, 1), 2, True, 1, 6),
    ('L', ((.757, -1.427, 1.56, .012, .05), (.824, -1.396, 1.558, .028, .09), (.953, -1.311, 1.557, .03, .1), (.975, -1.211, 1.591, .026, .13)), .008, (.1, 0, 1), 2, True, 1, 6), ('L', ((-.144, .131, 1.275, .36, .38), (.165, -.174, 1.169, .3, .32), (.31, -.3, .99, .25, .27)), .07, (0, 0, 1), 2, False, 1, 8),
    ('L', ((.296, -.298, .997, .24, .26), (.329, -.3, .813, .245, .25), (.42, -.26, .655, .185, .21), (.544, -.255, .498, .2, .22), (.659, -.319, .309, .135, .16), (.716, -.377, .177, .16, .19)), .04, (1, 0, 0), 1.7, False, 1, 8), ('L', ((.717, -.371, .217, .14, .18), (.994, -.483, .116, .09, .17)), .06),
    ('E', (.348, .092, .727), (.18, .22, .26), .1), ('E', (1.071, -.615, .085), (.075, .04, .055), .01), ('E', (1.05, -.549, .083), (.075, .04, .055), .01), ('E', (1.028, -.481, .082), (.075, .04, .055), .01), ('E', (1.005, -.412, .081), (.075, .04, .055), .01), ('E', (.982, -.34, .082), (.075, .04, .055), .01),
    ('L', ((-.205, .338, 1.194, .3, .32), (-.352, .394, .962, .27, .28), (-.441, .323, .753, .315, .31), (-.436, .273, .53, .28, .27), (-.451, .242, .289, .25, .26), (-.468, .226, .086, .29, .3)), .06, (1, 0, 0), 2, False, 1, 8),
    ('L', ((.114, .225, 1.765, .18, .2), (.541, .082, 1.618, .17, .2), (1.334, .342, 1.837, .15, .24)), .09),
    # coiled tail
    ('L', ((.871, .319, .937, .321, .24), (.88, .371, .605, .321, .24)), .012, (.985, 0, .174), 2.8, False, .45, 2), ('L', ((.49, .344, 1.045, .244, .2), (.566, .312, 1.163, .244, .2)), .012, (-.94, 0, .342), 2.8, False, .45, 2),
    ('L', ((.613, .29, 1.291, .244, .2), (.783, .27, 1.4, .244, .2)), .012, (-.743, 0, .669), 2.8, False, .45, 2), ('L', ((1.003, .268, 1.421, .218, .2), (1.291, .284, 1.466, .218, .2)), .012, (-.242, 0, .97), 2.8, False, .45, 2),
    ('L', ((1.337, .207, 1.326, .205, .2), (1.384, .176, 1.201, .205, .2)), .012, (.616, 0, .788), 2.8, False, .45, 2), ('L', ((1.406, .207, 1.019, .231, .2), (1.427, .231, .955, .231, .2)), .012, (.985, 0, .174), 2.8, False, .45, 2),
    ('L', ((1.44, .276, .825, .231, .2), (1.441, .289, .775, .231, .2)), .012, (.996, 0, .087), 2.8, False, .45, 2), ('L', ((1.378, .292, .651, .224, .2), (1.343, .281, .594, .224, .2)), .012, (.97, 0, -.242), 2.8, False, .45, 2),
    ('L', ((1.261, .205, .458, .256, .24), (1.134, .146, .319, .256, .24)), .012, (.883, 0, -.469), 2.8, False, .45, 2),
    ('L', ((.689, .346, .774, .12, .14), (.541, .311, 1.055, .12, .14), (.755, .25, 1.304, .12, .14), (1.216, .244, 1.386, .12, .14), (1.354, .186, 1.214, .12, .14), (1.409, .227, .987, .12, .14), (1.433, .3, .802, .12, .14), (1.344, .32, .629, .12, .14), (1.167, .248, .426, .12, .14)), .012, (0, 1, 0), 2, False, 1, 3),
    ('E', (1.421, .356, 1.698), (.1, .1, .066), .012), ('E', (1.439, .37, 1.874), (.1, .1, .066), .012), ('E', (1.444, .341, 2.029), (.1, .1, .066), .012), ('E', (1.438, .295, 2.167), (.1, .1, .066), .012), ('S', ((.774, .152, .638), (1.13, .158, .678), (1.281, .239, .764)), .05, -.05),
    ('S', ((.868, .141, .563), (1.217, .052, .509)), .05, -.03),
    # knots, tendons and hollows of the legs (photographs from the south-west and west)
    ('B', (-1.736, -1.242, 3.987), .3, -.1), ('B', (-2.197, -.915, 4.584), .2, .05), ('S', ((-3.026, -1.313, 3.8), (-2.694, -1.308, 4.063), (-2.31, -1.222, 4.318), (-2.153, -.943, 4.572)), .1, .055), ('S', ((-2.986, -1.165, 3.527), (-2.623, -1.238, 3.786), (-2.318, -1.231, 3.98)), .12, -.07),
    ('S', ((-1.449, -1.344, 4.272), (-1.311, -1.281, 4.204), (-1.291, -1.111, 3.983)), .16, -.06), ('B', (-3.873, -1.269, 3.383), .24, -.05), ('S', ((-3.388, -1.236, 3.801), (-3.087, -1.307, 3.787)), .12, .04), ('S', ((-4.353, -1.338, 3.402), (-4.515, -1.493, 2.889), (-4.898, .087, 3.408)), .1, .035),
    ('B', (-2.497, -1.087, 4.576), .16, -.08), ('S', ((-3.069, -1.358, 3.882), (-2.87, -1.238, 4.231), (-2.643, -1.056, 4.515)), .09, .04), ('S', ((3.077, .854, 3.728), (3.204, .817, 3.845), (3.398, .903, 3.705), (3.701, .961, 3.412)), .12, -.07), ('S', ((2.965, .793, 3.717), (3.154, .825, 3.991), (3.287, .984, 4.075)), .12, .05),
    ('S', ((4.122, 1.179, 2.852), (4.25, 1.268, 2.822), (4.446, 1.483, 2.8)), .1, .045), ('S', ((4.058, 1.093, 3.064), (4.067, 1.09, 2.934), (4.141, 1.253, 2.776)), .1, -.05), ('S', ((2.737, -.174, 2.537), (3.191, -.126, 2.592), (3.47, .04, 2.546), (3.588, .097, 2.171)), .1, .045),
    ('S', ((2.417, .582, 2.768), (3.411, -.12, 2.355), (3.587, -.06, 2.127)), .09, -.05), ('S', ((2.801, -.475, 2.041), (3.212, -.359, 2.176), (3.472, -.028, 2.022), (3.695, .025, 1.794)), .11, .045), ('B', (3.67, -.127, 1.55), .16, -.06), ('S', ((3.784, -.101, 1.199), (4.033, -.035, .786), (4.339, .276, .926)), .1, .04),
    ('S', ((-.237, -.975, 2.095), (.17, -1.158, 2.028), (.526, -1.219, 1.922)), .1, .035), ('B', (-.161, -.915, 1.956), .16, -.04), ('S', ((.02, -.434, 1.327), (.249, -.539, 1.19), (.393, -.544, .968), (.649, .152, .711)), .1, .045), ('S', ((0, -.487, 1.029), (.19, -.516, .775), (.427, -.454, .534)), .1, -.05),
    ('S', ((-1.289, -.928, 5.19), (-1.014, -1.004, 5.117), (-.72, -.896, 5.076), (-.508, -.496, 5.022)), .17, .05), ('S', ((-.313, -.67, 5.349), (.11, -.668, 5.256), (.422, -.638, 5.138)), .17, .045), ('B', (3.56, -.149, 1.652), .17, .05), ('B', (3.309, -.131, 2.507), .16, .045), ('B', (-3.072, -1.329, 4.086), .13, .05),
    ('B', (3.211, -.195, 1.533), .14, .045), ('S', ((3.782, -.01, 1.702), (3.66, -.133, 1.418), (3.495, -.205, 1.293)), .09, -.05),
    # large planes of the limbs
    ('P', (-3.922, -1.293, 3.135), (.653, -.691, -.31), .42), ('P', (.154, -1.118, 3.258), (-.1, -.978, -.183), .42), ('P', (3.702, -.161, 1.026), (-.255, -.957, -.138), .34),]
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
        if o == "C" and a[1][2] < .5: n = unit(a[1]); w, X = G.win(A(a[0]), A(a[0]), a[2]); e = sum((X[i] - np.float32(a[0][i])) * np.float32(n[i]) for i in range(3)); G.f[w] = np.where(e < .3, np.maximum(G.f[w], e + .012), G.f[w])
    G.f = redist(G.f, G.h); hewn(G); return G
def hewn(G):
    """the skin as the tool left it: shallow facets of a hand's breadth and less, irregular in size, with small pits between them"""
    i = np.nonzero(np.abs(G.f) < .06); p = np.stack([G.lo[c] + G.h * i[c] for c in range(3)], 1); p = p + .05 * np.stack([vnoise(p, 5., 51 + c) - .5 for c in range(3)], 1); a, b = vnoise(p, 9., 61), vnoise(p, (13., 13., 9.), 67); k = np.clip((vnoise(p, 2.1, 71) - .25) * 2.2, .25, 1)
    G.f[i] += (.5 * k * (.010 * np.abs(a - .5) - .0025 + .005 * np.abs(b - .5) - .001 + .012 * np.clip(vnoise(p, 17., 73) - .74, 0, 1))).astype(np.float32)
def skin(P):
    """true relief of the metal in metres: tool marks, pits of 3 to 8 mm, a coarse grain"""
    q = P + .03 * np.stack([vnoise(P, 11., 81 + c) - .5 for c in range(3)], 1); k = .45 + .9 * np.clip((vnoise(P, 3., 71) - .3) * 2, 0, 1); a, b = vnoise(q, (15., 15., 11.), 83), vnoise(q, 24., 87)
    return .4 * k * (-.014 * np.abs(a - .5) + .003 - .009 * np.clip(b - .60, 0, 1) / .4 - .004 * np.abs(vnoise(P, 38., 91) - .5))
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
def belle_bronze(P, N, A):
    """grey-black to purple-brown metal; verdigris in patches a metre wide, in runs, and all over the hanging wing (2017 to 2019)"""
    c = belle_colour(P, N, A) * V(.655, .615, .635); n = fbm(P, 1.0, 3, 33) + .20 * (fbm(P, (6, 6, .8), 2, 9) - .5)
    fan = np.clip(1 - np.maximum(np.abs(P[:, 0] + 1.60) / .95, np.abs(P[:, 2] - 2.0) / 1.10) ** 4, 0, 1) * (P[:, 1] < .5)
    return mix(c, c * V(.80, 1.12, 1.03), np.clip((n - .50) * 4, 0, .45) + fan * .55)
def bellerophon(shot=None):
    reset(); GRIDS.clear(); MARK.clear(); G = belle_volume(); GRIDS.append(G); m = mark("BRONZE", 1, painted(belle_bronze))          # between what fits the sunny photograph from the street corner (.55) and the cloudy one from the plaza (.75)
    def near(P): return np.max([np.clip((1.3 - np.sqrt((((P - A(c)) / A(r)) ** 2).sum(1))) * 1.6, 0, 1) for c, r in (((.95, -1.95, 2.55), (.75, 1.05, .8)), ((.75, -1.15, 1.85), (.5, .4, .4)), ((-1.35, -1.0, 2.3), (1., .75, 1.2)), ((.7, -.2, .5), (.8, .5, .7)), ((4.0, .2, 1.2), (.7, .6, .5)))], axis=0)          # head, fist, hanging wing, legs and coil, near hoof
    def fine(P): N = G.normal(P, .05); return np.where(N[:, 1] < .45, .126 - .046 * near(P), .46)
    L = G.mesh("bel", m, [55000], weight=lambda P: near(P) * .15)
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
    # trunk: massive, sunk forward and turned to his left thigh, the back one great arch
    torso(G, pel, che, nec, shL, shR, hipL, hipR, (.12, -.80, -.60), 1.35); G.tube([(-.07, .255, .97), (-.075, .285, 1.14), (-.07, .215, 1.36), (-.050, .085, 1.51), (-.030, -.03, 1.595), (-.020, -.14, 1.650), (-.010, -.26, 1.705), (-.008, -.36, 1.715)], [.140, .130, .134, .134, .128, .116, .100, .080], .10, flat=((1, -.45, 0), 1.25), sp=3); G.ell((-.03, .06, 1.17), (.185, .150, .17), .08); G.ell((-.15, .06, 1.11), (.10, .13, .13), .06)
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
    G.f = redist(G.f, G.h); G.f = G.f + (gsmooth(np.clip(G.f, -.1, .1), .007 / G.h) - G.f) * (np.abs(G.f) < .06); G.f = redist(G.f, G.h)
    for s_, k_, m_ in ((.045, .70, .014), (.020, .70, .007)): f = np.clip(G.f, -.12, .12); G.f = np.where(np.abs(G.f) < .06, G.f + np.clip((f - gsmooth(f, s_ / G.h)) * k_, -m_, m_), G.f); G.f = redist(G.f, G.h)          # the modelling deepened: ribs, blades and sinews stand out as in the film, hollows lie deeper
    B_ = [(shL, elL), (elL, wrL), (shR, elR), (elR, wrR), (hipL, knL), (knL, anL), (hipR, knR), (knR, anR), (V(.05, .33, 1.00), V(.16, .06, 1.50)), (V(-.10, .33, 1.00), V(-.22, .02, 1.45)), (V(.10, .05, 1.02), V(.17, -.10, 1.36)), (V(-.16, .05, 1.02), V(-.22, -.14, 1.32))]          # sinews and strings of muscle run along the limbs and fan out over the back
    def strung(P):
        D = np.stack([np.linalg.norm(P - a - np.clip(((P - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)[:, None] * (b - a), axis=1) for a, b in B_], 1); w = np.exp(-(D - D.min(1, keepdims=True)) / .025); d = w @ A([unit(b - a) for a, b in B_]); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-6
        s1 = streaks(P + .02 * np.stack([vnoise(P, 7, 91), vnoise(P, 7, 92), vnoise(P, 7, 93)], 1), d, 14, .085, 5); s2 = streaks(P, d, 34, .050, 8); return (.027 * (smooth01(s1) - .5) + .009 * (s2 - .5)) * smooth01((P[:, 2] - .30) / .2)
    press(G, strung, .035); G.f = redist(G.f, G.h)
    G.rough(.0016, 11, 3); press(G, lambda P: (fbm(P, 21, 2, 47) - .5) * .009, .03); G.f = redist(G.f, G.h)          # Rodin's skin is never smooth: thumbed lumps all over
    SOFT[0] = 1.; G.tube([(-.02, -.04, 1.60), (-.015, -.17, 1.655), (-.010, -.26, 1.70)], [.130, .118, .108], .06, sp=3); [G.tube([(-.02 + s * .15, -.03, 1.60), (-.015 + s * .088, -.14, 1.650), (-.010 + s * .080, -.25, 1.70)], [.045, .052, .045], .035, sp=3) for s in (1, -1)]                                       # bull neck
    return G, (nec, wrR, wrL)
# the rock under him, carved from its outline in six views round the statue (February film, 1036 to 1062 s): height, middle and the way out in 24 directions in mm; origin the middle of the block's top, he faces -y
TROCK = [(0, -24, 104, [532,516,512,544,552,516,496,516,548,516,512,492,504,512,524,524,532,548,524,540,540,488,472,496]),
         (0.05, -25, 110, [532,512,508,536,544,508,492,508,540,508,508,488,500,512,524,520,528,532,512,524,540,488,476,496]),
         (0.1, -25, 112, [512,500,492,524,524,504,488,508,504,476,480,484,496,508,520,516,516,504,488,500,532,484,468,488]),
         (0.16, 22, 165, [440,408,404,416,420,400,408,452,460,432,436,476,496,436,376,352,352,376,440,480,500,452,440,444]),
         (0.23, 49, 203, [352,324,316,324,332,336,344,376,436,412,412,448,416,324,280,264,264,288,340,436,472,428,416,396]),
         (0.31, 59, 244, [288,268,264,272,284,288,292,320,384,384,384,416,336,264,228,216,220,236,280,368,416,412,384,340]),
         (0.4, 71, 267, [252,232,228,228,236,248,256,280,336,368,372,380,264,212,188,180,184,204,244,332,384,384,352,292]),
         (0.5, 60, 252, [216,200,200,212,228,232,240,264,316,360,360,332,228,184,164,156,160,180,216,304,372,376,332,252]),
         (0.6, 54, 218, [236,220,220,232,256,256,256,280,336,364,368,340,244,200,180,176,184,204,252,360,392,356,324,276]),
         (0.68, 41, 198, [260,240,240,256,272,276,280,308,364,360,360,368,272,224,200,196,204,228,280,396,392,356,320,296]),
         (0.74, 27, 178, [276,252,248,248,268,296,304,332,376,356,356,356,284,236,212,208,216,244,300,416,388,352,320,296]),
         (0.78, 3, 162, [236,228,236,244,264,292,308,348,352,332,336,336,276,228,208,200,208,236,292,400,396,352,304,260]),
         (0.81, -76, 171, [160,160,168,188,232,256,284,296,264,248,248,224,204,188,176,172,180,204,248,336,316,256,204,176]),
         (0.83, -105, 181, [136,132,140,160,204,232,264,256,224,212,196,168,156,156,160,164,172,192,236,304,252,204,172,148])]
def thinker_stone(h=.0085):
    """nearly plumb block with a flat, tilted top, folds at its foot that run out over the plinth"""
    G = Vol((-.64, -.64, -.03), (.64, .72, .92), h); n = G.f.shape; x, y, z = (G.lo[a] + G.h * np.arange(n[a]) for a in range(3)); zz = A([r[0] for r in TROCK]); cx = np.interp(z, zz, [r[1] / 1000 for r in TROCK]); cy = np.interp(z, zz, [r[2] / 1000 for r in TROCK]); RR = A([r[3] for r in TROCK], float) / 1000; RR = np.concatenate([RR, RR[:, :1]], 1)
    for k in range(n[2]):
        X, Y = np.meshgrid(x - cx[k], y - cy[k], indexing="ij"); a = (np.arctan2(Y, X) / (PI / 12)) % 24; i = np.minimum(a.astype(int), 23); t = a - i; row = A([np.interp(z[k], zz, RR[:, j]) for j in range(25)]); r = row[i] * (1 - t) + row[i + 1] * t; G.f[:, :, k] = np.maximum.reduce([(np.hypot(X, Y) - r) * .86, np.full(X.shape, z[k] - .845), np.abs(X + cx[k]) - .515, np.abs(Y + cy[k]) - .525])
    G.f = redist(G.f, G.h)
    G.tube([(.115, -.06, .20), (.03, -.22, .125), (-.055, -.37, .055)], [.095, .10, .085], .05); G.tube([(-.27, -.12, .19), (-.27, -.25, .10), (-.25, -.385, .025)], [.09, .095, .08], .05); G.ell((-.12, -.26, .02), (.30, .22, .10), .05)          # the clay he sets his feet on; under snow in the film
    G.f = redist(G.f, G.h); G.box((-.075, -.06, .36), (.135, .165, .37), .07, .06)          # it reaches forward to his calves (1040, 1054)
    G.f = redist(G.f, G.h); G.f = gsmooth(G.f, .012 / G.h); G.f = redist(G.f, G.h); G.rough(.006, 6, 3); G.f = redist(G.f, G.h); G.box((0, 0, -.06), (2, 2, .06), 0, .004, cut=True); return G
def thinker_hands(h=.0048):
    from figurelib import hand
    wrR, wrL = V(*TH["wrR"]), V(*TH["wrL"]); M1 = Vol(wrR - .27, wrR + .27, h); hand(M1, wrR + V(0, .012, .022), (.02, .90, -.40), (-.10, -.40, -.90), .345, (.62, .70, .80, .90), .02, (.15, .5), -1, wrist=.118, fat=1.40)          # bent sharply at the wrist: his mouth rests on the back of it, the fingers hang towards the breast (1054, 1062)
    M2 = Vol(wrL - .28, wrL + .28, h); hand(M2, wrL, (-.62, -.40, -.68), (-.28, .62, -.45), .305, (.25, .32, .38, .48), .06, (.3, .25), 1, wrist=.115, fat=1.18); return M1, M2
def thinker_head(h=.0040):
    from figurelib import head
    hd = V(-.005, -.408, 1.444); Rh = rot((0, 0, 1), 7) @ rot((0, 1, 0), 3) @ rot((1, 0, 0), 36); k = .380; H = Vol(hd + V(-.27, -.46, -.18), hd + V(.27, .42, .50), h); head(H, Rh, hd, k, fem=0, age=1., eyes=1, es=.95, bl=.045, deep=.025, neck=False, jaw=1.08); H.local(Rh, hd, k)
    for s in (1, -1): H.tube([(s * .02, -.350, .565), (s * .10, -.366, .575), (s * .19, -.314, .560), (s * .245, -.21, .52)], [.022, .034, .031, .016], .02, sp=3); H.tube([(s * .035, -.350, .635), (s * .12, -.335, .650), (s * .20, -.27, .635)], [.008, .013, .008], .02, sp=3)                          # knotted brow
    H.ell((0, .085, .705), (.330, .415, .322), .03); H.ell((0, .30, .50), (.285, .235, .34), .08); H.tube([(.30, -.03, .66), (.255, -.18, .70), (.15, -.300, .735), (0, -.345, .745), (-.15, -.300, .735), (-.255, -.18, .70), (-.30, -.03, .66)], .045, .03, sp=3)          # a heavy cap of tousled hair, down over the nape
    rs = np.random.RandomState(7)
    for i in range(150):
        a = rs.uniform(-PI, PI); e = rs.uniform(-.75, 1.45); d = V(math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)); p = V(0, .10, .68) + d * V(.335, .420, .330 if e > 0 else .46)
        if p[1] < .16 and p[2] < .74 - .30 * max(0, p[1] + .10): continue
        w = rs.normal(0, .5, 3); f = V(d[0] * .3, 0, 0) + (V(0, -1, .1) if p[1] < .0 else V(0, .4, -1)) + w; f -= d * (f @ d); f = unit(f); b = np.cross(d, f) * rs.uniform(-.05, .05); q = rs.uniform(.8, 1.3); H.tube([p - f * .095 * q - d * .012, p - f * .03 + b + d * .014, p + f * .05 * q + b + d * .012, p + f * .115 * q - d * .010], [.016 * q, .036 * q, .032 * q, .010], .012, sp=3)
    for s in (1, -1): [H.tube([(s * x, y, z), (s * (x + .02), y - .03, z - .06), (s * (x + .01), y - .02, z - .13)], [.034, .032, .012], .015, sp=3) for x, y, z in ((.07, -.335, .74), (.165, -.285, .74), (.245, -.18, .71), (.295, -.06, .68))]          # locks over the forehead and the temples
    H.tube([(0, .16, .32), (0, .29, .12), (0, .42, -.02)], [.235, .235, .245], .06); H.world(); return H, hd
def thinker(shot=None):
    """heroic seated nude, 1.86 m with its rock (Musee Rodin gives 1.89 x .98 x 1.40 for the large model), on a plain granite block"""
    from figurelib import hand
    reset(); GRIDS.clear(); MARK.clear(); G, (nec, wrR, wrL) = thinker_volume(.0075); H, hd = thinker_head(); a = mark("BRONZE", 1, painted(lambda P, N, A: thinker_colour(P, N, A) * V(.58, .66, .66))); o = [[], [], []]
    M1, M2 = thinker_hands()
    K = mark("BRONZE", 2, painted(lambda P, N, A: np.zeros((len(P), 3)) + V(0, .5, .5))); Q = thinker_stone(.0080)          # its paint is the sign by which thinker_rock.py knows the rock
    [o[i].append(m) for i, m in enumerate(Q.mesh("rock", K, [9000, 2600, 700]))]
    for g, n, q, w in ((G, "body", [46000, 7500, 1400], None), (H, "head", [6500, 1500, 300], lambda p: .2 + .4 * (p[:, 1] < hd[1] + .10)), (M1, "hr", [2600, 600, 120], None), (M2, "hl", [2600, 600, 120], None)):
        g.rough(.0016, 40, 5); g.f = redist(g.f, g.h); [o[i].append(m) for i, m in enumerate(g.mesh(n, a, q, weight=w) if w else g.mesh(n, a, q))]
    import mathutils; [m.data.transform(mathutils.Matrix.Translation((0, 0, THZ))) for l in o for m in l]; GRIDS.append(H); GRIDS.append(G)
    for g in GRIDS: g.lo = g.lo + V(0, 0, THZ)
    st = mat("GRANITE", (160, 158, 144))                # coarse pale grey granite, stained; darker than the wall behind it in the film (928 s)
    for i in range(3): b = Build(); b.mat(st).rect([(.215, -.55), (.215, -.040), (.205, -.030), (.115, .012), (.115, .042), (.100, .050), (.100, .080), (.080, .090), (.066, .112), (.040, .132), (.030, .150), (.026, .30), (.004, 1.297), (-.001, 1.300), (-.001, 1.304), (.003, 1.307), (.001, 1.378), (-.011, 1.39)][:: 1 if i < 2 else 17], .555, .565, (0, 0, 0)); o[i].append(b.obj("block", 40))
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
def modelled(P, N, seed=0):
    """what thumb and tool left in the clay: flat dabs and short strokes, never quite smooth"""
    return .0042 * (np.abs(2 * fbm(P, (13, 13, 9), 2, 3 + seed) - 1) - .22) + .0030 * (np.abs(2 * fbm(P + V(.3, .1, .5) * P[:, 2:3], (34, 34, 22), 2, 9 + seed) - 1) - .22)
def pulled(P, who='jefferson'):
    """folds where the cloth is drawn: fine slanting ones on the thighs, strongest below the seat and round the knee, long upright ones in the greatcoat, rings of them in the crook of the sleeves"""
    ridge = lambda q, sd: 1 - np.abs(2 * fbm(q, (1, 1, 1), 2, sd) - 1); up = lambda r, a: np.clip((r - a) / (1 - a), 0, 1) ** 1.4; x, y, z = P.T
    if who == 'hamilton':
        arm = np.clip((np.abs(x) - .275) / .03, 0, 1) * np.interp(z, [1.25, 1.33, 1.93, 2.02], [0, 1, .8, 0]); q = np.stack([x * 5, y * 6, (z - np.abs(x) * .6) * 20], 1); a = arm * .014 * (up(ridge(q, 41), .66) - .1); q = np.stack([x * 4, y * 4, (z + .15 * x) * 15], 1); f = np.clip((-y - .10) / .05, 0, 1) * (1 - arm)
        q = np.stack([x * 3, y * 3, (z + .25 * x) * 9], 1); a = a + f * np.interp(z, [.86, .95, 1.9, 2.05], [0, 1, .8, 0]) * .0075 * up(ridge(q, 52), .60); q = np.stack([x * 6, y * 6, (z + .5 * np.abs(x)) * 17], 1); return a + .006 * np.interp(z, [.66, .72, .82, .95], [0, .9, .9, 0]) * up(ridge(q, 21), .74)
    s = np.where(x < .06, 1., -1.); q = np.stack([x * 6, y * 6, (z + s * .75 * x + .35 * y) * 17], 1); a = .0070 * np.interp(z, [.66, .72, .82, .95, 1.15, 1.34, 1.42], [0, .9, .9, .20, .30, .9, 0]) * (x < .30) * up(ridge(q, 21), .74)
    w = np.clip((x - .29) / .03, 0, 1) * np.interp(z, [.36, .46, 1.60, 1.72], [.3, 1, 1, 0]); q = np.stack([(x + .10 * z) * 10, y * 10, z * 1.3], 1); a = a + w * (.013 * (up(ridge(q, 33), .55) - .22) + .003 * up(ridge(q * (2.3, 2.3, 3.), 35), .70))
    c = np.exp(-((z - 1.60) / .11) ** 2) * (y < 0) * np.clip((.30 - np.abs(x - .09)) / .05, 0, 1); q = np.stack([x * 6 + 2, y * 6, (z - .30 * np.abs(x - .08)) * 20], 1); a = a + c * .011 * up(ridge(q, 51), .72)
    w = np.where(x < 0, np.clip((-.165 - x) / .03, 0, 1), np.clip((x - .335) / .03, 0, 1)) * np.interp(z, [1.60, 1.68, 1.95, 2.02], [0, 1, .7, 0]); t = np.where(x < 0, z - .5 * y, z - .5 * y); q = np.stack([x * 5, y * 6, t * 21 + 4 * x], 1); return a + w * .014 * (up(ridge(q, 41), .66) - .1)
def gent2(who, fig, colour, base, sc=1., turn=0.):
    """a new figure on the block and stone of statues.py"""
    import statues as st, mathutils
    reset(); GRIDS.clear(); MARK.clear(); parts = []; fig(parts); Q = np.asarray(rot((0, 0, 1), turn)); a = mark("BRONZE", 1, painted(lambda P, N, A: colour(P @ Q, N @ Q, A))); o = [[], [], []]          # the figure is coloured in the frame it was made in
    for g, n, q, w, *part in parts:
        if os.environ.get('ONLY') and n not in os.environ['ONLY'].split(','): continue
        part = part[0] if part else None
        if n in ("coat", "head"): g.f = redist(g.f, g.h); press(g, (lambda P: modelled(P, None) + pulled(P, who)) if n == "coat" else (lambda P: .25 * modelled(P * 1.6, None, 4)), .04); g.f = redist(g.f, g.h)
        g.rough(.0012, 46, 5); [o[i].append(m) for i, m in enumerate(g.coarse(n, a, q[1], part) if q[0] == 'coarse' else g.mesh(n, a, list(q), weight=w, part=part))]; g.lo = g.lo * sc + V(0, 0, base); g.h *= sc; g.f = g.f * np.float32(sc); GRIDS.append(g)
    [m.data.transform(mathutils.Matrix.Translation((0, 0, base)) @ mathutils.Matrix.Rotation(math.radians(turn), 4, 'Z') @ mathutils.Matrix.Scale(sc, 4)) for l in o for m in l]
    S = st.Set(); S.l = [[], [], []]; g = mat("LIMESTONE", (246, 240, 230)); MARK[(246, 240, 230)] = lambda P, N, A: stained(P, N, A); br = mark("BRONZE", 1, painted(colour)); S.poly(st.block([(.02, 0), (.02, .035), (.005, .04), (.005, .07), (-.01, .075), (-.01, .105)], .40, .40, br)); S.up(1.50); st.pier(S, g, who.upper())
    [o[i].extend(l) for i, l in enumerate(S.l)]; ship2(who, o, (20, 60, 1e9), stone=.5); return o[0]
def jefferson(shot=None):
    import gents2; return gent2("jefferson", gents2.jefferson2, weathered((21, 20, 20), (29, 27, 26), (50, 49, 47), (26, 21, 18), .55), 1.603)
def hamilton(shot=None):
    import gents2; return gent2("hamilton", gents2.hamilton2, weathered((24, 24, 22), (33, 33, 30), (56, 58, 52), (28, 23, 19), .55), 1.603, .865, 20)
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
