"""Bodies of the birds, made from numbers alone (species.py): rounded sections along a line from the bill to the tail, wings folded and wings spread feather by feather, bill, eyes, legs.
Millimetres; x ahead, y left, z up from the ground between the feet. Every corner knows up to four bones."""
import numpy as np
BONES = "body neck1 neck2 head jaw tailL tailR thighL shankL footL toesL thighR shankR footR toesR armL foreL handL armR foreR handR foldL foldR".split(); B = {n: k for k, n in enumerate(BONES)}
SIZE = 1024      # one picture: rows of it
BODY = (0, 0, 1024, 544); CELL = {}      # name: x0, y0, x1, y1
for k, n in enumerate("P10 P8 P6 P4 P1 PC S1 S4 S7 T1 T2 T3 R1 R3 R6 GCo".split()): CELL[n] = (k % 2 * 512, 544 + k // 2 * 32, k % 2 * 512 + 512, 576 + k // 2 * 32)
for k, n in enumerate("LC1 LC2 LC3 MC1 MC2 MC3 GC1 GC2 GC3 SC1 SC2 SC3 AL UT UV MC4".split()): CELL[n] = (k % 8 * 128, 800 + k // 8 * 64, k % 8 * 128 + 128, 864 + k // 8 * 64)
CELL.update(BILL=(0, 928, 192, 1024), EYE=(192, 928, 256, 992), LEG=(256, 928, 512, 1024), OVER=(512, 928, 682, 1024), OVER2=(682, 928, 853, 1024), UNDER=(853, 928, 1024, 1024), LID=(192, 992, 256, 1024))
KIND = dict(body=0, feather=1, bare=2, eye=3)
def smooth(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def unit(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def spline(K, P, t):      # Catmull-Rom with uneven steps (monotone enough for what is asked of it)
    K, P, t = np.asarray(K, float), np.asarray(P, float), np.asarray(t, float); one = P.ndim == 1; P = P[:, None] if one else P; n = len(K); m = np.zeros_like(P); d = (P[1:] - P[:-1]) / (K[1:] - K[:-1])[:, None]; h = K[1:] - K[:-1]
    m[1:-1] = (d[:-1] * h[1:, None] + d[1:] * h[:-1, None]) / (h[:-1] + h[1:])[:, None]; m[0] = d[0]; m[-1] = d[-1]; i = np.clip(np.searchsorted(K, t, side="right") - 1, 0, n - 2); u = ((t - K[i]) / h[i])[..., None]; H = h[i][..., None]
    r = P[i] * (1 + 2 * u) * (1 - u) ** 2 + m[i] * H * u * (1 - u) ** 2 + P[i + 1] * u * u * (3 - 2 * u) + m[i + 1] * H * u * u * (u - 1); return r[..., 0] if one else r
class Mesh:
    def __init__(s): s.p, s.n, s.uv, s.b, s.w, s.k, s.f = [], [], [], [], [], [], []; s.c = 0
    def add(s, p, n, uv, bones, kind, faces, ao=1.):      # bones: list of (bone, weight array or number); kind: a number, ao: how open the place is
        p = np.asarray(p, float).reshape(-1, 3); m = len(p); W = np.zeros((m, 4)); I = np.zeros((m, 4), int); W4 = np.stack([np.broadcast_to(np.asarray(w, float).reshape(-1) if np.ndim(w) else float(w), m) for _, w in bones], 1); ids = np.array([B[b] if isinstance(b, str) else b for b, _ in bones])
        o = np.argsort(-W4, 1)[:, :4]; q = np.take_along_axis(W4, o, 1); W[:, :q.shape[1]] = q; I[:, :q.shape[1]] = ids[o]; W /= np.maximum(W.sum(1, keepdims=True), 1e-9)
        s.p.append(p); s.n.append(np.asarray(n, float).reshape(-1, 3)); s.uv.append(np.asarray(uv, float).reshape(-1, 2)); s.b.append(I); s.w.append(W); s.k.append(np.stack([np.full(m, kind, float), np.broadcast_to(np.asarray(ao, float).reshape(-1) if np.ndim(ao) else float(ao), m)], 1)); s.f.append(np.asarray(faces, int).reshape(-1, 3) + s.c); s.c += m
    def done(s): return {k: np.concatenate(v) for k, v in dict(p=s.p, n=s.n, uv=s.uv, b=s.b, w=s.w, k=s.k, f=s.f).items()}
def grid(nu, nv, flip=False, closed=False):
    i = np.arange((nu - 1) * nv).reshape(nu - 1, nv)[:, :nv - (0 if closed else 1)]; j = i + 1 if not closed else (i // nv) * nv + (i % nv + 1) % nv; a = np.stack([i, i + nv, j, j, i + nv, j + nv], -1).reshape(-1, 3); return a[:, ::-1] if flip else a
def normals(P, flip=False, wrap=False):      # of a grid of points
    du = np.gradient(P, axis=0); dv = (np.roll(P, -1, 1) - np.roll(P, 1, 1)) if wrap else np.gradient(P, axis=1); n = np.cross(du, dv); return unit(-n if flip else n)
def cell(name, a, b, inset=1.5):      # a, b 0..1 along and across to the place in the picture
    x0, y0, x1, y1 = CELL[name] if isinstance(name, str) else name; return np.stack([(x0 + inset + np.asarray(a) * (x1 - x0 - 2 * inset)) / SIZE, (y0 + inset + np.asarray(b) * (y1 - y0 - 2 * inset)) / SIZE], -1)
class Bird:
    """What can be asked of a species once its numbers are read: points of the skin, of the folded wing, joints."""
    def __init__(s, q):
        s.q = q; o, k = np.array(q["origin"], float), 1. / q["scale"]; s.mm = lambda p: (np.asarray(p, float) - o) * [k, -k]      # from the traced picture to millimetres
        R = np.array(q["rings"], float); s.K = np.arange(len(R), dtype=float); s.T, s.Bt = s.mm(R[:, 0:2]), s.mm(R[:, 2:4]); s.W, s.M, s.E1, s.E2 = R[:, 4], R[:, 5], R[:, 6], R[:, 7]
        t = np.linspace(0, len(R) - 1, 600); mid = (s.skin(t, np.full(600, np.pi / 2))[:, [0, 2]]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(mid, axis=0), axis=1))]; hb = q.get("head_rings", 6); boost = 1 + 1.1 * (1 - smooth(hb - 2, hb + 3, t)); u = np.r_[0, np.cumsum(np.diff(L) * (boost[1:] + boost[:-1]) / 2)]; s.tu, s.tt, s.len = u / u[-1], t, L
    def ring(s, t): g = lambda a: spline(s.K, a, t); return g(s.T), g(s.Bt), np.maximum(g(s.W), .3), np.clip(g(s.M), .2, .85), np.clip(g(s.E1), 1.2, 5), np.clip(g(s.E2), 1.2, 5)
    def skin(s, t, f):      # t along the rings, f 0 back .. pi belly; the left half
        t, f = np.broadcast_arrays(np.asarray(t, float), np.asarray(f, float)); T, Bt, w, m, e1, e2 = s.ring(t); c, d = np.abs(np.cos(f)), np.abs(np.sin(f)); up = f < np.pi / 2; e = np.where(up, 2 / e1, 2 / e2); y = w * d ** e; a = np.where(up, m * (1 - c ** e), m + (1 - m) * c ** e); xz = T + (Bt - T) * a[..., None]; return np.stack([xz[..., 0], y, xz[..., 1]], -1)
    def t_of(s, u): return np.interp(u, s.tu, s.tt)
    def u_of(s, t): return np.interp(t, s.tt, s.tu)
    def spine(s, t):      # weights of body, neck and head along the rings
        a, b, c = s.q["neck"]; h = 1 - smooth(a - 1.6, a + 1.6, t); n2 = (1 - smooth(b - 1.6, b + 1.6, t)) - h; n1 = (1 - smooth(c - 2, c + 2, t)) - n2 - h; n2, n1 = np.maximum(n2, 0), np.maximum(n1, 0); return [("head", h), ("neck2", n2), ("neck1", n1), ("body", np.maximum(1 - h - n1 - n2, 0))]
    def length(s): e = s.mm(s.q["bill"]["top"][-1]) - s.mm(s.q["tail"][1]); return float(np.linalg.norm(e)) / 1000      # bill to tail as it stands, metres
    def joints(s):
        a, b, c = s.q["neck"]; mid = lambda t, f=.5: (lambda T, Bt: T + (Bt - T) * f)(*s.ring(np.array(t))[:2]); q = s.q; J = {}; v = lambda p, y=0.: np.array([p[0], y, p[1]])
        J["body"] = v(mid(q["hip_ring"], .5)); J["neck1"] = v(mid(c, .42)); J["neck2"] = v(mid(b, .42)); J["head"] = v(mid(a, .45)); J["jaw"] = v(s.mm(q["gape"])); J["tailL"] = J["tailR"] = v(s.mm(q["tail"][0]))
        for S, g in (("L", 1), ("R", -1)):
            k, an, ft = (s.mm(q["leg"][i]) for i in range(3)); y = q["leg_y"]; J["thigh" + S] = v(k, g * y); J["shank" + S] = v(an, g * y); J["foot" + S] = v(ft, g * y); J["toes" + S] = v(ft, g * y)
            o = q["open"]; sh = v(s.mm(o["shoulder"]), g * o["y"]); J["arm" + S] = sh; J["fore" + S] = sh + [o["elbow"][0], g * o["elbow"][1], 0]; J["hand" + S] = sh + [o["wrist"][0], g * o["wrist"][1], 0]; J["fold" + S] = v(s.mm(q["shoulder"]), g * q["wing"][2][3] * .6)
        return np.array([J[n] for n in BONES])
def mirrored(p, S): return p * [1, S, 1]
def put(M, b, P, uv, bones, kind, flip=False, ao=1., wrap=False, sides=(1, -1), N=None):      # a grid of points of the left side and its mirror image
    nu, nv = P.shape[:2]; n = normals(P, flip, wrap) if N is None else N; 
    for S in sides: M.add(mirrored(P.reshape(-1, 3), S), mirrored(n.reshape(-1, 3), S), uv, [((x + ("L" if S > 0 else "R")) if x + "L" in B else x, w) for x, w in bones], kind, grid(nu, nv, flip != (S < 0), wrap), ao)
# ---- the folded wing: a curved leaf beside the body on which feathers lie ----------
class Folded:
    def __init__(s, b):
        w = np.array(b.q["wing"], float); s.c = b.mm(w[:, 0:2]); s.h = w[:, 2] / b.q["scale"]; s.yo, s.yt, s.yb = w[:, 3], w[:, 4], w[:, 5]; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(s.c, axis=0), axis=1))]; s.k = L / L[-1]; s.len = L[-1]
    def raw(s, a, v):
        a, v = np.broadcast_arrays(np.asarray(a, float), np.asarray(v, float)); q = lambda x: spline(s.k, x, a); c = q(s.c); d = unit(spline(s.k, s.c, np.clip(a + .02, 0, 1)) - spline(s.k, s.c, np.clip(a - .02, 0, 1))); up = np.stack([d[..., 1], -d[..., 0]], -1); up = np.where(up[..., 1:] < 0, -up, up)
        h, yo, yt, yb = q(s.h), q(s.yo), q(s.yt), q(s.yb); xz = c - up * (v * h)[..., None]; y = np.where(v < 0, yo + (yt - yo) * np.abs(v) ** 2.2, yo + (yb - yo) * np.abs(v) ** 2.2); return np.stack([xz[..., 0], y, xz[..., 1]], -1)
    def at(s, a, v):      # a 0 wrist .. 1 tips, v -1 upper edge .. 1 lower edge, measured along the round of the leaf
        a, v = np.broadcast_arrays(np.asarray(a, float), np.asarray(v, float))
        if not hasattr(s, "tab"):
            A, V = np.meshgrid(np.linspace(0, 1, 49), np.linspace(-1.15, 1.25, 97), indexing="ij"); P = s.raw(A, V); L = np.concatenate([np.zeros((49, 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=-1), 1)], 1); s.tab = np.empty((49, 97, 3)); W = np.linspace(-1.15, 1.25, 97)
            for i in range(49):
                l0, l1 = np.interp([-1, 1], W, L[i]); w = l0 + (W + 1) / 2 * (l1 - l0)
                for k in range(3): s.tab[i, :, k] = np.interp(w, L[i], P[i, :, k])
        from scipy.ndimage import map_coordinates as mc; g = np.stack([np.clip(a, 0, 1) * 48, (np.clip(v, -1.15, 1.25) + 1.15) / 2.4 * 96]); p = np.stack([mc(s.tab[..., k], g, order=1, mode="nearest") for k in range(3)], -1); past = np.clip(a - 1, 0, None)[..., None]; return p + past * s.len * np.array([-.95, -.05, -.3])
    def normal(s, a, v): e = .03; a = np.clip(a, e, 1 - e); n = np.cross(s.at(a + e, v) - s.at(a - e, v), s.at(a, v + e) - s.at(a, v - e)); n = unit(n); return np.where(n[..., 1:2] < 0, -n, n)
def feather(M, place, bones, name, nl, nw, width, lift, camber, sides=(1, -1), droop=0., ao=(.75, 1.), root=.0, under=True):
    """place(s) -> middle line, its outward normal; width(s) half width in mm. One strip of nl by nw corners."""
    s = np.linspace(root, 1, nl); c, n = place(s); d = unit(np.gradient(c, axis=0)); side = unit(np.cross(n, d)); v = np.linspace(-1, 1, nw); w = width(s); P = c[:, None] + side[:, None] * (v[None, :, None] * w[:, None, None]) + n[:, None] * ((lift(s)[:, None] - camber * w[:, None] * v[None] ** 2)[..., None])
    uv = cell(name, np.broadcast_to(s[:, None], (nl, nw)), np.broadcast_to(.5 + .5 * v[None], (nl, nw))); N = normals(P); N = np.where((N * n[:, None]).sum(-1, keepdims=True) < 0, -N, N); a = ao[0] + (ao[1] - ao[0]) * smooth(0, .8, s); bn = [(b, np.repeat(w_, nw) if np.ndim(w_) else w_) for b, w_ in bones(s)]
    f = np.cross(P[1, 0] - P[0, 0], P[0, 1] - P[0, 0]); put(M, None, P, uv, bn, KIND["feather"], flip=bool((f * n[0]).sum() < 0), ao=np.repeat(a, nw), sides=sides, N=N)
def quill(kind):      # half width along a feather, 1 at its widest: the picture's own outline cuts the rest
    return {"flight": lambda s: .30 + .70 * smooth(0, .25, s), "covert": lambda s: .55 + .45 * smooth(0, .5, s)}[kind]
