"""Thomas Jefferson (W. O. Partridge, 1914) before the School of Journalism, modelled anew after the 4K films (winter 1666 to 1690, walk 1916, 1924): poses and widths from two cameras
fitted to the corners of the stone. Feet at z = 0, facing -y; the viewer's left is the figure's right (-x). Used by b_statues.py."""
from gents import *
def sheet(G, P, t=.004, k=.003):
    """a thin leaf of cloth: P (U, V, 3) points of its middle, t half its thickness (a number or U x V)"""
    from mathutils.bvhtree import BVHTree
    P = np.asarray(P, float); U, W = P.shape[:2]; t = np.broadcast_to(t, (U, W)).ravel(); q = P.reshape(-1, 3); I = np.arange(U * W).reshape(U, W); F = np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 4); T = BVHTree.FromPolygons(q.tolist(), F.tolist()); far = t.max() + k + 3 * G.h
    n = np.array(G.f.shape); near = np.zeros(n, bool); m = 2; D = np.concatenate([lerp(lerp(P[:-1, :-1], P[1:, :-1], a), lerp(P[:-1, 1:], P[1:, 1:], a), b).reshape(-1, 3) for a in np.linspace(0, 1, m + 1) for b in np.linspace(0, 1, m + 1)]); g = np.round((D - G.lo) / G.h).astype(int); g = g[((g >= 0) & (g < n)).all(1)]
    if not len(g): return
    near[g[:, 0], g[:, 1], g[:, 2]] = True; lo = np.maximum(g.min(0) - 8, 0); hi = np.minimum(g.max(0) + 9, n); w = tuple(slice(a, b) for a, b in zip(lo, hi)); z = near[w].copy()
    for _ in range(int(far / G.h) + 1):
        for a in range(3): y = np.moveaxis(z, a, 0); c = y.copy(); c[1:] |= y[:-1]; c[:-1] |= y[1:]; z = np.moveaxis(c, 0, a)
    J = np.argwhere(z); f = G.f[w]; d = np.full(len(J), 9., np.float32); X = G.lo + (J + lo) * G.h
    for i, x in enumerate(X.tolist()):
        a = T.find_nearest(x, far)
        if a[0] is not None: d[i] = a[3] - t[F[a[2]][0]]
    J = tuple(J.T); o = f[J]; f[J] = np.where(d < 8, smin(o, d, k), o)
def frill(G, top, down, w, n, amp, seed, out, t=.0034, U=None, closed=False):
    """a gathered strip: top(u) the seam, down(u) the way it falls (unit), out(u) the way it stands off; w its depth; n folds of the figure of an omega"""
    rs = np.random.RandomState(seed); U = U or n * 14; V_ = 9; P = np.zeros((U + 1, V_, 3)); a = rs.uniform(.65, 1.25, n + 1); b = rs.uniform(.75, 1.2, n + 1); a[-1] = a[0] if closed else a[-1]; b[-1] = b[0] if closed else b[-1]
    for i in range(U + 1):
        u = i / U; c = u * n; am = np.interp(c, range(n + 1), a); bm = np.interp(c, range(n + 1), b); ph = TAU * c; T = V(*top(u)); T2 = V(*top(min(1, u + .01))) - V(*top(max(0, u - .01))); T2 = unit(T2); D = unit(V(*down(u))); O = unit(V(*out(u)))
        for j in range(V_): v = j / (V_ - 1); P[i, j] = T + D * w * bm * v + O * (amp * am * v ** .8 * (.75 + math.sin(ph)) + .10 * w * v) + T2 * amp * am * .9 * v * math.sin(2 * ph + .4) + D * w * .10 * v * math.sin(ph + 1.)
    sheet(G, P, t)
def laid(G, C, off, t=.005, n=(20, 14), wave=None, k=.004, d=(0, 1, 0)):
    """a leaf that lies on the body: C four corners (x, z) in order round it, or a function (u, v) -> (x, z); off(u, v) how far it stands off the skin under it"""
    if not callable(C): A_ = [V(a[0], a[1]) for a in C]; f = lambda u, v: lerp(lerp(A_[0], A_[1], u), lerp(A_[3], A_[2], u), v)
    else: f = C
    U, W = n; q = np.array([[f(u, v) for v in np.linspace(0, 1, W)] for u in np.linspace(0, 1, U)]); h, ok = G.hit(np.stack([q[..., 0].ravel(), np.full(U * W, -1.), q[..., 1].ravel()], 1), d); P = np.asarray(h, float).reshape(U, W, 3); ok = np.asarray(ok).reshape(U, W)
    y = np.where(ok, P[..., 1], np.nan); y[np.isnan(y)] = np.nanmedian(y)
    for _ in range(6): z = np.pad(y, 1, "edge"); y = np.minimum(y, (z[1:-1, 1:-1] * 2 + z[2:, 1:-1] + z[:-2, 1:-1] + z[1:-1, 2:] + z[1:-1, :-2]) / 6)
    P = np.stack([q[..., 0], y, q[..., 1]], -1); u, v = np.meshgrid(np.linspace(0, 1, U), np.linspace(0, 1, W), indexing="ij"); P[..., 1] -= off(u, v) + (0 if wave is None else wave(u, v)); sheet(G, P, t, k); return P
def hand2(G, w, z, palm, k, bend, thumb, side=1, spread=.05, fat=1.):
    """a hand with bones in it: w wrist, z where the palm points, palm where its inside looks, k wrist to the tip of the middle finger; bend: for index to little the angles of the three joints in degrees; thumb: three points after its root, in the hand's own frame (thumb side, away from the palm, forward)"""
    Z = unit(z); Y = -unit(L(palm) - Z * (L(palm) @ Z)); X = np.cross(Z, Y) * side; M = np.stack([X, Y, Z], 1); f = lambda p: L(w) + M @ (L(p) * k); q = k * fat
    def tb(P, r, kk=.004, **a): G.tube([f(p) for p in P], np.asarray(r, float) * q, k=kk, **a)
    tb([(0, .0, -.16), (0, 0, .03)], [.112, .108], .01, flat=(X, 1.28)); tb([(.004, 0, .02), (.012, .004, .20), (.006, .006, .40)], [.088, .078, .058], .012, flat=(X, 2.05), sp=4)
    tb([(.07, -.045, .07), (.10, -.052, .19), (.085, -.022, .34)], [.050, .060, .030], .014, sp=3); tb([(-.085, -.04, .06), (-.10, -.036, .22), (-.095, -.012, .37)], [.040, .046, .036], .014, sp=3); B = []
    for i, (x, y, l, zz, r) in enumerate(((.105, .012, .425, .460, 1.0), (.035, .022, .475, .478, 1.04), (-.036, .018, .440, .458, .98), (-.100, .004, .345, .420, .86))):
        p = L((x, y, zz)); a = 0; s = spread * (1.2 - i); P = [L((x * .55, y + .016, .16)), L((x * .85, y + .014, .34)), p]; R = [.018, .024, .050]
        for b, e in zip(bend[i], (.47, .30, .23)): a += math.radians(b); d = unit(L((math.sin(s) * abs(math.cos(a * .5)), -math.sin(a), math.cos(a)))); P += [p + d * l * e * .5, p + d * l * e]; p = P[-1]
        R += [.040, .0445, .0355, .0375, .0345, .024]; tb(P[2:], np.array(R[2:]) * r, .003, sp=5); tb(P[:3], np.array(R[:3]) * r, .010, sp=4); tb([p - d * l * .085 + M.T @ (M @ L((0, .0, 0))), p - d * l * .03], [.034 * r, .030 * r], .003); B.append(P)
    for a, b in zip(B, B[1:]):                                          # clefts between the fingers, hollows between the tendons
        m = [(u + v) / 2 for u, v in zip(a, b)]; out = [L((0, .044, 0))] * 3; tb([m[2] + L((0, .034, -.02)), m[3] + L((0, .0, 0)), m[4]], [.006, .012, .010], .004, cut=True, sp=3); tb([m[0] + L((0, .055, 0)), m[1] + L((0, .050, 0)), m[2] + L((0, .046, -.03))], [.006, .013, .009], .010, cut=True, sp=3)
    t = [L((.060, -.030, .06))] + [L(v) for v in thumb]; tb(t, [.060, .052, .046, .034], .006, sp=6); tb([lerp(t[-2], t[-1], .45), t[-1]], [.043, .033], .003); return f(t[-1])
def skull(H, O, R, K, shape):
    """the mean head of Google's GNM Head 4.0 (Apache License 2.0; read from $GNM, not part of the repository), its lines moved by shape(), melted into the distance volume"""
    from mathutils.bvhtree import BVHTree
    d = np.load(os.environ["GNM"], allow_pickle=False); T = d["template_vertex_positions"].astype(float); names = [str(n) for n in d["vertex_group_names"]]; Q = d["quads"]; skin = d["vertex_groups"][names.index("skin")] > .5; X = shape(np.stack([T[:, 0], .044 - T[:, 2], T[:, 1] - .303], 1) * K)
    qs = Q[skin[Q].all(1)]; ids = np.unique(qs); im = np.full(len(X), -1); im[ids] = np.arange(len(ids)); F = im[qs]; P = X[ids]; e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 3]], F[:, [3, 0]]]); s = {(a, b) for a, b in e.tolist()}; bd = {a: b for a, b in s if (b, a) not in s}; FF = [tuple(q) for q in F.tolist()]
    while bd:
        a0, b = bd.popitem(); loop = [a0]
        while b != a0: loop.append(b); b = bd.pop(b)
        c = P[loop].mean(0); P = np.concatenate([P, [c]]); FF += [(len(P) - 1, loop[(i + 1) % len(loop)], loop[i]) for i in range(len(loop))]
    W = P @ np.asarray(R).T + O; t = BVHTree.FromPolygons(W.tolist(), FF); band = .011; n = np.array(H.f.shape); near = np.zeros(n, bool); g = np.round((W - H.lo) / H.h).astype(int); q = int(band / H.h) + 2
    for a in range(3): g[:, a] = np.clip(g[:, a], 0, n[a] - 1)
    near[g[:, 0], g[:, 1], g[:, 2]] = True
    for a in range(3):
        for _ in range(q): near |= np.roll(near, 1, a) | np.roll(near, -1, a)
    f = np.full(n, band, np.float32); I = np.argwhere(near)
    for i, x in zip(I, H.lo + I * H.h):
        p, m, _, dist = t.find_nearest(x.tolist())
        if p is not None: v = x - np.array(p); f[tuple(i)] = dist if v @ np.array(m) > 0 else -dist
    from collections import deque                                # the inside beyond the band
    ins = np.zeros(n, bool); far = ~near; seen = np.zeros(n, bool); seen[0] = far[0]; grow = seen
    while True:
        g2 = grow.copy()
        for a in range(3): g2 |= np.roll(grow, 1, a) | np.roll(grow, -1, a)
        g2 &= far
        if (g2 == grow).all(): break
        grow = g2
    f[far & ~grow] = -band; H.f = np.minimum(H.f, f)
def jeffersonface(X):
    """long and square-jawed: high forehead, straight long nose, eyes set deep under a level brow, thin firm lips, hollow cheeks (his left out, back, up; millimetres)"""
    X = X.copy(); s = np.sign(X[:, 0]); ax = np.abs(X[:, 0]); y, z = X[:, 1].copy(), X[:, 2].copy(); D = np.zeros_like(X)
    def pull(c, r, v): q = np.stack([ax - c[0], y - c[1], z - c[2]], 1) / np.broadcast_to(r, (3,)); w = np.exp(-(q ** 2).sum(1)); D[:, 0] += w * v[0] / 1000 * s; D[:, 1] += w * v[1] / 1000; D[:, 2] += w * v[2] / 1000
    D[:, 2] += np.where(z < -.02, (z + .02) * .07, 0) + np.clip(z - .03, 0, .1) * .08; D[:, 0] -= X[:, 0] * .035 * smooth((-y - .03) / .05)
    pull((.026, -.118, .030), (.022, .03, .010), (0, -5.5, -3.5)); pull((.052, -.105, .029), (.018, .03, .010), (.5, -5, -3.5)); pull((0, -.12, .026), (.012, .03, .012), (0, -3, 0)); pull((.044, -.085, .001), (.028, .025, .017), (0, 2.5, 0)); pull((.022, -.1, .004), (.008, .02, .012), (0, 4., 0))
    pull((0, -.125, .004), (.010, .03, .020), (0, -4.5, 0)); pull((0, -.14, -.026), (.011, .03, .020), (0, -6., -1)); pull((0, -.145, -.050), (.013, .03, .013), (0, -5., -4)); pull((.013, -.125, -.020), (.007, .03, .022), (-2.4, 1, 0)); pull((.020, -.128, -.052), (.010, .02, .012), (-.6, -1, 0))
    pull((.066, -.085, -.026), (.022, .03, .016), (1.5, -2.5, 1)); pull((.056, -.09, -.065), (.026, .03, .028), (-1.5, 5., 0)); pull((.044, -.1, -.040), (.012, .03, .016), (0, 2.6, 0)); pull((.070, -.045, -.100), (.034, .045, .030), (9., -2, -4)); pull((.045, -.085, -.125), (.022, .03, .020), (5., -3, 0)); pull((.066, -.070, -.035), (.020, .04, .025), (4., -2, 0)); pull((0, -.125, -.030), (.022, .03, .030), (0, -2.5, -2.)); pull((.085, -.06, .03), (.02, .03, .025), (-2.5, 0, 0))
    pull((0, -.13, -.081), (.034, .03, .010), (0, 2.6, 0)); pull((0, -.12, -.093), (.030, .03, .006), (0, 3.5, 0)); pull((0, -.12, -.128), (.030, .04, .020), (0, -6, 0)); pull((.022, -.11, -.128), (.016, .03, .018), (1, -4, 0)); pull((0, -.08, -.155), (.05, .05, .018), (0, 5, 5))
    X = X + D; c = V(0, .020); r = np.hypot(X[:, 0] - c[0], X[:, 1] - c[1]); lim = .072 + .06 * smooth((X[:, 2] + .215) / .045); q = np.where(r > lim, lim / np.maximum(r, 1e-6), 1.) * (X[:, 2] < -.165) + (X[:, 2] >= -.165); X[:, :2] = c + (X[:, :2] - c) * q[:, None]; return X
HK = 1.44          # over life
def portrait(O, R, h=.0025, shape=jeffersonface, low=.26, back=.27):
    """O: between the eyes"""
    from b_statues import press, redist, fbm
    H = Grid(O + V(-.21, -.22, -low), O + V(.21, back, .235), h); skull(H, O, R, HK, shape); f = lambda *p: O + R @ V(*p); G = H
    G.ell(f(0, -.074, -.100), (.047, .051, .025), .004); G.tube([f(x, y + .013, z) for x, y, z in ((-.036, -.107, -.1015), (-.022, -.1215, -.1005), (0, -.1270, -.1000), (.022, -.1215, -.1005), (.036, -.107, -.1015))], [.009, .0125, .013, .0125, .009], .003, sp=5); G.tube([f(x, y, z) for x, y, z in ((-.040, -.107, -.1015), (-.022, -.1235, -.1005), (0, -.1290, -.1000), (.022, -.1235, -.1005), (.040, -.107, -.1015))], [.0012, .0022, .0026, .0022, .0012], .006, cut=True, sp=5)
    for s in (1, -1):
        for x, z, r in ((-.014, .000, .0080), (-.004, .0015, .0105), (.007, .0015, .0100), (.017, -.001, .0070)): G.ell(f(s * (.044 + x), -.0960, z), (.0085, .0200, r), .002, R=np.asarray(R), cut=True)
        e = f(s * .0440, -.0745, .0); G.ell(e, .0226, .002); pts = [(-.026, .004), (-.012, .0125), (.002, .0145), (.016, .010), (.027, .000)]
        G.tube([f(s * (.044 + x), -.0745 - math.sqrt(max(1e-6, .0256 ** 2 - (x * .80) ** 2 - z * z)), z) for x, z in pts], [.002, .0042, .0046, .0040, .002], .006, sp=4); G.tube([f(s * (.044 + x), -.0745 - math.sqrt(max(1e-6, .0246 ** 2 - (x * .80) ** 2 - z * z)), z) for x, z in ((-.025, -.003), (-.008, -.0115), (.010, -.0115), (.026, -.002))], [.0018, .0032, .0034, .0018], .006, sp=4)
        G.ell(f(s * .0425, -.0980, .001), (.0058, .0050, .0058), .002, cut=True)
        G.tube([f(s * .016, -.112, .033), f(s * .040, -.111, .0395), f(s * .064, -.096, .0375), f(s * .080, -.074, .028)], [.0035, .0062, .0055, .0025], .012, sp=4)
    return H
def hair(H, O, R, seed=5, tied=False):
    """his own hair, not a wig: a full cap combed back from the brow in broad waves, rolled out over the ears to the jaw, a queue behind"""
    from b_statues import press, redist, vnoise
    f = lambda *p: O + R @ V(*p); import copy; C = copy.copy(H); C.f = np.full_like(H.f, 1.); rr = np.asarray(R)
    C.ell(f(0, .052, .062), (.121, .146, .110), .01, R=rr); C.ell(f(.012, .012, .112) if not tied else f(0, .026, .098), (.096, .112, .088) if not tied else (.098, .116, .086), .05, R=rr); C.ell(f(0, .115, -.030), (.095, .075, .105) if not tied else (.080, .065, .085), .06, R=rr)
    for s in (1, -1): C.tube([f(s * .098, .040, .045), f(s * .108, .075, .000), f(s * .085, .115, -.060)], [.022, .030, .024], .035, sp=4) if tied else C.tube([f(s * .098, -.036, .055), f(s * .118, .005, .010), f(s * .121, .035, -.045), f(s * .098, .070, -.090)], [.026, .043, .047, .030], .035, sp=4)
    # the face and the hairline are kept free
    P = H.lo; n = C.f.shape; g = np.stack(np.meshgrid(*[C.lo[a] + C.h * np.arange(n[a]) for a in range(3)], indexing="ij"), -1).reshape(-1, 3).astype(np.float32); L_ = (g - O) @ rr; x, y, z = L_.T; ax = np.abs(x)
    line = np.interp(ax, [0, .03, .06, .080, .092], [-.082, -.076, -.072, -.050, -.018]); line = np.where(z < .078, np.interp(z, [-.09, -.06, -.02, .03, .078], [.030, .012, -.012, -.030, -.048]), np.where(z > .078, np.minimum(line, -.05 - (z - .078) * 1.6), line)); keep = (line - y) * .8; keep = np.maximum(keep, (.020 - z) * .5 - 1.0 * np.maximum(y + .03, 0) - .0) if False else keep
    C.f = np.maximum(C.f.ravel() + (np.clip(keep + .026, 0, .026) * .55 if not tied else np.clip(keep + .060, 0, .060) * .90), keep).reshape(n); C.f = redist(C.f, C.h)
    def comb(Q):
        L_ = (Q - O) @ rr; x, y, z = L_.T; a = np.arctan2(x, z - .02); w1 = vnoise(L_, 9., 3) - .5; w2 = vnoise(L_, 22., 7) - .5; u = a * 2.6 + 1.6 * w1 + .55 * np.sin(y * 26 + a * 2.) + .45 * w2; big = np.abs(np.sin(PI * u)) ** .75; v = u * 3.0 + 1.0 * w2; fine = np.abs(np.sin(PI * v))
        t = np.clip((y + .062) / .05, .25, 1); return t * (.0130 * (big - .62) + .0030 * (fine - .5))
    press(C, comb, .030); C.f = redist(C.f, C.h); rs = np.random.RandomState(seed)
    for s in (1, -1) if not tied else ():                                               # ends of locks that roll outwards over ear and jaw, and stray ones on the crown
        for q, r in (([(.108, -.030, -.012), (.134, -.016, -.030), (.150, .012, -.052), (.140, .040, -.050), (.128, .036, -.030)], .013), ([(.106, -.012, -.052), (.128, .004, -.075), (.142, .034, -.092), (.128, .058, -.084)], .012), ([(.092, .018, -.088), (.110, .040, -.112), (.112, .068, -.118), (.098, .080, -.102)], .011), ([(.100, -.052, .040), (.122, -.034, .020), (.138, -.004, .010), (.134, .028, .020)], .012), ([(.066, -.088, .092), (.096, -.074, .096), (.118, -.036, .080), (.128, .004, .066)], .012), ([(.020, -.096, .108), (.050, -.090, .134), (.072, -.050, .152), (.080, .010, .156)], .012)):
            q = [f(s * a, b, c + rs.uniform(-.004, .004)) for a, b, c in q]; lock(C, q, [r * .5] + [r] * (len(q) - 2) + [r * .4], f(0, .05, .03), n=2, k=.010, groove=.0036, seed=rs.randint(99), sp=5, wave=.12)
    if tied:                                                        # drawn back over the ear in one roll on either side, a queue under a bow of ribbon
        for s in (1, -1): [lock(C, [f(s * a, b, c) for a, b, c in q], r, f(0, .05, .03), n=3, k=.012, groove=.0036, seed=seed + int(1e3 * r[1]), sp=5, wave=.06) for q, r in (([(.090, -.020, .052), (.110, .020, .046), (.112, .070, .020), (.080, .120, -.020)], [.010, .019, .022, .014]), ([(.098, .036, .000), (.108, .070, -.022), (.085, .115, -.050)], [.010, .017, .012]))]
        w = lambda *p: O + V(*p); q = [f(0, .118, -.020), w(.088, .172, -.128), w(.062, .252, -.226), w(.050, .292, -.272)]; C.tube(q, [.084, .070, .048, .030], .03, sp=5)                      # over the collar to the bow (winter 1310)
        for a, r_ in ((-.046, .017), (-.018, .021), (.012, .021), (.042, .018)): lock(C, [f(a * 1.6, .150, .010)] + [q[1] + V(a * 1.4, .046, .006), q[2] + V(a, .030, .012), q[3] + V(a * .5, .016, .004)], [.012, r_, r_, .009], q[1], n=2, k=.010, groove=.0040, seed=rs.randint(99), sp=5, wave=.05)
        k_ = q[3] + V(0, .012, -.004); C.ell(k_, (.022, .018, .020), .005)
        for s in (1, -1): sheet(C, [[k_ + V(s * (.010 + .070 * u), .010 + .016 * math.sin(PI * u) - .010 * u, (.5 - v) * (.022 + .044 * u ** .6) - .010 * u + .004 * math.sin(v * 9)) for v in np.linspace(0, 1, 7)] for u in np.linspace(0, 1, 9)], .0052); sheet(C, [[k_ + V(s * (.010 + .030 * u) + (v - .5) * (.018 + .026 * u), .010 + .010 * math.sin(4 * u), -.012 - .105 * u - .016 * abs(v - .5) * u) for v in np.linspace(0, 1, 6)] for u in np.linspace(0, 1, 10)], .0046)
        C.tube([k_ + V(0, .008, -.01), k_ + V(.004, .014, -.055), k_ + V(.0, .004, -.095)], [.021, .023, .008], .008, sp=4); return C
    C.tube([f(0, .165, -.040), f(0, .180, -.10), f(0, .165, -.20)], [.030, .024, .012], .02, sp=4); C.tube([f(-.03, .185, -.070), f(0, .200, -.072), f(.03, .185, -.070)], [.010, .008, .010], .006, sp=3); return C
def upperarm(G, sh, el, wr, seed, r=(.080, .081, .080, .072, .064)):
    """a fitted sleeve with folds from the crook of the arm and a turned-back cuff, open at its lower side, with three buttons"""
    sh, el, wr = V(*sh), V(*el), V(*wr); s = np.sign(sh[0] - .1); G.tube([sh + V(-.06 * s, .0, .010), sh, lerp(sh, el, .25)], [.080, .083, .078], .06); sleeve(G, sh, el, wr, r=r, amp=.007, seed=seed, end=.86); ax = unit(wr - el); inn = unit(unit(sh - el) + unit(wr - el)); nr = unit(np.cross(unit(el - sh), ax)); G.ell(el + unit(el - (sh + wr) / 2) * .012, .070, .05)
    for i in range(6):
        t = (i - 2.5) / 2.5; q = nr * (1 if i % 2 else -1); c0 = el + inn * .055; far = (lerp(el, sh, .20 + .32 * abs(t)) if t < 0 else lerp(el, wr, .16 + .34 * t)); G.tube([c0 + q * .045, lerp(c0, far, .5) + q * .076, far + q * .062 - inn * .050], [.005, .012, .005], .018, sp=4)
    c0, c1 = lerp(el, wr, .52), lerp(el, wr, .93); w = np.linalg.norm(c1 - c0); mid = (c0 + c1) / 2; F = frame(ax)
    def cuff(P): x, y, z = loc(P, mid, F); q = np.sqrt(x * x + y * y); a = np.arctan2(y, x); return np.maximum(np.maximum(q - (.080 - .010 * z / w + .005 * np.sin(a * 3 + seed) + .003 * np.sin(a * 7 + z * 20)), .058 - q), np.abs(z) - w / 2 + .006 * np.sin(a * 2 + seed))
    G.apply(mid - .16, mid + .16, .006, cuff)
    for i in range(3): p = lerp(c0, c1, .2 + .3 * i); G.ell(p + unit(V(-.3 * s, -.6, -.6)) * .082, .0125, .003)
def band(G, W):
    """knee bands over the stockings, buckled outside"""
    for s, (hp, kn, an, toe, fr) in ((-1, W["R"]), (1, W["L"])): kn, an = V(*kn), V(*an); u = unit(an - kn); fr = unit(V(*fr)); G.tube([kn + u * .045, kn + u * .085], .0885, .004, flat=(fr, 1.10)); G.tube([kn + u * .040, kn + u * .0395], .0925, .004, flat=(fr, 1.10)); o = np.cross(u, fr) * s; G.box(kn + u * .065 + o * .088, (.010, .020, .016), .003, .003)
def wristlace(M, wr, el, sd):
    """lace at the wrist, two rows, hanging in rags"""
    wr, el = V(*wr), V(*el); ax = unit(wr - el); F = frame(ax); ring = lambda r, b: (lambda u: lerp(wr, el, b) + F @ V(math.cos(TAU * u) * r, math.sin(TAU * u) * r, 0)); o = lambda u: F @ V(math.cos(TAU * u), math.sin(TAU * u), 0); dn = V(0, 0, -1) * (1 - .55 * max(0, -ax[2])) + ax * (.2 + .6 * max(0, -ax[2]))
    frill(M, ring(.052, .10), lambda u: dn + o(u) * .10, .100, 11, .013, sd, o, closed=True); frill(M, ring(.056, .16), lambda u: dn + o(u) * .12, .125, 12, .013, sd + 4, o, closed=True); M.tube([lerp(wr, el, .04), lerp(wr, el, .24)], [.040, .050], .010)
def hamiltonface(X):
    """younger and finer: straight pointed nose, full lips, small firm chin; the head thrown back"""
    X = X.copy(); s = np.sign(X[:, 0]); ax = np.abs(X[:, 0]); y, z = X[:, 1].copy(), X[:, 2].copy(); D = np.zeros_like(X)
    def pull(c, r, v): q = np.stack([ax - c[0], y - c[1], z - c[2]], 1) / np.broadcast_to(r, (3,)); w = np.exp(-(q ** 2).sum(1)); D[:, 0] += w * v[0] / 1000 * s; D[:, 1] += w * v[1] / 1000; D[:, 2] += w * v[2] / 1000
    D[:, 2] += np.where(z < -.02, (z + .02) * .05, 0) + np.clip(z - .03, 0, .1) * .06; pull((.026, -.118, .030), (.022, .03, .010), (0, -4.5, -2.5)); pull((.052, -.105, .029), (.018, .03, .010), (.5, -4, -2)); pull((.044, -.085, .001), (.028, .025, .017), (0, 2., 0)); pull((.022, -.1, .004), (.008, .02, .012), (0, 3.5, 0))
    pull((0, -.125, .004), (.010, .03, .020), (0, -4.5, 0)); pull((0, -.14, -.026), (.010, .03, .020), (0, -6., 0)); pull((0, -.145, -.048), (.012, .03, .012), (0, -7., -3)); pull((.013, -.125, -.020), (.007, .03, .022), (-2.4, 1, 0)); pull((.056, -.09, -.065), (.026, .03, .028), (-1., 3., 0)); pull((.070, -.045, -.100), (.034, .045, .030), (4., -2, -2)); pull((0, -.12, -.093), (.030, .03, .006), (0, 3., 0)); pull((0, -.12, -.128), (.026, .04, .020), (0, -7, 0)); pull((0, -.08, -.155), (.05, .05, .018), (0, 5, 5))
    X = X + D; c = V(0, .020); r = np.hypot(X[:, 0] - c[0], X[:, 1] - c[1]); lim = .072 + .06 * smooth((X[:, 2] + .215) / .045); q = np.where(r > lim, lim / np.maximum(r, 1e-6), 1.) * (X[:, 2] < -.165) + (X[:, 2] >= -.165); X[:, :2] = c + (X[:, :2] - c) * q[:, None]; return X
def hamilton2(grids):
    """a speaker: right foot forward, right hand at the breast among his lace, the left held away from the side with a roll of paper; the left front of the coat hangs straight from the standing collar, the right one is thrown back (winter 1310 to 1334)"""
    from b_statues import vnoise
    lean = lambda z: (-.010 * smooth(np.float64((z - 1.3) / .7)), .0 * z); G = Grid((-.60, -.66, -.01), (.72, .60, 2.24), .0060); Lg = dict(R=((-.118, .0, 1.34), (-.150, -.185, .745), (-.155, -.200, .135), (-.235, -.510, .035), (-.25, -1, 0)), L=((.120, .03, 1.34), (.135, .085, .735), (.125, .205, .135), (.225, -.110, .035), (.32, -1, 0)), shoe=.385); limbs(G, Lg, None); band(G, Lg)
    coat = [(.835, 0, .060, .400, .345, 1), (1.05, 0, .045, .345, .290, 1), (1.32, 0, .022, .278, .225, 1), (1.54, 0, .012, .236, .190, 1), (1.80, 0, .003, .256, .196, 1), (1.99, 0, .018, .258, .172, 1), (2.075, 0, .032, .192, .124, 1), (2.115, 0, .036, .122, .102, 1), (2.165, 0, .036, .108, .094, 1)]
    dress(G, dict(lean=lean, neck=V(-.005, -.010, .0), rag=.008, buttons=0, low=False, coat=coat, open=lambda z: np.interp(z, [.8, 1.1, 1.40, 1.62, 1.9, 2.08], [.92, .84, .66, .52, .36, .60]), pleats=pleats(12, lambda z: np.interp(z, [.83, 1.20, 1.44, 1.52, 2.1], [.062, .045, .012, .004, .003]), 2, .22, .7), lapel=None))
    q = [(z, x + lean(z)[0], y - .004, a + .016, b + np.interp(z, [.83, 1.4, 2.1], [.055, .035, .020])) for z, x, y, a, b, _ in coat if z < 2.12]; a0 = lambda z: np.interp(z, [.8, 1.2, 1.6, 1.9, 2.1], [.26, .29, .34, .38, .48]); e_ = rag(4, .008, 6)
    cloth(G, q, lambda th, z: .006 * np.sin(z * 21 + 2.2 * np.sin(th * 3)) * (.4 + .6 * np.abs(np.sin(z * 5 + th))) + .018 * np.interp(z, [.83, 1.4], [1, 0]) * np.sin(th * 7 + 1), lambda z: (a0(z), np.full_like(z, 1.45)), .022, e_, sym=False); edge(G, q, lambda z: float(a0(z)) + .03, .86, 2.08, .0085, 24, .002, side=1)
    G.tube([V(.105, -.115, 2.05), V(.112, -.085, 2.15), V(.112, -.030, 2.185), V(.090, .04, 2.185)], [.020, .024, .020, .012], .01, sp=4, flat=((0, 0, 1), 2.4))                                # its collar stands up by the cheek
    h, ok = G.hit(V(1.5, -.09, 1.34), (-1, 0, 0)); sheet(G, [[h[0] + V(.010 + .010 * v, (u - .5) * .20, .03 - v * .085 - .012 * math.sin(u * PI * 2) * v) for v in np.linspace(0, 1, 6)] for u in np.linspace(0, 1, 14)], .005)                    # pocket flap on his left hip
    for s_ in (-1, 1): h, ok = G.hit(V(s_ * .075, 2, 1.445), (0, -1, 0)); G.ell(h[0], .019, .003)                                       # two buttons at the head of the pleats behind
    c0 = -.012; laid(G, [(c0 - .004, 1.560), (.045, 1.290), (.170, 1.370), (.190, 1.560)], lambda u, v: -.020 + .034 * v ** .7, .0055, (22, 22)); laid(G, [(c0 + .006, 1.560), (-.060, 1.290), (-.190, 1.370), (-.200, 1.560)], lambda u, v: -.020 + .038 * v ** .7, .0055, (22, 22))
    shR, elR, wrR = (-.215, .015, 2.030), (-.440, -.075, 1.765), (-.170, -.285, 1.850); shL, elL, wrL = (.222, .020, 2.030), (.392, .105, 1.610), (.535, .060, 1.285); upperarm(G, shR, elR, wrR, 11, (.086, .088, .086, .078, .070)); upperarm(G, shL, elL, wrL, 21, (.086, .088, .084, .076, .070))
    M1 = Grid(V(*wrR) + V(-.17, -.18, -.24), V(*wrR) + V(.25, .20, .28), .0030); hand2(M1, wrR, (.46, -.05, .88), (.62, .76, .0), .275, [(50, 70, 35), (56, 78, 40), (62, 80, 42), (66, 82, 44)], [(.150, -.075, .20), (.150, -.150, .35), (.110, -.200, .47)], -1, fat=1.14); wristlace(M1, wrR, elR, 3)
    M2 = Grid(V(*wrL) + V(-.20, -.32, -.36), V(*wrL) + V(.30, .22, .22), .0030); hand2(M2, wrL, (.42, -.30, -.86), (-.70, -.55, -.20), .270, [(58, 62, 34), (62, 64, 36), (66, 66, 38), (70, 66, 38)], [(.150, -.090, .20), (.120, -.180, .33), (.060, -.215, .44)], 1, fat=1.14); wristlace(M2, wrL, elL, 9)
    c, d = V(.577, -.065, 1.135), unit(V(.60, -.55, -.48)); F = frame(d); M2.tube([c - d * .17, c + d * .17], [.036, .040], .003); M2.tube([c + d * .13, c + d * .20], [.027, .029], .002, cut=True); M2.tube([c + F @ V(.012 * math.cos(a), .012 * math.sin(a), .168) for a in np.linspace(0, 5.5, 14)], .004, .002, sp=2)          # the roll, its inner turn showing at the end
    n = V(-.008, -.036, 0); J = Grid(V(-.20, -.36, 1.72), V(.20, .10, 2.24), .0034)
    for i in range(6): z = 2.090 - .046 * i; w_ = .048 + .007 * i - (.012 if i == 5 else 0); y_ = -.075 - .012 * i; e2 = .012 * (-1) ** i - .012 * i; frill(J, lambda u: n + V((u * 2 - 1) * w_ + e2, y_ + .055 * (u * 2 - 1) ** 2, z + .012 * (u * 2 - 1) ** 2), lambda u: (.35 * (u * 2 - 1), -.62, -1), .068, 3 + i % 2, .0165, 80 + i, lambda u: (.8 * (u * 2 - 1), -1, 0.)); J.tube([n + V(0, y_ + .040, z), n + V(0, y_ + .034, z - .04)], [.034, .030], .012)
    J.ell(V(-.008, .035, 2.09), (.105, .090, .055), .02); J.tube([V(-.008, .020, 2.05), V(-.012, -.010, 2.225)], [.100, .094], .01); [J.tube([V(-.083, -.055, z), V(-.010, -.098 + (2.16 - z) * .1, z - .012), V(.066, -.055, z)], .009, .008, sp=4) for z in (2.125, 2.160)]
    O = V(-.022, -.095, 2.405); R = rot((0, 0, 1), -56) @ rot((1, 0, 0), -3); H = portrait(O, R, .0025, hamiltonface, .43, .42); C = hair(H, O, R, 9, True)
    grids += [(G, "coat", (46000, 8000, 1500), lambda p: .25 + .25 * (p[:, 2] > 1.4)), (H, "head", (10000, 1500, 260), None, lambda p: .062 + .10 * ((p - O) @ R[:, 2] < -.09) - ((p - O) @ R[:, 1])), (C, "hair", ("coarse", (.0058, .015, .036)), None), (M1, "hr", (9000, 1300, 200), None), (M2, "hl", (9000, 1300, 200), None), (J, "frill", (5000, 1100, 220), None)]
def fall(G, prof, folds, hem, thick=.020, hollow=.55, k=.008, span=None, more=None):
    """a coat that hangs by itself: an ellipse whose surface is broken by single creases, each of its own width and course (what a sine wave never gives), open from below
    folds rows ((angle at the heights ZS), (how far it stands out there, negative: a furrow), width before it, width after it, sharpness); hem(th) height of the lower edge over prof's lowest; more(th, z): what lies on top of it"""
    p = np.asarray(prof, float); z0, z1 = p[:, 0].min(), p[:, 0].max(); m = .12; lo = V((p[:, 1] - p[:, 3]).min() - m, (p[:, 2] - p[:, 4]).min() - m, z0 - .01); hi = V((p[:, 1] + p[:, 3]).max() + m, (p[:, 2] + p[:, 4]).max() + m, z1); ZS = np.linspace(z0, z1, 4)
    def fn(P):
        x, y, z = P; zz = z.ravel(); cx, cy, rx, ry = prof_at(prof, zz); dx = x - cx; dy = y - cy; q = np.sqrt((dx / rx) ** 2 + (dy / ry) ** 2); g = np.sqrt((dx / rx ** 2) ** 2 + (dy / ry ** 2) ** 2); d = q * (q - 1) / np.maximum(g, 1e-4); th = np.arctan2(dx, -dy); o = 0.
        for i, (t, a, w0, w1, e) in enumerate(folds):
            c = np.interp(zz, ZS, t[::-1]) + .045 * np.sin(zz * (7 + i % 4 * 2.3) + i * 1.9); u = (th - c + PI) % TAU - PI; o = o + np.interp(zz, ZS, a[::-1]) * np.clip(1 - np.abs(u) / np.where(u < 0, w0, w1), 0, 1) ** e
        if more is not None: o = o + more(th, zz)
        d = d - o; h = np.maximum(d + thick, zz - hollow); d = np.maximum(d, -h)
        if span is not None: a0, a1 = span; r = np.sqrt(dx * dx + dy * dy); d = np.maximum(d, np.maximum(a0 - th, th - a1) * r)
        return np.maximum(d, np.maximum(z0 + hem(th) - z, z - z1)).astype(np.float32)
    G.apply(lo, hi, k, fn)
def jefferson2(grids):
    """grids: list to fill with (Grid, name, triangles, weight)"""
    sx = lambda z: float(np.interp(z, [.7, 1.2, 1.46, 1.75, 2.05, 2.2], [.0, .040, .078, .088, .092, .098])); sy = lambda z: float(np.interp(z, [1.3, 1.7, 2.1], [0, -.020, -.030]))
    lean = lambda z: (np.interp(z, [.7, 1.2, 1.46, 1.75, 2.05, 2.2], [.0, .040, .078, .088, .092, .098]), np.interp(z, [1.3, 1.7, 2.1], [0, -.020, -.030]))
    G = Grid((-.56, -.62, -.01), (.92, .62, 2.30), .0060)
    Lg = dict(R=((-.050, -.01, 1.34), (-.135, -.165, .765), (-.170, -.125, .14), (-.285, -.400, .035), (-.32, -1, 0)), L=((.165, .02, 1.34), (.195, .075, .745), (.205, .150, .135), (.150, -.170, .035), (-.12, -1, 0)), shoe=.375); limbs(G, Lg, None)
    band(G, Lg)
    dress(G, dict(lean=lean, neck=V(sx(2.1), sy(2.1) - .010, .0), rag=.014, buttons=6, low=False, coat=[(.775, 0, .100, .255, .205, 1), (1.02, 0, .075, .252, .205, 1), (1.32, 0, .032, .236, .190, 1), (1.58, 0, .012, .222, .180, 1), (1.82, 0, .0, .246, .190, 1), (1.99, 0, .012, .248, .168, 1), (2.09, 0, .03, .200, .128, 1), (2.16, 0, .045, .128, .105, 1)],
        open=lambda z: np.interp(z, [.8, 1.1, 1.40, 1.62, 1.86, 2.0, 2.1], [1.35, 1.20, .90, .62, .42, .34, .60]), pleats=pleats(9, lambda z: np.interp(z, [.76, 1.25, 1.50, 1.75, 2.1], [.050, .032, .012, .006, .003]), 9, .45, .85), lapel=lambda z: np.interp(z, [1.52, 1.70, 1.88, 1.98, 2.10], [.05, .50, .80, .62, .40])))
    c0 = .080                                                                       # the two leaves of the waistcoat under the waist, their edge bound, a flap over each pocket
    laid(G, [(c0 - .004, 1.690), (.158, 1.345), (.300, 1.450), (.300, 1.700)], lambda u, v: -.022 + .036 * u ** .7, .0055, (26, 22)); laid(G, [(c0 + .006, 1.690), (.014, 1.345), (-.110, 1.425), (-.105, 1.690)], lambda u, v: -.022 + .041 * u ** .7, .0055, (26, 22))
    for q in ([(.156, 1.362), (.294, 1.460)], [(.013, 1.360), (-.106, 1.436)]): laid(G, [(q[0][0], q[0][1] - .008), (q[1][0], q[1][1] - .008), (q[1][0], q[1][1] + .012), (q[0][0], q[0][1] + .012)], lambda u, v: .003 + .0014 * np.sin(u * 60), .004, (60, 4))
    laid(G, [(.148, 1.592), (.290, 1.612), (.296, 1.560), (.152, 1.532)], lambda u, v: -.005 + .011 * v, .0036, (22, 8), lambda u, v: .003 * np.sin(u * 40) * v); laid(G, [(.010, 1.585), (-.095, 1.600), (-.100, 1.545), (.004, 1.525)], lambda u, v: -.005 + .011 * v, .0036, (18, 8), lambda u, v: .003 * np.sin(u * 40) * v)
    # his left breast: a broad lapel, its long pointed end bent back towards the arm (1672, 1688); his right front hangs open from the hand to the thigh
    P = laid(G, lambda u, v: V(np.interp(v, [0, .35, .7, 1], [.135, .172, .190, .180]) + u * np.interp(v, [0, .30, .48, .52, .8, 1], [.045, .085, .135, .070, .050, .012]), np.interp(v, [0, 1], [2.085, 1.600]) + u * np.interp(v, [0, .3, .5, 1], [.0, .0, .025, .03])), lambda u, v: .012 + .030 * u ** 2 * np.exp(-((v - .45) / .25) ** 2), .0060, (18, 44), lambda u, v: .004 * np.sin(v * 17 + u * 5) * u)
    laid(G, lambda u, v: V(np.interp(v, [0, .3, .6, 1], [-.030, -.062, -.070, -.118]) - u * np.interp(v, [0, .3, 1], [.045, .070, .100]), 2.060 - v * .86), lambda u, v: .016 + .030 * (1 - u) ** 2 * np.clip(v * 2, 0, 1), .0070, (16, 60), lambda u, v: .012 * np.sin(v * 13 + 1 + u * 3) * (1 - u) * v)
    laid(G, lambda u, v: V(np.interp(v, [0, 1], [-.050, -.075]) - u * np.interp(v, [0, .5, .56, 1], [.030, .085, .050, .010]), 2.080 - v * .40), lambda u, v: .030 + .012 * u, .0055, (12, 30))
    shR, elR, wrR = (-.105, .005, 2.020), (-.296, .040, 1.668), (-.105, -.250, 1.890); shL, elL, wrL = (.318, .010, 2.025), (.470, .070, 1.650), (.432, -.195, 1.655)
    upperarm(G, shR, elR, wrR, 11); upperarm(G, shL, elL, wrL, 21)
    # the greatcoat over his left forearm (1676, 1684, 1688): a fall to the calf in two or three broad sheets between sharp creases, its front edge turned back, the hem faced and flaring to his left; over it collar and cape, sagging between hand and elbow, with two loose corners
    for an, toe in ((V(-.170, -.125, .14), V(-.285, -.400, .035)), (V(.205, .150, .135), V(.150, -.170, .035))):          # the tongues of the shoes stand up over their buckles (1684)
        d = unit((toe - an) * V(1, 1, 0)); o = np.cross((0, 0, 1), d); f = lambda a, b, c: an + d * a + o * b + V(0, 0, c); h, ok = G.hit(np.array([f(.135, 0, .3)]), (0, 0, -1)); zt = float(h[0][2]) - an[2] if np.asarray(ok).ravel()[0] else -.02
        sheet(G, [[f(.142 - .058 * v, (u - .5) * (.062 + .020 * v), zt - .006 + .066 * v - .012 * (2 * u - 1) ** 2) for v in np.linspace(0, 1, 9)] for u in np.linspace(0, 1, 13)], .0050, .005)
        G.tube([f(.158 + .022 * a, .034 * b, zt - .004 - .012 * abs(b) - .012 * a) for a, b in ((-1, -1), (-1, 1), (1, 1), (1, -1), (-1, -1), (-1, 1))], 0.0046, .003, sp=2); G.tube([f(.156, -.044, zt - .022), f(.156, 0, zt - .004), f(.156, .044, zt - .022)], .009, .004, sp=4, flat=((0, 0, 1), .5))
    w2 = rag(4, .006, 7); hm = lambda th: w2(th) + np.interp(th, [-PI, -2.0, -1.30, -.70, .0, .60, 1.10, 1.60, 2.2, PI], [.09, .07, .05, .010, .015, .050, .085, .120, .13, .11])                                       # the lip of the outer sheet climbs to his left
    def leaf(th, z): e = np.interp(z, [.62, .74, .90, 1.05, 1.18, 1.30, 1.42, 1.52], [-.24, -.26, -.34, -.46, -.50, -.34, -.10, .0]) + .06 * np.sin(z * 19); u = e - th; on = np.interp(z, [.64, .72, 1.48, 1.58], [0, 1, 1, 0]) * np.clip((th + 1.75) / .3, 0, 1); return on * (.026 * np.clip(u / .04, 0, 1) + .020 * np.exp(-((u - .09) / .08) ** 2) - .024 * np.exp(-((u + .10) / .09) ** 2)) + .026 * np.clip(1 - (z - .36 - hm(th)) / .085, 0, 1) ** 1.8 + .006 * np.sin(z * 17 + 3 * th) * np.interp(z, [.4, .6, .8], [1, .6, 0])
    F_ = [((-1.15, -1.25, -1.35, -1.40), (.010, .044, .056, .060), .16, .36, 1.0), ((-.72, -.90, -.84, -.70), (-.012, -.030, -.034, -.030), .26, .30, 1.), ((.24, .14, .08, .16), (.016, .036, .048, .056), .22, .62, 1.2), ((.58, .50, .46, .56), (-.010, -.020, -.024, -.028), .16, .26, 1.),
          ((.86, .74, .66, .84), (.012, .026, .036, .050), .14, .60, 1.15), ((1.50, 1.45, 1.40, 1.50), (-.018, -.042, -.052, -.070), .36, .20, .9), ((1.98, 1.92, 1.80, 1.92), (.016, .036, .046, .060), .18, .60, 1.2), ((2.62, 2.6, 2.62, 2.7), (-.016, -.034, -.044, -.05), .3, .3, 1.), ((-2.3, -2.3, -2.4, -2.4), (-.016, -.03, -.04, -.05), .3, .4, 1.)]
    fall(G, [(.360, .444, .082, .140, .148), (.46, .440, .076, .132, .142), (.70, .430, .052, .114, .122), (1.10, .426, .022, .094, .104), (1.38, .434, -.020, .088, .100), (1.55, .438, -.055, .078, .096), (1.64, .438, -.075, .055, .080)], F_, hm, .030, .50, .005, None, leaf)
    I_ = [((-1.2, -1.2, -1.25, -1.3), (.02, .03, .04, .05), .4, .5, 1.1), ((-.55, -.55, -.5, -.5), (-.01, -.02, -.03, -.035), .3, .3, 1.), ((.15, .15, .1, .1), (.01, .015, .02, .025), .3, .6, 1.2), ((.85, .85, .9, .9), (-.01, -.02, -.03, -.04), .2, .2, .9), ((1.35, 1.35, 1.35, 1.35), (.02, .03, .045, .06), .3, .5, 1.1), ((2.3, 2.3, 2.3, 2.3), (-.01, -.02, -.03, -.03), .4, .4, 1.)]
    w4 = rag(4, .008, 5); fall(G, [(.305, .436, .088, .128, .138), (.40, .436, .084, .116, .126), (.62, .432, .060, .090, .098)], I_, lambda th: w4(th) + np.interp(th, [-PI, -1.3, -.3, .5, 1.1, 1.7, PI], [.06, .02, .0, -.0, .035, .055, .07]), .024, .44, .004)
    def sag(th, z): u = (z - .98 - .20 * (1 - np.cos(th - 1.15))) * 4.6 + .35 * np.sin(th * 1.7 + .4); r = 1 - np.abs(2 * (u % 1.) - 1); return np.interp(z, [.95, 1.10, 1.30, 1.55, 1.70], [.0, .012, .036, .036, .008]) * (r ** 1.5 - .40)
    w3 = rag(4, .014, 3); corner = lambda th: w3(th) + np.interp(th, [-1.0, -.45, .10, .60, 1.00, 1.30, 1.58, 1.70, 1.95, 2.35, 2.70, 3.1], [.62, .46, .32, .22, .15, .12, .15, .06, .01, .0, .08, .30])
    fall(G, [(.94, .492, .110, .098, .150), (1.16, .512, .092, .114, .165), (1.36, .540, .072, .122, .176), (1.52, .552, .036, .116, .172), (1.64, .526, -.006, .098, .145), (1.72, .488, -.040, .050, .095)], [((.35, .30, .25, .2), (.0, .02, .02, .02), .5, .3, 1.), ((1.65, 1.6, 1.55, 1.5), (0, -.03, -.045, -.05), .35, .3, 1.)], corner, .016, 1.62, .010, (-.75, 2.95), sag)
    for P, r in (([(.400, -.205, 1.640), (.470, -.190, 1.690), (.560, -.090, 1.650), (.630, .030, 1.500), (.640, .090, 1.330)], .020), ([(.430, -.110, 1.722), (.520, -.050, 1.720), (.605, .050, 1.610), (.650, .130, 1.430)], .024)): P = [V(*a) for a in P]; m = len(P); G.tube(P, [r * .3] + [r] * (m - 2) + [r * .3], .034, sp=5, flat=((0, 0, 1), 1.9))
    # hands: the right one holds the edge of the coat at the breast, the left lies against it palm upwards, fingers closing
    M1 = Grid(V(*wrR) + V(-.16, -.17, -.24), V(*wrR) + V(.24, .20, .27), .0030); hand2(M1, wrR, (.42, -.12, .90), (.62, .74, -.10), .275, [(62, 95, 45), (66, 98, 48), (70, 98, 50), (74, 96, 50)], [(.150, -.075, .20), (.135, -.150, .35), (.085, -.200, .47)], -1, fat=1.14)
    M2 = Grid(V(*wrL) + V(-.30, -.22, -.24), V(*wrL) + V(.16, .20, .20), .0030); hand2(M2, wrL, (-.95, -.24, .12), (.10, .42, .90), .275, [(38, 62, 30), (52, 72, 38), (62, 78, 42), (68, 80, 44)], [(.160, -.080, .22), (.150, -.130, .39), (.110, -.135, .53)], 1, fat=1.14)
    wristlace(M1, wrR, elR, 3); wristlace(M2, wrL, elL, 8)
    J = Grid(V(-.12, -.36, 1.72), V(.30, .10, 2.24), .0034); n = V(sx(2.05), sy(2.05) - .030, 0)                                 # the frill under the stock, in five falls
    for i in range(6): z = 2.100 - .046 * i; w_ = .046 + .006 * i - (.012 if i == 5 else 0); y_ = -.078 - .012 * i; e_ = .012 * (-1) ** i; frill(J, lambda u: n + V((u * 2 - 1) * w_ + e_, y_ + .055 * (u * 2 - 1) ** 2, z + .012 * (u * 2 - 1) ** 2), lambda u: (.35 * (u * 2 - 1), -.62, -1), .068, 3 + i % 2, .0165, 60 + i, lambda u: (.8 * (u * 2 - 1), -1, 0.)); J.tube([n + V(0, y_ + .040, z), n + V(0, y_ + .034, z - .04)], [.034, .030], .012)
    J.tube([V(sx(2.1), .0, 2.06), V(sx(2.2), -.025, 2.225)], [.098, .086], .01); J.tube([V(sx(2.1) - .075, -.075, 2.135), V(sx(2.1), -.118, 2.120), V(sx(2.1) + .075, -.075, 2.135)], .010, .008, sp=4); J.tube([V(sx(2.1) - .075, -.070, 2.165), V(sx(2.1), -.110, 2.160), V(sx(2.1) + .075, -.070, 2.165)], .008, .008, sp=4)
    O = V(sx(2.2) + .030, -.100, 2.405); R = rot((0, 0, 1), -17) @ rot((1, 0, 0), 17); H = portrait(O, R); C = hair(H, O, R)
    grids += [(G, "coat", (46000, 8000, 1500), lambda p: .25 + .25 * (p[:, 2] > 1.4)), (H, "head", (10000, 1500, 260), None, lambda p: .062 - ((p - O) @ R[:, 1])), (C, "hair", ("coarse", (.0058, .015, .036)), None), (M1, "hr", (9000, 1300, 200), None), (M2, "hl", (9000, 1300, 200), None), (J, "frill", (5000, 1100, 220), None)]
