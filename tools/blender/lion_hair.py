"""Hair of the Scholar's Lion as the films show it (4K walk 434 to 446, winter 438 to 444): tapering locks, 6 to 12 cm wide and 20 to 45 cm long, one over the other with
torn tips, modelled out of one skin (relief() raises the volume), each combed with parallel grooves. What lies along and across a lock goes into
the texture coordinates (metres), from which shaders/metal.glsl (furrows) cuts the grooves 3 to 7 mm apart. The short hair of face and body gets the same
coordinates from small cells, each with one direction. u = 10 x kind + metres along, v = metres across; kind 1 lock, 2 short strokes of the face, 3 marks of the comb on the body."""
import numpy as np
V = lambda *a: np.array(a, float)
unit = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)

def paths(S, seeds, flow, noise, rs, length, steps, curl, swirl):
    """flow lines over the bare body: neighbours swing alike (one field of swirl for all)"""
    n = len(seeds); P = [seeds]; p = seeds.copy(); own = rs.normal(0, .08, n); wave = 6 * noise(seeds, 2.6, 40 + swirl) + rs.uniform(-.3, .3, n); NN = []; SS = []
    for i in range(steps):
        N = S.normal(p, .024); d = flow(p, N); d = unit(d - N * (d * N).sum(1, keepdims=True)); s = np.cross(N, d); t = i / steps; a = curl * (1.0 * (noise(p, 3.4, 60 + swirl) - .5) + own + (.26 + .40 * t) * np.sin(wave + 6.4 * t)); d = d * np.cos(a)[:, None] + s * np.sin(a)[:, None]
        NN.append(N); SS.append(np.cross(N, d)); p = p + d * (length / steps)[:, None]; q = S.sample(p); N = S.normal(p, .024); p = p - N * np.clip(q, -.02, .02)[:, None]; P.append(p)
    NN.append(NN[-1]); SS.append(SS[-1]); return np.stack(P, 1), np.stack(NN, 1), np.stack(SS, 1)

def tufts(S, seeds, flow, noise, rs, length, width, lift, steps=20, curl=1., swirl=0):
    """locks as centre lines with a width and a height; relief() raises them out of the body"""
    n = len(seeds); L = length * rs.uniform(.75, 1.3, n); W = width * rs.uniform(.70, 1.35, n) * .5; C, N, E = paths(S, seeds, flow, noise, rs, L, steps, curl, swirl)
    return dict(C=C, N=N, E=E, L=L, W=W, H=np.broadcast_to(lift, (n,)) * rs.uniform(.6, 1.4, n), ph=rs.uniform(0, 6.28, n), end=rs.uniform(.58, 1., (n, 5)), k=np.maximum(2, np.round(W * 2 / .034)))
def relief(sets, P, own=None):
    """the highest lock over each point: height in metres, its number, place along (0..1) and across (-1..1). A lock begins under its neighbours, rises towards its tip and ends there with a step;
    two to four strands show in it, each with its own length. own: numbers of the locks to use instead of the highest"""
    T = {k: np.concatenate([t[k] for t in sets]) for k in sets[0]}; n = len(P); H = np.zeros(n); no = np.full(n, -1); at = np.zeros(n); ac = np.zeros(n); m = T["C"].shape[1] - 1; o_ = np.argsort(P[:, 0]); X = P[o_, 0]; Q = P[o_]; ow = None if own is None else own[o_]
    for i in range(len(T["L"])):
        C, w0 = T["C"][i], T["W"][i] * 1.15; a, b = C.min(0) - w0, C.max(0) + w0; k0, k1 = np.searchsorted(X, (a[0], b[0])); p = Q[k0:k1]; g = (p[:, 1] > a[1]) & (p[:, 1] < b[1]) & (p[:, 2] > a[2]) & (p[:, 2] < b[2])
        if ow is not None: g = ow[k0:k1] == i
        g = np.nonzero(g)[0]
        if not len(g): continue
        rough = np.min([((p[g] - c) ** 2).sum(1) for c in C[::4]], 0); g = g[rough < (w0 + T["L"][i] * .11) ** 2 + .0004]
        if not len(g): continue
        p = p[g]; D = C[1:] - C[:-1]; l2 = (D * D).sum(1); r = p[:, None] - C[None, :-1]; s_ = np.clip((r * D).sum(-1) / l2, 0, 1); q = r - s_[..., None] * D; d2 = (q * q).sum(-1); j = d2.argmin(1); z = np.arange(len(g)); s_ = s_[z, j]; q = q[z, j]; t = (j + s_) / m
        E = T["E"][i][j]; N = T["N"][i][j]; u = (q * E).sum(1); dn = (q * N).sum(1); w = T["W"][i] * np.interp(t, (0, .15, .50, .80, 1), (.60, .90, 1, .78, .30)); x = u / w; ks = T["k"][i]; ph = T["ph"][i]; v = (np.clip(x, -1, 1) * .5 + .5) * ks + .28 * np.sin(5 * t + ph); c = np.clip(np.floor(v), 0, 4).astype(int); fr = 2 * (v - np.floor(v)) - 1
        e = t / T["end"][i][c]; rest = np.abs(q - E * u[:, None] - N * dn[:, None]).max(1); ok = (np.abs(x) < 1) & (e < 1) & (np.abs(dn) < .075) & (rest < .012)
        if ow is not None: ok = np.ones(len(ok), bool)
        h = T["H"][i] * np.interp(e, (0, .25, .72, .92, 1), (.02, .42, 1, .88, .55)) * (.42 + .58 * np.sqrt(np.clip(1 - x * x, 0, 1))) + (.0085 * np.sqrt(np.clip(1 - fr * fr, 0, 1)) - .0055) * np.interp(e, (0, .3, 1), (.5, 1, 1.1)) * (.4 + 1.1 * np.modf(i * .618 + c * .37)[0]); g = o_[k0 + g[ok]]; h = h[ok]; b_ = np.ones(len(g), bool) if ow is not None else (h > H[g]) | (no[g] < 0)
        g = g[b_]; H[g] = np.maximum(h[b_], 0); no[g] = i; at[g] = e[ok][b_]; ac[g] = x[ok][b_]
    return H, no, at, ac, T

def beads(P, N, r, h, seg=6):
    """small round bumps (roots of the whiskers): low domes on the skin, three rows per triangle -> points, normals"""
    A_, B_ = [], []; N = unit(N); X = unit(np.cross(N, V(0, 0, 1.))); Y = np.cross(N, X); a = np.linspace(0, 2 * np.pi, seg + 1)
    for i in range(seg):
        e0, e1 = (X * np.cos(q) + Y * np.sin(q) for q in (a[i], a[i + 1]))
        for tri in (((0, h, e0), (r * .62, h * .72, e0), (r * .62, h * .72, e1)), ((r * .62, h * .72, e0), (r, -h * .5, e0), (r, -h * .5, e1)), ((r * .62, h * .72, e0), (r, -h * .5, e1), (r * .62, h * .72, e1))): A_.append(np.stack([P + e * d + N * z for d, z, e in tri], 1)); B_.append(np.stack([unit(N + e * d / r * 1.3) for d, z, e in tri], 1))
    return np.stack(A_, 1).reshape(-1, 3), np.stack(B_, 1).reshape(-1, 3)

def cells(P, N, flow, kind, size, rs):
    """coordinates for short hair on a finished mesh (three rows per triangle): every face belongs to the nearest cell, and a cell is combed in one direction"""
    from mathutils import kdtree
    c = P.reshape(-1, 3, 3).mean(1); n = unit(N.reshape(-1, 3, 3).mean(1)); _, i = np.unique(np.floor(c / size + rs.uniform(0, 1, 3)).astype(int), axis=0, return_index=True); S = c[i]; K = kdtree.KDTree(len(S)); [K.insert(p, k) for k, p in enumerate(S)]; K.balance(); own = np.array([K.find(p)[1] for p in c])
    d = flow(S, n[i]); d = d - n[i] * (d * n[i]).sum(1, keepdims=True); d = unit(d + .22 * rs.normal(0, 1, d.shape) * np.linalg.norm(d, axis=1, keepdims=True)); s = np.cross(n[i], d); o = np.repeat(own, 3); r = P - S[o]
    return np.stack([10. * kind + 1. + (o % 37) * .2 + (r * d[o]).sum(1), .3 + (o % 53) * .2 + (r * s[o]).sum(1)], 1)
