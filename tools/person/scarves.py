#!/usr/bin/env python3
"""Headscarves for the women's heads of passers-by (src/face.cpp, PersonDraw::veil): a sheet between the edge of the face and a hem on the shoulders, drawn taut round the very head it is for.
   scarves.py assets/person/face NAME ...      NAME_scarf.bin: SCRF, u32 how many ways of wearing; for each three ranges: u32 corners, u32 indexes, the corners (as those of the head), the indexes"""
import os, struct, sys, zlib
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import ConvexHull, cKDTree
from gnm import EYE_E, ID, packn, smooth
from gnm_check import VT, read
from hair import unit
NT, NS = 96, 44      # places round the face, and from there to the hem

def shirts():
    """what the four women of the cast have on under a jacket, all of it: of each place only what lies outermost"""
    import bodies, mend; C = []
    for J, up, P, _ in bodies.everybody()[1:5]:
        for n, q in P.items():
            if n not in ('top_summer', 'top_autumn', 'topunder'): continue
            d, t = q['r'][0]; _, same = np.unique(np.round(d['p'].astype(float), 4), axis=0, return_inverse=True); same = same.ravel(); g = coo_matrix((np.ones(2 * len(t)), (np.r_[same[t[:, 0]], same[t[:, 1]]], np.r_[same[t[:, 1]], same[t[:, 2]]])), (same.max() + 1,) * 2); lab = connected_components(g, False)[1][same[t[:, 0]]]; big = np.bincount(lab).argmax(); print(n, len(t), 'triangles in', len(np.bincount(lab)), 'pieces, the shirt', (lab == big).sum()); t = t[lab == big]      # the shirt alone: no hood, no strings
            t = t[(d['p'][t][:, :, 2] > 1.22).all(1)]; q_ = d['p'][t].astype(float).mean(1); t = t[~((q_[:, 0] < -.125) & (q_[:, 2] > 1.47 - .6 * (q_[:, 0] + .125)) | (q_[:, 0] < -.185))]
            if len(t): c = mend.cloud(d['p'].astype(float), t, 24000); C.append((c[0], c[1]))
    out = []; trees = [cKDTree(a) for a, _ in C]
    for k, (p, n) in enumerate(C):
        keep = np.ones(len(p), bool)
        for j, (a, m) in enumerate(C):
            if j != k: d, i = trees[j].query(p); keep &= ~((((p - a[i]) * m[i]).sum(1) < -.0015) & (d < .05))
        out.append((p[keep], n[keep]))
    return out

class Body:
    """what the cloth cannot go through: the skin of the head, and a shirt"""
    def __init__(s, at, n, T):
        v, t, solid, _ = read(f'{at}/{n}.bin')[3][0]; t = t[:solid]; t = t[(v['x'][t][:, :, 0] == 0).all(1)]; p = v['p'].astype(float); r = np.random.default_rng(5); c = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]); A = np.linalg.norm(c, axis=1); k = r.choice(len(t), 90000, p=A / A.sum()); b = r.random((len(k), 2)); f = b.sum(1) > 1; b[f] = 1 - b[f]; b = np.stack([1 - b.sum(1), b[:, 0], b[:, 1]], 1)
        n_ = np.zeros_like(p); [np.add.at(n_, t[:, e], c) for e in range(3)]; mix = lambda x: (x[t[k]] * b[..., None]).sum(1); q, m = mix(p), unit(mix(unit(n_))); ok = q[:, 2] > (1.47 if T else 1.40); s.eye = v['p'][v['x'][:, 0] == 1].mean(0) if (v['x'][:, 0] == 1).any() else EYE_E
        k_ = r.normal(0, 1, (9000, 3)); k_ = unit(k_); knot = np.array([s.eye[0] - .158, 0, s.eye[2] + .012]) + k_ * [.044, .050, .046]      # the hair is up at the back
        q, m = q[ok], m[ok]
        for side in (-1, 1):      # an ear is spanned, not wrapped: what lies between its rim and the skull is filled
            d = q - s.eye * [1, 0, 1]; box = (q[:, 1] * side > .045) & (d[:, 0] < -.055) & (d[:, 0] > -.165) & (np.abs(d[:, 2] + .010) < .062); H = ConvexHull(q[box]); far = np.full(len(q), -1.); far[box] = (q[box] @ H.equations[:, :3].T + H.equations[:, 3]).max(1); f = q[box][H.simplices]; hn = H.equations[:, :3]; c = np.linalg.norm(np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]), axis=1) * (hn[:, 1] * side > .15); k = r.choice(len(f), 14000, p=c / c.sum()); b = r.dirichlet([1, 1, 1], len(k)); keep = ~box | (far > -.0006); q, m = np.concatenate([q[keep], (f[k] * b[..., None]).sum(1)]), np.concatenate([m[keep], hn[k]])
        s.p = np.concatenate([q, knot] + [a for a, _ in T]); s.n = np.concatenate([m, k_] + [b for _, b in T]); s.tree = cKDTree(s.p)
    def out(s, q, gap):
        d, i = s.tree.query(q, k=8); w = 1 / (d + .002) ** 2; w /= w.sum(1, keepdims=True); o = (s.p[i] * w[..., None]).sum(1); n = unit((s.n[i] * w[..., None]).sum(1)); h = ((q - o) * n).sum(1); return q + n * np.maximum(gap - h, 0)[:, None], h, n

def wrap(B, way, r):
    """way 0: closed under the chin, the end thrown over a shoulder; 1: looser, lower on the chest, a finger of the forehead more; 2: as 0, its ends inside a collar"""
    e = B.eye; t = np.linspace(0, 2 * np.pi, NT, endpoint=False); up, side = np.cos(t), np.sin(t); u = np.linspace(0, 1, NS)
    # the edge of the face: hairline, temples, cheeks, below the chin
    high = .036 if way != 1 else .043; edge = np.stack([np.interp(up, [-1, -.7, -.2, .4, .8, 1], [.040, .036, .034, .042, .056, .070]) + e[0] - .083, side * np.interp(up, [-1, -.7, -.2, .4, .8, 1], [.05, .058, .062, .061, .060, .056]), e[2] + np.where(up > 0, up * high, up * .118)], 1)
    hem = np.stack([-.035 - up * (.125 if way != 1 else .145), side * (.132 if way != 1 else .155), np.where(up > 0, 1.455, 1.455 + up * (.075 if way != 1 else .125))], 1)      # behind for the forehead, in front for the chin
    k = B.tree.query(hem)[1]; hem = B.p[k] + B.n[k] * .006; hem = .5 * hem + .25 * (np.roll(hem, 1, 0) + np.roll(hem, -1, 0))      # on the shirt
    if way == 2:      # down along the neck, a finger off it
        q = B.p[(B.p[:, 2] > 1.46) & (B.p[:, 2] < 1.49) & (np.abs(B.p[:, 1]) < .075)]; c = (q.min(0) + q.max(0)) / 2; ring = np.stack([c[0] - up * .045, side * .045, 1.462 + .010 * up], 1); hem = B.out(ring, .013)[0]; hem[:, 2] = ring[:, 2]
    P = np.zeros((NT, NS, 3)); crown = np.array([e[0] - .115, 0, e[2] + .150]); nape = np.array([e[0] - .215, 0, e[2] - .05])
    for i in range(NT):      # first guess: a bow from the edge over the head to the hem
        a, b = edge[i], hem[i]; w = max(up[i], 0) ** .7; m1 = a * (1 - w) + (crown + [0, side[i] * .09, 0]) * w; m2 = b * (1 - w) + (nape + [0, side[i] * .09, 0]) * w; m1 = m1 if up[i] > 0 else a + (b - a) * .33; m2 = m2 if up[i] > 0 else a + (b - a) * .66; uu = u[:, None]; P[i] = (1 - uu) ** 3 * a + 3 * uu * (1 - uu) ** 2 * m1 + 3 * uu ** 2 * (1 - uu) * m2 + uu ** 3 * b
    gap = (.0060 + .0065 * smooth(0, .12, u) - .0065 * smooth(.6, .95, u))[None] * np.ones((NT, 1)) + (.006 * smooth(.5, .9, u) if way == 2 else 0); fixed = P[:, 0].copy(); fixed, _, _ = B.out(fixed, .0045)
    for _ in range(6): fixed = .5 * fixed + .25 * (np.roll(fixed, 1, 0) + np.roll(fixed, -1, 0)); fixed, _, _ = B.out(fixed, .0040)
    for k in range(420):      # drawn taut, never through what is below; along the threads to the hem less than round
        Q = P.copy(); Q[:, 1:-1] = .5 * P[:, 1:-1] + .15 * (np.roll(P, 1, 0) + np.roll(P, -1, 0))[:, 1:-1] + .10 * (P[:, 2:] + P[:, :-2]); Q[:, -1] = .5 * P[:, -1] + .25 * (np.roll(P, 1, 0) + np.roll(P, -1, 0))[:, -1]; Q[:, -1] += (hem - Q[:, -1]) * .5; Q[:, 0] = fixed; q, h, n = B.out(Q.reshape(-1, 3), gap.ravel()); low = np.tile(smooth(.55, .85, u), (NT, 1)).ravel(); q -= n * (np.clip(h - gap.ravel(), 0, .02) * low * .35)[:, None] * (h < .09)[:, None]; P = q.reshape(P.shape)      # and its weight lays the lower half on chest and back
        if k > 60: P[:, 0] = fixed
    return folds(P, t, u, way, r), t, u

def folds(P, t, u, way, r):
    """round the throat they hang from ear to ear, below the chin closest; over the head hardly any. And the end of the cloth, which lies across: one sees its edge"""
    n = normals(P); T, U = np.meshgrid(t, u, indexing='ij'); f = np.exp(-((T - np.pi) / 1.15) ** 2); a = r.uniform(0, 6.28, 8)
    wave = lambda q: (1 - np.abs(np.sin(q))) ** 1.4 * 1.6 - .6      # soft valleys, narrower ridges
    d = .0052 * f * wave(np.pi * (U * (5.5 if way != 1 else 4.5) + .35 * np.sin(T * 1.7 + a[0]) + .22 * np.sin(T * 4.1 + a[1]))) * smooth(.06, .25, U) * smooth(1., .75, U)
    d += .0030 * (1 - .75 * f) * wave(np.pi * (T * 2.6 + .9 * np.sin(U * 5 + a[2]) + a[3])) * smooth(.35, .75, U) + .0012 * np.sin(T * 9 + U * 11 + a[4]) * smooth(.1, .4, U)
    across = U - (.62 + .30 * np.sin(T - np.pi + (.55 if way != 1 else -.4)) + .02 * np.sin(5 * T + a[5])); d += .0042 * smooth(-.012, .012, -across) * smooth(1.9, 1.5, np.abs(T - np.pi)) * smooth(.02, .16, U)
    return P + n * d[..., None]

def normals(P):
    a = np.roll(P, -1, 0) - np.roll(P, 1, 0); b = np.gradient(P, axis=1); n = unit(np.cross(a, b)); c = P - np.array([-.01, 0, 1.6]); return n * np.sign((n * c).sum(2, keepdims=True).mean())


def at_(P, nt, ns):      # the same sheet with other numbers of places
    t = np.arange(nt) * NT / nt; a = t.astype(int); f = (t - a)[:, None, None]; Q = P[a] * (1 - f) + P[(a + 1) % NT] * f; u = np.linspace(0, NS - 1, ns); b = np.minimum(u.astype(int), NS - 2); g = (u - b)[None, :, None]; return Q[:, b] * (1 - g) + Q[:, b + 1] * g
def sheet(P, L):
    nt, ns = L; Q = at_(P, nt, ns); N = normals(P); N = unit(at_(N, nt, ns)); T = unit(np.roll(Q, -1, 0) - np.roll(Q, 1, 0)); even = P.copy()
    for _ in range(12): even = .4 * even + .15 * (np.roll(even, 1, 0) + np.roll(even, -1, 0)) + .15 * (np.concatenate([even[:, :1], even[:, :-1]], 1) + np.concatenate([even[:, 1:], even[:, -1:]], 1))
    deep = at_((((P - even) * normals(P)).sum(2))[..., None], nt, ns)[..., 0]; ao = np.clip(.86 + deep / .0045 * .30, .45, 1)      # what lies in a fold sees less sky
    j = np.arange((nt + 1) * ns).reshape(nt + 1, ns); wrap_ = lambda x: np.concatenate([x, x[:1]]); d = np.zeros((nt + 1, ns), VT); q = wrap_(Q); d['p'] = q; d['n'] = packn(wrap_(N).reshape(-1, 3)).reshape(nt + 1, ns); d['t'] = packn(wrap_(T).reshape(-1, 3)).reshape(nt + 1, ns); d['uv'][..., 0] = np.round(np.linspace(0, 1, nt + 1) * 65535)[:, None]; d['uv'][..., 1] = np.round(np.linspace(0, 1, ns) * 65535)[None]
    f = smooth(1.545, 1.44, q[..., 2]) * .97; w1 = np.round(255 * f * (.45 - .35 * smooth(1.49, 1.44, q[..., 2]))).astype(int); w2 = np.round(255 * f).astype(int) - w1; d['b'][..., 0] = ID['head']; d['b'][..., 1] = ID['neck_01']; d['b'][..., 2] = ID['spine_03']; d['w'][..., 0] = 255 - w1 - w2; d['w'][..., 1] = w1; d['w'][..., 2] = w2; d['x'][..., 0] = 7; d['x'][..., 1] = np.round(wrap_(ao) * 255)
    I = np.stack([j[:-1, :-1], j[1:, :-1], j[1:, 1:], j[:-1, :-1], j[1:, 1:], j[:-1, 1:]], 2).transpose(1, 0, 2).reshape(-1, 3)
    return d.reshape(-1), I
def write(at, n, T):
    B, bare = Body(at, n, T), Body(at, n, []); raw = [struct.pack('<4sI', b'SCRF', 3)]
    for way in (0, 1, 2):
        P, _, _ = wrap(bare if way == 2 else B, way, np.random.default_rng([sum(map(ord, n)), way]))
        for L in ((96, 44), (64, 30), (24, 12)): d, I = sheet(P, L); raw += [struct.pack('<II', len(d), I.size), d.tobytes(), I.astype('<u4').tobytes()]
    raw = b''.join(raw); a = np.frombuffer(raw + bytes(-len(raw) % 36), np.uint8).reshape(-1, 36); q = a.copy(); q[1:] -= a[:-1]; path = f'{at}/{n}_scarf.bin'; open(path, 'wb').write(struct.pack('<II', a.size, 36) + zlib.compress(q.T.tobytes(), 9)); print(n, os.path.getsize(path) // 1024, 'KB', flush=True)
if __name__ == '__main__':
    T = shirts()
    for n in sys.argv[2:]: write(sys.argv[1], n, T)
