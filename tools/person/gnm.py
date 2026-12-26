#!/usr/bin/env python3
"""Heads out of Google's GNM Head 4.0 (Apache 2.0, https://github.com/google/GNM; notice in docs/licences/GNM.txt): shape, the three ranges, skin weights, expressions. The model itself (54 MB) stays outside the repository.
usage: gnm.py gnm_head.npz BODY.npz assets/person/face [tools/person/faces/NAME.json ...]      BODY.npz: what base.py makes of the walker's body. Without a name: the head of the model itself, face.bin; else NAME.bin for each (gnm_shape.py: how a file of controls becomes a shape)
Every face has the same corners, pictures' places, bones and names of expressions: which corners stay in a range is chosen once, by what it costs in a dozen different faces and expressions at a time (Garland and Heckbert 1997, summed over the shapes), and a corner that stays keeps its place in the model, so any identity can be put on it.
What was changed against the model: only the skin that can be seen, the front shell of the eyes, teeth, gums and tongue are kept; the neck runs into the neck of our body under the collar; the pictures' places are stretched so that the face has more of them; lashes and brows are added; some fifty expressions with ARKit's names are put together out of its 383."""
import heapq, os, struct, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from skeleton import *
SOLE = .022; SCALE = 1.03; EYE_G = np.array([0, .30314, .09893]); EYE_E = np.array([.0800, 0, 1.6370])      # middle between the eyes, in the model and in our body
NOD = np.radians(11.5); JOINT = np.array([0, .20993, .01756]); REST = np.radians(-2.)      # the model looks up: so much between level and its line from the opening of the ear to the lower rim of the eye; where the skull turns on the neck; people at rest look a little down
MARK = dict(ear_opening=(.0696, .2716, .0266), ear_top=(.082, .3019, .018), ear_lobe=(.0672, .2424, .029), eye_rim_low=(.0319, .2906, .1135), nose_wing=(.0185, .2600, .1240), brow_in=(.0125, .3165, .125), brow_out=(.053, .3215, .100), jaw_corner=(.056, .2130, .040), cheekbone=(.060, .2750, .085), temple=(.066, .3250, .070))      # both sides; looked up as the nearest corner of the skin
KIND = dict(skin=0, eye=1, lash=2, brow=3, teeth=4, mouth=5)
def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def cyc(p): return np.stack([p[..., 2], p[..., 0], p[..., 1]], -1)      # the model looks along +z with y up
def nod(d, a=None): a = NOD if a is None else a; c, s = np.cos(a), np.sin(a); return np.stack([d[..., 0], d[..., 1] * c - d[..., 2] * s, d[..., 1] * s + d[..., 2] * c], -1)
def to_engine(p): return cyc(nod(p - EYE_G) * SCALE) + EYE_E      # the skull; the neck below it: join
class Gnm:
    def __init__(s, path):
        z = np.load(path); s.V = z['template_vertex_positions'].astype(float); s.T = z['triangles'].astype(int); s.U = z['triangle_uvs'].astype(float); s.G = dict(zip([str(x) for x in z['vertex_group_names']], z['vertex_groups'])); s.W = z['skinning_weights'].astype(float); s.J = z['template_joint_positions'].astype(float)
        s.V0 = s.V; s.kept = {}; s.B = z['vertex_identity_basis']; s.bn = [str(x) for x in z['identity_names']]; s.E = z['expression_basis']; s.en = [str(x) for x in z['expression_names']]; s.mirror = z['mirror_indices'].astype(int); s.finer()
    def finer(s):
        """the outer side of the ears with four triangles for one: folds 5 mm wide need corners closer than the 3 mm of the model. New corners lie in the middle of edges, on the curve through the corners round them (butterfly, Dyn et al. 1990), and are a fixed mixture of old ones, so every shape and expression carries them along"""
        from gnm_ear import front, MID
        s.n0, s.T0 = len(s.V), s.T; f, _ = front(s, s.V); near = (np.abs(s.V[:, 0]) > .05) & (np.linalg.norm(s.V[:, 1:] - MID, axis=1) < .037) & (f > .25); pick = near[s.T].all(1) & s.on('skin'); of = {}
        for t, r in enumerate(s.T):
            if near[r].any(): [of.setdefault((min(r[k], r[k - 2]), max(r[k], r[k - 2])), []).append((t, r[k - 1])) for k in range(3)]
        new = {}; I, W = [], []
        for t in np.nonzero(pick)[0]:
            for k in range(3):
                a, b = sorted((s.T[t, k], s.T[t, (k + 1) % 3]))
                if (a, b) in new: continue
                new[a, b] = s.n0 + len(I); i, w = [a, b], [.5, .5]; opp = [c for _, c in of[a, b]]; wing = [[c for _, c in of.get((min(e, o), max(e, o)), []) if c not in (a, b)] for o in opp for e in (a, b)]
                if len(opp) == 2 and all(len(x) == 1 for x in wing): i += opp + [x[0] for x in wing]; w += [.125] * 2 + [-.0625] * 4
                I.append(i + [a] * (8 - len(i))); W.append(w + [0] * (8 - len(w)))
        s.mix = np.array(I), np.array(W); more = lambda A, ax: np.concatenate([A, sum(np.take(A, s.mix[0][:, k], ax) * s.mix[1][:, k].astype(A.dtype).reshape([-1 if d == ax else 1 for d in range(A.ndim)]) for k in range(8))], ax); half = lambda A, ax: np.concatenate([A, (np.take(A, s.mix[0][:, 0], ax) + np.take(A, s.mix[0][:, 1], ax)) * A.dtype.type(.5)], ax)
        T, U, keep = [], [], np.ones(len(s.T), bool)
        for t, r in enumerate(s.T):
            m = [new.get((min(r[k], r[(k + 1) % 3]), max(r[k], r[(k + 1) % 3]))) for k in range(3)]; n = sum(x is not None for x in m)
            if not n: continue
            keep[t] = False; u = s.U[t]; k = next(k for k in range(3) if m[k] is not None and (n != 2 or m[k - 1] is None)); a, b, c = r[k], r[(k + 1) % 3], r[(k + 2) % 3]; x, y, z = m[k], m[(k + 1) % 3], m[(k + 2) % 3]; ua, ub, uc = u[k], u[(k + 1) % 3], u[(k + 2) % 3]; ux, uy, uz = (ua + ub) / 2, (ub + uc) / 2, (uc + ua) / 2
            if n == 1: t_ = [(a, x, c), (x, b, c)]; u_ = [(ua, ux, uc), (ux, ub, uc)]
            elif n == 2: t_ = [(x, b, y), (a, x, y), (a, y, c)]; u_ = [(ux, ub, uy), (ua, ux, uy), (ua, uy, uc)]
            else: t_ = [(a, x, z), (x, b, y), (z, y, c), (x, y, z)]; u_ = [(ua, ux, uz), (ux, ub, uy), (uz, uy, uc), (ux, uy, uz)]
            T += t_; U += u_
        s.T = np.concatenate([s.T[keep], np.array(T)]); s.U = np.concatenate([s.U[keep], np.array(U)]); s.V = s.V0 = more(s.V, 0); s.B = more(s.B, 1); s.E = more(s.E, 1); s.G = {k: half(v, 0) for k, v in s.G.items()}; s.W = half(s.W, 1)
        from scipy.spatial import cKDTree
        s.mirror = np.concatenate([s.mirror, s.n0 + cKDTree(s.V[s.n0:]).query(s.V[s.n0:] * [-1, 1, 1])[1]])
    def settle(s, V):
        """the corners between once more in the middle of theirs"""
        V = V.copy(); V[s.n0:] = (V[s.mix[0]] * s.mix[1][:, :, None]).sum(1); return V
    def on(s, g, all_=True): m = s.G[g] > .5; return m[s.T].all(1) if all_ else m
    def once(s, k, f):
        """which corners something is made of: looked up on the model as it comes, the same for every face"""
        if k not in s.kept: V, s.V = s.V, s.V0; s.kept[k] = f(); s.V = V
        return s.kept[k]
    def become(s, V):
        """from now on the head of somebody else"""
        s.V = V; s.__dict__.pop('asleep', None); s.__dict__.pop('rim', None)
def warp(U):
    """places in the picture: the face gets more of it, neck and back of the head less. The same for all"""
    u = np.interp(U[..., 0], [0, .15, .35, .65, .85, 1], [0, .10, .27, .73, .90, 1]); v = np.interp(U[..., 1], [0, .30, .42, .70, .78, 1], [0, .13, .27, .79, .87, 1]); return np.stack([u, v], -1)
def vnormals(V, T, n=None):
    f = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); N = np.zeros_like(V); [np.add.at(N, T[:, k], f) for k in range(3)]; return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-15)
# ---- fewer triangles ----------------------------------------------------------------
def reduce_mesh(shapes, T, UI, UV, weight, goal, mirror=None, border=True):
    """shapes: K x N x 3 places of the same corners; T: triangles, UI: number of the picture place of each of their corners (into UV); weight: per corner. Half-edge collapses: a corner goes, another stays where it is"""
    K, N = shapes.shape[:2]; X = np.concatenate([shapes, np.ones((K, N, 1))], 2); T = T.copy(); UI = UI.copy(); alive = np.ones(len(T), bool); Q = np.zeros((N, K, 4, 4))
    a, b, c = (shapes[:, T[:, k]] for k in range(3)); n = np.cross(b - a, c - a); l = np.linalg.norm(n, axis=2, keepdims=True); n = n / np.maximum(l, 1e-15); P = np.concatenate([n, -(n * a).sum(2, keepdims=True)], 2); q = np.einsum('kti,ktj->tkij', P, P) * (l[:, :, 0].T[:, :, None, None] * .5)
    for k in range(3): np.add.at(Q, T[:, k], q)
    of = [set() for _ in range(N)]
    for t, r in enumerate(T):
        for v in r: of[v].add(t)
    edge = {}
    for t, r in enumerate(T):
        for k in range(3): i, j = r[k], r[(k + 1) % 3]; edge.setdefault((min(i, j), max(i, j)), []).append((t, k))
    nuv = [set() for _ in range(N)]
    for t in range(len(T)):
        for k in range(3): nuv[T[t, k]].add(UI[t, k])
    # an open edge or a seam of the picture: a wall upright on it keeps it in place, and its corners go along it only
    hard = [set() for _ in range(N)]
    for (i, j), ts in edge.items():
        seam = len(ts) == 2 and len({UI[t][list(T[t]).index(i)] for t, _ in ts}) + len({UI[t][list(T[t]).index(j)] for t, _ in ts}) > 2
        if len(ts) == 1 or seam:
            hard[i].add(j); hard[j].add(i); d = shapes[:, j] - shapes[:, i]; m = n[:, ts[0][0]]; w = np.cross(d, m); w /= np.maximum(np.linalg.norm(w, axis=1, keepdims=True), 1e-15); p = np.concatenate([w, -(w * shapes[:, i]).sum(1, keepdims=True)], 1); q = np.einsum('ki,kj->kij', p, p) * ((d ** 2).sum(1)[:, None, None] * 3); Q[i] += q; Q[j] += q
    Q *= weight[:, None, None, None]; ver = np.zeros(N, int); gone = np.zeros(N, bool); heap = []
    def around(i): s = set(); [s.update(T[t]) for t in of[i]]; s.discard(i); return s
    def cost(i, j): x = X[:, j]; e = np.einsum('ki,kij,kj->', x, Q[i], x) / K; return e + 1e-9 * ((shapes[0, i] - shapes[0, j]) ** 2).sum() * weight[i]
    def push(i):
        for j in around(i):
            for a, b in ((i, j), (j, i)):
                if not hard[a] or b in hard[a]: heapq.heappush(heap, (cost(a, b), a, b, ver[a], ver[b]))
    for (i, j) in edge:
        for a, b in ((i, j), (j, i)):
            if not hard[a] or b in hard[a]: heap.append((cost(a, b), a, b, 0, 0))
    heapq.heapify(heap); left = len(T)
    def can(i, j):
        if gone[i] or gone[j] or (hard[i] and (j not in hard[i] or len(hard[i]) != 2)): return False
        both = of[i] & of[j]
        if not both or len(around(i) & around(j)) != len(both): return False
        for t in of[i] - both:
            r = T[t]; k = list(r).index(i); p = shapes[:, r[(k + 1) % 3]]; q = shapes[:, r[(k + 2) % 3]]; a = np.cross(p - shapes[:, i], q - shapes[:, i]); b = np.cross(p - shapes[:, j], q - shapes[:, j]); la, lb = np.linalg.norm(a, axis=1), np.linalg.norm(b, axis=1); d = ((a * b).sum(1) / np.maximum(la * lb, 1e-20))
            if (d < .35).any() or (lb < 1e-9).any(): return False
            e = max(((q[0] - p[0]) ** 2).sum(), ((p[0] - shapes[0, j]) ** 2).sum(), ((q[0] - shapes[0, j]) ** 2).sum())
            if lb[0] < .10 * e: return False      # no needles
        return True
    def do(i, j):
        nonlocal left
        both = of[i] & of[j]; to = {}
        for t in both: r = list(T[t]); to[UI[t][r.index(i)]] = UI[t][r.index(j)]
        for t in both:
            alive[t] = False; left -= 1
            for v in T[t]: of[v].discard(t)
        for t in list(of[i]):
            k = list(T[t]).index(i); T[t, k] = j; UI[t, k] = to.get(UI[t, k], next(iter(to.values()))); of[j].add(t)
        of[i] = set(); gone[i] = True; Q[j] += Q[i]
        if hard[i]:
            o = [x for x in hard[i] if x != j]
            for x in hard[i]: hard[x].discard(i)
            for x in o: hard[x].add(j); hard[j].add(x)
        ver[j] += 1; push(j)
    while left > goal and heap:
        c, i, j, vi, vj = heapq.heappop(heap)
        if gone[i] or gone[j] or vi != ver[i] or vj != ver[j] or not can(i, j): continue
        do(i, j)
        if mirror is not None:
            a, b = mirror[i], mirror[j]
            if a != i and a >= 0 and b >= 0 and not gone[a] and not gone[b] and b in around(a) and can(a, b): do(a, b)
    return T[alive], UI[alive]
# ---- expressions ----------------------------------------------------------------------
def fit(g, want, lam, names):
    """weights of the directions whose names begin so, for which some corners go where they are wanted and the rest does what goes with it in people (each direction has the spread 1 there). want: (corners, way, weight)"""
    use = [k for k, s in enumerate(g.en) if any(s.startswith(n) for n in names)]; A, y = [], []
    for idx, d, w in want: idx = np.asarray(idx); A.append((g.E[use][:, idx] * w).reshape(len(use), -1).T); y.append((np.broadcast_to(d, (len(idx), 3)) * w).ravel())
    A = np.concatenate(A) * 1000; y = np.concatenate(y) * 1000; c = np.linalg.solve(A.T @ A + lam * np.eye(len(use)), A.T @ y); return np.tensordot(c, g.E[use], 1), np.abs(c).max()
def margins(g, side): return g.once('lids%d' % side, lambda: margins_(g, side))
def margins_(g, side):
    """edge of the lids: corners of the outer skin beside the lining of the socket. -> upper, lower, each from the nose outwards"""
    inn = g.G['eye_sockets'] > .5; out = (g.G['skin_exterior'] > .5) & ~inn; m = np.zeros(len(g.V), bool); sk = g.on('skin'); t = g.T[sk]
    for k in range(3):
        for j in range(3): m[t[:, k][inn[t[:, j]]]] = True
    m &= ~inn & (g.V[:, 0] * side > 0) & (g.V[:, 1] > .28) & (np.abs(g.V[:, 0]) < .06); i = np.nonzero(m)[0]; x = g.V[i, 0] * side; a, b = i[np.argmin(x)], i[np.argmax(x)]; t = (x - g.V[a, 0] * side) / ((g.V[b, 0] - g.V[a, 0]) * side); line = g.V[a, 1] + t * (g.V[b, 1] - g.V[a, 1]); up = i[g.V[i, 1] > line + 1e-5]; lo = i[g.V[i, 1] < line - 1e-5]; o = lambda q: q[np.argsort(g.V[q, 0] * side)]; return o(up), o(lo), a, b
def ball(g, side): m = g.on('left_eye' if side > 0 else 'right_eye', False) & g.on('eye_exteriors', False) & (g.V0[:, 2] < .105); back = g.V[m]; A = np.c_[2 * back, np.ones(len(back))]; s = np.linalg.lstsq(A, (back ** 2).sum(1), rcond=None)[0]; return s[:3], np.sqrt(s[3] + (s[:3] ** 2).sum())
def clear(g, V, side, gap=.00025, ahead=False):
    """lids slide over the eye, not through it: over the cornea too"""
    from scipy.spatial import cKDTree
    m = g.on('left_eye' if side > 0 else 'right_eye', False) & g.on('eye_exteriors', False); idx = np.nonzero(m)[0]; c, R = ball(g, side); n = vnormals(g.V, g.T)[idx]; n *= np.sign(((g.V[idx] - c) * n).sum(1, keepdims=True)); near = np.nonzero((g.G['skin'] > .5) & (np.linalg.norm(V - c, axis=1) < R + .004) & (V[:, 2] > c[2]))[0]; V = V.copy()
    _, j = cKDTree(g.V[idx]).query(V[near], k=4); d = ((V[near][:, None] - g.V[idx][j]) * n[j]).sum(2).mean(1); up = np.maximum(gap - d, 0); r = V[near] - c; l = np.linalg.norm(r, axis=1, keepdims=True); r /= l; V[near] += (np.array([0, 0, 1.]) if ahead else r) * up[:, None]
    # the lining goes behind the ball at once: only its first bit, the wet edge of the lids, is seen
    if not hasattr(g, 'rim'): g.rim = cKDTree(g.V[np.concatenate(margins(g, 1) [:2] + margins(g, -1)[:2])]).query(g.V)[0]
    in_ = (g.G['eye_sockets'][near] > .5) & (g.rim[near] > .0007); V[near[in_]] = c + r[in_] * np.minimum(l[in_], R - .0008); return V
def expressions(g):
    out = {}; V = g.V; sk = np.nonzero(g.G['skin_exterior'] > .5)[0]; quiet = lambda m, w: (np.nonzero(m)[0], 0, w)
    for side, L in ((1, 'Left'), (-1, 'Right')):
        up, lo, a, b = margins(g, side); x = V[up, 0] * side; to = np.stack([V[up, 0], np.interp(x, np.r_[V[a, 0] * side, V[lo, 0] * side, V[b, 0] * side], np.r_[V[a, 1], V[lo, 1], V[b, 1]]) - .0002, np.interp(x, np.r_[V[a, 0] * side, V[lo, 0] * side, V[b, 0] * side], np.r_[V[a, 2], V[lo, 2], V[b, 2]]) + .0004], 1)
        d, m = fit(g, [(up, to - V[up], 1.), (lo, [0, .0006, 0], .5), ([a, b], 0, .5)], .35, ['left_eye' if side > 0 else 'right_eye']); W = V + d
        # the closed lid is laid on the ball by hand: its edge along that of the lower lid and a little over it, from there up to the crease one smooth curve
        from scipy.spatial import cKDTree
        P0 = np.r_[[V[a]], V[up], [V[b]]]; f = np.linspace(0, len(P0) - 1, 600); fi = np.minimum(f.astype(int), len(P0) - 2); f = (f - fi)[:, None]; Pm = g.V0[np.r_[a, up, b]]; du = cKDTree(Pm[fi] * (1 - f) + Pm[fi + 1] * f).query(g.V0)[0]; above0 = g.V0[:, 1] - np.interp(g.V0[:, 0] * side, Pm[:, 0] * side, Pm[:, 1]); c, R = ball(g, side); W = V + d
        lid = (g.G['skin_exterior'] > .5) & ~(g.G['eye_sockets'] > .5) & (above0 > -1e-6) & (g.V0[:, 0] * side > .008) & (g.V0[:, 2] > .06); fr = np.clip((W[:, 0] - W[a, 0]) / (W[b, 0] - W[a, 0]), 0, 1); TOP = .0100; EDGE = .0009
        el = lambda q: np.arctan2(q[:, 1] - c[1], q[:, 2] - c[2]); q = W[np.r_[a, lo, b]]; x = lambda q: (q[:, 0] - c[0]) * 100; low = np.polyfit(x(q), el(q), 4, w=np.r_[3, np.ones(len(lo)), 3]); lowr = np.polyfit(x(q), np.hypot(q[:, 1] - c[1], q[:, 2] - c[2]), 4, w=np.r_[3, np.ones(len(lo)), 3]); q = W[lid & (np.abs(du - TOP) < .0016) & (fr > .02) & (fr < .98)]; top = np.polyfit(x(q), el(q), 3); far = np.polyfit(x(q), np.hypot(q[:, 1] - c[1], q[:, 2] - c[2]), 3)
        X_ = x(W); t = np.clip((du - EDGE) / (TOP - EDGE), 0, 1); e0 = np.polyval(low, X_); e = np.where(du < EDGE, e0 + .012 - .036 * du / EDGE, e0 - .024 + (np.polyval(top, X_) - e0 + .024) * t); bump = .0010 * np.exp(-(e ** 2 + (X_ / 100 / R) ** 2) / .16); over = .0014 * smooth(0, EDGE, du); r = np.sqrt(np.maximum((R + .0003 + bump + over) ** 2 - (X_ / 100) ** 2, 1e-6)); r = np.maximum(r, np.polyval(lowr, np.clip(X_, x(W[[a, b]]).min(), x(W[[a, b]]).max())) + .0001 + over * (.35 + .65 * np.sin(np.pi * fr))); s_ = smooth(.15, 1, t); r = r * (1 - s_) + np.polyval(far, X_) * s_
        Q = np.stack([W[:, 0], c[1] + r * np.sin(e), c[2] + r * np.cos(e)], 1); k = lid * smooth(TOP + .0015, TOP - .0025, du) * smooth(.0, .05, fr) * smooth(1., .95, fr); W = clear(g, W + (Q - W) * k[:, None], side, ahead=True); W = spread(g, W, lid * smooth(.0140, .0100, du) * smooth(EDGE, .0022, du), 6)
        out['eyeBlink' + L] = W - V; print('blink', L, 'largest weight %.1f' % m, 'gap left mm', np.round(np.abs((V + d)[up, 1] - to[:, 1]).max() * 1000, 2))
    x = g.V0[:, 0]; lip = (g.G['upper_lip'] > .5) | (g.G['lower_lip'] > .5); li = np.nonzero(lip)[0]; ends = [li[np.argmax(x[li])], li[np.argmin(x[li])]]
    # the smile: corners out, up and back; cheeks and the folds beside the nose follow as they do in people
    w = [(np.array([ends[0]]), [.0085, .0075, -.0050], 3.), (np.array([ends[1]]), [-.0085, .0075, -.0050], 3.), quiet((g.G['lower_teeth_and_gums'] > .5), .08), quiet((g.G['nose_region'] > .5) & (np.abs(x) < .008), .15)]
    d, m = fit(g, w, 3., ['lower_face']); print('smile largest weight %.1f' % m, 'corner mm', np.round(d[ends] * 1000, 1).tolist())
    for side, L in ((1, 'Left'), (-1, 'Right')): out['mouthSmile' + L] = d * smooth(-.011, .011, x * side)[:, None]
    # the jaw turns about its joints before the ears
    ear = landmarks(g); ear = [ear['ear_opening_l'], ear['ear_opening_r']]; P = np.array([0, .262, .028]) + ((V - g.V0)[ear].mean(0) * [0, 1, 1]); an = np.radians(11.5); r = V - P; turned = np.stack([r[:, 0], r[:, 1] * np.cos(an) - r[:, 2] * np.sin(an), r[:, 1] * np.sin(an) + r[:, 2] * np.cos(an)], 1) - r + [0, -.0005, .002]
    teeth = np.nonzero(g.G['lower_teeth_and_gums'] > .5)[0][::6]; chin = np.nonzero(g.G['chin_region'] > .5)[0]; d, m = fit(g, [(teeth, turned[teeth], .3), (chin, turned[chin], .5), quiet(g.G['upper_teeth_and_gums'] > .5, .1), quiet((g.G['nose_region'] > .5), .15), (ends, turned[ends] * .42 + [0, 0, -.001], 1.2)], 2., ['lower_face']); print('jaw largest weight %.1f' % m, 'chin mm', np.round(d[chin].mean(0) * 1000, 1), 'teeth', np.round(d[teeth].mean(0) * 1000, 1)); ton = g.G['tongue'] > .5; d[ton] = d[teeth].mean(0) * 0 + turned[ton] * 1.05 + [0, -.0025, -.004]; out['jawOpen'] = d
    return out
# ---- on to our body ---------------------------------------------------------------------
class Body:
    def __init__(s, path):
        from scipy.spatial import cKDTree
        z = np.load(path); v = z['v'] + [0, 0, SOLE]; body = [i for i, n in enumerate(z['groups']) if str(n) == 'body']; f = z['f'][np.isin(z['g'], body)][:, :, 0]; f = f[(v[f][:, :, 2] > 1.25).all(1) & (v[f][:, :, 2] < 1.66).all(1) & (np.abs(v[f][:, :, 1]) < .24).all(1)]; H, W = reduce([str(b) for b in z['bones']], z['head'], z['w'], z['v'], z['eye'])
        a = np.stack(np.meshgrid(np.linspace(0, 1, 9), np.linspace(0, 1, 9)), -1).reshape(-1, 2); q = np.stack([(1 - a[:, 0]) * (1 - a[:, 1]), a[:, 0] * (1 - a[:, 1]), a[:, 0] * a[:, 1], (1 - a[:, 0]) * a[:, 1]], 1); s.p = np.einsum('kj,fji->fki', q, v[f]).reshape(-1, 3); s.w = np.einsum('kj,fji->fki', q, W[f]).reshape(-1, W.shape[1]); from bodies import everybody; J, _, parts, _ = everybody()[0]; s.p += J[0] - H[0] - [0, 0, SOLE]; s.tree = cKDTree(s.p)      # where the finished body stands: pack.py moved it over its feet, some 17 mm forward
        a = np.radians(np.arange(-180, 180, 15)); s.rim = np.full(24, 9.)
        for n in ('top_summer', 'top_autumn'): q = parts[n]['r'][0][0]['p']; q = q[np.hypot(q[:, 0] + .013, q[:, 1]) < .11]; b = np.arctan2(q[:, 1], q[:, 0] + .013); s.rim = np.minimum(s.rim, [q[np.cos(b - x) > .985, 2].max() for x in a])      # how high the collars stand, all round
    def collar(s, p): a = np.degrees(np.arctan2(p[:, 1], p[:, 0] + .013)); return np.interp(a, np.arange(-180, 181, 15), np.append(s.rim, s.rim[0]))
    def near(s, p): d, i = s.tree.query(p, k=6); w = 1 / (d + 1e-4); w /= w.sum(1, keepdims=True); return (s.p[i] * w[:, :, None]).sum(1), (s.w[i] * w[:, :, None]).sum(1), d[:, 0]
def wake(g, droop=(0, 0)):
    """the head once level, the eyes must rise in it to look ahead, and the lids go with them: the upper one ends a little over the edge of the iris, the lower one at it, more or less so as this person's are open. droop: degrees by which the upper lid of the own left and right hangs lower"""
    if hasattr(g, 'asleep'): return
    lifts = []; V = g.V.copy(); M = [(margins(g, s), ball(g, s)[0]) for s in (1, -1)]; D = np.zeros_like(V); el = lambda i, c: np.arctan2(V[i, 1] - c[1], V[i, 2] - c[2]); iris = np.radians(23.2); own = V; V0 = g.V0; g.V = V0; C0 = [ball(g, s)[0] for s in (1, -1)]; g.V = own; el0 = lambda i, c: np.arctan2(V0[i, 1] - c[1], V0[i, 2] - c[2])
    for ((up, lo, a, b), c), c0, dr in zip(M, C0, droop):
        want = []; mid = c[0]
        for i, to in ((up, NOD + REST + iris - np.radians(8.5 + dr)), (lo, NOD + REST - iris + np.radians(1.5))):
            j = i[np.argmin(np.abs(V[i, 0] - mid))]; lift = to - el(j, c) + np.clip(.8 * (el(j, c) - el0(j, c0)), -np.radians(6 if i is up else 1.5), np.radians(4)); t = np.clip((V[i, 0] - V[a, 0]) / (V[b, 0] - V[a, 0]), 0, 1); q = V[i] - c; want.append((i, nod(q, -lift * np.sin(np.pi * t) ** .75) - q, 1.)); lifts.append(np.degrees(lift))
        d, m = fit(g, want + [([a, b], [0, .0004, 0], .6)], 1.2, ['left_eye' if c[0] > 0 else 'right_eye']); D += d
    skin = g.G['skin'] > .5; g.asleep = V; g.V = np.where(skin[:, None], V + D, V)
    show = []      # white under the iris makes a stare: where the lower lid hangs lower, the look goes down a little, both eyes alike
    for (_, lo, _, _), c in M: j = lo[np.argmin(np.abs(V[lo, 0] - c[0]))]; show.append(NOD + REST - iris - np.arctan2(g.V[j, 1] - c[1], g.V[j, 2] - c[2]))
    down = np.clip(max(show) + np.radians(.5), 0, np.radians(4)); print('white under the iris', np.round(np.degrees(show), 1), 'look down', np.round(np.degrees(down), 1))
    for s, (_, c) in zip((1, -1), M): m = g.on('left_eye' if s > 0 else 'right_eye', False); g.V[m] = nod(g.V[m] - c, down - NOD - REST) + c
    for s in (1, -1): g.V = clear(g, g.V, s)
    print('lids lifted by', np.round(lifts, 1), 'degrees')
def bite(g):
    """the model's teeth stand edge on edge with gaps between them, which shows as black notches in a smile: the lower ones go back behind the edge of the upper, as in people, and each tooth of the upper row is made as wide as its place"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    V = g.V = g.V.copy(); up = g.G['upper_teeth_and_gums'] > .5; te = g.G['teeth'] > .5; low = (te | (g.G['gums'] > .5)) & ~up; V[low] += [0, .0014, -.0026]; V[g.G['tongue'] > .5] += [0, -.0010, -.0035]
    t = g.T[g.on('teeth')]; t = t[up[t].all(1)]; n, lab = connected_components(coo_matrix((np.ones(len(t) * 2), (np.r_[t[:, 0], t[:, 1]], np.r_[t[:, 1], t[:, 2]])), shape=(len(V),) * 2), directed=False); ids = np.unique(lab[t]); mid = np.array([V[lab == i].mean(0) for i in ids]); o = np.argsort(np.arctan2(mid[:, 0], mid[:, 2] - .080)); ids, mid = ids[o], mid[o]
    for k, i in enumerate(ids):
        m = lab == i; way = mid[min(k + 1, len(ids) - 1)] - mid[max(k - 1, 0)]; way[1] = 0; way /= np.linalg.norm(way); s = (V[m] - mid[k]) @ way; h = (s.max() - s.min()) / 2; q = (s - (s.max() + s.min()) / 2) / h; low_ = smooth(.0045, .0, V[m][:, 1] - V[m][:, 1].min()); wide = 1.05 + .13 * low_ * np.abs(q) ** 2      # squarer at the edge
        V[m] += ((wide - 1) * q * h)[:, None] * way
    m = up & te; V[m, 1] -= .0023 * smooth(.2385, .2315, g.V0[m, 1])      # and a little longer, down to the lower lip
def landmarks(g): return dict(g.once('marks', lambda: landmarks_(g)))
def landmarks_(g):
    """name -> corner of the model; whoever fits a face to a photograph starts from these. l: the person's own left"""
    out = {}; ext = np.nonzero((g.G['skin_exterior'] > .5) & ~(g.G['eye_sockets'] > .5))[0]; ext = ext[ext < g.n0]; near = lambda p, V=g.V: int(ext[np.argmin(((V[ext] - p) ** 2).sum(1))]); lip = lambda n: ext[g.G[n][ext] > .5]; mid = ext[np.abs(g.V[ext, 0]) < .0012]; m = lambda lo, hi: mid[(g.V[mid, 1] > lo) & (g.V[mid, 1] < hi) & (g.V[mid, 2] > .06)]
    for s, q in ((1, 'l'), (-1, 'r')):
        up, lo, a, b = margins(g, s); c = ball(g, s)[0]; out['eye_in_' + q], out['eye_out_' + q] = int(a), int(b)
        for n, i in (('lid_up', up), ('lid_low', lo)): out[n + '_' + q] = int(i[np.argmin(np.abs(g.V[i, 0] - c[0]))])
        for n, p in MARK.items(): out[n + '_' + q] = near(np.array(p) * [s, 1, 1])
        l = np.nonzero((g.G['upper_lip'] > .5) | (g.G['lower_lip'] > .5))[0]; out['mouth_' + q] = near(g.V[l[np.argmax(g.V[l, 0] * s)]])
    for n in [n for n in out if n.endswith('_l')]: out[n[:-1] + 'r'] = int(g.mirror[out[n]])
    M = lambda k, i: out.__setitem__(k, int(i)); i = m(.25, .29); M('nose_tip', i[np.argmax(g.V[i, 2])]); i = m(.30, .33); M('nose_root', i[np.argmin(g.V[i, 2])]); i = m(.248, .262); M('nose_base', i[np.argmin(g.V[i, 2] + .5 * g.V[i, 1])]); i = m(.235, .248); M('lip_top', i[np.argmax(g.V[i, 2])]); i = m(.215, .232); M('lip_low', i[np.argmax(g.V[i, 2])]); i = m(.18, .21); M('chin_front', i[np.argmax(g.V[i, 2])]); i = m(.16, .21); M('chin_low', i[np.argmin(g.V[i, 1] - .8 * g.V[i, 2])]); i = m(.33, .37); M('forehead', i[np.argmin(np.abs(g.V[i, 1] - .350))]); i = ext[np.abs(g.V[ext, 0]) < .0012]; M('crown', i[np.argmax(g.V[i, 1])]); M('back', i[np.argmin(g.V[i, 2] + (g.V[i, 1] < .27) * 9)]); return out
def spread(g, x, keep, turns):
    """a field over the skin made even, where keep is 0 it stays as it is"""
    from scipy.sparse import coo_matrix
    t = g.T; e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]); e = np.concatenate([e, e[:, ::-1]]); A = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(g.V),) * 2).tocsr(); A.data[:] = 1; d = np.maximum(np.asarray(A.sum(1)).ravel(), 1)
    for _ in range(turns): x = x + ((A @ x) / d[:, None] - x) * keep[:, None] * .6
    return x
def join(g, V, body):
    """the skull is level, the neck stays as it was under it and runs into that of the body where the collar begins; bones: the head as the model has it, below as in the body"""
    wh = np.clip(g.W[1] + g.W[2] + g.W[3], 0, 1); below = cyc((V - JOINT) * SCALE) + to_engine(JOINT); sk = (g.G['skin'] > .5) & ~(g.G['mouth_sock'] > .5) & ~(g.G['eye_sockets'] > .5); wh = np.where(sk, spread(g, wh[:, None], sk * 1., 12)[:, 0], wh); P = to_engine(V) * wh[:, None] + below * (1 - wh)[:, None]
    # the model's neck is as wide as an athlete's: slimmer, most of all at the nape, so that the back of the head stands out over it
    y, z = V[:, 1], V[:, 2]; rise = y + .42 * (z - .0176); jaw = smooth(.192, .172, rise); ax = -.012; f = smooth(-.030, .040, z); band = (jaw * f + smooth(.268, .222, y) * (1 - f)) * sk; band = spread(g, band[:, None], sk * 1., 25)[:, 0]; P[:, 1] *= 1 - .095 * band; P[:, 0] -= (P[:, 0] - ax) * np.where(P[:, 0] < ax, .10, .06) * band
    low = P[:, 2] - body.collar(P)      # over the collar
    k = np.where(sk, 1 - smooth(.004, .050, low), 0); to, w, dist = body.near(P); D = (to - P) * k[:, None]; D = spread(g, D, np.where(sk & (k > 0) & (k < 1), 1., 0), 30); n = vnormals(P + D, g.T); deep = spread(g, np.where(sk & (k > 0), .0005 + .0065 * (1 - smooth(-.020, -.005, low)), 0)[:, None], sk * 1., 6); P = P + D - n * deep      # what the clothes cover lies deeper
    w = w.copy(); w[:, ID['head']] = 0; w = np.maximum(w, 0); w[w.sum(1) < 1e-4, ID['neck_01']] = 1; w /= w.sum(1, keepdims=True); w = spread(g, w, np.where(sk, 1., 0), 12); k2 = 1 - smooth(1.50, 1.56, P[:, 2]); neck = np.zeros_like(w); neck[:, ID['neck_01']] = 1; w = w * k2[:, None] + neck * (1 - k2)[:, None]; W = w * (1 - wh)[:, None]; W[:, ID['head']] += wh; inside = ~(g.G['skin'] > .5); W[inside] = 0; W[inside, ID['head']] = 1
    for s, n_ in ((1, 'l'), (-1, 'r')): m = g.on('left_eye' if s > 0 else 'right_eye', False); W[m] = 0; W[m, ID['eye_' + n_]] = 1
    # the skull 16 cm wide over the ears is that of the model (15.5) made 3 % larger; people have 15 to 15.5
    P[:, 1] -= np.sign(P[:, 1]) * .0032 * smooth(.045, .076, np.abs(P[:, 1])) * smooth(1.60, 1.655, P[:, 2]) * (g.G['skin'] > .5); return P, W, k, wh
def openness(P, N, tris, V, dirs=256, size=320):
    """how much of the sky each place sees past the rest of the head, weighed by the cosine: depth pictures of a dense cloud of points from many sides"""
    r = np.random.default_rng(3); a = np.linalg.norm(np.cross(V[tris[:, 1]] - V[tris[:, 0]], V[tris[:, 2]] - V[tris[:, 0]]), axis=1); t = tris[r.choice(len(tris), 500000, p=a / a.sum())]; b = r.random((len(t), 2)); f = b.sum(1) > 1; b[f] = 1 - b[f]; C = V[t[:, 0]] + (V[t[:, 1]] - V[t[:, 0]]) * b[:, :1] + (V[t[:, 2]] - V[t[:, 0]]) * b[:, 1:]; C = np.concatenate([C, V[np.unique(tris)]]); s = np.zeros(len(P)); all_ = np.zeros(len(P)); mid = (C.min(0) + C.max(0)) / 2; R = np.linalg.norm(C - mid, axis=1).max() * 1.01
    for k in range(dirs):
        z = 1 - 2 * (k + .5) / dirs; ph = k * 2.399963; d = np.array([np.sqrt(1 - z * z) * np.cos(ph), np.sqrt(1 - z * z) * np.sin(ph), z]); c = N @ d; m = c > 0
        if not m.any(): continue
        u = np.cross(d, [0, 0, 1.] if abs(d[2]) < .9 else [1., 0, 0]); u /= np.linalg.norm(u); v = np.cross(d, u); F = np.stack([u, v, d]); q = (C - mid) @ F.T; ij = ((q[:, :2] / R * .5 + .5) * (size - 1) + .5).astype(int); D = np.full(size * size, -9.); np.maximum.at(D, ij[:, 1] * size + ij[:, 0], q[:, 2]); p = (P[m] - mid) @ F.T; ij = ((p[:, :2] / R * .5 + .5) * (size - 1) + .5).astype(int).clip(0, size - 1); see = smooth(.0045, .0015, D[ij[:, 1] * size + ij[:, 0]] - p[:, 2]); s[m] += see * c[m]; all_[m] += c[m]
    return s / np.maximum(all_, 1e-9)
def thickness(P, N, tris, V, far=.04):
    """how thick the flesh is, metres: the largest ball that fits in under each place without coming out on another side. (The way straight in along the normal, as it was at first, runs through the whole breadth of an ear from its rim, and no ear let light through)"""
    out = np.full(len(P), far); a, b, c = V[tris[:, 0]], V[tris[:, 1]], V[tris[:, 2]]; m = np.cross(b - a, c - a); m /= np.maximum(np.linalg.norm(m, axis=1, keepdims=True), 1e-12); q = np.concatenate([(a + b + c) / 3] + [(4 * x + y + z) / 6 for x, y, z in ((a, b, c), (b, c, a), (c, a, b))]); m = np.tile(m, (4, 1))
    from scipy.spatial import cKDTree
    tree = cKDTree(q)
    for i, (p, n) in enumerate(zip(P, N)):
        k = np.array(tree.query_ball_point(p - n * far / 2, far / 2), int)
        if not len(k): continue
        w = q[k] - p; deep = -(w @ n); ok = (m[k] @ n < .1) & (deep > .0005)
        if ok.any(): out[i] = min(far, np.partition((w[ok] ** 2).sum(1) / deep[ok], min(2, ok.sum() - 1))[min(2, ok.sum() - 1)])
    return out
# ---- lashes and brows: narrow cards with a few hairs each -----------------------------------
def frames(a, b, c):
    """x along a-b, y towards c"""
    x = b - a; x /= np.linalg.norm(x, axis=-1, keepdims=True); y = c - a; y -= (y * x).sum(-1, keepdims=True) * x; y /= np.maximum(np.linalg.norm(y, axis=-1, keepdims=True), 1e-9); return np.stack([x, y, np.cross(x, y)], -2)
def outside(g):
    """-> f(places): whether they lie outside of the skin round the eyes as this person has it"""
    from scipy.spatial import cKDTree
    t = g.T[g.on('skin_exterior') & (np.abs(g.V[g.T].mean(1) - [0, .305, .09]) < [.07, .035, .06]).all(1)]; c = g.V[t]; n = np.cross(c[:, 1] - c[:, 0], c[:, 2] - c[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12; w = np.array([(a, b, 1 - a - b) for a in (.05, .2, .35, .5, .65, .8) for b in (.05, .2, .35, .5, .65, .8) if a + b < 1]); q = np.einsum('kj,tjx->tkx', w, c).reshape(-1, 3); n = np.repeat(n, len(w), 0); tree = cKDTree(q)
    def f(p, by=.0002): d, i = tree.query(p); return ((p - q[i]) * n[i]).sum(1) > by
    return f
def under_lid(g, v):
    """how far corners of the balls lie below the edge of the upper lid, metres"""
    o = np.zeros(len(v))
    for side in (1, -1): up, _, a, b = margins(g, side); L = g.V[np.r_[a, up, b]]; m = g.V[v, 0] * side > 0; o[m] = np.interp(g.V[v[m], 0] * side, L[:, 0] * side, L[:, 1]) - g.V[v[m], 1]
    return o
def lashes(g, shapes, rng):
    """on every shape the same cards, rooted in the edge of the lids and turned with them. -> places K x n x 3, uv, triangles, normals"""
    P, UV, T, base = [[] for _ in shapes], [], [], 0
    for side in (1, -1):
        up, lo, a, b = margins(g, side); c, R = ball(g, side)
        for line, n, top in ((up, 26, True), (lo, 18, False)):
            line = np.r_[a, line, b]; L = g.V[line]; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; d /= d[-1]; at = np.linspace(.10 if top else .22, .97, n) + rng.uniform(-.006, .006, n); i = np.clip(np.searchsorted(d, at) - 1, 0, len(line) - 2); f = (at - d[i]) / (d[i + 1] - d[i])
            root0 = L[i] * (1 - f)[:, None] + L[i + 1] * f[:, None]
            out = root0 - c; out /= np.linalg.norm(out, axis=1, keepdims=True); x = np.linspace(-1, 1, n) * side; ln = (.0088 if top else .0050) * g.look.get('lashes', 1) * np.interp(at, [0, .3, .75, 1], [.62, .85, 1.05, .75]) * rng.uniform(.88, 1.1, n); wd = (.0030 if top else .0026) * rng.uniform(.9, 1.1, n)
            tilt = np.interp(at, [0, .5, 1], [-.45, .05, .80]) * side; dirn = out * np.array([1, .35, 1]) + np.stack([tilt * .75, np.full(n, -.12 if top else -.50), np.zeros(n)], 1); dirn /= np.linalg.norm(dirn, axis=1, keepdims=True); curl = np.array([0, 1. if top else -.55, 0]); rows = np.array([0, .34, .68, 1.]); across = L[np.clip(i + 1, 0, len(line) - 1)] - L[i]; across /= np.linalg.norm(across, axis=1, keepdims=True); loc = []
            for r in rows: p = dirn * (ln * r)[:, None] + curl * (ln * (.58 if top else .22) * r * r)[:, None] - np.array([0, .0004 if top else -.0002, 0]) * (r == 0) - out * .0003 * (r == 0); w = wd * (1 - .10 * r) / 2; loc += [p - across * w[:, None], p + across * w[:, None]]
            loc = np.stack(loc, 1)      # n x 8 x 3
            if top:      # where the fold of the lid hangs over its edge lashes come out below it, straighter and more ahead: each is let down until it is clear of the skin
                done = np.zeros(n, bool); first = loc.copy(); clear_ = outside(g); mid = np.repeat(rows, 2)[None, :, None] * ln[:, None, None]
                for low in np.arange(0, 1.3, .1):
                    q = first - mid * np.array([0, 1., 0]) * low + mid * (out * [1, 0, 1])[:, None] * .25 * min(low, .6) ; new = root0[:, None] + (q * (np.linalg.norm(first, axis=2, keepdims=True) / np.maximum(np.linalg.norm(q, axis=2, keepdims=True), 1e-9)) if low else q); ok = clear_(new[:, 3:].reshape(-1, 3)).reshape(n, -1).all(1) & ~done; loc[ok] = (new - root0[:, None])[ok]; done |= ok
                loc[~done] = (new - root0[:, None])[~done]; under = np.linalg.norm(loc - first, axis=2).max(1) > .0015; bent = np.zeros(n)
                for lift in (.0034, .0027, .0020, .0013, .0007):      # and before the fold their tips turn up again
                    new = loc.copy(); new[:, 4:6, 1] += lift * .22; new[:, 6:, 1] += lift; ok = under & (bent == 0) & clear_((root0[:, None] + new)[:, 4:].reshape(-1, 3), .0004).reshape(n, -1).all(1); loc[ok] = new[ok]; bent[ok] = lift
                print('tips turned up mm', np.round(bent[under].mean() * 1000, 1) if under.any() else 0, end='; '); print('lashes let down: %d of %d' % ((np.abs(loc - first).max((1, 2)) > 1e-6).sum(), n), 'not clear:', (~done).sum())
            high = lambda r: np.arctan2(r[:, 1] - c[1], np.linalg.norm((r - c)[:, [0, 2]], axis=1))
            for k, V in enumerate(shapes):      # a lid that goes down turns its lashes down, by more than its own way round the eye
                r = V[line[i]] * (1 - f)[:, None] + V[line[i + 1]] * f[:, None]; an = (high(r) - high(root0)) * (1.42 if top else 1.); q = loc.copy(); co, si = np.cos(an)[:, None], np.sin(an)[:, None]; q[..., 1], q[..., 2] = loc[..., 1] * co + loc[..., 2] * si, loc[..., 2] * co - loc[..., 1] * si; P[k].append((r[:, None] + q).reshape(-1, 3))
            v0 = rng.integers(0, 4, n) if top else 4 + rng.integers(0, 4, n)
            for q in range(n):
                fl = rng.random() < .5; u0, u1 = (v0[q] + (.02 if fl else .98)) / 8, (v0[q] + (.98 if fl else .02)) / 8; UV += [(u, .5 + .49 * r) for r in rows for u in (u0, u1)]; T += [(base + 2 * r + x, base + 2 * r + y, base + 2 * r + z) for r in range(3) for x, y, z in ((0, 1, 3), (0, 3, 2))]; base += 8
    return [np.concatenate(p) for p in P], np.array(UV), np.array(T)
def browof(b):
    """the brow of a person: wide, long, high (mm), arch (mm), gap (mm nearer to or farther from the middle), dense"""
    q = {k: np.array(v) for k, v in BROW.items()}; t = np.linspace(0, 1, 6); q['x'] = q['x'][0] + b.get('gap', 0) * .001 + (q['x'] - q['x'][0]) * b.get('long', 1); q['y'] = q['y'] + .001 * (b.get('high', 0) + b.get('arch', 0) * (np.interp(t, [0, .62, 1], [-.35, 1, -.5]))); q['w'] = q['w'] * b.get('wide', 1); q['dense'] = b.get('dense', 1); return q
BROW = dict(x=[.0105, .016, .026, .036, .0455, .0525], y=[.3185, .3205, .3225, .3240, .3215, .3165], w=[.0036, .0046, .0046, .0038, .0026, .0010])      # its middle line and half width in the model, by the way from the nose (skin.py of the head paints the same)
def onskin(g, V, xy, side):
    """places on the front of the face over (x, y): triangle and shares"""
    t = g.T[g.on('skin_exterior') & (V[g.T][:, :, 1] > .300).all(1) & (V[g.T][:, :, 1] < .340).all(1) & (V[g.T][:, :, 2] > .07).all(1)]; a, b, c = (V[t[:, k]][:, :2] for k in range(3)); D = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1]); tri, sh = [], []
    for p in xy: w1 = ((p[0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (p[1] - a[:, 1])) / D; w2 = ((b[:, 0] - a[:, 0]) * (p[1] - a[:, 1]) - (p[0] - a[:, 0]) * (b[:, 1] - a[:, 1])) / D; s = np.minimum(np.minimum(w1, w2), 1 - w1 - w2); k = np.argmax(s); tri.append(t[k]); sh.append((1 - w1[k] - w2[k], w1[k], w2[k]))
    return np.array(tri), np.array(sh)
def browdir(t, h):
    """way of the hairs in the plane of the face, t from the nose (0) to the temple (1), h from the lower edge (-1) to the upper (1)"""
    a = np.interp(t, [0, .12, .35, .7, 1], [1.45, 1.05, .52, .18, -.30]) - .38 * h * np.interp(t, [0, .3, 1], [.2, 1, 1]); return np.cos(a), np.sin(a)
def brows(g, shapes, rng, n=44):
    B = browof(g.look.get('brows', {})); wide = min(1.25, max(.55, B['dense'] ** .5))
    P, UV, T, base = [[] for _ in shapes], [], [], 0
    for side in (1, -1):
        t = .22 + .72 * (np.arange(n) + rng.random(n)) / n; h = rng.uniform(-.95, .75, n); X = np.interp(t, np.linspace(0, 1, 6), B['x']); Y = np.interp(X, B['x'], B['y']) + h * np.interp(X, B['x'], B['w']); dx, dy = browdir(t, h); ln = np.interp(t, [0, .2, .7, 1], [.0060, .0078, .0074, .0050]) * rng.uniform(.8, 1.15, n); tri, sh = onskin(g, g.V0, np.stack([X * side, Y], 1), side); N0 = vnormals(g.V, g.T); no = np.einsum('ni,nij->nj', sh, N0[tri]); no /= np.linalg.norm(no, axis=1, keepdims=True); d = np.stack([dx * side, dy, np.zeros(n)], 1); d -= (d * no).sum(1, keepdims=True) * no; d /= np.linalg.norm(d, axis=1, keepdims=True); ac = np.cross(no, d); loc = []
        for r, lift in ((0, -.0002), (.5, .0009), (1., .0007)): w = .0011 * wide * (1 - .15 * r); loc += [d * (ln * r)[:, None] + no * lift - ac * w, d * (ln * r)[:, None] + no * lift + ac * w]
        loc = np.stack(loc, 1); F0 = frames(g.V[tri[:, 0]], g.V[tri[:, 1]], g.V[tri[:, 2]]); body = np.einsum('nij,nkj->nki', F0, loc)
        for k, V in enumerate(shapes): F = frames(V[tri[:, 0]], V[tri[:, 1]], V[tri[:, 2]]); P[k].append((np.einsum('ni,nij->nj', sh, V[tri])[:, None] + np.einsum('nij,nki->nkj', F, body)).reshape(-1, 3))
        v = rng.integers(0, 8, n)
        for q in range(n): UV += [((v[q] + u) / 8, .49 * r + .005) for r in (0, .5, 1) for u in (.03, .97)]; T += [(base + 2 * r + x, base + 2 * r + y, base + 2 * r + z) for r in range(2) for x, y, z in ((0, 1, 3), (0, 3, 2))]; base += 6
    return [np.concatenate(p) for p in P], np.array(UV), np.array(T)
# ---- the file -------------------------------------------------------------------------------
def packn(n, w=0): q = np.round(np.clip(n, -1, 1) * 511).astype(int) & 1023; return (q[:, 0] | q[:, 1] << 10 | q[:, 2] << 20 | (np.asarray(w).astype(int) & 3) << 30).astype('<u4')
def tangents(P, N, T, UI, UV):
    """along the picture's u, on every corner of the picture"""
    e1, e2 = P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]; d1, d2 = UV[UI[:, 1]] - UV[UI[:, 0]], UV[UI[:, 2]] - UV[UI[:, 0]]; r = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]; t = (e1 * d2[:, 1:] - e2 * d1[:, 1:]) * np.sign(r)[:, None]; A = np.zeros((len(UV), 3)); [np.add.at(A, UI[:, k], t) for k in range(3)]; return A
def ranges(g):
    """which corners and triangles stay in each range; the same for every face, chosen on the model as it comes"""
    g.become(g.V0); wake(g); bite(g); X = expressions(g); eng = join(g, g.V, g.body)[0]
    # what is kept: skin down to under the collar, the first bit of lining behind lips and lids, the front of the eyes, teeth, gums, tongue
    ce = g.V[g.T].mean(1); mid = eng[g.T].mean(1); low = mid[:, 2] + np.where(mid[:, 0] > -.02, .30, .45) * (mid[:, 0] + .02) - .55 * np.maximum(np.abs(mid[:, 1]) - .062, 0);      # the shoulders are the shirt's
    eyeT = g.on('eye_exteriors'); front = eyeT & (ce[:, 2] > .0965); skinT = g.on('skin') & (low > 1.452); sock = g.on('eye_sockets'); lid = np.concatenate(margins(g, 1)[:2] + margins(g, -1)[:2]); from scipy.spatial import cKDTree; dl, _ = cKDTree(g.V[lid]).query(ce); skinT &= ~sock | (dl < .0016); mouthT = g.on('teeth') | g.on('gums') | g.on('tongue'); fn = np.cross(g.V[g.T[:, 1]] - g.V[g.T[:, 0]], g.V[g.T[:, 2]] - g.V[g.T[:, 0]]); fn /= np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12; zf = ce[g.on('teeth'), 2].max(); outw = fn[:, 0] * ce[:, 0] + fn[:, 2] * (ce[:, 2] - zf + .048) > -.012 * np.abs(fn[:, 1]); outw |= g.on('teeth') & (np.abs(fn[:, 1]) > .30) & (ce[:, 2] < zf - .012); mouthT &= outw & (ce[:, 2] > zf - .040); teethT = mouthT & g.on('teeth'); mouthT &= ~teethT      # what is seen from in front: no backs of teeth
    U = warp(g.U); r = np.random.default_rng(7); n = np.array([s.startswith('head') for s in g.bn]); many = [g.V] + [g.V + np.tensordot(r.normal(size=len(n)) * np.where(n, .9, .5), g.B, 1) for _ in range(5)] + [g.V + X['eyeBlinkLeft'] + X['eyeBlinkRight'] + X['mouthSmileLeft'] + X['mouthSmileRight'], g.V + X['jawOpen']]; from gnm_ear import sculpt; many = [sculpt(g, V, {}) for V in many]
    parts = [('skin', skinT, [14600, 4300, 800]), ('eye', front, [760, 260, 60]), ('teeth', teethT, [1500, 330, 0]), ('mouth', mouthT, [560, 120, 0])]; w = np.ones(len(g.V)); D = lambda grp, a: w.__setitem__(slice(None), np.where(g.G[grp] > .5, np.maximum(w, a), w)); D('left_orbital_region', 14); D('right_orbital_region', 14); D('eye_sockets', 6); D('nose_region', 7); D('upper_lip_region', 6); D('lower_lip_region', 5); D('upper_lip', 14); D('lower_lip', 14); D('mouth_sock', 1); D('ears', 45); D('chin_region', 2.5); D('left_infraorbital_region', 3); D('right_infraorbital_region', 3); D('forehead_region', 2); D('teeth', 1); w[(g.G['teeth'] > .5) & (g.G['upper_teeth_and_gums'] > .5)] = 4; w[lid] = 60; marks = landmarks(g); i = np.array(list(marks.values())); w[i] = 400; w[g.mirror[i]] = 400; w[(g.V[:, 1] > .30) & (g.V[:, 2] < .06) & (g.G['ears'] < .5)] = .8; w[eng[:, 2] < 1.50] = .35; w[g.V[:, 1] < .10] = .2; w = np.where((g.G['skin'] > .5) & (g.G['mouth_sock'] < .5), spread(g, w[:, None], np.ones(len(w)), 2)[:, 0], w)
    uvs, ui = np.unique(np.round(U.reshape(-1, 2), 6), axis=0, return_inverse=True); ui = ui.reshape(-1, 3); lods = [[], [], []]
    for name, m, goals in parts:
        t, u = g.T[m], ui[m]; used = np.unique(t); to = np.full(len(g.V), -1); to[used] = np.arange(len(used)); t = to[t]; mir = to[g.mirror[used]]; sh = np.stack([s[used] for s in many])
        for l, goal in enumerate(goals):
            if not goal: continue
            t, u = reduce_mesh(sh, t, u, uvs, w[used], goal, mir); lods[l].append((name, used[t], u)); print(name, 'range', l, len(t), 'triangles', flush=True)
    return dict(lods=lods, uvs=uvs, ui=ui, zf=zf, skinT=skinT, front=front, teethT=teethT, mouthT=mouthT, sock=sock, eng=eng)
def skin_mean(c):
    """light the skin throws back in the middle of the face, linear: tone from 0 (very light) to 10 (very dark), undertone from -1 (rosy) to 1 (golden)"""
    s = c.get('skin', {}); T = np.log([(.520, .345, .245), (.445, .282, .190), (.375, .232, .150), (.300, .178, .110), (.225, .124, .073), (.160, .083, .048), (.110, .057, .033), (.068, .037, .0225)]); t = np.clip(s.get('tone', 1.4) / 10 * 7, 0, 7); i = min(int(t), 6); u = s.get('undertone', 0); return np.exp(T[i] + (T[i + 1] - T[i]) * (t - i)) * [1 + .005 * u, 1 + .005 * u, 1 - .10 * u]
def look_of(c):
    """what of a person the engine is told besides shape and pictures: skin, hair, brows, the rim of the iris and its inner colour (linear light)"""
    e = {'dark': ((.050, .024, .011), (.080, .038, .016)), 'brown': ((.058, .027, .011), (.115, .060, .023)), 'hazel': ((.061, .050, .024), (.187, .108, .040)), 'green': ((.068, .086, .056), (.180, .149, .068)), 'blue': ((.074, .089, .105), (.179, .198, .201)), 'grey': ((.085, .105, .120), (.200, .205, .185)), 'amber': ((.090, .047, .016), (.180, .102, .035))}[c.get('eyes', {}).get('colour', 'brown')]; h = np.array(HAIR[c.get('hair', {}).get('colour', 'brown')]); b = np.array(HAIR[c.get('brows', {}).get('colour', c.get('hair', {}).get('colour', 'brown'))]); return np.concatenate([skin_mean(c), h, b, *e]).astype('<f4')
HAIR = dict(black=(.013, .0098, .0080), dark=(.022, .016, .013), brown=(.045, .029, .020), light=(.105, .068, .040), red=(.110, .040, .016), grey=(.17, .165, .155), white=(.36, .35, .33), greying=(.060, .044, .031), salt=(.062, .054, .046))      # linear
def build(g, R, c, out):
    """one person's file; c: the controls (gnm_shape.py); g has become that person"""
    import zlib
    g.look = c; wake(g, c.get('eyes', {}).get('droop', (0, 0))); bite(g); body = g.body; X = expressions(g); names = list(X); shapes = [g.V] + [g.V + X[n] for n in names]; eng, W, k, wh = join(g, g.V, body); E = [eng] + [eng + cyc(nod(X[n]) * wh[:, None] + X[n] * (1 - wh)[:, None]) * SCALE * (1 - k)[:, None] for n in names]
    for e in E: e[(g.G['teeth'] > .5) | (g.G['gums'] > .5) | (g.G['tongue'] > .5), 0] -= .0018      # a little deeper behind the lips
    lods, uvs, ui, zf, skinT, front, teethT, mouthT, sock = (R[k] for k in ('lods', 'uvs', 'ui', 'zf', 'skinT', 'front', 'teethT', 'mouthT', 'sock')); marks = landmarks(g)
    # how deep the pores are
    coarse = np.full(len(g.V), .55); F = lambda n, a: coarse.__setitem__(g.G[n] > .5, a); F('forehead_region', .75); F('left_cheek_region', .75); F('right_cheek_region', .75); F('left_infraorbital_region', .7); F('right_infraorbital_region', .7); F('chin_region', .75); F('nose_region', 1.); F('left_orbital_region', .30); F('right_orbital_region', .30); F('eye_sockets', 0); F('ears', .30); F('upper_lip', .0); F('lower_lip', .0); F('mouth_sock', 0); coarse[(g.V0[:, 1] > .39) | (g.V0[:, 2] < 0)] = .3; coarse = np.clip(spread(g, coarse[:, None], np.ones(len(coarse)), 5)[:, 0], 0, 1); coarse[(g.G['upper_lip'] > .5) | (g.G['lower_lip'] > .5) | (g.G['eye_sockets'] > .5)] *= .3
    # light and flesh at every corner of the whole model
    keep = skinT | front; N = [vnormals(p, g.T) for p in E]; vis = np.unique(g.T[keep | mouthT | teethT]); solid = g.T[(g.on('skin') & ~sock & ~g.on('mouth_sock')) | front]; op = np.ones(len(g.V)); op[vis] = openness(eng[vis], N[0][vis], solid, eng); th = np.full(len(g.V), .04); skv = np.unique(g.T[g.on('skin_exterior')]); th[skv] = thickness(eng[skv], N[0][skv], g.T[g.on('skin_exterior')], eng); th = spread(g, th[:, None], (g.G['skin'] > .5) * 1., 2)[:, 0] * (1 - .5 * np.clip(g.G['ears'], 0, 1))      # the ears of the model are 4 to 6 mm thick, real ones 2 to 3; the light goes by the real ones
   
    rng = c['rng']('cards') if 'rng' in c else np.random.default_rng(11); cards = []
    for fn, kind in ((lashes, 'lash'), (brows, 'brow')): P, uv, t = fn(g, shapes, rng); cards.append((kind, [to_engine(p) for p in P], uv, t))
    raw = [struct.pack('<4sI', b'FACE', 2)]; now = [ball(g, q)[0] for q in (1, -1)]; pivot = [to_engine(g.J[k] + a - b) for k, a, b in zip((2, 3), now, g.once('balls', lambda: [ball(g, q)[0] for q in (1, -1)]))]; raw += [struct.pack('<6f', *pivot[0], *pivot[1]), struct.pack('<I', len(names))] + [struct.pack('<B', len(n)) + n.encode() for n in names] + [look_of(c).tobytes()]; VT = np.dtype([('p', '<3f4'), ('n', '<u4'), ('t', '<u4'), ('uv', '<2u2'), ('b', '4u1'), ('w', '4u1'), ('x', '4u1')])
    for l, ps in enumerate(lods):
        VS, I, DP, DN, count = [], [], [], [], 0; solidn = 0
        for name, t, u in ps:
            key, inv = np.unique(np.stack([t.ravel(), u.ravel()], 1), axis=0, return_inverse=True); inv = inv.ravel(); v, uu = key[:, 0], key[:, 1]; d = np.zeros(len(key), VT); d['p'] = eng[v]; tu = u; Tn = np.zeros((len(uvs), 3))
            m = {'skin': skinT, 'eye': front, 'mouth': mouthT, 'teeth': teethT}[name]; A = tangents(eng, N[0], g.T[m], ui[m], uvs)[uu]; A -= (A * N[0][v]).sum(1, keepdims=True) * N[0][v]; A /= np.maximum(np.linalg.norm(A, axis=1, keepdims=True), 1e-12); d['n'] = packn(N[0][v]); d['t'] = packn(A); d['uv'] = np.round(np.clip(uvs[uu], 0, 1) * 65535); d['b'], d['w'] = four(W[v]); kind = np.full(len(v), KIND['skin'] if name == 'skin' else KIND['eye'])
            if name in ('mouth', 'teeth'): kind = np.full(len(v), KIND[name])
            if name == 'skin': kind = np.where(g.G['mouth_sock'][v] > .5, KIND['mouth'], kind)
            d['x'][:, 0] = kind; d['x'][:, 1] = np.round(np.clip(op[v], 0, 1) * 255); d['x'][:, 2] = np.round(np.clip(th[v] / .025, 0, 1) * 255); d['x'][:, 2] = np.where(kind == KIND['skin'], d['x'][:, 2], np.round(255 * (1 - .85 * smooth(.010, .024, np.abs(g.V0[v, 0]))) * smooth(-.040, -.004, g.V0[v, 2] - zf) * np.where((g.G['upper_teeth_and_gums'][v] > .5) & (name == 'teeth'), 1 - .5 * smooth(.2355, .2400, g.V0[v, 1]), np.where(name == 'teeth', .72, 1))));      # teeth and mouth: darker to the corners and to the throat
            if name == 'eye': d['x'][:, 2] = np.round(255 * (1 - np.clip(under_lid(g, v) / .008, 0, 1)))      # how near to the edge of the upper lid: 255 at it, 0 from 8 mm below it on (or not known); its shade lies on the ball there (face.frag)
            d['x'][:, 3] = np.round(coarse[v] * 255) if name == 'skin' else np.where(g.V[v, 0] > 0, 0, 255); VS.append(d); I.append(inv.reshape(-1, 3) + count); count += len(d); DP.append(np.stack([e[v] - eng[v] for e in E[1:]])); DN.append(np.stack([q[v] - N[0][v] for q in N[1:]]))
        solidn = sum(len(i) for i in I)
        if l == 0 and c.get('neutral'):      # where they are in the engine's own list too
            has = {}; at = 0
            for name, t, u in ps: key = np.unique(np.stack([t.ravel(), u.ravel()], 1), axis=0); [has.setdefault(int(v), at + j) for j, v in enumerate(key[:, 0])]; at += len(key)
            open(os.path.join(os.path.dirname(out), 'landmarks.txt'), 'w').write('# places on the head, the same for every face: name, corner of GNM Head 4.0 (of 17821), corner in the first range of face.bin, metres in the engine (ahead, left, up; the person stands at 0 0 0). l and r are the own left and right of the person. Made by tools/person/gnm.py\n' + ''.join('%-15s %5d %5d  %8.4f %8.4f %8.4f\n' % (n, v, has[v] if v in has else has[min(has, key=lambda q: ((eng[q] - eng[v]) ** 2).sum())], *eng[v]) for n, v in marks.items()))
        if l < 2:
            for kind, P, uv, t in cards:
                if l == 1:      # farther off a third of them, wider
                    per = 8 if kind == 'lash' else 6; q = np.arange(len(P[0]) // per); q = q[q % 2 == 0]; idx = (q[:, None] * per + np.arange(per)).ravel(); to = np.full(len(P[0]), -1); to[idx] = np.arange(len(idx)); t = to[t[(to[t] >= 0).all(1)]]; P = [p[idx] for p in P]; uv = uv[idx]
                    if kind == 'lash': s = per // 2; a = P[0].reshape(-1, per, 3); mid = (a[:, 0::2] + a[:, 1::2]) / 2; P = [((p.reshape(-1, s, 2, 3) - p.reshape(-1, s, 2, 3).mean(2, keepdims=True)) * 1.7 + p.reshape(-1, s, 2, 3).mean(2, keepdims=True)).reshape(-1, 3) for p in P]
                d = np.zeros(len(P[0]), VT); d['p'] = P[0]; c0 = to_engine(np.array([0, .30, .02])); nn = [vnormals(p, t) for p in P]; f = [np.sign((q * (p - c0)).sum(1, keepdims=True)) for q, p in zip(nn, P)]; o = P[0] - c0; o /= np.linalg.norm(o, axis=1, keepdims=True); d['n'] = packn(o); d['t'] = packn(np.tile([0, 1., 0], (len(o), 1))); d['uv'] = np.round(np.clip(uv, 0, 1) * 65535); d['b'][:, 0] = ID['head']; d['w'][:, 0] = 255; d['x'][:, 0] = KIND[kind]; d['x'][:, 1] = 235; d['x'][:, 2] = 255; d['x'][:, 3] = np.where(P[0][:, 1] > 0, 0, 1); VS.append(d); I.append(t + count); count += len(d); DP.append(np.stack([p - P[0] for p in P[1:]])); DN.append(np.zeros((len(names), len(o), 3)))
        d = np.concatenate(VS); t = np.concatenate(I); raw += [struct.pack('<IIII', len(d), t.size, solidn * 3, len(names) if l < 2 else 0), d.tobytes(), t.astype('<u4').tobytes()]; print('range %d: %d triangles, %d of them cards, %d corners' % (l, len(t), len(t) - solidn, len(d)))
        if l < 2: dp, dn = np.concatenate(DP, 1), np.concatenate(DN, 1); q = np.zeros((len(names), len(d), 2, 4), '<i2'); q[:, :, 0, :3] = np.round(dp * 5e5).clip(-32767, 32767); q[:, :, 1, :3] = np.round(dn * 16383).clip(-32767, 32767); raw.append(q.tobytes()); print('largest way of a shape mm', np.round(np.linalg.norm(dp, axis=2).max(1) * 1000, 1))
    raw = b''.join(raw); a = np.frombuffer(raw + bytes(-len(raw) % 36), np.uint8).reshape(-1, 36); q = a.copy(); q[1:] -= a[:-1]; open(out + '.new', 'wb').write(struct.pack('<II', a.size, 36) + zlib.compress(q.T.tobytes(), 9)); os.replace(out + '.new', out); print(out, os.path.getsize(out) // 1024, 'KB')
def main(model, bodyfile, out, *people):
    import pickle; from gnm_shape import controls, head; from gnm_ear import sculpt
    g = Gnm(model); g.body = Body(bodyfile); g.look = {}; kept = model + '.ranges'      # choosing the corners takes minutes: it is kept beside the model
    if not os.path.exists(kept): R = ranges(g); pickle.dump(R, open(kept + '.new', 'wb')); os.replace(kept + '.new', kept)
    R = pickle.load(open(kept, 'rb'))
    if not people: g.become(g.V0); build(g, R, dict(neutral=True), out + '/face.bin')
    for p in people: c = controls(p); g.become(g.V0); V = sculpt(g, g.settle(head(g, c)[0]), c); g.become(V); build(g, R, c, '%s/%s.bin' % (out, c['name']))
if __name__ == '__main__': main(*sys.argv[1:])
