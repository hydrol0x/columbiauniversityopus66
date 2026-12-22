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
        N = A([S[i][0][j] for i in range(steps + 1)]); s = A([S[i][1][j] for i in range(steps + 1)]); C0 = A([P[i][j] for i in range(steps + 1)]); up = lift * rs.uniform(.55, 1.4) * np.interp(t, (0, .3, .75, 1), (-.25, .25, .9, .75)); r = W[j] / strands * 1.18; m = strands
        for q in range(m):
            u = (q - (m - 1) / 2) * 2 / m; ph = rs.uniform(0, 6.28); e = rs.uniform(.82, 1.) if q not in (m // 2,) else 1.; c = C0 + s * (u * W[j] * prof + .20 * r * np.sin(ph + 6 * t))[:, None] + N * (up + .012 * (1 - u * u) * prof + .30 * r * np.cos(ph + 5 * t))[:, None]; kk = max(4, int(round((steps + 1) * e))); G.tube(c[:kk], (r * (.35 + .65 * prof) * rs.uniform(.85, 1.15) * np.interp(np.arange(kk), (0, kk - 3, kk - 1), (1, 1, .45)))[:kk], k)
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
        e((s * .125, .07, -.10), (.055, .10, .09), .05); e((s * .046, -.150, -.172), (.046, .050, .042), .018); e((s * .078, -.095, -.170), (.030, .070, .046), .025)       # cheek bone, whisker pads
        t([(s * .012, -.196, -.196), (s * .056, -.172, -.214), (s * .092, -.10, -.216), (s * .106, -.02, -.236), (s * .112, .03, -.285)], [.012, .016, .017, .017, .014], .012)       # upper lip hanging over the corner of the mouth
        t([(s * .090, -.14, -.085), (s * .112, -.06, -.105), (s * .128, .02, -.165), (s * .124, .05, -.23)], [.008, .013, .014, .010], .022)                    # fold from the nose down the cheek
        t([(s * .096, -.09, -.120), (s * .114, -.02, -.165)], [.010, .010], .02, True)
    bx((0, -.198, -.112), (.058, .016, .021), .013, .008, rx=-14); t([(-.052, -.196, -.100), (0, -.206, -.094), (.052, -.196, -.100)], [.012, .014, .012], .008); t([(0, -.212, -.122), (0, -.212, -.150), (0, -.204, -.185)], [.013, .010, .007], .006)     # nose leather and the column under it
    for s in (-1, 1): t([(s * .017, -.222, -.128), (s * .036, -.216, -.122), (s * .055, -.196, -.112), (s * .068, -.172, -.106)], [.0085, .0145, .012, .005], .005, True); t([(s * .010, -.214, -.158), (s * .034, -.206, -.182), (s * .070, -.170, -.196)], [.003, .004, .003], .008, True)      # nostrils, slit of the lip
    t([(-.070, .02, -.345), (-.060, -.070, -.352), (0, -.110, -.360), (.060, -.070, -.352), (.070, .02, -.345)], [.030, .031, .034, .031, .030], .03); e((0, -.070, -.392), (.056, .052, .034), .03); e((0, .02, -.38), (.085, .10, .05), .05)      # lower jaw, chin
    e((0, -.055, -.292), (.090, .125, .054), .010, True, rx=6); e((0, -.15, -.283), (.076, .09, .050), .012, True); e((0, .04, -.28), (.10, .08, .034), .012, True)        # the open mouth
    t([(-.092, .015, -.300), (-.074, -.060, -.322), (-.036, -.108, -.326), (0, -.120, -.322), (.036, -.108, -.326), (.074, -.060, -.322), (.092, .015, -.300)], [.011, .013, .013, .014, .013, .013, .011], .007)                 # lower lip, a rolled rim
    t([(-.066, -.075, -.350), (0, -.128, -.352), (.066, -.075, -.350)], [.006, .008, .006], .012, True); e((0, -.050, -.330), (.045, .085, .018), .01, rx=8)
    for s in (-1, 1):
        t([(s * .046, -.158, -.206), (s * .048, -.162, -.236), (s * .045, -.154, -.264)], [.013, .010, .003], .005, sp=0); t([(s * .040, -.104, -.328), (s * .042, -.110, -.304), (s * .041, -.103, -.282)], [.011, .008, .003], .005, sp=0)      # canines
        e((s * .112, -.024, -.010), (.038, .044, .024), .010, True, ry=s * 12, rz=-s * 28); e((s * .104, .003, -.008), (.0245, .0245, .021), .003)                     # eyes, deep under the brow
        t([(s * .070, -.040, -.018), (s * .098, -.036, .009), (s * .126, -.012, .008), (s * .148, .022, -.012)], [.005, .008, .008, .005], .005); t([(s * .070, -.040, -.020), (s * .100, -.030, -.030), (s * .130, -.004, -.026), (s * .148, .022, -.014)], [.004, .0065, .0065, .004], .005); t([(s * .076, -.040, -.050), (s * .115, -.018, -.056), (s * .146, .018, -.040)], [.003, .006, .003], .014, True)
    for i in range(5):
        x = .012 * (i - 2); t([(x, -.184, -.200), (x * 1.1, -.180, -.217)], [.006, .005], .003, sp=0)                             # incisors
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
    v = s0 * (.017 * smooth((d + .008) / .026) * np.exp(-np.maximum(d, 0) / .11) - .013 * smooth(-d / .012) * np.exp(-np.maximum(-d, 0) / .07)); u = (y - .62 * np.maximum(2.22 - z, 0) + 1.5 * np.maximum(2.02 - z, 0) ** 1.5 + .012 * np.sin(9 * z)) / .057; w = np.abs((u + .5) % 1 - .5) * 2
    rib = smooth(-d / .035) * smooth((z - 1.90) / .10) * smooth((y + .40) / .10) * smooth((.27 - y) / .10); v += rib * (.0125 * (1 - w ** 1.7) - .0065) * (.75 + .5 * vnoise(P, 6., 3))
    q = np.hypot((y - .325 + .25 * (z - 2.17)) / .062, (z - 2.18) / .135); v -= .026 * smooth(1.25 - q); g = np.interp(z, [1.75, 1.9, 2.0, 2.15, 2.28, 2.38, 2.44], [.37, .335, .33, .42, .485, .61, .66]); e = y - g; tz = smooth((z - 1.80) / .1) * smooth((2.43 - z) / .05); v += tz * (.012 * smooth(e / .02) * np.exp(-np.maximum(e, 0) / .06) - .010 * smooth(-e / .02) * np.exp(-np.maximum(-e, 0) / .05))
    v += .016 * np.exp(-(((y - .33) / .035) ** 2 + ((z - 2.44) / .035) ** 2)) + .012 * np.exp(-(((y - .64) / .05) ** 2 + ((z - 2.36) / .04) ** 2)); r = np.hypot((y + .590 - .12 * (z - 2.1)) / .092, (z - 2.09) / .185); v += .024 * smooth((1.05 - r) / .28) - .010 * np.exp(-((r - 1.12) / .10) ** 2)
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
def lion_volume(h=.0085, seed=4):
    G = Vol((-.68, -1.54, 1.19), (.66, 1.50, 3.08), h); G.local(np.eye(3), (0, 0, DZ)); rs = np.random.RandomState(seed)
    for k, b, d in LION:
        if k == "ell": G.ell(d[:3], d[3:], b)
        else: d = A(d); G.tube(d[:, :3], np.maximum(d[:, 3], .01), b, sp=4 if len(d) > 2 else 0)
    Q = relief_points("lion"); Q = Q[~((Q[:, 1] > .78) & (Q[:, 2] > 1.75))]; face = (np.abs(Q[:, 0] + .08) < .22) & (Q[:, 1] < -1.10) & (Q[:, 2] > 2.0 + DZ); leg = Q[:, 2] < 1.80 + DZ; relief(G, Q[~leg], s=.05, lim=.14, keep=.3); relief(G, Q[Q[:, 2] < 1.95 + DZ], s=.055, lim=.05, keep=2.); fur = Q[:, 1] < -.40; relief(G, Q[~face & fur & ~leg], s=.030, lim=.07, keep=.5); relief(G, Q[~fur & ~leg], s=.040, lim=.05, keep=.8)
    G.world(); G.f = redist(G.f, G.h); p0 = V(-.07, -1.08, 2.36 + DZ); hx = (P_ := None)
    def mane(p):
        y, z = p[:, 1], p[:, 2]; r = np.hypot(p[:, 0] + .07, (z - 2.46) / 1.22); f = np.minimum((np.interp(z, *MANE) - y) / .05, 1) * np.where(y < -1.0, np.clip((r - .155) / .05, 0, 1), 1) * np.clip((z - 1.80) / .06, 0, 1); return np.clip(f, 0, 1)
    # bare body first, then the mane drawn in under its locks
    press(G, flank); press(G, sinews)
    press(G, lambda P: -mane(P) * (.034 + .014 * smooth((2.40 - P[:, 2]) / .3)), .07); G.f = redist(G.f, G.h)
    B = Grid(G.lo, G.lo + G.h * (G.n - 1) - 1e-6, G.h); B.f = gsmooth(np.clip(G.f, -.12, .12), .012 / G.h)
    class Surf: normal = staticmethod(lambda p, e: B.normal(p, e)); sample = staticmethod(B.sample)              # flow lines follow the bare body, the locks go into the volume
    def flow(p, N): r = p - p0; r /= np.maximum(np.linalg.norm(r, axis=1, keepdims=True), 1e-6); return r * .80 + V(0, .50, 0) + V(0, 0, -.85) * np.clip(1.15 - np.abs(N[:, 2:3]), .15, 1)
    def seeds(S, c, j): _, i = np.unique(np.floor(S / c).astype(int), axis=0, return_index=True); S = S[i] + rs.uniform(-j, j, (len(i), 3)); return S[np.argsort(-np.linalg.norm(S - p0, axis=1))]
    S0, _ = B.nets(3); S = S0[mane(S0) > .5]; a = seeds(S, .060, .016); print("locks", len(a)); combed(Surf, G, a, flow, rs, .22, .034, .012, 4); a = seeds(S, .094, .03); combed(Surf, G, a, flow, rs, .27, .042, .034, 5, swirl=3)
    # hair round the shoulder and the elbow, a fringe under the belly
    y, z, x = S0[:, 1], S0[:, 2], np.abs(S0[:, 0] + .01); a = S0[(np.abs(y - np.interp(z, [1.85, 2.0, 2.2, 2.32], [-.50, -.475, -.47, -.50])) < .022) & (z > 1.85) & (z < 2.32) & (x > .10)]; combed(Surf, G, seeds(a, .040, .01), lambda p, N: V(0, .25, -1) + 0 * N, rs, .13, .022, .018, 3, swirl=5)
    a = S0[(x < .11) & (z < 2.05) & (y > -.55) & (y < .22)]; a = a[B.normal(a, .02)[:, 2] < -.75]; combed(Surf, G, seeds(a, .062, .02), lambda p, N: V(0, 1, -.2) + 0 * N, rs, .11, .018, .024, 3, swirl=6)
    G.local(np.eye(3), (0, 0, DZ)); lion_head(G); lion_ears(G, B, rs); G.world(); B.f = redist(G.f, G.h); S1, _ = G.nets(2)
    # cheeks: short tufts swept back from the eye and the muzzle; the beard along the jaw
    x = np.abs(S1[:, 0] + .075); z = S1[:, 2] - DZ; y = S1[:, 1]; ck = (y > -1.27) & (y < -1.00) & (x > .112) & (x < .27) & (z > 2.09) & (z < 2.44); combed(Surf, G, seeds(S1[ck], .036, .008), lambda p, N: V(0, 1, -.50) + V(.25, 0, 0) * np.sign(p[:, :1] + .075) + 0 * N, rs, .115, .017, .010, 3, steps=7, swirl=8)
    jaw = (y > -1.24) & (y < -.98) & (x > .070) & (x < .30) & (z < 2.22) & (z > 1.98); combed(Surf, G, seeds(S1[jaw], .040, .01), lambda p, N: V(0, .35, -1) + V(.30, 0, 0) * np.sign(p[:, :1] + .075) + 0 * N, rs, .15, .022, .022, 4, swirl=9)
    top = (y > -1.14) & (y < -1.02) & (x < .15) & (z > 2.50); combed(Surf, G, seeds(S1[top], .045, .01), lambda p, N: V(0, .5, 1.) + V(.8, 0, 0) * (p[:, :1] + .075) / .15 + 0 * N, rs, .16, .026, .030, 4, swirl=11)       # the forelock
    # paws: long, furred, four toes; heel and wrist knobs
    G.local(np.eye(3), (0, 0, DZ))
    for (cx, cy, a, wd) in ((.198, -.86, 0, 1), (-.21, -.22, -3, 1), (.212, .33, 3, .96), (-.20, .96, -4, .96)):
        R = rot((0, 0, 1), a); q = lambda *p: tuple(R @ (V(*p) * wd) + V(cx, cy, 0) + V(0, 0, 1.175))
        for i in range(4): u = i - 1.5; f = -.030 * (1.5 - abs(u)); G.tube([q(u * .034, .10, .115), q(u * .042, .02, .098), q(u * .047, -.060 + f, .066), q(u * .048, -.105 + f, .032)], [.030, .033, .033, .026], .008, sp=3); G.tube([q(u * .048, -.118 + f, .048), q(u * .048, -.142 + f, .030), q(u * .048, -.146 + f, .010)], [.010, .008, .003], .004)
        G.ell(q(0, .05, .045), (.088, .100, .055), .03, R)
    for p, r in (((.205, -.655, 1.44), .020), ((-.21, -.04, 1.44), .020), ((.20, .655, 1.49), .030), ((-.17, 1.19, 1.49), .030)): G.ell(p, (r * .9, r, r * 1.5), .025)
    G.world()
    def brush(P):
        """marks of the modelling tool, combed along the hair and down the limbs"""
        N = B.normal(P, .03); d = np.where((mane(P) > .3)[:, None], flow(P, N), np.where((P[:, 2] < 1.95)[:, None], V(0, .15, -1) + 0 * N, V(0, .8, -.55) + 0 * N)); hd = (P[:, 1] < -1.0) & (mane(P) < .3); d = np.where(hd[:, None], V(0, 1, .10) + 0 * N, d); d = d - N * (d * N).sum(1, keepdims=True); d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6); return (streaks(P, d, 52., .040, 3) - .5) * np.where(mane(P) > .3, .0055, np.where(hd, .0040, .0060)) + (streaks(P, d, 24., .06, 7) - .5) * .006 * (mane(P) < .3) * ~hd
    B.f = gsmooth(np.clip(G.f, -.12, .12), .010 / G.h); press(G, brush, .02); G.f = redist(G.f, G.h); return G
def on_mane(P): return np.clip((np.interp(P[:, 2], *MANE) + .05 - P[:, 1]) / .05, 0, 1) * np.where(P[:, 1] < -1.02, np.clip((np.hypot(P[:, 0] + .07, (P[:, 2] - 2.48) / 1.15) - .13) / .07, 0, 1), 1)
