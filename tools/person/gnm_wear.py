#!/usr/bin/env python3
"""Lays pictures made for other heads on to the head of gnm.py: which place of the one is which place of the other.
GNM's own space of faces is fitted to the other head, so that eyes, nose, lips and ears find themselves, then a small smooth warp sets the edges of the lids and the lips exactly.
Drawn(BODY.npz): MakeHuman's head, for its skins; Scan(head.OBJ): a scanned head, mirrored, for its finest relief only.
wear(g, other) -> for every corner of the model its place on the other head; other.uv(points, normals) -> where that is in its picture (0..1, v down)"""
import os, sys, numpy as np
from collections import defaultdict
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gnm import *
class Other:
    def surface(s):
        a, b, c = (s.V[s.T[:, k]] for k in range(3)); n = np.cross(b - a, c - a); s.fn = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-15); s.a, s.e1, s.e2 = a, b - a, c - a; s.tree = cKDTree(s.a + (s.e1 + s.e2) / 3)
    def near(s, P, N=None, k=16):
        """nearest places on the surface that look the same way -> triangle, shares, distance"""
        T, B, D = [], [], []
        for q in range(0, len(P), 100000):
            p = P[q:q + 100000]; _, i = s.tree.query(p, k=k); w = p[:, None] - s.a[i]; e1, e2 = s.e1[i], s.e2[i]; d11, d12, d22 = (e1 * e1).sum(-1), (e1 * e2).sum(-1), (e2 * e2).sum(-1); d1, d2 = (w * e1).sum(-1), (w * e2).sum(-1); den = np.maximum(d11 * d22 - d12 * d12, 1e-20); u, v = (d22 * d1 - d12 * d2) / den, (d11 * d2 - d12 * d1) / den
            # outside: the nearest place on the three edges
            best = np.stack([u, v], -1); ins = (u >= 0) & (v >= 0) & (u + v <= 1); c = [np.stack([np.clip(d1 / np.maximum(d11, 1e-20), 0, 1), 0 * u], -1), np.stack([0 * u, np.clip(d2 / np.maximum(d22, 1e-20), 0, 1)], -1)]; t = np.clip(((d2 - d1) + (d11 - d12)) / np.maximum(d11 + d22 - 2 * d12, 1e-20), 0, 1); c.append(np.stack([1 - t, t], -1)); dist = lambda x: np.linalg.norm(w - e1 * x[..., :1] - e2 * x[..., 1:], axis=-1); dd = np.stack([dist(x) for x in c], -1); j = dd.argmin(-1); alt = np.take_along_axis(np.stack(c, -2), j[..., None, None], -2)[..., 0, :]; x = np.where(ins[..., None], best, alt); D_ = np.where(ins, dist(best), dd.min(-1))
            if N is not None: D2 = D_ + .02 * np.clip(.3 - (s.fn[i] * N[q:q + 100000][:, None]).sum(-1), 0, 2)
            else: D2 = D_
            j = D2.argmin(1); r = np.arange(len(p)); T.append(i[r, j]); B.append(x[r, j]); D.append(D_[r, j])
        T, B, D = np.concatenate(T), np.concatenate(B), np.concatenate(D); return T, np.concatenate([1 - B.sum(1, keepdims=True), B], 1), D
    def at(s, T, B): return s.a[T] + s.e1[T] * B[:, 1:2] + s.e2[T] * B[:, 2:]
    def uv(s, P, N=None): T, B, D = s.near(P, N); return np.einsum('ni,nij->nj', B, s.vt[s.U[T]]), D
class Drawn(Other):
    """MakeHuman's head, in the model's axes, metres"""
    def __init__(s, path):
        z = np.load(path); V = z['v']; f = z['f'][z['g'] == [str(n) for n in z['groups']].index('body')]; f = f[(V[f[:, :, 0]][:, :, 2] > 1.40).all(1)]; s.V = V[:, [1, 2, 0]]; s.Q = f[:, :, 0]; s.vt = np.stack([z['vt'][:, 0], 1 - z['vt'][:, 1]], 1)
        s.T = np.concatenate([f[:, [0, 1, 2], 0], f[:, [0, 2, 3], 0]]); s.U = np.concatenate([f[:, [0, 1, 2], 1], f[:, [0, 2, 3], 1]]); ok = (s.T[:, 0] != s.T[:, 1]) & (s.T[:, 1] != s.T[:, 2]) & (s.T[:, 0] != s.T[:, 2]); s.T, s.U = s.T[ok], s.U[ok]; s.surface(); s.edge = defaultdict(list); s.nb = defaultdict(set)
        for i, q in enumerate(s.Q):
            for x, y in zip(q, np.roll(q, -1)): s.edge[(min(x, y), max(x, y))].append(i); s.nb[x].add(y); s.nb[y].add(x)
    def loop(s, v, w):
        """the line of edges that goes straight on from v over w until it is back"""
        o = [v, w]
        while True:
            a, b = o[-2:]; on = set(np.ravel([s.Q[i] for i in s.edge[(min(a, b), max(a, b))]])); r = [q for q in s.nb[b] if q not in on]
            if len(s.nb[b]) != 4 or len(r) != 1 or len(o) > 99: raise ValueError('line ends')
            if r[0] == v: return np.array(o)
            o.append(r[0])
    def ring(s, v):
        """the closed line round an opening through v: the shorter of the two that cross there"""
        out = []
        for w in s.nb[v]:
            try: out.append(s.loop(v, w))
            except ValueError: pass
        return min(out, key=len)
    def lines(s):
        """places along the lids and the lips, from the least x to the greatest; every line is known by one corner of it"""
        out = {k: [s.V[l] for l in halves(s.V, s.ring(int(np.argmin(np.linalg.norm(s.V - s.V[13372] * [k, 1, 1], axis=1)))))] for k in (1, -1)}; out['lips'] = [s.V[l] for l in halves(s.V, s.ring(7214))]; out['parting'] = [s.V[l] for l in halves(s.V, s.ring(7229))]; mid = np.unique(s.T); mid = mid[np.abs(s.V[mid, 0]) < .0006]; out['tip'] = s.V[mid[np.argmax(s.V[mid, 2])]]; return out
class Scan(Other):
    """'Infinite, 3D Head Scan' by Lee Perry-Smith (CC BY 3.0), left and right changed over. Its lids and lips are given by places in its picture, 4096 wide"""
    LINES = {'eye': ([(1636, 1212), (1660, 1190), (1700, 1177), (1750, 1176), (1820, 1180), (1860, 1197), (1876, 1210)], [(1636, 1212), (1660, 1234), (1700, 1246), (1750, 1247), (1820, 1243), (1860, 1232), (1876, 1210)]), 'lips': ([(1815, 1898), (1870, 1868), (1950, 1852), (1995, 1848), (2045, 1853), (2095, 1848), (2150, 1853), (2230, 1870), (2275, 1898)], [(1815, 1898), (1850, 1935), (1930, 1970), (2045, 1987), (2160, 1972), (2240, 1937), (2275, 1898)]), 'parting': ([(1862, 1893), (1950, 1897), (2045, 1903), (2140, 1897), (2232, 1893)], [(1862, 1897), (1950, 1925), (2045, 1937), (2140, 1925), (2232, 1897)])}
    def __init__(s, path):
        v, vt, f = [], [], []
        for l in open(path, errors='ignore'):
            q = l.split()
            if q and q[0] == 'v': v.append([float(x) for x in q[1:4]])
            elif q and q[0] == 'vt': vt.append([float(x) for x in q[1:3]])
            elif q and q[0] == 'f': f.append([[int(a) - 1 for a in x.split('/')[:2]] for x in q[1:]])
        q = np.array(f)[:, ::-1]; s.V = np.array(v) * [-1, 1, 1]; s.vt = np.array(vt) * [1, -1] + [0, 1]; s.T = np.concatenate([q[:, [0, 1, 2], 0], q[:, [0, 2, 3], 0]]); s.U = np.concatenate([q[:, [0, 1, 2], 1], q[:, [0, 2, 3], 1]]); s.surface()
    def lines(s):
        t = s.vt[s.U]; a, b, c = t[:, 0], t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]; d = b[:, 0] * c[:, 1] - c[:, 0] * b[:, 1]; d = np.where(np.abs(d) < 1e-12, 1e-12, d)
        def on(u): q = (np.array(u) + .5) / 4096 - a; x, y = (q[:, 0] * c[:, 1] - c[:, 0] * q[:, 1]) / d, (b[:, 0] * q[:, 1] - q[:, 0] * b[:, 1]) / d; w = np.stack([1 - x - y, x, y], 1); i = np.argmax(w.min(1)); return w[i] @ s.V[s.T[i]]
        line = lambda l, turn=False: np.array([on((4090 - x if turn else x, y)) for x, y in l])[::1 if turn else -1]; m = np.unique(s.T); m = m[np.abs(s.V[m, 0]) < .004]; return {1: [line(l) for l in s.LINES['eye']], -1: [line(l, True) for l in s.LINES['eye']], 'lips': [line(l) for l in s.LINES['lips']], 'parting': [line(l) for l in s.LINES['parting']], 'tip': s.V[m[np.argmax(s.V[m, 2])]]}
def evenly(L, n): d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; t = np.linspace(0, d[-1], n); return np.stack([np.interp(t, d, L[:, k]) for k in range(L.shape[1])], 1)
def halves(P, loop):
    """a closed line round eye or mouth as two, upper and lower, both from the least x to the greatest"""
    i = np.asarray(loop); a, b = np.argmin(P[i, 0]), np.argmax(P[i, 0]); r = np.roll(i, -a); k = (b - a) % len(i); one, two = r[:k + 1], np.r_[r[k:], r[0]][::-1]; return (one, two) if P[one, 1].mean() > P[two, 1].mean() else (two, one)
def border(g):
    """lip border of the model: corners of the lips beside other outer skin, upper and lower, from the least x to the greatest"""
    lip = (g.G['upper_lip'] > .5) | (g.G['lower_lip'] > .5); ext = (g.G['skin_exterior'] > .5) & ~lip & ~(g.G['mouth_sock'] > .5); t = g.T[g.on('skin')]; m = np.zeros(len(g.V), bool)
    for k in range(3):
        for j in range(3): m[t[:, k][ext[t[:, j]]]] = True
    out = []
    for n in ('upper_lip', 'lower_lip'): i = np.nonzero(m & (g.G[n] > .5))[0]; out.append(i[np.argsort(g.V[i, 0])])
    return out
def parting(g):
    """where upper and lower lip lie on one another: the foremost corners of each beside the inside of the mouth"""
    s = g.G['mouth_sock'] > .5; t = g.T[g.on('skin')]; m = np.zeros(len(g.V), bool)
    for k in range(3):
        for j in range(3): m[t[:, k][s[t[:, j]]]] = True
    out = []
    for n in ('upper_lip', 'lower_lip'): i = np.nonzero(m & ~s & (g.G[n] > .5))[0]; out.append(i[np.argsort(g.V[i, 0])])
    return out
def wear(g, o, say=print):
    V0 = g.V; pairs = []      # corners of the model with shares, places on the other
    def match(idx, line, n, w):      # both by their length
        L = V0[idx]; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; t = np.linspace(0, d[-1], n); k = np.clip(np.searchsorted(d, t) - 1, 0, len(idx) - 2); f = (t - d[k]) / np.maximum(d[k + 1] - d[k], 1e-12); to = evenly(line, n); pairs.append((np.stack([idx[k], idx[k + 1]], 1), np.stack([1 - f, f], 1), to, np.full(n, w)))
    Ln = o.lines()
    for side in (1, -1): (u, l), (up, lo, a, b) = Ln[side], margins(g, side); ends = (a, b) if g.V[a, 0] < g.V[b, 0] else (b, a); srt = lambda i: np.r_[ends[0], i[np.argsort(V0[i, 0])], ends[1]]; match(srt(up), u, 24, 3.); match(srt(lo), l, 24, 3.)
    for (u, l), (bu, bl), n, w in ((Ln['lips'], border(g), 30, 3.), (Ln['parting'], parting(g), 24, 2.)): match(bu, u, n, w); match(bl, l, n, w)
    v = landmarks(g)['nose_tip']; pairs.append((np.array([[v, v]]), np.array([[1., 0.]]), Ln['tip'][None], np.array([2.])))
    use = np.arange(g.B.shape[0])[[n.startswith('head') for n in g.bn]]; E = np.concatenate([g.B[use], g.E[[k for k, n in enumerate(g.en) if not n.startswith('tongue') and not n.startswith('pupil')]]]).astype(float); lam = np.r_[np.full(len(use), 1.), np.full(len(E) - len(use), 2.)]; ext = np.nonzero((g.G['skin_exterior'] > .5) & ~(g.G['eye_sockets'] > .5) & (g.V[:, 1] > .17))[0]; r = np.random.default_rng(1); idx = r.choice(ext, 5000, replace=False); c = np.zeros(len(E)); I = np.concatenate([p[0] for p in pairs]); S_ = np.concatenate([p[1] for p in pairs]); To = np.concatenate([p[2] for p in pairs]); Wt = np.concatenate([p[3] for p in pairs]); W = V0.copy()
    for it in range(14):
        X = (W[I] * S_[:, :, None]).sum(1); src, dst, wt = X, To, Wt * 3      # turn, size and place first, by the lines and (later) all of the surface
        N = vnormals(W, g.T)
        if it:
            Y = (W @ R.T) * sc + tr; T, B, D = o.near(Y[idx], N[idx] @ R.T); P = o.at(T, B); keep = (D < max(.004, .03 * .7 ** it)) & ((o.fn[T] * (N[idx] @ R.T)).sum(1) > .5); src, dst, wt = np.r_[X, W[idx][keep]], np.r_[To, P[keep]], np.r_[wt, np.full(keep.sum(), .3)]
        ms, md = np.average(src, axis=0, weights=wt), np.average(dst, axis=0, weights=wt); A = ((dst - md) * wt[:, None]).T @ (src - ms); U, s_, Vt = np.linalg.svd(A); R = U @ np.diag([1, 1, np.linalg.det(U @ Vt)]) @ Vt; sc = (s_ * [1, 1, np.linalg.det(U @ Vt)]).sum() / ((src - ms) ** 2 * wt[:, None]).sum(); tr = md - sc * R @ ms
        if not it: continue
        back = lambda p: ((p - tr) / sc) @ R; rows = [(E[:, I] * S_[None, :, :, None]).sum(2).reshape(len(E), -1).T * np.repeat(Wt, 3)[:, None]]; rhs = [((back(To) - (V0[I] * S_[:, :, None]).sum(1)) * Wt[:, None]).ravel()]; n = o.fn[T[keep]] @ R; j = idx[keep]; rows.append(np.einsum('kni,ni->nk', E[:, j], n) * .8); rhs.append(((back(P[keep]) - V0[j]) * n).sum(1) * .8)
        A = np.concatenate(rows) * 1000; y = np.concatenate(rhs) * 1000; c = np.linalg.solve(A.T @ A + np.diag(lam * 6), A.T @ y); W = V0 + np.tensordot(c, E, 1)
    X = (W[I] * S_[:, :, None]).sum(1) @ R.T * sc + tr; Y = W @ R.T * sc + tr; say('fitted: lines left %.2f mm (worst %.2f), surface %.2f mm, size %.3f, largest weight %.1f' % (np.linalg.norm(X - To, axis=1).mean() * 1000, np.linalg.norm(X - To, axis=1).max() * 1000, D[keep].mean() * 1000, sc, np.abs(c).max()))
    # the rest: a smooth warp that dies away within some 15 mm of the lines
    K = lambda d: np.exp(-(d / .009) ** 2); q, first = np.unique(np.round(X, 5), axis=0, return_index=True); X1, T1 = X[first], To[first]; A = K(np.linalg.norm(X1[:, None] - X1[None], axis=2)) + np.eye(len(X1)) * .02; w = np.linalg.solve(A, T1 - X1); t = cKDTree(X1); near = np.nonzero(t.query(Y)[0] < .035)[0]; Y = Y.copy(); Y[near] += K(np.linalg.norm(Y[near][:, None] - X1[None], axis=2)) @ w; X = (Y[I] * S_[:, :, None]).sum(1); say('after the warp: %.2f mm (worst %.2f)' % (np.linalg.norm(X - To, axis=1).mean() * 1000, np.linalg.norm(X - To, axis=1).max() * 1000)); return Y
