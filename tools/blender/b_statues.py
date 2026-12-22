"""The bronzes the walk passes closely:  blender -b --python tools/blender/b_statues.py -- assets/models [names] [--shot DIR]
Each figure is sculpted in a distance volume (sculptlib.Grid) laid out in metres; proportions were measured on the walking tour (structure from motion over
some hundred frames, then the surface points of tools/blender/relief/*.npz, which hold measured positions only). The colour of the metal is worked out per vertex:
dark where the cast is hollow or sheltered, pale green where rain reaches it, worn bronze on the ridges, streaks down the steep faces."""
import os, sys, struct, zlib; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sculptlib import *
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
def ship2(name, lods, dist, ao=.8, collide=False, stone=1., bronze=1., soft=None):
    """like sculptlib.ship, with the colouring functions applied per vertex: f(P, N, A) -> sRGB 0..1; stone: how much of the corner shade stays on masonry, whose big plain faces it would smear over; soft(P) 0..1 takes some of it off elsewhere; bronze: the same for bronze (the colouring still gets all of it)"""
    body = b""; counts = []; rad = 0
    for L in lods:
        P, N, M = mx._gather(L, 1); A = mx._ao(P, N, ao, True); M = M.copy(); A = np.where(np.isin(M[:, 0], [mx.IDS[k] for k in ("LIMESTONE", "GRANITE", "PINKGRANITE", "MARBLE")]), 1 - (1 - A) * stone, A).astype(np.float32); A = A if soft is None else (1 - (1 - A) * (1 - soft(P))).astype(np.float32)
        for k, f in MARK.items():
            g = (M[:, 1:4] == A3(k)).all(1)
            if g.any(): M[g, 1:4] = np.clip(np.round(f(P[g], N[g], A[g]) * 255), 0, 255)
        A = np.where((M[:, 0] == mx.IDS['BRONZE']) | (M[:, 0] == mx.IDS['SASH']), 1 - (1 - A) * bronze, A).astype(np.float32); v, i = mx._pack(P, N, M, A); rad = max(rad, float(np.linalg.norm(P, axis=1).max())); body += struct.pack("<ii", len(v), len(i)) + v.tobytes() + i.astype("<u4").tobytes(); counts.append(len(i) // 3)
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
def lion_head(G):
    """long straight profile, broad square muzzle, wide nose leather, open mouth. H = point between the eyes, the head turned a few degrees to its right"""
    H = V(-.070, -1.19, 2.45); R = rot((0, 0, 1), -6.); T = lambda *p: tuple(R @ V(*p) + H)
    def e(p, r, k=.02, cut=False, rx=0., ry=0., rz=0.): G.ell(T(*p), r, k, R @ rot((0, 0, 1), rz) @ rot((0, 1, 0), ry) @ rot((1, 0, 0), rx), cut)
    def t(P, r, k=.02, cut=False, flat=None, sp=3): G.tube([T(*p) for p in P], r, k, cut, None if flat is None else (R @ V(*flat[0]), flat[1]), sp)
    def bx(p, h, rad, k=.02, cut=False, rx=0.): G.box(T(*p), h, rad, k, R @ rot((1, 0, 0), rx), cut)
    e((0, .10, -.01), (.145, .17, .120), .05); t([(0, .06, .030), (0, -.02, -.004), (0, -.095, -.050), (0, -.168, -.094)], [.066, .058, .052, .046], .035, flat=((1, 0, 0), 1.15))      # skull, straight bridge
    bx((0, -.112, -.140), (.082, .080, .050), .040, .035, rx=28)                                                        # the square of the muzzle
    for s in (-1, 1):
        t([(s * .030, -.045, .020), (s * .080, -.040, .036), (s * .135, .015, .020), (s * .150, .07, -.01)], [.016, .021, .020, .014], .03)                  # brow
        e((s * .125, .07, -.10), (.055, .10, .09), .05); e((s * .046, -.150, -.182), (.046, .050, .054), .018); e((s * .078, -.095, -.182), (.030, .070, .056), .025)       # cheek bone, whisker pads
        t([(s * .012, -.196, -.212), (s * .056, -.172, -.234), (s * .092, -.10, -.236), (s * .108, -.02, -.258), (s * .112, .03, -.300)], [.012, .016, .015, .011, .007], .018)       # upper lip hanging over the corner of the mouth
        t([(s * .078, -.15, -.080), (s * .100, -.08, -.095), (s * .120, .0, -.145), (s * .124, .05, -.22)], [.002, .007, .010, .008], .035)                    # fold from the nose down the cheek
        t([(s * .096, -.09, -.120), (s * .114, -.02, -.165)], [.006, .006], .03, True)
    bx((0, -.190, -.116), (.074, .020, .026), .016, .010, rx=-14); t([(-.070, -.180, -.100), (-.036, -.200, -.092), (0, -.206, -.090), (.036, -.200, -.092), (.070, -.180, -.100)], [.012, .014, .014, .014, .012], .008); t([(0, -.212, -.122), (0, -.212, -.160), (0, -.204, -.200)], [.016, .012, .008], .006)     # nose leather and the column under it
    for s in (-1, 1): t([(s * .022, -.224, -.136), (s * .044, -.214, -.126), (s * .066, -.192, -.114), (s * .084, -.164, -.108)], [.0095, .0175, .014, .005], .005, True); t([(s * .010, -.214, -.170), (s * .034, -.206, -.196), (s * .070, -.170, -.210)], [.003, .004, .003], .008, True)      # nostrils, slit of the lip
    t([(-.070, .02, -.345), (-.060, -.070, -.352), (0, -.110, -.360), (.060, -.070, -.352), (.070, .02, -.345)], [.030, .031, .034, .031, .030], .03); e((0, -.070, -.382), (.056, .052, .032), .03); e((0, .02, -.38), (.085, .10, .05), .05)      # lower jaw, chin
    e((0, -.055, -.296), (.090, .125, .044), .010, True, rx=5); e((0, -.15, -.288), (.076, .09, .036), .012, True); e((0, .04, -.29), (.10, .08, .030), .012, True)        # the open mouth
    t([(-.092, .015, -.300), (-.074, -.060, -.322), (-.036, -.108, -.326), (0, -.120, -.322), (.036, -.108, -.326), (.074, -.060, -.322), (.092, .015, -.300)], [.011, .013, .013, .014, .013, .013, .011], .007)                 # lower lip, a rolled rim
    t([(-.066, -.075, -.350), (0, -.128, -.352), (.066, -.075, -.350)], [.006, .008, .006], .012, True); e((0, -.050, -.330), (.045, .085, .018), .01, rx=8)
    for s in (-1, 1):
        t([(s * .046, -.158, -.226), (s * .048, -.162, -.254), (s * .045, -.154, -.282)], [.013, .010, .003], .005, sp=0); t([(s * .040, -.104, -.328), (s * .042, -.110, -.304), (s * .041, -.103, -.282)], [.011, .008, .003], .005, sp=0)      # canines
        e((s * .112, -.024, -.010), (.038, .044, .024), .010, True, ry=s * 12, rz=-s * 28); e((s * .104, .003, -.008), (.0245, .0245, .021), .003)                     # eyes, deep under the brow
        t([(s * .070, -.040, -.018), (s * .098, -.036, .009), (s * .126, -.012, .008), (s * .148, .022, -.012)], [.005, .008, .008, .005], .005); t([(s * .070, -.040, -.020), (s * .100, -.030, -.030), (s * .130, -.004, -.026), (s * .148, .022, -.014)], [.004, .0065, .0065, .004], .005); t([(s * .076, -.040, -.050), (s * .115, -.018, -.056), (s * .146, .018, -.040)], [.003, .006, .003], .014, True)
    for i in range(5):
        x = .012 * (i - 2); t([(x, -.184, -.220), (x * 1.1, -.180, -.237)], [.006, .005], .003, sp=0)                             # incisors
def lion_ears(G, B, rs):
    """leaf-shaped ears laid out sideways, hollow side forward, hair in the shell"""
    for s, c in ((1, (.235, -.80, 2.630)), (-1, (-.365, -.775, 2.630))):
        f = lambda a, d, u: V(c[0] + s * a, c[1] + d, c[2] + u); sp_ = lambda P, r, k, cut=False: G.tube([f(*p) for p in P], r, k, cut, sp=4)
        sp_([(-.03, .0, -.02), (.03, .012, .0), (.085, .035, .012), (.128, .062, .006)], [.055, .058, .046, .016], .02); sp_([(.0, -.052, -.006), (.045, -.040, .004), (.095, .0, .010), (.118, .030, .006)], [.030, .040, .026, .008], .008, True)
        for j in range(4): sp_([(-.02, -.030 + .004 * j, -.030 + .016 * j), (.030, -.018, -.022 + .015 * j), (.075, .010, -.012 + .010 * j)], [.010, .008, .003], .003)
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
def lion_volume(h=.0085, seed=4, lo=(-.68, -1.54, 1.19), hi=(.66, 1.50, 3.08)):
    G = Vol(lo, hi, h); G.local(np.eye(3), (0, 0, DZ)); rs = np.random.RandomState(seed)
    for k, b, d in LION:
        if k == "ell": G.ell(d[:3], d[3:], b)
        else: d = A(d); G.tube(d[:, :3], np.maximum(d[:, 3], .01), b, sp=4 if len(d) > 2 else 0)
    G.tube([(-.05, -.93, 2.10), (-.035, -.85, 1.90), (-.02, -.81, 1.77), (-.02, -.80, 1.70)], [.27, .23, .16, .09], .12, sp=3); G.ell((-.04, -.62, 2.12), (.335, .20, .30), .14); [G.tube([(-.05 + s * .27, -.84, 2.34), (-.045 + s * .275, -.82, 2.14), (-.04 + s * .235, -.80, 1.96), (-.03 + s * .17, -.78, 1.82)], [.13, .135, .12, .09], .13, sp=3) for s in (1, -1)]                      # the ruff goes over into the hair of the chest without a crease
    Q = relief_points("lion"); Q = Q[~((Q[:, 1] > .78) & (Q[:, 2] > 1.75))]; face = (np.abs(Q[:, 0] + .08) < .22) & (Q[:, 1] < -1.10) & (Q[:, 2] > 2.0 + DZ); leg = Q[:, 2] < 1.80 + DZ; relief(G, Q[~leg], s=.05, lim=.14, keep=.3); relief(G, Q[Q[:, 2] < 1.95 + DZ], s=.055, lim=.05, keep=2.); fur = Q[:, 1] < -.40; relief(G, Q[~face & fur & ~leg], s=.030, lim=.07, keep=.5); relief(G, Q[~fur & ~leg], s=.040, lim=.05, keep=.8)
    G.world(); zz = G.lo[2] + G.h * np.arange(G.n[2]); q = smooth((2.06 - zz) / .10)[None, None].astype(np.float32); G.f = redist(G.f, G.h); G.f = G.f + (gsmooth(np.clip(G.f, -.1, .1), .017 / G.h) - .003 - G.f) * q * (np.abs(G.f) < .09); G.f = redist(G.f, G.h); p0 = V(-.07, -1.08, 2.36 + DZ)
    def mane(p):
        y, z = p[:, 1], p[:, 2]; r = np.hypot(p[:, 0] + .07, (z - 2.46) / 1.22); f = np.minimum((np.interp(z, *MANE) - y) / .05, 1) * np.where(y < -1.0, np.clip((r - .155) / .05, 0, 1), 1) * np.clip((z - 1.80) / .06, 0, 1); return np.clip(f, 0, 1)
    G.tube([(-.05, -.92, 2.24), (-.04, -.87, 2.05), (-.03, -.86, 1.93), (-.03, -.87, 1.85)], [.25, .21, .15, .07], .10, sp=3)          # hair of the chest hanging before the fore legs
    # bare body first, then the mane drawn in under its locks
    press(G, flank); press(G, sinews)
    man2 = lambda p: np.minimum(mane(p), mane(p + V(0, .06, 0))); press(G, lambda P: -man2(P) * (.046 + .012 * smooth((2.40 - P[:, 2]) / .3)), .07); G.f = redist(G.f, G.h)
    B = Grid(G.lo, G.lo + G.h * (G.n - 1) - 1e-6, G.h); B.f = gsmooth(np.clip(G.f, -.12, .12), .012 / G.h)
    class Surf: normal = staticmethod(lambda p, e: B.normal(p, e)); sample = staticmethod(B.sample)              # flow lines follow the bare body, the locks go into the volume
    def flow(p, N): r = p - p0; r /= np.maximum(np.linalg.norm(r, axis=1, keepdims=True), 1e-6); return r * .80 + V(0, .50, 0) + V(0, 0, -.85) * np.clip(1.15 - np.abs(N[:, 2:3]), .15, 1)
    def seeds(S, c, j): _, i = np.unique(np.floor(S / c).astype(int), axis=0, return_index=True); S = S[i] + rs.uniform(-j, j, (len(i), 3)); return S[np.argsort(-np.linalg.norm(S - p0, axis=1))]
    S0, _ = B.nets(3); S = S0[mane(S0 + V(0, .09, 0)) > .5]; near = lambda a: np.clip((np.interp(a[:, 2], *MANE) - a[:, 1] + .02) / .36, .42, 1); a = seeds(S, .060, .016); print("locks", len(a)); combed(Surf, G, a, flow, rs, .30 * near(a), .034, .010 * near(a), 4, curl=.5); a = seeds(S, .088, .03); combed(Surf, G, a, flow, rs, .36 * near(a), .040, .036 * near(a) ** 2, 5, steps=11, curl=.7, swirl=3)
    # hair round the shoulder and the elbow, a fringe under the belly
    y, z, x = S0[:, 1], S0[:, 2], np.abs(S0[:, 0] + .01); a = S0[(np.abs(y - np.interp(z, [1.85, 2.0, 2.2, 2.32], [-.50, -.475, -.47, -.50])) < .022) & (z > 1.85) & (z < 2.32) & (x > .10)]; a = seeds(a, .062, .028); combed(Surf, G, a, lambda p, N: V(0, .35, -1) + 0 * N, rs, .13 * rs.uniform(.6, 1.7, len(a)), .024, .012 * rs.uniform(.3, 1.6, len(a)), 4, curl=.6, swirl=5)
    a = S0[(x < .11) & (z < 2.05) & (y > -.55) & (y < .22)]; a = seeds(a[B.normal(a, .02)[:, 2] < -.75], .075, .03); combed(Surf, G, a, lambda p, N: V(0, 1, -.2) + 0 * N, rs, .11 * rs.uniform(.6, 1.5, len(a)), .019, .024 * rs.uniform(.3, 1.5, len(a)), 4, curl=.5, swirl=6)
    G.local(np.eye(3), (0, 0, DZ)); lion_head(G); lion_ears(G, B, rs); G.world(); B.f = redist(G.f, G.h); S1, _ = G.nets(2)
    # cheeks: short tufts swept back from the eye and the muzzle; the beard along the jaw
    x = np.abs(S1[:, 0] + .075); z = S1[:, 2] - DZ; y = S1[:, 1]; ck = (y > -1.225) & (y < -1.00) & (x > .108) & (x < .27) & (z > 2.09) & (z < 2.38 + (y + 1.17) * .5); combed(Surf, G, seeds(S1[ck], .044, .008), lambda p, N: V(0, 1, -.65) + V(.25, 0, 0) * np.sign(p[:, :1] + .075) + 0 * N, rs, .17, .022, .009, 4, steps=8, curl=.45, swirl=8)
    jaw = (y > -1.24) & (y < -.98) & (x > .070) & (x < .30) & (z < 2.12) & (z > 1.98); combed(Surf, G, seeds(S1[jaw], .040, .01), lambda p, N: V(0, .35, -1) + V(.30, 0, 0) * np.sign(p[:, :1] + .075) + 0 * N, rs, .17, .024, .020, 4, curl=.5, swirl=9)
    top = (y > -1.14) & (y < -1.02) & (x < .15) & (z > 2.50); combed(Surf, G, seeds(S1[top], .045, .01), lambda p, N: V(0, .5, 1.) + V(.8, 0, 0) * (p[:, :1] + .075) / .15 + 0 * N, rs, .16, .026, .030, 4, swirl=11)       # the forelock
    cr = (y > -1.10) & (y < -.72) & (x < .21) & (z > 2.52); a = seeds(S1[cr], .066, .022); combed(Surf, G, a, lambda p, N: V(0, .55, .55) + V(1.1, 0, 0) * (p[:, :1] + .075) / .25 + 0 * N, rs, .125 * rs.uniform(.7, 1.3, len(a)), .044, .034 * rs.uniform(.3, 1.4, len(a)), 6, curl=.6, swirl=13)       # wild curls of the crown, standing up before and behind the ears
    ch = (y > -1.33) & (y < -1.14) & (x < .09) & (z < 2.06); a = seeds(S1[ch], .036, .01); combed(Surf, G, a, lambda p, N: V(0, .45, -1) + 0 * N, rs, .10 * rs.uniform(.7, 1.4, len(a)), .017, .006, 4, curl=.35, swirl=15)       # tufts under the chin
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
        N = B.normal(P, .03); d = np.where((mane(P) > .3)[:, None], flow(P, N), np.where((P[:, 2] < 1.95)[:, None], V(0, .15, -1) + 0 * N, V(0, .8, -.55) + 0 * N)); hd = (P[:, 1] < -1.0) & (mane(P) < .3); d = np.where(hd[:, None], V(0, 1, .10) + 0 * N, d); d = d - N * (d * N).sum(1, keepdims=True); d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6); return (streaks(P, d, 46., .045, 3) - .5) * np.where(mane(P) > .3, .0100, np.where(hd, .0075, .0070)) + (streaks(P, d, 24., .06, 7) - .5) * np.where(P[:, 2] < 2.0, .017, .008) * (mane(P) < .3) * ~hd
    B.f = gsmooth(np.clip(G.f, -.12, .12), .010 / G.h); press(G, brush, .02); G.f = redist(G.f, G.h); return G
def on_mane(P): return np.clip((np.interp(P[:, 2], *MANE) + .05 - P[:, 1]) / .05, 0, 1) * np.where(P[:, 1] < -1.02, np.clip((np.hypot(P[:, 0] + .07, (P[:, 2] - 2.48) / 1.15) - .13) / .07, 0, 1), 1)
def patina(P, N, A, dark=1., green=0.):
    """weathered bronze: grey-green where rain washes, brown-black in hollows and under ledges, rubbed ridges, streaks down steep faces"""
    up = N[:, 2]; h1 = hollow(P, .014); h2 = hollow(P, .040); n = fbm(P, 5.5, 3); v = fbm(P, (34, 34, 4.5), 2, 5); c = mix(rgb(84, 104, 108), rgb(116, 126, 112), (n - .30) * 2.6); c = mix(c, rgb(120, 116, 80), (fbm(P, 3.2, 3, 9) - .52) * 4.5); c = mix(c, rgb(88, 124, 112), green)
    c = mix(c, rgb(42, 46, 46), np.clip((v - .50) * 5, 0, .8) * (1 - np.abs(up)) * dark); c = mix(c, rgb(134, 142, 128), np.clip(up * 1.2 - .35, 0, .55) * (.5 + v)); c = mix(c, rgb(150, 156, 142), np.clip(-h1 * .7, 0, .4)); c = mix(c, rgb(26, 28, 28), np.clip(h1 * 1.2 + h2 * .8, 0, .85)); c = mix(c, rgb(38, 40, 39), np.clip(-up * 1.1 - .25, 0, .8)); return mix(c, rgb(24, 25, 25), np.clip(1.05 - A * 1.35, 0, .85))
def lift_(c): return np.clip(c, 0, 1) ** .76 * np.array([.665, .735, .685])[None]            # dark olive, more in the shadows than on the first castings: 434 to 446 s
def lion_colour(P, N, A):
    c = patina(P, N, A); m = on_mane(P); up = N[:, 2]; h1 = hollow(P, .012); h2 = hollow(P, .030); k = fbm(P, 9, 3, 3); q = mix(rgb(42, 43, 42), rgb(102, 103, 92), np.clip(-h1 * 1.7 - h2 * .5 + up * .35 + (k - .5) * 1.1 + .22, 0, 1)); q = mix(q, rgb(18, 19, 20), np.clip(h1 * 1.6 + h2 * 1.2, 0, .95)); q = mix(q, rgb(22, 23, 24), np.clip(-up * 1.3 + (1.0 - P[:, 2] + 1.25) * .9 - .15, 0, .85) * (P[:, 1] < -.7)); q = mix(q, rgb(20, 21, 22), np.clip(1.15 - A * 1.6, 0, .85)); c = mix(c, q, m)
    w = fbm(P, (13, 13, 5), 3, 12); w2 = fbm(P, 4.5, 3, 14); st = (1 - np.abs(up)) * np.clip(1 - h1 * 1.2, 0, 1); c = mix(c, rgb(136, 132, 84), np.clip((w - .53) * 6, 0, .44) * st * (1 - .5 * m)); c = mix(c, rgb(84, 128, 116), np.clip((w2 - .52) * 6, 0, .38) * st * (1 - .5 * m))          # it is streaked with pale olive and green
    z = P[:, 2] - DZ; x = np.abs(P[:, 0] + .075); face = (P[:, 1] < -1.0) & (z > 2.02); f = face * (1 - m); g = mix(rgb(112, 124, 112), rgb(118, 118, 94), (k - .40) * 2.4); g = mix(g, rgb(30, 33, 33), np.clip(h1 * 1.5 + h2 * .9 - up * .35 * (up < 0), 0, .9)); g = mix(g, rgb(24, 25, 26), np.clip(1.05 - A * 1.35, 0, .9)); g = mix(g, rgb(58, 60, 58), ((z < 2.20) * .75)); c = mix(c, g, f)
    nose = (P[:, 1] < -1.345) & (z > 2.27) & (z < 2.35) & (x < .07); c = mix(c, rgb(62, 60, 50), nose * .75); mouth = (P[:, 1] < -1.10) & (z > 2.095) & (z < 2.225) & (x < .10) & (A < .62); c = c * (1 + (.24 * smooth((z - 1.72) / .16) * smooth((P[:, 1] + .45) / .12) * smooth((.78 - P[:, 1]) / .12) - .07 * smooth((1.72 - z) / .16)) * (1 - np.clip(up * 1.5 - .3, 0, 1)) * (1 - m))[:, None]; return lift_(mix(c, rgb(16, 17, 18), mouth * .85))
def plinth_colour(P, N, A):
    up = N[:, 2]; n = fbm(P, 4, 3, 2); v = fbm(P, (26, 26, 3), 2, 8); c = mix(rgb(96, 118, 84), rgb(138, 144, 96), (n - .3) * 2.2); c = mix(c, rgb(66, 70, 50), np.clip((v - .52) * 5, 0, .8)); t = mix(rgb(84, 112, 108), rgb(118, 134, 120), (fbm(P, 9, 3, 4) - .3) * 2.2); c = mix(c, t, np.clip(up * 2 - .6, 0, 1)); c = mix(c, rgb(40, 44, 40), np.clip(hollow(P, .012) * 1.4, 0, .7)); return lift_(mix(c, rgb(30, 33, 32), np.clip(1.0 - A * 1.4, 0, .8))) * (1 + .26 * (np.abs(up) < .5))[:, None]
def pedestal(lod):
    """pink-grey granite, half sizes .475 x 1.44, on a low rounded base, under a heavy round-nosed cap; panels a shade darker than their dressed margins"""
    b = Build(); hx, hy, y0 = .475, 1.44, .02; st = mat("PINKGRANITE", (232, 224, 216)); dk = mat("PINKGRANITE", (222, 212, 204)); seg = (9, 5, 3)[lod]
    b.mat(st).rect([(.085, -.35), (.085, .108), (.078, .120), (.062, .126), (0, .128)], hx, hy, (0, y0, 0), top=False); m = .055; z0, z1 = .128, .985            # the paving of the model lies 6.5 cm over the one measured, the step at the foot is kept clear of it
    for c, u, w in (((0, y0 - hy), (1, 0), hx), ((0, y0 + hy), (-1, 0), hx), ((hx, y0), (0, 1), hy), ((-hx, y0), (0, -1), hy)):
        q = lambda a, z: (c[0] + u[0] * a, c[1] + u[1] * a, z); X = [-w, -w + m, w - m, w]; Z = [z0, z0 + .02, z1 - m, z1]
        for i in range(3):
            for j in range(3): b.mat(dk if i == 1 and j == 1 else st); b.ngon([q(X[i], Z[j]), q(X[i + 1], Z[j]), q(X[i + 1], Z[j + 1]), q(X[i], Z[j + 1])])
    a = np.linspace(-PI / 2, PI / 2, seg); b.mat(st).rect([(0, .985), (.012, .990), (.013, 1.022), (.026, 1.034)] + [(.026 + .064 * math.cos(t), 1.105 + .071 * math.sin(t)) for t in a] + [(-.030, 1.190)], hx, hy, (0, y0, 0)); o = [b.obj("ped", 40)]
    # the lettered plaque on the north side is "lion_plaque" in src/area_plates.cpp
    return o
def scholars_lion(shot=None):
    reset(); GRIDS.clear(); MARK.clear(); G = lion_volume(float(os.environ.get("LIONH", ".0066"))); G.f = redist(G.f, G.h); y = G.lo[1] + G.h * np.arange(G.n[1]); n = int((y < -.40).sum()); c = closed(G.f[:, :n], G.h, .0065); x, y, z = np.meshgrid(*[G.lo[a] + G.h * np.arange(G.n[a]) for a in range(3)], indexing="ij", sparse=True); bare = (y[:, :n] < -1.16) & (np.abs(x + .075) < .17) & (z - DZ > 2.0); G.f[:, :n] = np.where(bare, G.f[:, :n], c); GRIDS.append(G)
    F = Vol((-.47, -1.36, 1.17), (.47, 1.44, 1.38), .011); F.box((0, .04, 1.250), (.420, 1.330, .060), .014, 0); F.rough(.0045, 22, 3, lo=(-.47, -1.36, 1.285), hi=(.47, 1.44, 1.38)); F.rough(.0018, 60, 4)
    for x, y, r in ((.198, -.80, .15), (-.21, -.17, .15), (.212, .40, .15), (-.19, 1.02, .15)): F.ell((x, y, 1.300), (r * .9, r * 1.4, .022), .05)
    F.f = redist(F.f, F.h); GRIDS.append(F); a = mark("BRONZE", 1, painted(lion_colour)); p = mark("BRONZE", 2, painted(plinth_colour))
    fur = lambda P: np.minimum(-.50 - P[:, 1], P[:, 2] - 1.93); face = lambda P: np.minimum(np.minimum(-1.10 - P[:, 1], .150 - np.abs(P[:, 0] + .075)), np.minimum(P[:, 2] - DZ - 2.03, 2.54 + DZ - P[:, 2]))      # head and mane: many small folds, the face finer than the hair
    M_ = G.coarse("mane", a, [.0122, .025, .054], part=lambda P: np.minimum(fur(P) + .012, .012 - face(P))); H_ = G.coarse("face", a, [.0084, .017, .040], part=lambda P: face(P) + .006); L = G.mesh("lion", a, [26000, 8000, 1900], part=lambda P: .015 - fur(P)); Q = F.mesh("plinth", p, [4500, 1300, 300]); lods = []
    for i in range(3):
        g = Build(); g.mat(p).rect([(.012, 1.176), (.014, 1.200), (0, 1.206)], .42, 1.33, (0, .04, 0), top=False); lods.append([M_[i], H_[i], L[i], Q[i], g.obj("lip")] + pedestal(i))
    ship2("scholars_lion", lods, (16, 45, 160), collide=False)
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
    c = patina(P, N, A, .8, .25); n = fbm(P, 7, 3, 4); c = mix(c, rgb(58, 62, 62), .30 + .35 * n); up = N[:, 2]; c = mix(c, rgb(92, 122, 110), np.clip(up * .9 - .35 + (n - .5), 0, .45)); return c * .46
def marteleur(shot=None):
    """the hammerman at rest: cap with a broad brim, head bent to his left, left hand on the hip, the right on the long tongs, leather apron to the shins. 1.95 m on a rough tan stone block"""
    reset(); GRIDS.clear(); MARK.clear(); Z0 = 1.36; G = Vol((-.60, -.55, Z0 - .02), (.62, .50, Z0 + 2.06), .0125); G.local(np.eye(3), (0, 0, Z0)); k = .03
    for s, x, y, yaw in ((-1, -.135, .02, -14), (1, .165, -.10, 24)):                                    # boots, trouser legs gathered over them
        R = rot((0, 0, 1), yaw); q = lambda *p: tuple(R @ V(*p) + V(x, y, 0)); G.tube([q(0, .07, .10), q(0, -.02, .115), q(0, -.13, .075), q(0, -.20, .06)], [.062, .066, .058, .048], .03, sp=3); G.box(q(0, -.05, .025), (.055, .165, .022), .02, .02, R); G.tube([q(0, .05, .10), q(0, .045, .24), q(0, .03, .46), (x * .75, .02, 1.0)], [.060, .078, .092, .125], .03, sp=3)
        for z in (.20, .27, .34): G.tube([q(.075 * math.cos(a), .045 + .080 * math.sin(a), z + .02 * math.sin(2 * a + s)) for a in np.linspace(0, 2 * PI, 9)], .014, .02)
    fold = lambda a, t: 1 + (.020 + .050 * (1 - t)) * np.sin(a * 7 + 1.2 + 2.2 * t) * (1 - t * .7) + .018 * (1 - t) * np.sin(a * 13 + t * 5)
    loft(G, [.34, .55, .80, 1.03], [(.055, -.035), (.035, -.02), (.012, .0), (0, .02)], [(.285, .215), (.245, .195), (.205, .165), (.185, .145)], .02, mod=fold)       # leather apron
    loft(G, [.30, .52, .70], [(.05, .10), (.03, .10), (.01, .10)], [(.21, .15), (.18, .13), (.14, .08)], .03, cut=True)                                                  # open behind
    G.tube([(-.165, .02, .34), (-.150, -.18, .36), (-.01, -.245, .345), (.16, -.235, .37), (.33, -.09, .36)], [.012, .018, .016, .018, .012], .02, sp=4)
    loft(G, [1.00, 1.15, 1.32, 1.46, 1.55], [(0, .02), (.005, .025), (.0, .02), (-.005, .03), (0, .04)], [(.175, .140), (.180, .145), (.205, .155), (.215, .135), (.125, .095)], .05); G.tube([(-.215, .04, 1.485), (0, .035, 1.555), (.215, .04, 1.485)], [.078, .085, .078], .05, sp=3)
    for z, r in ((1.03, .024), (1.075, .020)): G.tube([(.190 * math.cos(a) * (1.02 if z < 1.05 else .98), .02 + .150 * math.sin(a), z + .015 * math.sin(a * 3)) for a in np.linspace(0, 2 * PI, 17)], r, .015, sp=2)      # sash
    G.tube([(-.06, -.145, 1.05), (.02, -.175, 1.03), (.09, -.165, .98), (.10, -.16, .88)], [.03, .036, .030, .012], .02, sp=3)
    G.tube([(-.10, -.115, 1.52), (-.02, -.150, 1.40), (.0, -.150, 1.20)], [.012, .010, .008], .02, sp=3)
    for i in range(5): t = i / 4; G.tube([(-.18 + .04 * t, -.06 - .03 * t, 1.42 - .30 * t), (-.02, -.150, 1.36 - .27 * t), (.16 - .02 * t, -.07, 1.44 - .32 * t)], [.004, .010, .004], .035, sp=4)      # shirt creases
    G.tube([(0, .035, 1.52), (.010, .015, 1.64)], [.075, .066], .03); H = V(.018, -.015, 1.735); R = rot((0, 0, 1), 30) @ rot((1, 0, 0), 16); T = lambda *p: tuple(R @ V(*p) + H)          # head bent down and to his left
    G.ell(T(0, .01, .0), (.078, .096, .112), .03, R); G.ell(T(0, -.045, -.055), (.054, .055, .062), .03, R); G.tube([T(0, -.090, .012), T(0, -.112, -.022), T(0, -.094, -.040)], [.012, .016, .012], .012, sp=3); G.tube([T(-.045, -.078, .024), T(0, -.092, .026), T(.045, -.078, .024)], [.010, .012, .010], .015, sp=3); G.tube([T(-.036, -.082, -.058), T(0, -.098, -.052), T(.036, -.082, -.058)], [.008, .013, .008], .012, sp=3); G.ell(T(0, -.070, -.095), (.034, .032, .026), .02, R)
    for s in (-1, 1): G.ell(T(s * .030, -.092, .004), (.016, .014, .011), .008, R, True); G.ell(T(s * .080, .012, -.008), (.014, .024, .034), .012, R)
    G.ell(T(0, .012, .062), (.094, .112, .070), .02, R); G.ell(T(0, -.055, .050), (.118, .125, .016), .015, R); G.tube([T(-.075, .075, .03), T(0, .115, -.02), T(.075, .075, .03)], [.030, .040, .030], .03, sp=3); G.ell(T(0, .10, -.06), (.085, .040, .070), .03, R)            # cap, brim, neck flap
    # right arm hanging, sleeve rolled at the elbow, hand on the tongs
    G.tube([(-.225, .04, 1.480), (-.285, .055, 1.33), (-.320, .055, 1.185)], [.082, .078, .070], .04, sp=3); G.tube([(-.322, .05, 1.215), (-.328, .045, 1.165)], [.079, .076], .015); G.tube([(-.322, .05, 1.18), (-.305, -.03, 1.05), (-.288, -.088, .945)], [.056, .050, .036], .02, sp=3); G.ell((-.283, -.105, .900), (.038, .045, .052), .02)
    for i in range(4): G.tube([(-.300, -.140 + .012 * i, .925 - .021 * i), (-.262, -.152 + .012 * i, .915 - .021 * i), (-.246, -.115 + .010 * i, .905 - .021 * i)], .0115, .008, sp=3)
    G.tube([(-.262, -.105, .985), (-.300, -.135, .62), (-.365, -.175, .12), (-.375, -.180, .03)], [.013, .014, .015, .018], .006, sp=3); G.tube([(-.248, -.112, .985), (-.320, -.175, .55), (-.350, -.215, .10), (-.385, -.215, .03)], [.011, .012, .013, .016], .006, sp=3); G.box((-.385, -.195, .035), (.060, .030, .030), .012, .01, rot((0, 0, 1), 30))
    # left arm akimbo
    G.tube([(.225, .04, 1.480), (.330, .085, 1.36), (.405, .115, 1.225)], [.082, .076, .066], .04, sp=3); G.tube([(.405, .115, 1.235), (.355, .075, 1.140), (.268, .010, 1.070)], [.060, .050, .037], .02, sp=3); G.tube([(.412, .118, 1.250), (.390, .105, 1.200)], [.074, .070], .015); G.ell((.222, -.030, 1.045), (.052, .046, .034), .02, rot((0, 0, 1), 30))
    for i in range(4): G.tube([(.215 - .004 * i, -.055, 1.065 - .018 * i), (.170, -.110 + .006 * i, 1.050 - .020 * i), (.130, -.130 + .010 * i, 1.035 - .020 * i)], [.013, .012, .009], .008, sp=3)
    G.world(); G.rough(.0022, 26, 2); G.f = redist(G.f, G.h); GRIDS.append(G); a = mark("SASH", 1, marteleur_colour); L = G.mesh("man", a, [21000, 5600, 1400]); lods = []
    stone = mark("LIMESTONE", 2, lambda P, N, A: mix(mix(rgb(208, 198, 176), rgb(168, 154, 128), (fbm(P, 4, 4, 1) - .36) * 2.8), rgb(226, 214, 188), np.clip((.24 - P[:, 2]) * 9, 0, 1))); brz = mat("SASH", (46, 48, 46))
    for i in range(3):
        b = Build(); b.mat(stone); n = (14, 5, 1)[i]; b.rect([(.17, -.35), (.17, .085), (.155, .10), (.045, .185), (.04, .20)], .42, .42, top=False)
        if n > 1:                                                                                          # quarry-faced block, tapering
            u = np.linspace(-1, 1, n + 1); z = np.linspace(.20, 1.27, n + 3)
            for f in range(4):
                R = rot((0, 0, 1), 90 * f); g = np.zeros((n + 1, n + 3, 3))
                for ii, a0 in enumerate(u):
                    for j, zz in enumerate(z): h = lerp(.455, .405, (zz - .20) / 1.07); g[ii, j] = R @ V(a0 * h, -h, zz)
                e = 1 - np.maximum(np.abs(u)[:, None], np.abs(np.linspace(-1, 1, n + 3))[None]) ** 8; q = g.reshape(-1, 3); g += (R @ V(0, -1, 0)) * ((fbm(q, 9, 3, 7).reshape(n + 1, n + 3) - .42) * .060 * e)[..., None]; b.grid(g)
            b.ngon([(-.405, -.405, 1.27), (.405, -.405, 1.27), (.405, .405, 1.27), (-.405, .405, 1.27)])
        else: b.rect([(.035, .20), (-.015, 1.27)], .42, .42)
        b.mat(brz).rect([(0, 1.27), (0, 1.355), (-.012, 1.366)], .385, .365, (0, -.02, 0)); lods.append([L[i], b.obj("block", 50)])
    ship2("marteleur", lods, (16, 45, 170), collide=True); return lods[0]
# ---- Henry Moore, Three Way Piece: Points, Revson Plaza ----------------------------------------------------------------------------------------------
# x runs to the right and y away from the walker at 1148 s; outline read off that frame and scaled by the camera's distance: 2.2 m across, 2.1 m high, drum 2.23 x .87 m
def points_colour(P, N, A):
    """bright verdigris on everything the rain reaches, nearly black bronze under the overhangs"""
    up = N[:, 2]; n = fbm(P, 2.2, 4); v = fbm(P, (16, 16, 1.6), 2, 3); t = np.clip((up + .5 * (n - .5) - .02) / .40, 0, 1); g = mix(rgb(78, 128, 122), rgb(104, 156, 146), (n - .3) * 2.2); d = mix(rgb(54, 52, 54), rgb(78, 68, 64), (n - .3) * 2.); d = mix(d, rgb(66, 100, 98), np.clip((v - .56) * 5, 0, .45) * np.clip(up + .8, 0, 1)); return mix(d, g, t)
def points_volume(h=.0145):
    lo, hi = (-1.34, -1.05, .78), (1.36, 1.12, 3.06); G = Vol(lo, hi, h); t = G.tube
    t([(-.22, .20, 2.30), (-.46, .06, 1.62), (-.46, .02, 1.25), (-.40, -.02, .95), (-.39, -.02, .84)], [.40, .38, .33, .18, .10], .10, sp=4); t([(.36, .12, 2.12), (.50, .04, 1.62), (.54, .0, 1.16), (.53, -.02, .84)], [.56, .50, .26, .09], .12, sp=4); t([(.0, .25, 2.05), (-.12, .55, 1.45), (-.22, .72, .84)], [.45, .34, .10], .14, sp=4)
    G.ell((.40, .10, 2.10), (.60, .62, .58), .16); t([(.45, .02, 2.12), (.78, -.02, 2.02), (1.06, -.03, 1.90)], [.44, .33, .085], .16, sp=4); t([(.10, .10, 2.35), (.25, .06, 2.80)], [.36, .10], .16)
    t([(.09, -1.2, .74), (.09, .30, .80)], [.17, .13], .10, cut=True); G.ell((-.52, -.66, 1.88), (.52, .52, .40), .10, None, True); W = Vol(lo, hi, h); W.ell((-.36, -.06, 2.26), (.74, .86, .565), .02); W.tube([(-.30, -.05, 2.30), (.10, .0, 2.40)], [.46, .40], .12); q = -8.8; W.box((-.35, -.10, 1.62), (1.6, 1.6, .565), 0, .02, R=rot((0, 1, 0), q), cut=True)       # the overhanging cap, cut off sharp along its lower edge
    W.tube([(-.30, -1.0, 2.86), (-.02, .0, 2.84), (.05, .9, 2.78)], [.05, .10, .06], .14, cut=True, sp=3); W.blur(1); a, b = G.f, W.f; k = .05; u = np.clip(.5 + .5 * (b - a) / k, 0, 1); G.f = b + (a - b) * u - k * u * (1 - u); G.f = redist(G.f, G.h); return G
def three_way(shot=None):
    reset(); GRIDS.clear(); MARK.clear(); G = points_volume(); GRIDS.append(G); L = G.mesh("pts", mark("VERDIGRIS", 1, points_colour), [9000, 2400, 600]); lods = []; st = mat("LIMESTONE", (206, 202, 192))
    for i in range(3): b = Build(); b.mat(st).lathe([(1.13, 0), (1.13, .02), (1.115, .03), (1.115, .85), (1.10, .87), (0, .87)], (56, 28, 14)[i]); lods.append([L[i], b.obj("drum", 40)])
    ship2("three_way_points", lods, (22, 70, 1e9), collide=True); return lods[0]

# ---- Jacques Lipchitz, Bellerophon Taming Pegasus, over the door of the Law School ----------------------------------------------------------------------
def belle_colour(P, N, A):
    up = N[:, 2]; h1 = hollow(P, .10); n = fbm(P, 1.1, 4); v = fbm(P, (7, 7, .9), 2, 5); c = mix(rgb(62, 70, 76), rgb(92, 102, 104), (n - .32) * 2.4); c = mix(c, rgb(132, 144, 144), np.clip(up * .8 - .1, 0, .7)); c = mix(c, rgb(78, 104, 98), np.clip((v - .54) * 5, 0, .5)); c = mix(c, rgb(32, 36, 42), np.clip(h1 * 1.5, 0, .8)); return .50 * mix(c, rgb(24, 27, 32), np.clip(1.0 - A * 1.4, 0, .85))
def belle_volume(h=.040):
    """read off the frame at 1050 s: one pixel there is .0652 m at the figure; x to the right, y away from the walk, z above the disc"""
    K = .0652; X = lambda x, y, d=0.: ((x - 349) * K, d, (129 - y) * K); G = Vol((-4.75, -2.1, -.12), (5.0, 2.1, 7.2), h)
    def t(P, r, k=.10, sp=4, **q): G.tube([X(*p) for p in P], r, k, sp=sp, **q)
    e = lambda c, r, k=.12, **q: G.ell(X(*c), r, k, **q)
    t([(343, 128, -.45), (345, 116, -.5), (352, 107, -.3)], [.30, .26, .42]); t([(357, 128, -.35), (353, 114, -.45), (358, 104, -.2)], [.30, .25, .42]); t([(365, 126, .25), (367, 112, .2), (366, 98, 0)], [.34, .36, .62]); t([(349, 126, .55), (352, 108, .5), (356, 92, .3)], [.34, .42, .70])                                                                                  # what stands on the disc
    e((357, 86, 0), (.95, 1.10, .95), .25); e((349, 68, .1), (1.45, 1.15, .72), .25); e((342, 57, .0), (1.00, .85, .42), .15); e((359, 58, .1), (.75, .85, .50), .15); t([(330, 62, .1), (345, 57, .1), (364, 60, .1)], [.42, .50, .45], .12)                                                                                                          # the horse's trunk
    t([(334, 57, -.1), (326, 53, -.2), (320, 49, -.3), (312, 47, -.35)], [.42, .40, .42, .25], .10); t([(319, 47, -.3), (317, 39, -.2), (317, 34, -.1)], [.20, .13, .05], .05); t([(322, 47, .1), (321, 39, .15), (322, 36, .2)], [.18, .11, .04], .05); t([(313, 50, -.35), (316, 55, -.4)], [.24, .13], .06)                                    # hoof raised to the left
    t([(340, 70, -.7), (328, 69, -.85), (317, 71, -.95)], [.50, .56, .50], .10); t([(317, 71, -.95), (308, 77, -.9), (300, 79, -.9)], [.46, .33, .36], .06); t([(300, 79, -.9), (292, 80, -.9), (287, 87, -.85), (287, 92, -.8)], [.34, .37, .36, .33], .05); e((301, 78, -.92), (.40, .42, .40), .05)                                              # foreleg like a jointed log
    t([(336, 64, .6), (320, 63, .8), (308, 65, .8), (304, 69, .8)], [.36, .27, .24, .12], .08)
    e((337, 75, -1.05), (.44, .46, .44), .06); t([(342, 80, -1.0), (352, 78, -1.05), (360, 76, -1.0)], [.40, .34, .26], .08); t([(338, 80, -.9), (346, 88, -.9), (352, 94, -.7)], [.42, .55, .50], .10); t([(341, 98, -1.1), (350, 94, -1.3), (359, 95, -1.2), (366, 99, -.8)], [.27, .32, .30, .20], .05); t([(344, 104, -.8), (356, 105, -.8), (366, 104, -.5)], [.22, .30, .26], .08)    # the man and his arms
    for i in range(7): u = i / 6.; t([(326 + 9 * u, 84 + 2 * u, -.9 - .25 * math.sin(PI * u)), (322 + 13 * u, 98 + 1 * u, -1.1 - .3 * math.sin(PI * u)), (315 + 18 * u, 112 - 1.5 * u, -.95 - .2 * math.sin(PI * u))], [.13, .19, .15], .035)                                                                                                                                     # fluted cloth hanging at the left
    t([(320, 108, -.8), (315, 114, -.7), (313, 121, -.6)], [.24, .17, .06], .06); t([(333, 108, -.7), (330, 116, -.6), (326, 121, -.5)], [.20, .13, .05], .06)
    e((358, 82, -1.05), (.30, .42, .62), .06); t([(354, 71, -1.0), (353, 65, -1.0)], [.15, .04], .04); t([(362, 71, -1.0), (364, 65, -1.0)], [.15, .04], .04); t([(358, 88, -1.25), (358, 95, -1.25)], [.24, .19], .06)                                                                                                                                   # the horse's head turned to the front
    for q in ([(350, 52, .1), (345, 44, 0), (343, 36, 0), (347, 32, 0)], [(354, 50, -.2), (351, 40, -.3), (350, 29, -.3), (353, 26, -.3)], [(357, 50, .2), (357, 38, .1), (356, 25, 0), (359, 21, 0)], [(361, 52, -.2), (364, 42, -.25), (361, 30, -.2), (364, 27, -.2)], [(364, 54, .1), (371, 47, .1), (369, 37, .1), (366, 36, .1)], [(352, 47, .5), (355, 37, .5), (352, 31, .5)]): t(q, [.30, .27, .22, .08][:len(q)] if len(q) > 3 else [.30, .26, .08], .06)
    e((357, 44, 0), (.62, .55, .50), .15); t([(367, 40, -.2), (372, 44, -.3), (370, 50, -.2)], [.22, .24, .10], .05)                                                                                                                                                                                                                 # tips of the raised wing
    for d0, F_ in ((-.75, [[(362, 57), (372, 55), (383, 64), (386, 67)], [(364, 64), (374, 61), (386, 69), (389, 73)], [(365, 70), (376, 67), (387, 74), (391, 79)], [(366, 76), (378, 73), (388, 80), (393, 84)], [(368, 82), (380, 79), (392, 84), (399, 90)], [(372, 88), (386, 84), (396, 82), (406, 90), (420, 93)], [(372, 95), (386, 93), (398, 92), (408, 95), (419, 95)], [(394, 98), (402, 103), (411, 107), (420, 110)], [(396, 103), (404, 110), (411, 113), (419, 115)]]), (.55, [[(364, 60), (376, 59), (388, 70)], [(366, 70), (380, 70), (394, 82)], [(370, 80), (386, 80), (402, 92)], [(372, 90), (388, 92), (410, 106)], [(388, 76), (394, 75), (401, 86), (409, 96)]])):   # wings swept to the right in rows of feathers
        for i, q in enumerate(F_): n = len(q); t([(x, y, d0 + .25 * math.sin(i * 1.7) + .30 * k / n) for k, (x, y) in enumerate(q)], [.17, .20, .19, .17, .05][:n - 1] + [.05], .018, flat=((0, 0, 1), 1.12))
    t([(371, 98, .3), (384, 97, .4), (398, 99, .4)], [.34, .30, .22], .08); G.rough(.030, 3.2, 9); G.f = redist(G.f, G.h); return G
def bellerophon(shot=None):
    reset(); GRIDS.clear(); MARK.clear(); G = belle_volume(); GRIDS.append(G); L = G.mesh("bel", mark("SASH", 1, belle_colour), [34000, 9000, 1800]); ship2("bellerophon", [[o] for o in L], (34, 110, 1e9)); return L[0]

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
    G.box((-.02, .17, .42), (.25, .21, .43), .10, .07, R=rot((0, 0, 1), -6)); G.tube([(-.03, .25, .70), (-.02, .37, .45), (.0, .50, .18), (.01, .57, .02)], [.17, .20, .18, .14], .14, flat=((1, -.15, 0), 1.60)); G.ell((.03, .02, .03), (.42, .46, .13), .08); G.ell((.02, .28, .05), (.43, .45, .19), .12); G.box((.03, -.08, .10), (.19, .22, .12), .06, .08); G.ell((-.19, -.27, .05), (.16, .20, .10), .06); G.ell((.07, -.20, .13), (.14, .16, .07), .05)
    rs = np.random.RandomState(11)
    for i in range(16): a = rs.uniform(-.25, 1.25) * PI; x = .32 * math.cos(a); y = .20 + .26 * math.sin(a); G.tube([(x * .75, .17 + (y - .17) * .5, .86), (x * .98, y, rs.uniform(.50, .70)), (x * 1.18 + rs.uniform(-.06, .06), y + .14 * math.sin(a), rs.uniform(.22, .38)), (x * 1.32, y + .24 * math.sin(a), .05)], A([.008, .018, .024, .014]) * rs.uniform(.6, 1.6), .06, sp=4)
    G.f = redist(G.f, G.h); G.rough(.030, 6, 3, hi=(.66, .98, .92), lo=(-.66, -.86, 0)); G.rough(.012, 19, 4, hi=(.66, .98, .92), lo=(-.66, -.86, 0)); G.box((0, 0, -.06), (2, 2, .06), 0, .004, cut=True)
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
    G.f = redist(G.f, G.h); G.f = G.f + (gsmooth(np.clip(G.f, -.1, .1), .007 / G.h) - G.f) * (np.abs(G.f) < .06); G.f = redist(G.f, G.h); G.rough(.0050, 11, 3); G.f = redist(G.f, G.h)          # Rodin's skin is never smooth: thumbed lumps all over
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
    reset(); GRIDS.clear(); MARK.clear(); G, (nec, wrR, wrL) = thinker_volume(.0075); H, hd = thinker_head(); a = mark("BRONZE", 1, thinker_colour); o = [[], [], []]
    M1, M2 = thinker_hands()
    for g, n, q, w in ((G, "body", [27000, 7000, 1500], None), (H, "head", [6500, 1500, 300], lambda p: .2 + .4 * (p[:, 1] < hd[1] + .10)), (M1, "hr", [2600, 600, 120], None), (M2, "hl", [2600, 600, 120], None)):
        g.rough(.0016, 40, 5); g.f = redist(g.f, g.h); [o[i].append(m) for i, m in enumerate(g.mesh(n, a, q, weight=w) if w else g.mesh(n, a, q))]
    import mathutils; [m.data.transform(mathutils.Matrix.Translation((0, 0, THZ))) for l in o for m in l]; GRIDS.append(H); GRIDS.append(G)
    for g in GRIDS: g.lo = g.lo + V(0, 0, THZ)
    st = mat("GRANITE", (240, 222, 206))
    for i in range(3): b = Build(); b.mat(st).rect([(.10, -.3), (.10, .16), (.08, .18), (.0, .19), (0, .60), (0, 1.0), (0, 1.375), (-.015, 1.39)][:: 1 if i < 2 else 7], .60, .84); o[i].append(b.obj("block", 40))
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
    n = fbm(P, 2.6, 4, 2); v = fbm(P, (9, 9, .8), 3, 5); up = N[:, 2]; c = mix(rgb(238, 224, 204), rgb(214, 208, 196), (n - .36) * 3); cap = np.clip((P[:, 2] - 1.38) / .03, 0, 1); c = mix(c, rgb(196, 212, 200), cap * np.clip(.25 + (v - .4) * 3, 0, .8)); c = mix(c, rgb(190, 206, 192), (1 - cap) * np.clip((v - .60) * 5, 0, .5) * (P[:, 2] < 1.3)); c = mix(c, rgb(206, 178, 150), np.clip((fbm(P, 3.7, 3, 8) - .55) * 4, 0, .5) * (P[:, 2] > 1.19) * (P[:, 2] < 1.33)); return mix(c, rgb(150, 138, 122), np.clip((.22 - P[:, 2]) * 3 + (n - .5), 0, .4))
def gentleman_(who, colour):
    import statues as st, sculptlib
    reset(); GRIDS.clear(); MARK.clear(); reg = []
    class Kept(sculptlib.Grid):
        def __init__(s, *a, **q): super().__init__(*a, **q); reg.append(s)
    st.Grid = Kept; S = st.statue_on_block(who); P0 = reg[0].nets(2)[0]; o = [o for o in S.l[0] if o.name.startswith("coat")][0]; dz = min(v.co.z for v in o.data.vertices) - P0[:, 2].min(); print("figure lifted", round(float(dz), 3))
    for g in reg: g.world(); g.f = redist(g.f, g.h); g.lo = g.lo + V(0, 0, dz); GRIDS.append(g)
    MARK[(246, 240, 230)] = lambda P, N, A: stained(P, N, A)
    MARK[st.BLACKENED if who == "jefferson" else st.DARK] = colour; ship2(who, S.l, (26, 80, 1e9), stone=.5); return S.l[0]
def jefferson(shot=None): return gentleman_("jefferson", weathered((44, 47, 50), (60, 70, 74), (122, 156, 160), (50, 36, 30)))
def hamilton(shot=None): return gentleman_("hamilton", weathered((52, 54, 46), (74, 78, 64), (138, 150, 124), (38, 36, 30)))
# ---- George Grey Barnard, The Great God Pan (1899), on the lawn west of Low ------------------------------------------------------------------------
PZ = .82                                           # top of the bronze plinth above the gravel; the knee stands 1.96 m high in the lidar and in the picture
def pan_volume(h=.009):
    """stretched out on a rock on his left side, head to the viewer's right, right knee drawn up, left leg hanging over the end, a reed pipe at his lips"""
    from figurelib import torso, leg, arm, foot, SOFT
    G = Vol((-1.80, -.62, .42), (1.62, .56, 2.06), h); SOFT[0] = .55; J = {k: V(*v) for k, v in dict(pel=(-.15, .02, 1.300), che=(.36, .02, 1.405), nec=(.64, -.02, 1.500), shL=(.80, -.19, 1.265), shR=(.44, .10, 1.605), hipL=(-.22, -.10, 1.245), hipR=(-.24, .12, 1.365), knL=(-1.135, -.17, 1.320), anL=(-1.520, -.12, .800), knR=(-.905, .10, 1.920), anR=(-.735, .17, 1.180), elL=(1.345, -.12, 1.245), wrL=(1.02, .02, 1.480), elR=(-.085, -.11, 1.590), wrR=(.245, -.245, 1.615)).items()}; g = lambda *k: [J[a] for a in k]
    G.tube([(-1.17, .02, .98), (-.90, .04, 1.03), (-.30, .03, .98), (.30, .03, .97), (.90, .02, 1.02), (1.14, .02, 1.02)], [.17, .20, .17, .17, .20, .16], .10, flat=((0, 1, 0), 2.2)); G.box((-.02, .0, .84), (1.30, .42, .06), .05, .05); G.ell((-1.00, .0, 1.12), (.24, .28, .13), .08); G.ell((1.08, .02, 1.08), (.24, .28, .11), .08); G.ell((-.62, .16, 1.05), (.30, .24, .17), .08)
    rs = np.random.RandomState(5)
    for x in np.linspace(-1.13, 1.10, 9): [G.ell((x + rs.uniform(-.06, .06), s * .27, .93), (.24, .15, rs.uniform(.11, .17)), .08, rot((0, 1, 0), rs.uniform(-20, 20))) for s in (1, -1)]
    G.f = redist(G.f, G.h); G.rough(.036, 6, 3); G.f = redist(G.f, G.h); G.rough(.018, 17, 3); G.f = redist(G.f, G.h); G.rough(.008, 44, 3); G.box((0, 0, PZ - .25), (3, 3, .25), 0, .004, cut=True); G.f = redist(G.f, G.h)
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
    hd = V(.690, -.155, 1.520); Rh = rot((0, 1, 0), 9) @ rot((0, 0, 1), -24) @ rot((1, 0, 0), 20); k = .385; H = Vol(V(.22, -.56, .98), V(1.10, .30, 2.10), h); head(H, Rh, hd, k, fem=0, age=1., eyes=1, es=.95, bl=.03, deep=.015, neck=False, ears=False, jaw=1.12); H.local(Rh, hd, k); rs = np.random.RandomState(3)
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
        for i in range(n): a = 2 * PI * (i + rs.uniform(-.2, .2)) / n; d = V(math.sin(a), 0, math.cos(a)); M.tube([d * r0 * .55 + V(0, -.030, 0), d * r0 * .85 + V(0, -.045, 0), d * r0 * 1.12 + V(.016 * math.cos(a), -.022, -.016 * math.sin(a))], [w, w * .95, w * .5], .008, sp=3)
    M.ell((0, -.03, .0), (.072, .050, .078), .02); M.ell((0, -.070, -.024), (.036, .040, .030), .02); M.ell((0, -.098, -.006), (.018, .016, .012), .008); M.tube([(-.028, -.080, -.044), (0, -.096, -.040), (.028, -.080, -.044)], [.006, .012, .006], .006, True)
    for s in (1, -1): M.tube([(s * .012, -.074, .020), (s * .034, -.080, .030), (s * .052, -.062, .024)], [.010, .013, .008], .008); M.ell((s * .029, -.074, .012), (.012, .012, .008), .006, None, True); M.ell((s * .055, -.045, .066), (.018, .014, .022), .01)
    M.f = redist(M.f, M.h); return M
PAN = weathered((30, 42, 38), (46, 68, 58), (92, 128, 108), (28, 28, 24))
def great_pan(shot=None):
    reset(); GRIDS.clear(); MARK.clear(); G = pan_volume(.0088); H = pan_head(); R, L_ = pan_hands(); a = mark("BRONZE", 1, PAN); o = [[], [], []]
    for g, n, q in ((H, "head", [21000, 5000, 900]), (G, "body", [25000, 6500, 1500]), (R, "hr", [2600, 700, 120]), (L_, "hl", [2200, 600, 120])): GRIDS.append(g); [o[i].append(m) for i, m in enumerate(g.mesh(n, a, q))]
    M = pan_mask(); MM = M.mesh("mask", a, [2200, 500, 90]); st = mat("PINKGRANITE", (150, 112, 92)); import bpy, mathutils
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
