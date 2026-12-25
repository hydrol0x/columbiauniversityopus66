#!/usr/bin/env python3
"""Lays the skins drawn for MakeHuman's body (CC0) on to the head of gnm.py: which place of the one is which place of the other.
GNM's own space of faces is fitted to MakeHuman's head, so that eyes, nose, lips and ears find themselves, then a small smooth warp sets the edges of the lids and the lips exactly.
wear(g, BODY.npz) -> for every corner of the model its place on MakeHuman's head; Other.uv(points, normals) -> where that is in the skins' picture (0..1, v down)"""
import os, sys, numpy as np
from collections import defaultdict
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gnm import *
class Other:
    """MakeHuman's head: its mesh, the closed lines of its lids and lips, its places in the picture. In the model's axes, metres"""
    def __init__(s, path):
        z = np.load(path); V = z['v']; f = z['f'][z['g'] == [str(n) for n in z['groups']].index('body')]; f = f[(V[f[:, :, 0]][:, :, 2] > 1.40).all(1)]; s.V = V[:, [1, 2, 0]]; s.Q = f[:, :, 0]; s.vt = np.stack([z['vt'][:, 0], 1 - z['vt'][:, 1]], 1)
        s.T = np.concatenate([f[:, [0, 1, 2], 0], f[:, [0, 2, 3], 0]]); s.U = np.concatenate([f[:, [0, 1, 2], 1], f[:, [0, 2, 3], 1]]); ok = (s.T[:, 0] != s.T[:, 1]) & (s.T[:, 1] != s.T[:, 2]) & (s.T[:, 0] != s.T[:, 2]); s.T, s.U = s.T[ok], s.U[ok]
        a, b, c = (s.V[s.T[:, k]] for k in range(3)); n = np.cross(b - a, c - a); s.fn = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-15); s.a, s.e1, s.e2 = a, b - a, c - a; s.vn = vnormals(s.V, s.T); m = s.a + (s.e1 + s.e2) / 3; s.tree = cKDTree(m)
        s.edge = defaultdict(list); s.nb = defaultdict(set)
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
def evenly(L, n): d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; t = np.linspace(0, d[-1], n); return np.stack([np.interp(t, d, L[:, k]) for k in range(L.shape[1])], 1)
def halves(P, loop):
    """a closed line round eye or mouth as two, upper and lower, both from the least x to the greatest"""
    i = np.asarray(loop); a, b = np.argmin(P[i, 0]), np.argmax(P[i, 0]); r = np.roll(i, -a); k = (b - a) % len(i); one, two = r[:k + 1], np.r_[r[k:], r[0]][::-1]; return (one, two) if P[one, 1].mean() > P[two, 1].mean() else (two, one)
def border(g, name_in):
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
        L = V0[idx]; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; t = np.linspace(0, d[-1], n); k = np.clip(np.searchsorted(d, t) - 1, 0, len(idx) - 2); f = (t - d[k]) / np.maximum(d[k + 1] - d[k], 1e-12); to = evenly(o.V[line], n); pairs.append((np.stack([idx[k], idx[k + 1]], 1), np.stack([1 - f, f], 1), to, np.full(n, w)))
    # MakeHuman's lines: known by one corner each (left eye; the right one is found by its place)
    for side in (1, -1):
        p = o.V[13372] * [side, 1, 1]; v = int(np.argmin(np.linalg.norm(o.V - p, axis=1))); u, l = halves(o.V, o.ring(v)); up, lo, a, b = margins(g, side); ends = (a, b) if g.V[a, 0] < g.V[b, 0] else (b, a); srt = lambda i: np.r_[ends[0], i[np.argsort(V0[i, 0])], ends[1]]; match(srt(up), u, 24, 3.); match(srt(lo), l, 24, 3.)
    u, l = halves(o.V, o.ring(7214)); bu, bl = border(g, None); match(bu, u, 30, 3.); match(bl, l, 30, 3.); u, l = halves(o.V, o.ring(7229)); pu, pl = parting(g); match(pu, u, 24, 2.); match(pl, l, 24, 2.); mid = np.nonzero(np.abs(o.V[:, 0]) < .0006)[0]; mid = mid[np.isin(mid, np.unique(o.T))]
    marks = landmarks(g); one = lambda n, p, w: pairs.append((np.array([[marks[n], marks[n]]]), np.array([[1., 0.]]), np.array([p]), np.array([w]))); tip = mid[np.argmax(o.V[mid, 2])]; one('nose_tip', o.V[tip], 2.)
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
