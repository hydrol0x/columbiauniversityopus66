"""Hair of the Scholar's Lion as the 4K film shows it (seconds 434 to 446): flat tapering locks, 5 to 9 cm wide and 12 to 30 cm long, laid over one another like
shingles with ragged tips that stand off the body, each combed with parallel grooves. A lock is a piece of mesh of its own; what lies along and across it goes into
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

def locks(S, seeds, flow, noise, rs, length, width, lift, thick=.016, steps=10, curl=1., swirl=0, na=(8, 5, 2), nc=(6, 4, 2), share=(1., 1., .55)):
    """-> for three levels of detail (points, normals, uv, height on the lock 0..1, place along 0..1, number), three rows per triangle"""
    n = len(seeds)
    if not n: return [None] * 3
    L = length * rs.uniform(.7, 1.3, n); W = width * rs.uniform(.65, 1.35, n) * .5; up = np.broadcast_to(lift, (n,)) * rs.uniform(.5, 1.5, n); T = thick * rs.uniform(.75, 1.25, n) * np.clip(W / (.5 * width), .7, 1.3); C, N, E = paths(S, seeds, flow, noise, rs, L, steps, curl, swirl)
    rag = rs.uniform(0, 1, (n, 4)); ph = rs.uniform(0, 6.28, n); ids = rs.randint(0, 4000, n); order = rs.permutation(n); out = []
    for l in range(3):
        k = np.sort(order[:max(1, int(n * share[l]))]); m = len(k); grow = share[l] ** -.5; a = np.linspace(0, 1, na[l] + 1); u = np.linspace(-1, 1, nc[l] + 1); A_, U = np.meshgrid(a, u, indexing="ij")
        # the tip is torn: every strand across the lock has its own length
        end = 1 - .20 * U[None] ** 2 - .24 * np.stack([np.interp(U, (-1, -.34, .34, 1), r) for r in rag[k]]); t = A_[None] * end; f = t * steps; i = np.minimum(f.astype(int), steps - 1); w = (f - i)[..., None]; j = np.arange(m)[:, None, None]
        c = C[k][j, i] * (1 - w) + C[k][j, i + 1] * w; nn = unit(N[k][j, i] * (1 - w) + N[k][j, i + 1] * w); e = unit(E[k][j, i] * (1 - w) + E[k][j, i + 1] * w); Wk, Tk, Uk = (q[k][:, None, None] for q in (W * grow, T, up))
        prof = np.interp(t, (0, .15, .50, .80, 1), (.74, .94, 1, .80, .26)); lens = np.clip(1 - U ** 2, 0, 1) ** .55; tear = 1 + .22 * np.sin(t * 13 + 3 * ph[k][:, None, None] + 2.2 * U[None]) * np.abs(U[None]); rib = .75 * np.sin(U[None] * 5.6 + 4 * t + ph[k][:, None, None]) * np.interp(t, (0, .4, 1), (.2, .8, 1.2)) * (1 - U[None] ** 4)      # two or three strands show in it
        hgt = np.interp(t, (0, .22, .60, .85, 1), (-.9, .35, 1., .45, -.35)) * Uk + Tk * prof * (lens - .62 + rib); P = c + e * (U[None] * Wk * prof * tear)[..., None] + nn * hgt[..., None]
        ga, gc = np.gradient(P, axis=1), np.gradient(P, axis=2); q = np.cross(gc, ga); q = unit(q * np.sign((q * nn).sum(-1, keepdims=True))); uv = np.stack([t * L[k][:, None, None] + 11. + (ids[k] % 37)[:, None, None] * .2, np.broadcast_to(U[None], t.shape) * Wk + .3 + (ids[k] % 53)[:, None, None] * .2], -1)
        r, s = na[l] + 1, nc[l] + 1; g = np.arange(r * s).reshape(r, s); tri = np.concatenate([np.stack([g[:-1, :-1], g[:-1, 1:], g[1:, 1:]], -1).reshape(-1, 3), np.stack([g[:-1, :-1], g[1:, 1:], g[1:, :-1]], -1).reshape(-1, 3)]); back = np.concatenate([np.stack([g[:-1, 0], g[1:, 0], g[1:, -1]], -1), np.stack([g[:-1, 0], g[1:, -1], g[:-1, -1]], -1)]) if l < 2 else np.zeros((0, 3), int)
        f_ = lambda x: x.reshape(m, r * s, -1); Pt, Nt, Uv, Ht, Tt, Nb = f_(P), f_(q), f_(uv), f_(np.broadcast_to(np.clip(lens[None] + rib, 0, 1.2), t.shape)), f_(t), -f_(nn)
        x = Pt[0][tri[:, 1]] - Pt[0][tri[:, 0]]; y = Pt[0][tri[:, 2]] - Pt[0][tri[:, 0]]
        if (np.cross(x, y) * Nt[0][tri[:, 0]]).sum() < 0: tri = tri[:, ::-1]; back = back[:, ::-1]
        cat = lambda F, B=None: np.concatenate([F[:, tri].reshape(-1, F.shape[-1]), (F if B is None else B)[:, back].reshape(-1, F.shape[-1])]); no = np.broadcast_to(ids[k][:, None, None], (m, r * s, 1)).astype(float)
        out.append((cat(Pt), cat(Nt, Nb), cat(Uv), cat(Ht, Ht * 0)[:, 0], cat(Tt)[:, 0], cat(no)[:, 0]))
    return out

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
