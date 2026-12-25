"""Dogs made from numbers: rounded cones and ellipsoids along the bones, melted into one skin; everything a corner needs (normal, bones, way and length of the hair, colour) is a function of the place.
Metres; x ahead, y left, z up from the ground between the feet. The left half is given, the right one is its mirror."""
import numpy as np
BONES = "PEL LOIN CHE NECK1 NECK2 HEAD JAW EARL EARR T1 T2 T3 T4 T5 SCAL HUML RADL MCL PAWL SCAR HUMR RADR MCR PAWR FEML TIBL MTL TOEL FEMR TIBR MTR TOER".split()
B = {n: k for k, n in enumerate(BONES)}; NB = len(BONES)
V = lambda *a: np.array(a, float)
unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
smooth = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
# a small noise that repeats nowhere near: sums of sines turned every way
_r = np.random.default_rng(12); _D = unit(_r.normal(size=(24, 3))); _F = _r.uniform(.7, 1.4, 24); _S = _r.uniform(0, 6.28, 24)
def noise(p, f, o=0):
    p = np.asarray(p) + (0 if not o else unit(_r.normal(size=3) * 0 + np.array([o * 1.7, 3.1, -o]))[None] * 5 * o); return np.sin(p @ (_D * _F[:, None]).T * f + _S).sum(-1) / 3.46
class Part:
    """one piece: a cone from a to b with round ends (ra, rb), pressed flat across by flat (y) or an ellipsoid (rot: pitch, then roll, then yaw in degrees)"""
    def __init__(s, bone, a, b=None, ra=.03, rb=None, k=.02, flat=1., r=None, rot=(0, 0, 0), fur=.01, flow=None, mix=(1, 0, 0), side=False, off=False, kind=0):
        s.bone, s.a, s.b, s.ra, s.rb, s.k, s.flat, s.r = bone, V(*a), None if b is None else V(*b), ra, ra if rb is None else rb, k, flat, None if r is None else V(*r); s.fur, s.flow, s.mix, s.side, s.off = fur, None if flow is None else unit(V(*flow)), V(*mix), side, off; s.kind = kind
        p, q, w = np.radians(rot); cp, sp, cq, sq, cw, sw = np.cos(p), np.sin(p), np.cos(q), np.sin(q), np.cos(w), np.sin(w)
        s.R = np.array([[cw, -sw, 0], [sw, cw, 0], [0, 0, 1]]) @ np.array([[cp, 0, -sp], [0, 1, 0], [sp, 0, cp]]) @ np.array([[1, 0, 0], [0, cq, -sq], [0, sq, cq]])
    def d(s, p):
        if s.r is not None:
            q = (p - s.a) @ s.R; k0 = np.linalg.norm(q / s.r, axis=-1); k1 = np.linalg.norm(q / (s.r * s.r), axis=-1); return np.where(k0 < 1e-6, -s.r.min(), k0 * (k0 - 1) / np.maximum(k1, 1e-9))
        a, b, q = s.a, s.b, p
        if s.flat != 1:
            q = p.copy(); t = np.clip(((p - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1); mid = a[1] + (b[1] - a[1]) * t; q[..., 1] = mid + (p[..., 1] - mid) / s.flat
        ba = b - a; l2 = ba @ ba; rr = s.ra - s.rb; a2 = l2 - rr * rr; il2 = 1 / l2; pa = q - a; y = pa @ ba; z = y - l2; w = pa * l2 - y[..., None] * ba; x2 = (w * w).sum(-1); y2 = y * y * l2; z2 = z * z * l2; k = np.sign(rr) * rr * rr * x2
        d = (np.sqrt(np.maximum(x2 * a2 * il2, 0)) + y * rr) * il2 - s.ra; u = np.sign(z) * a2 * z2 > k; v = np.sign(y) * a2 * y2 < k; d = np.where(v, np.sqrt(x2 + y2) * il2 - s.ra, d); d = np.where(u, np.sqrt(x2 + z2) * il2 - s.rb, d)
        return d * (s.flat if s.flat < 1 else 1)
class Dog:
    def __init__(s, name, parts, joints, step, lumps=None, sole=.0015): s.name, s.parts, s.j, s.step, s.lumps, s.sole = name, parts, joints, step, lumps, sole
    def dist(s, p, each=False):
        q = np.array(p, float); sg = np.where(q[..., 1] < 0, -1., 1.); q[..., 1] = np.abs(q[..., 1]); D = None; L = []
        for c in s.parts:
            d = c.d(q); L.append(d)
            if c.off: D = -smin(-D, d, .003 * s.j["size"]); continue      # taken away
            D = d if D is None else smin(D, d, c.k)
        if s.lumps is not None: D = D - s.lumps(p, q)
        D = np.maximum(D, s.sole - q[..., 2]); return (D, L, sg, q) if each else D
    def normal(s, p, e=.0012): g = np.stack([s.dist(p + V(*[e * (k == j) for j in range(3)])) - s.dist(p - V(*[e * (k == j) for j in range(3)])) for k in range(3)], -1); return unit(g)
    def corners(s, p):
        """normal, bones (4), weights, flow, fur, mix of the three colours"""
        n = s.normal(p, s.step * .4); D, L, sg, q = s.dist(p, True); W = np.zeros((len(p), NB)); keep = [k for k, c in enumerate(s.parts) if not c.off]; L = np.stack([L[k] for k in keep], -1); P = [s.parts[k] for k in keep]; m = L.min(-1, keepdims=True); size = s.j["size"]
        E = np.exp(-np.maximum(L - m, 0) / (np.array([.050 if c.bone in ("CHE", "LOIN", "PEL", "NECK1", "NECK2") else .013 if c.bone in ("EAR", "JAW") else .024 for c in P]) * size));
        E[:, [c.bone in ("CHE", "NECK1", "NECK2") for c in P]] *= 1 - smooth(-.01 * size, .045 * size, q[:, 0] - s.j["HEAD"][0])[:, None]      # the face is all head
        for k, c in enumerate(P):
            b = B[c.bone + "L"] if c.side else B[c.bone]; r = B[c.bone + "R"] if c.side else b; W[np.arange(len(p)), np.where(sg > 0, b, r)] = np.maximum(W[np.arange(len(p)), np.where(sg > 0, b, r)], E[:, k])
        W[W < .02] = 0; o = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, o, 1); w /= w.sum(1, keepdims=True)
        F = np.exp(-np.maximum(L - m, 0) / (.012 * size)); F /= F.sum(1, keepdims=True); fur = F @ np.array([c.fur for c in P]); mix = F @ np.array([c.mix for c in P]); fl = np.array([c.flow if c.flow is not None else unit(c.b - c.a) if c.b is not None else V(-1, 0, -.35) for c in P]); f = F @ fl; f[:, 1] *= sg; f = f - n * (f * n).sum(-1, keepdims=True); f = unit(f)
        kind = np.array([c.kind for c in P])[L.argmin(1)]; c = dict(p=p, n=n, b=o, w=w, flow=f, fur=fur * (kind == 0), mix=mix, kind=kind, bones=W / W.sum(1, keepdims=True), ridge=np.zeros(len(p)), size=size); c["fur"], c["mix"], c["bare"] = s.dress(s, c); c["fur"] = c["fur"] * (kind == 0); return c
def smin(a, b, k):
    if k <= 0: return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k * .25
def skin(dog, lo, hi):
    """the surface as a net: a corner in every cell through which it goes"""
    s = dog.step; N = np.ceil((np.array(hi) - lo) / s).astype(int); ax = [lo[k] + s * np.arange(N[k] + 1) for k in range(3)]; D = np.zeros([n + 1 for n in N], np.float32)
    for i, x in enumerate(ax[0]): G = np.stack(np.meshgrid([x], ax[1], ax[2], indexing="ij"), -1); D[i] = dog.dist(G.reshape(-1, 3)).reshape(D.shape[1:])
    I = D < 0; c = np.zeros([n for n in N], np.uint8)
    for a in (0, 1):
        for b in (0, 1):
            for e in (0, 1): c += I[a:a + N[0], b:b + N[1], e:e + N[2]]
    m = (c > 0) & (c < 8); idx = np.full(m.shape, -1); idx[m] = np.arange(m.sum()); C = np.argwhere(m); P = np.zeros((len(C), 3)); n = np.zeros(len(C))
    for k in range(3):
        for u in (0, 1):
            for v in (0, 1):
                o = [0, 0, 0]; o[(k + 1) % 3] = u; o[(k + 2) % 3] = v; q = C + o; e = q.copy(); e[:, k] += 1; a, b = D[tuple(q.T)], D[tuple(e.T)]; x = (a < 0) != (b < 0); t = a / np.where(x, a - b, 1); r = q.astype(float); r[:, k] += t; P[x] += r[x]; n[x] += 1
    P = P / n[:, None] * s + lo; F = []
    for k in range(3):
        a = I[tuple(slice(0, -1) if j == k else slice(1, -1) for j in range(3))]; b = I[tuple(slice(1, None) if j == k else slice(1, -1) for j in range(3))]; e = np.argwhere(a != b); fl = a[tuple(e.T)]; e = e + [0 if j == k else 1 for j in range(3)]; i, j = (k + 1) % 3, (k + 2) % 3; Q = []
        for u, v in ((1, 1), (0, 1), (0, 0), (1, 0)): q = e.copy(); q[:, i] -= u; q[:, j] -= v; Q.append(idx[tuple(q.T)])
        Q = np.stack(Q, 1); Q[~fl] = Q[~fl][:, ::-1]; F.append(Q)
    F = np.vstack(F)
    for _ in range(3): d = dog.dist(P); P = P - dog.normal(P, s * .4) * np.clip(d, -s, s)[:, None] * .9
    return P, F
