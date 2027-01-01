"""Vehicle bodies as implicit surfaces.  A body is a smooth intersection of side, top, front and rear sheets; a structured cage is shot onto it, then
outlines (glass, lamps, doors, bonnet, arches) are cut along level sets, panels are pulled apart into real V-shaped shut lines, and shading normals come
from the field gradient, so reflections stay clean however the cuts fall.  Car space: s forward, x to the side (one half, mirrored), z up; model space y = -s."""
import numpy as np, bpy, math
from mathutils import Vector
import street_lib as L

def smax(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.maximum(a, b) + h * h * k * .25
def smin(a, b, k): return -smax(-a, -b, k)
def step(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def curve(pts, sm=.03, ext=1.5):
    """C2-ish curve through (x, y) knots: monotone cubic, then gaussian smoothed and tabulated"""
    p = sorted(pts); X = np.array([q[0] for q in p], float); Y = np.array([q[1] for q in p], float); h = np.diff(X); d = np.diff(Y) / h; m = np.empty(len(X)); m[0], m[-1] = d[0], d[-1]
    for i in range(1, len(X) - 1): m[i] = 0 if d[i - 1] * d[i] <= 0 else (h[i] + h[i - 1]) * 3 / ((2 * h[i] + h[i - 1]) / d[i - 1] + (h[i] + 2 * h[i - 1]) / d[i])
    dx = .001; t = np.arange(X[0] - ext, X[-1] + ext, dx); i = np.clip(np.searchsorted(X, t) - 1, 0, len(h) - 1); u = (t - X[i]) / h[i]; y = Y[i] * (1 + 2 * u) * (1 - u) ** 2 + m[i] * h[i] * u * (1 - u) ** 2 + Y[i + 1] * u * u * (3 - 2 * u) + m[i + 1] * h[i] * u * u * (u - 1)
    y = np.where(t < X[0], Y[0] + m[0] * (t - X[0]), np.where(t > X[-1], Y[-1] + m[-1] * (t - X[-1]), y))
    if sm > 0: k = int(3 * sm / dx); w = np.exp(-.5 * (np.arange(-k, k + 1) * dx / sm) ** 2); w /= w.sum(); y = np.convolve(np.pad(y, k, "reflect", reflect_type="odd"), w, "valid")
    return lambda q: np.interp(q, t, y)
def sdpoly(px, py, poly, r=0.):
    """signed distance to a polygon grown by r (negative inside)"""
    P = np.array(poly, float); d = np.full(px.shape, 1e9); ins = np.zeros(px.shape, bool)
    for a, b in zip(P, np.roll(P, -1, 0)):
        e = b - a; wx, wy = px - a[0], py - a[1]; t = np.clip((wx * e[0] + wy * e[1]) / (e @ e), 0, 1); d = np.minimum(d, np.hypot(wx - e[0] * t, wy - e[1] * t)); c = (a[1] > py) != (b[1] > py); xi = a[0] + (py - a[1]) / np.where(b[1] == a[1], 1e-12, b[1] - a[1]) * (b[0] - a[0]); ins ^= c & (px < xi)
    return np.where(ins, -d, d) - r

SEAM = ("SASH", (11, 10, 9))        # inside of a shut line: this tint tells shaders/car.glsl to let it pale when it is narrower than a pixel
class Shell:
    hn = .012      # how far apart the field is felt for its normal
    def __init__(s, field):
        s.f = field; s.V = np.zeros((0, 3)); s.F = np.zeros((0, 3), int); s.lab = np.zeros(0, int); s.names = ["body"]; s.lock = np.zeros(0, bool)
    # ---- geometry helpers
    def grad(s, P, h=.003):
        g = np.empty_like(P)
        for k in range(3): d = np.zeros(3); d[k] = h; g[:, k] = s.f(P + d) - s.f(P - d)
        return g / (2 * h)
    def normal(s, P, h=.003): g = s.grad(P, h); return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)
    def project(s, P, it=3):
        P = P.copy(); z = np.abs(P[:, 1]) < 1e-7
        for _ in range(it): g = s.grad(P); P -= g * (s.f(P) / np.maximum((g * g).sum(1), 1e-6))[:, None] * .95
        P[z, 1] = 0; return P
    def cage(s, S, X, Z, top, box, core, ztc=.28, zcore=.45):
        """shoot grid lines S (along), X (across), Z (0..1 of local height) from a surrounding box toward an inner core"""
        S = np.array(S); zt = lambda q: top(np.clip(q, -box[0] + .2, box[0] - .2)) + .2; zb = -.15; idx, O = {}, []
        def vid(key, p):
            if key not in idx: idx[key] = len(O); O.append(p)
            return idx[key]
        nS, nX, nZ = len(S), len(X), len(Z); quads = []; J = max(j for j in range(nZ) if callable(Z[j])); low = lambda i, j: min(Z[j](S[i]), zb + (Z[j](0.) - zb) / (Z[J](0.) + .12 - zb) * (zt(S[i]) - zb)) if j else zb        # rows given as functions of s run level (or along a crease), the others share out what is left above them
        zrow = lambda i, j: low(i, j) if j <= J else low(i, J) + Z[j] * (zt(S[i]) - low(i, J)); side = lambda i, j: vid(("s", i, j) if 0 < i < nS - 1 else ("e", i, nX - 1, j), (S[i], X[-1], zrow(i, j)))
        topv = lambda i, k: side(i, nZ - 1) if k == nX - 1 else vid(("t", i, k) if 0 < i < nS - 1 else ("e", i, k, nZ - 1), (S[i], X[k], zt(S[i])))
        end = lambda i, k, j: side(i, j) if k == nX - 1 else topv(i, k) if j == nZ - 1 else vid(("e", i, k, j), (S[i], X[k], zrow(i, j)))
        for i in range(nS - 1):
            for j in range(nZ - 1): quads.append((side(i, j), side(i + 1, j), side(i + 1, j + 1), side(i, j + 1)))
            for k in range(nX - 1): quads.append((topv(i, k + 1), topv(i + 1, k + 1), topv(i + 1, k), topv(i, k)))
            bot = lambda i: vid(("b", i), (S[i], 0., zb)) if 0 < i < nS - 1 else end(i, 0, 0)
            quads.append((side(i, 0), bot(i), bot(i + 1), side(i + 1, 0)))
        for k in range(nX - 1):
            for j in range(nZ - 1): quads.append((end(nS - 1, k, j), end(nS - 1, k, j + 1), end(nS - 1, k + 1, j + 1), end(nS - 1, k + 1, j))); quads.append((end(0, k + 1, j), end(0, k + 1, j + 1), end(0, k, j + 1), end(0, k, j)))
        O = np.array(O, float); C = np.empty_like(O); C[:, 0] = np.clip(O[:, 0], -core[0], core[0]) if np.isscalar(core[0]) else np.clip(O[:, 0], *core[0]); C[:, 1] = np.clip(O[:, 1], 0, core[1]); C[:, 2] = np.clip(O[:, 2], zcore, np.maximum(top(C[:, 0]) - ztc, zcore + .02))
        a, b = np.zeros(len(O)), np.ones(len(O))
        for _ in range(34): m = (a + b) / 2; v = s.f(C + (O - C) * m[:, None]); a = np.where(v < 0, m, a); b = np.where(v < 0, b, m)
        P = C + (O - C) * ((a + b) / 2)[:, None]; P[O[:, 1] == 0, 1] = 0; T = []
        for a, b, c, d in quads:
            if len({a, b, c, d}) < 4: q = list(dict.fromkeys((a, b, c, d))); T.append(q) if len(q) == 3 else None; continue
            T += [(a, b, c), (a, c, d)] if np.linalg.norm(P[a] - P[c]) <= np.linalg.norm(P[b] - P[d]) else [(a, b, d), (b, c, d)]
        s.V, s.F = P, np.array(T); n = s.normal(P[s.F].mean(1)); fn = np.cross(P[s.F[:, 1]] - P[s.F[:, 0]], P[s.F[:, 2]] - P[s.F[:, 0]]); bad = (n * fn).sum(1) < 0; s.F[bad] = s.F[bad][:, ::-1]; s.lab = np.zeros(len(s.F), int); s.lock = np.zeros(len(P), bool); return s
    def lid(s, n):
        if n not in s.names: s.names.append(n)
        return s.names.index(n)
    def mask(s, fn=None, labels=("body",)):
        m = np.isin(s.lab, [s.lid(l) for l in labels])
        if fn is not None: c = s.V[s.F].mean(1); m &= fn(c, s.normal(c))
        return m
    def cut(s, g, name=None, labels=("body",), where=None, snap=.2):
        """split triangles of the given panels along g = 0; the negative side becomes panel `name`"""
        M = s.mask(where, labels); val = g(s.V); F = s.F[M]
        if not len(F): return
        def edges(F): e = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); return np.unique(e, axis=0)
        val = np.where(np.abs(val) < 1e-6, 0, val); e = edges(F); c = val[e[:, 0]] * val[e[:, 1]] < 0; e = e[c]
        # move free vertices that lie close to the curve onto it
        best = {}
        for a, b in e:
            t = val[a] / (val[a] - val[b])
            for v, w, q in ((a, b, t), (b, a, 1 - t)):
                lim = .03 if s.lock[v] else snap
                if q < lim and q < best.get(v, (9,))[0] and not (s.V[v, 1] == 0 and s.V[w, 1] != 0): best[v] = (q, w)
        if best:
            iv = np.array(list(best)); q = np.array([best[v][0] for v in iv]); w = np.array([best[v][1] for v in iv]); fr = ~s.lock[iv]; P = s.V[iv] + (s.V[w] - s.V[iv]) * q[:, None]; P = s.project(P)
            for _ in range(2): P = s._onto(P, g)
            s.V[iv[fr]] = P[fr]; val = g(s.V); val = np.where(np.abs(val) < 1e-6, 0, val); val[iv] = 0
        e = edges(F); e = e[val[e[:, 0]] * val[e[:, 1]] < 0]
        if len(e):
            a, b = s.V[e[:, 0]], s.V[e[:, 1]]; lo, hi = np.zeros(len(e)), np.ones(len(e)); sg = np.sign(val[e[:, 0]])
            for _ in range(22): m = (lo + hi) / 2; u = np.sign(g(a + (b - a) * m[:, None])) == sg; lo = np.where(u, m, lo); hi = np.where(u, hi, m)
            P = s.project(a + (b - a) * ((lo + hi) / 2)[:, None]); P = s._onto(P, g); n0 = len(s.V); s.V = np.concatenate([s.V, P]); s.lock = np.concatenate([s.lock, np.zeros(len(P), bool)]); val = np.concatenate([val, np.zeros(len(P))]); mid = {(x, y): n0 + i for i, (x, y) in enumerate(e.tolist())}
        else: mid = {}
        NM = s._split(mid, M); v = val[s.F].sum(1); ins = NM & (v < 0)
        if name: s.lab[ins] = s.lid(name)
        z = val == 0; on = np.zeros(len(s.V), bool); on[np.unique(s.F[NM])] = True; s.lock |= z & on; return s
    def rect(s, gs, name, labels=("body",), where=None):
        """exact cut along several straight lines: split along each, then label what lies on the negative side of all"""
        for g in gs: s.cut(g, None, labels, where)
        c = s.V[s.F].mean(1); m = s.mask(where, labels)
        for g in gs: m &= g(c) < 0
        s.lab[m] = s.lid(name)
    def _split(s, mid, M):
        if not mid: return M
        key = lambda a, b: np.minimum(a, b).astype(np.int64) << 32 | np.maximum(a, b); F = s.F; hit = np.isin(np.stack([key(F[:, 0], F[:, 1]), key(F[:, 1], F[:, 2]), key(F[:, 2], F[:, 0])], 1), np.array([x << 32 | y for x, y in mid], np.int64)).any(1); keep = ~hit; NF, NL, NM = [], [], []      # only the triangles that lose an edge are taken in hand
        for (a, b, c), l, m in zip(F[hit].tolist(), s.lab[hit].tolist(), M[hit].tolist()):
            k = [mid.get((min(p, q), max(p, q))) for p, q in ((a, b), (b, c), (c, a))]; n = sum(x is not None for x in k)
            if n == 0: T = [(a, b, c)]
            elif n == 1:
                i = [x is not None for x in k].index(True); p, q, r = ((a, b, c), (b, c, a), (c, a, b))[i]; T = [(p, k[i], r), (k[i], q, r)]
            elif n == 2:
                i = [x is None for x in k].index(True); p, q, r = ((a, b, c), (b, c, a), (c, a, b))[i]; x, y = k[(i + 1) % 3], k[(i + 2) % 3]; T = [(x, r, y)] + ([(p, q, x), (p, x, y)] if np.linalg.norm(s.V[p] - s.V[x]) < np.linalg.norm(s.V[q] - s.V[y]) else [(p, q, y), (q, x, y)])
            else: x, y, z = k; T = [(a, x, z), (x, b, y), (y, c, z), (x, y, z)]
            NF += T; NL += [l] * len(T); NM += [m] * len(T)
        s.F = np.concatenate([F[keep], np.array(NF, int).reshape(-1, 3)]); s.lab = np.concatenate([s.lab[keep], np.array(NL, int)]); return np.concatenate([M[keep], np.array(NM, bool)])
    def refine(s, maxlen, where=None, labels=("body",), it=3):
        for _ in range(it):
            M = s.mask(where, labels); F = s.F[M]
            if not len(F): return s
            e = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0); d = np.linalg.norm(s.V[e[:, 0]] - s.V[e[:, 1]], axis=1); e = e[d > maxlen]
            if not len(e): return s
            lk = s.lock[e[:, 0]] & s.lock[e[:, 1]]; P = s.project((s.V[e[:, 0]] + s.V[e[:, 1]]) / 2); n0 = len(s.V); s.V = np.concatenate([s.V, P]); s.lock = np.concatenate([s.lock, lk]); s._split({(x, y): n0 + i for i, (x, y) in enumerate(e.tolist())}, np.ones(len(s.F), bool))
        return s
    def copy(s): c = Shell(s.f); c.V, c.F, c.lab, c.names, c.lock = s.V.copy(), s.F.copy(), s.lab.copy(), list(s.names), s.lock.copy(); return c
    def merge(s, into, names):
        for n in names:
            if n in s.names: s.lab[s.lab == s.lid(n)] = s.lid(into)
        return s
    def simplify(s, tol=.0022, ang=2.6, seam=.0015, longest=.9, passes=4, thin=None, slim=None):
        """drop vertices that neither shape nor shading needs: free ones into any neighbour, seam ones along their seam; errors accumulate so nothing drifts"""
        V = [Vector(p) for p in s.V]; N = [Vector(n) for n in s.normal(s.V, s.hn)]; T = [list(t) for t in s.F.tolist()]; lab = s.lab.tolist(); vt = [set() for _ in V]; ea = [0.] * len(V); ed = [0.] * len(V); ca = math.radians(ang); face = 3 * math.cos(min(1.2, ca * 1.6 + .38)); thin = thin or (.012 if ang < 5 else .006); slim = slim or (.05 if ang < 5 else .02); crumb = 4e-6 if ang < 5 else 1e-4      # a splinter that lies wrong way round must not hold its neighbours
        for i, t in enumerate(T):
            for v in t: vt[v].add(i)
        for _ in range(passes):
            done = 0; order = sorted((v for v in range(len(V)) if vt[v]), key=lambda v: min((V[v] - V[w]).length for i in vt[v] for w in T[i] if w != v))
            for v in order:
                ts = vt[v]; nb = {}
                for i in ts:
                    for w in T[i]:
                        if w != v: nb.setdefault(w, []).append(i)
                feat = [w for w, q in nb.items() if len(q) == 1 or lab[q[0]] != lab[q[1]]]
                if len(feat) not in (0, 2): continue
                if feat:
                    a, b = V[feat[0]], V[feat[1]]; e = b - a; t = min(1, max(0, (V[v] - a).dot(e) / max(e.length_squared, 1e-12))); d = (a + e * t - V[v]).length; n = N[feat[0]].lerp(N[feat[1]], t); g = n.angle(N[v], 9)
                    if ed[v] + d > seam or ea[v] + g > ca * 1.4 or e.length > longest: continue
                best = None
                for w in feat or nb:
                    if (V[w] - V[v]).length > longest * .6: continue
                    common = {x for i in vt[w] for x in T[i]} & set(nb); common.discard(w); common.discard(v)
                    if len(common) != len(nb[w]): continue
                    ok = True; new = []; worst = 0
                    for i in ts:
                        t = T[i]
                        if w in t: continue
                        q = [V[w] if x == v else V[x] for x in t]; n = (q[1] - q[0]).cross(q[2] - q[0]); l = max((q[1] - q[0]).length, (q[2] - q[1]).length, (q[0] - q[2]).length); A = n.length
                        if A < 1e-7 or l > longest or A / l < thin or A / (l * l) < slim: ok = False; break
                        n /= A; old = (V[t[1]] - V[t[0]]).cross(V[t[2]] - V[t[0]]); k = [w if x == v else x for x in t]
                        if n.dot(N[k[0]] + N[k[1]] + N[k[2]]) < face or (old.dot(n) <= 0 and old.length > crumb): ok = False; break
                        new.append((q, n, k)); worst = max(worst, l)
                    if not ok: continue
                    if feat: cost = (V[w] - V[v]).length + worst * .3; er = (ed[v] + d, ea[v] + g)
                    else:
                        er = None
                        for q, n, k in new:
                            p = V[v] - n * (V[v] - q[0]).dot(n); A = (q[1] - q[0]).cross(q[2] - q[0]).dot(n); u = [(q[(j + 2) % 3] - q[(j + 1) % 3]).cross(p - q[(j + 1) % 3]).dot(n) / A for j in range(3)]
                            if min(u) < -.02: continue
                            m = N[k[0]] * u[0] + N[k[1]] * u[1] + N[k[2]] * u[2]; c = (ed[v] + abs((V[v] - q[0]).dot(n)), ea[v] + m.angle(N[v], 9)); er = c if er is None or c[1] < er[1] else er
                        if er is None or er[0] > tol or er[1] > ca: continue
                        cost = er[1] / ca + er[0] / tol + worst * .5
                    if best is None or cost < best[0]: best = (cost, w, er)
                if best is None: continue
                _, w, er = best; ed[w] = max(ed[w], er[0]); ea[w] = max(ea[w], er[1]); done += 1
                for i in list(ts):
                    if w in T[i]:
                        for x in T[i]: vt[x].discard(i)
                        T[i] = None
                    else: T[i] = [w if x == v else x for x in T[i]]; vt[w].add(i)
                vt[v] = set()
            if done < 20: break
        k = [i for i, t in enumerate(T) if t]; F = np.array([T[i] for i in k]); used, inv = np.unique(F, return_inverse=True); s.V = s.V[used]; s.lock = s.lock[used]; s.F = inv.reshape(-1, 3); s.lab = np.array([lab[i] for i in k]); return s
    def _onto(s, P, g):
        """nudge points sideways within the surface until g = 0"""
        P = P.copy(); h = .002; z = np.abs(P[:, 1]) < 1e-7; G = np.empty_like(P)
        for k in range(3): d = np.zeros(3); d[k] = h; G[:, k] = (g(P + d) - g(P - d)) / (2 * h)
        n = s.normal(P); G -= n * (G * n).sum(1)[:, None]; G[z, 1] = 0; P -= np.clip(G * (g(P) / np.maximum((G * G).sum(1), .04))[:, None], -.02, .02); P = s.project(P, 2); P[z, 1] = 0; return P
    def object(s, mats, flush=(), holes=(), recess={}, gap=.0021, depth=.009, grooves=True, well=None, name="body", lip=None, paint="CARPAINT", creased=None):
        """mats: panel -> material spec; flush: groups of panels that share edges without a shut line; holes: panels removed; recess: panel -> inset in metres"""
        grp = list(range(len(s.names)))
        for g in flush:
            ids = [s.lid(n) for n in g if n in s.names]
            for i in ids: grp[i] = grp[ids[0]] if ids else i
        if not grooves:
            hs = [s.lid(h) for h in holes if h in s.names]; grp = [i if i in hs else 0 for i in range(len(s.names))]
        hid = {s.lid(h) for h in holes if h in s.names}; F, lab, V = s.F, s.lab, s.V; N = s.normal(V, s.hn); E = {}; NT = [N] * len(F)
        if creased: NN, pick = creased(V, V[F].mean(1)); NT = [NN[k] for k in pick]      # either side of a crease shades with its own surface
        for i, (a, b, c) in enumerate(F.tolist()):
            for p, q, r in ((a, b, c), (b, c, a), (c, a, b)): E[(p, q)] = (i, r)
        rc = np.zeros(len(V)); shift = {}; border = []; g_of = [grp[l] for l in lab]
        for (p, q), (i, r) in E.items():
            j = E.get((q, p))
            if lab[i] in hid: continue
            if j is None: continue
            if lab[j[0]] in hid: border.append((p, q, i)); continue
            if g_of[i] == g_of[j[0]]: continue
            e = V[q] - V[p]; e /= np.linalg.norm(e) + 1e-9; d = np.cross(N[p] + N[q], e); d /= np.linalg.norm(d) + 1e-9
            for v in (p, q): shift.setdefault((v, g_of[i]), []).append(d)
        rs = {s.lid(k): v for k, v in recess.items() if k in s.names}
        for (p, q), (i, r) in E.items():
            for v in (p, q): rc[v] = max(rc[v], rs.get(lab[i], 0) if grooves else 0)
        vid, P, Nn, faces, fm, loops = {}, [], [], [], [], []; ml = []
        def mi(m):
            if m not in ml: ml.append(m)
            return ml.index(m)
        def vert(p): P.append(p); return len(P) - 1
        def corner(v, l):
            k = (v, grp[l], round(rs.get(l, 0) if grooves else 0, 4))
            if k not in vid:
                p = V[v].copy(); d = shift.get((v, grp[l]))
                if d: u = np.sum(d, 0); u = u / max(np.linalg.norm(u), .35 * len(d)) if len(d) > 1 else u; u = u / (np.linalg.norm(u) + 1e-9); p += u * gap / max(.45, float(np.mean([u @ x for x in d]))); p[1] = 0 if V[v, 1] == 0 else p[1]
                p -= N[v] * k[2]; vid[k] = vert(p)
            return vid[k]
        def face(q, m, n=None): faces.append(q); fm.append(mi(m)); loops.append(n)
        for i, t in enumerate(F.tolist()):
            if lab[i] in hid: continue
            face([corner(v, lab[i]) for v in t], mats.get(s.names[lab[i]], paint), [NT[i][v] for v in t])
        base = {}
        def bott(v):
            if v not in base: base[v] = vert(V[v] - N[v] * max(depth, rc[v]))
            return base[v]
        if grooves:
            for (p, q), (i, r) in E.items():
                j = E.get((q, p))
                if j is None or lab[i] in hid or lab[j[0]] in hid or g_of[i] == g_of[j[0]]: continue
                bare = mats.get("fbump") and any(s.names[k] in ("fbump", "rbump", "sill", "grille") for k in (lab[i], lab[j[0]])) and s.names[lab[i]] != "body"      # bumpers of plastic have edges of plastic
                face([corner(q, lab[i]), corner(p, lab[i]), bott(p), bott(q)], mats["fbump"] if bare else SEAM)
        if well:        # wheel housings: painted lip, dark liner, inner wall
            for p, q, i in border:
                c = min(well["at"], key=lambda w: abs(w - V[p, 0])); xi = well["x"]; a, b = V[p], V[q]; k1 = np.array([1, 0, 1]); lx = well.get("lip", .022); al, bl = a.copy(), b.copy(); al[1] = max(xi, a[1] - lx); bl[1] = max(xi, b[1] - lx); ai, bi = a.copy(), b.copy(); ai[1] = bi[1] = xi; cp, cq = corner(p, lab[i]), corner(q, lab[i])
                if a[1] > xi + 1e-4 or b[1] > xi + 1e-4:
                    va, vb = vert(al), vert(bl); face([cq, cp, va, vb], lip or mats.get(s.names[lab[i]], paint))
                    if al[1] > xi + 1e-4 or bl[1] > xi + 1e-4: face([vert(bl), vert(al), vert(ai), vert(bi)], "DARK")
                face([vert(np.array([c, xi, well["z"]])), vert(bi), vert(ai)], "DARK")
        # mirror, convert to model space (x side, y = -s)
        n = len(P); A = np.array(P); R = np.stack([A[:, 1], -A[:, 0], A[:, 2]], 1); mir = R * [-1, 1, 1]; fc, mm, ln = [], [], []
        for q, m, nn in zip(faces, fm, loops):
            pts = R[q]; ok = [k for k in range(len(q)) if np.linalg.norm(pts[k] - pts[k - 1]) > 1e-5]
            if len(ok) < 3: continue
            a = pts[ok]; fn = np.cross(a[1] - a[0], a[2] - a[0]) + (np.cross(a[2] - a[0], a[3] - a[0]) if len(a) > 3 else 0); l = np.linalg.norm(fn)
            if l < 1e-10: continue
            q = [q[k] for k in ok]; nn = [np.array([nn[k][1], -nn[k][0], nn[k][2]]) for k in ok] if nn else [fn / l] * len(ok); fc.append(q); mm.append(m); ln += nn; fc.append([k + n for k in q[::-1]]); mm.append(m); ln += [x * [-1, 1, 1] for x in nn[::-1]]
        me = bpy.data.meshes.new(name); W = np.concatenate([R, mir]); me.from_pydata([tuple(p) for p in W], [], fc)
        for m in ml: me.materials.append(L.mat(m))
        me.polygons.foreach_set("material_index", mm); me.polygons.foreach_set("use_smooth", [True] * len(fc)); me.use_auto_smooth = True; me.auto_smooth_angle = math.pi; me.normals_split_custom_set([tuple(x) for x in ln]); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
    def surf(s, S, X, Z, ax):
        """points on the body found by shooting along an axis: ax 's+' 's-' 'x' 'z'; pass the two known coordinates"""
        S, X, Z = np.broadcast_arrays(*(np.asarray(q, float) for q in (S, X, Z))); O = np.stack([S, X, Z], -1).reshape(-1, 3); d = {"s+": (1, 0, 0), "s-": (-1, 0, 0), "x": (0, 1, 0), "z": (0, 0, 1)}[ax]; d = np.array(d, float); a, b = np.zeros(len(O)), np.full(len(O), 3.)
        for _ in range(34): m = (a + b) / 2; v = s.f(O + d * m[:, None]); a = np.where(v < 0, m, a); b = np.where(v < 0, b, m)
        return O + d * a[:, None]
