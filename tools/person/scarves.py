#!/usr/bin/env python3
"""Headscarves for the women's heads of passers-by (src/face.cpp, PersonDraw::veil). One sheet: its edge goes from below the chin up one cheek, over the forehead, down the other cheek, under the chin and on, across what was
there first. It is laid as a plan round the very head it is for, over the outermost of the women's shirts and over hair that is up at the back; then drape.cpp lets it hang: threads of the length they have in the plan and a little more, its weight, itself as an obstacle.
   scarves.py assets/person/face NAME ...      NAME_scarf.bin: SCRF, u32 how many ways of wearing; for each three ranges: u32 corners, u32 indexes, the corners (as those of the head), the indexes
Ways: 0 the end goes across the throat to the left and round the neck, 1 the same the other way round and longer, 2 as 0, over jackets and coats."""
import os, struct, subprocess, sys, tempfile, zlib
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import binary_closing, binary_dilation, binary_fill_holes, distance_transform_edt as edt, gaussian_filter, map_coordinates
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import ConvexHull, cKDTree
from gnm import EYE_E, ID, packn, smooth
from gnm_check import VT, read
from hair import unit
SHIRTS, COATS = ('top_summer', 'top_autumn', 'collarup', 'collarfold'), ('top_autumn', 'top_winter', 'coatup', 'coatlong', 'jacket', 'collarwinter', 'collarup', 'collarfold', 'jcollarup', 'jcollarfold')
NU, NV = 236, 60; CELL = .005; LO, HI = np.array([-.30, -.33, 1.05]), np.array([.26, .33, 1.82]); DIM = np.ceil((HI - LO) / CELL).astype(int)      # places along and down; the room round head and chest

def shirts(names):
    """how far each place is from what the four women of the cast have on, all of it together; inside less than none"""
    import bodies, mend; full = np.zeros(DIM[::-1], bool)
    for J, up, P, _ in bodies.everybody()[1:5]:
        for n in names:
            d, t = P[n]['r'][0]; _, same = np.unique(np.round(d['p'].astype(float), 4), axis=0, return_inverse=True); same = same.ravel(); g = coo_matrix((np.ones(2 * len(t)), (np.r_[same[t[:, 0]], same[t[:, 1]]], np.r_[same[t[:, 1]], same[t[:, 2]]])), (same.max() + 1,) * 2); lab = connected_components(g, False)[1][same[t[:, 0]]]; t = t[lab == np.bincount(lab).argmax()] if n[:3] == 'top' else t      # the shirt alone: no strings
            p = mend.cloud(d['p'].astype(float), t, 500000)[0]; p = p[(p > LO + CELL).all(1) & (p < HI - CELL).all(1)]; i = np.round((p - LO) / CELL).astype(int); one = np.zeros_like(full); one[i[:, 2], i[:, 1], i[:, 0]] = True; full |= np.stack([binary_fill_holes(f) for f in binary_closing(one, iterations=2)])
    disc = np.hypot(*np.mgrid[-9:10, -9:10]) <= 9.2; full |= np.stack([binary_closing(np.pad(f, 12), disc)[12:-12, 12:-12] for f in full])      # cloth spans what is between arm and side
    return gaussian_filter((edt(~full) - edt(full)) * CELL + CELL / 2, 1.2)

def skin(at, n):
    """places on the head and which way is out there; ears are filled up to their rim: they are spanned, not wrapped"""
    v, t, solid, _ = read(f'{at}/{n}.bin')[3][0]; t = t[:solid]; t = t[(v['x'][t][:, :, 0] == 0).all(1)]; p = v['p'].astype(float); r = np.random.default_rng(5); c = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]); A = np.linalg.norm(c, axis=1); k = r.choice(len(t), 90000, p=A / A.sum()); b = r.dirichlet([1, 1, 1], len(k))
    n_ = np.zeros_like(p); [np.add.at(n_, t[:, e], c) for e in range(3)]; mix = lambda x: (x[t[k]] * b[..., None]).sum(1); q, m = mix(p), unit(mix(unit(n_))); ok = q[:, 2] > 1.40; q, m = q[ok], m[ok]; eye = v['p'][v['x'][:, 0] == 1].mean(0).astype(float) if (v['x'][:, 0] == 1).any() else EYE_E
    for side in (-1, 1):
        d = q - eye * [1, 0, 1]; box = (q[:, 1] * side > .045) & (d[:, 0] < -.055) & (d[:, 0] > -.165) & (np.abs(d[:, 2] + .010) < .062); H = ConvexHull(q[box]); far = np.full(len(q), -1.); far[box] = (q[box] @ H.equations[:, :3].T + H.equations[:, 3]).max(1); f = q[box][H.simplices]; hn = H.equations[:, :3]; c = np.linalg.norm(np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]), axis=1) * (hn[:, 1] * side > .15); k = r.choice(len(f), 14000, p=c / c.sum()); b = r.dirichlet([1, 1, 1], len(k)); keep = ~box | (far > -.0006); q, m = np.concatenate([q[keep], (f[k] * b[..., None]).sum(1)]), np.concatenate([m[keep], hn[k]])
    return q, m, eye

class Body:
    """what the cloth cannot go through, as distances on a grid"""
    def __init__(s, at, n, shirt):
        p, m, s.eye = skin(at, n); g = [LO[a] + CELL * np.arange(DIM[a]) for a in range(3)]; Z, Y, X = np.meshgrid(g[2], g[1], g[0], indexing='ij'); q = np.stack([X, Y, Z], -1).reshape(-1, 3); near = np.maximum(np.abs(q - [s.eye[0] - .09, 0, 1.60]) - [.17, .15, .24], 0).max(1) == 0; e = s.eye; d = np.full(len(q), .1); a = q[near]
        w_, i = cKDTree(p).query(a, k=6, workers=-1); w = 1 / (w_ + .002) ** 2; w /= w.sum(1, keepdims=True); o = (p[i] * w[..., None]).sum(1); h = ((a - o) * unit((m[i] * w[..., None]).sum(1))).sum(1); d[near] = np.where(w_[:, 0] > .02, np.sign(h) * w_[:, 0], h)
        hair = smooth(.066, .10, q[:, 2] - e[2]) * smooth(.02, -.03, q[:, 0] - e[0] + .05) + smooth(-.09, -.12, q[:, 0] - e[0]) * smooth(-.10, -.05, q[:, 2] - e[2]); d -= .007 * np.clip(hair, 0, 1)
        back = p[(np.abs(p[:, 1]) < .02) & (np.abs(p[:, 2] - e[2]) < .03)][:, 0].min(); r = np.array([.042, .062, .062]); b = (np.linalg.norm((q - [back - .006, 0, e[2] - .020]) / r, axis=1) - 1) * r.min(); k = .02; h = np.clip(.5 + .5 * (d - b) / k, 0, 1); d = d * (1 - h) + b * h - k * h * (1 - h)      # put up, low at the back
        s.neck = np.maximum(d, 1.465 - q[:, 2]).reshape(DIM[::-1]); s.of(shirt)
    def of(s, shirt): s.d = gaussian_filter(np.minimum(s.neck, shirt), .7).astype('<f4')
    def dist(s, p): return map_coordinates(s.d, ((p - LO) / CELL)[..., ::-1].reshape(-1, 3).T, order=1, mode='nearest').reshape(p.shape[:-1])
    def grad(s, p): return unit(np.stack([s.dist(p + np.eye(3)[a] * .004) - s.dist(p - np.eye(3)[a] * .004) for a in range(3)], -1))
    def on(s, p, gap):
        for _ in range(12): p = p - s.grad(p) * (s.dist(p) - gap)[..., None] * .8
        return p
    def out(s, p, gap):
        for _ in range(5): p = p + s.grad(p) * np.maximum(gap - s.dist(p), 0)[..., None]
        return p

def keys(B, way):
    """stations along the sheet, each: the edge, two guides, the hem"""
    ex, ez = B.eye[0], B.eye[2]; F = lambda x, y, z: (ex + x, y, ez + z)
    side = lambda s: [(F(-.020, .046 * s, -.107), (.05, .09 * s, 1.47), (.09, .12 * s, 1.42), (.115, .115 * s, 1.33 - .035 * s)), (F(-.034, .064 * s, -.055), (-.02, .10 * s, 1.52), (.00, .14 * s, 1.47), (.025, .178 * s, 1.415 - .02 * s)), (F(-.030, .070 * s, .012), (-.06, .105 * s, 1.60), (-.11, .13 * s, 1.49), (-.10, .172 * s, 1.385)), (F(-.004, .052 * s, .043), (-.07, .075 * s, 1.76), (-.19, .075 * s, 1.57), (-.17, .10 * s, 1.315))]
    top = (F(.022, 0, .052), (-.03, 0, 1.82), (-.23, 0, 1.63), (-.18, 0, 1.295)); chin = lambda o: (F(-.008, 0, -.123 + o), (.075, 0, 1.45), (.115, 0, 1.39), (.125, 0, 1.27))
    long = .03 * (way == 1); end = [(F(-.030, .055, -.106), (.05, .10, 1.465), (.09, .125, 1.42), (.11, .14, 1.29 - long)), (F(-.070, .076, -.098), (-.01, .13, 1.50), (.0, .16, 1.47), (.035, .178, 1.35 - long)), ((-.115, .056, 1.530), (-.10, .12, 1.49), (-.10, .15, 1.45), (-.10, .165, 1.33)), ((-.140, .0, 1.522), (-.165, .03, 1.47), (-.17, .05, 1.42), (-.17, .06, 1.27)), ((-.118, -.052, 1.518), (-.12, -.09, 1.48), (-.13, -.11, 1.44), (-.14, -.115, 1.29))]
    return np.array([chin(0)] + side(1) + [top] + side(-1)[::-1] + [chin(-.004)] + end) * [1, -1 if way == 1 else 1, 1]

def plan(B, way, r):
    K = keys(B, way); K[:, 3, 2] += gaussian_filter(r.normal(0, 1, len(K)), 1.) * .035 + r.uniform(-.03, .02); K[-1, 3, 2] -= r.uniform(0, .05);      # no two hems alike
    a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(K[:, 0], axis=0), axis=1) + .2 * np.linalg.norm(np.diff(K[:, 2], axis=0), axis=1))]; g = np.linspace(0, a[-1], NU); C = PchipInterpolator(a, K, axis=0)(g); order = np.interp(g, a, np.arange(len(a))); u = np.linspace(0, 1, NV); w = u[None, :, None]
    P = (1 - w) ** 3 * C[:, None, 0] + 3 * w * (1 - w) ** 2 * C[:, None, 1] + 3 * w * w * (1 - w) * C[:, None, 2] + w ** 3 * C[:, None, 3]; lay = np.interp(order, [8.2, 9.1], [0, 1])[:, None]; gap = .0050 + .017 * lay * np.interp(u, [0, .15], [.40, 1])[None]; on = gap[:, 0] - .0015; E = B.on(P[:, 0], on); hem = C[:, 3]
    for k in range(260):      # drawn even; below the neck close to what is there
        Q = P.copy(); Q[1:-1, 1:-1] = .4 * P[1:-1, 1:-1] + .15 * (P[2:, 1:-1] + P[:-2, 1:-1] + P[1:-1, 2:] + P[1:-1, :-2]); Q[1:-1, -1] = .5 * P[1:-1, -1] + .25 * (P[2:, -1] + P[:-2, -1]); Q[0, 1:-1] = .5 * P[0, 1:-1] + .25 * (P[0, 2:] + P[0, :-2]); Q[-1, 1:-1] = .5 * P[-1, 1:-1] + .25 * (P[-1, 2:] + P[-1, :-2])
        Q[:, -1] += (hem - Q[:, -1]) * .3; Q[:, 0] = E; P = B.out(Q, gap); low = np.clip((1.56 - P[..., 2]) / .05, 0, 1); P = P - B.grad(P) * (np.clip(B.dist(P) - gap, 0, .03) * low * .2)[..., None]
        if k % 20 == 0: E[1:-1] = .5 * E[1:-1] + .25 * (E[2:] + E[:-2]); E = B.on(E, on)
    return P, order

def hang(B, way, tmp, seed):
    """-> places, how far along the stations each column is"""
    r = np.random.default_rng(seed); P, order = plan(B, way, r); lu = np.linalg.norm(np.diff(P, axis=0, append=P[-1:]), axis=2); lv = np.linalg.norm(np.diff(P, axis=1, append=P[:, -1:]), axis=2); u = np.linspace(0, 1, NV)[None]; wild = gaussian_filter(r.normal(0, 1, NU), 9); wild = 1 + .5 * wild / np.abs(wild).max()
    loose = (np.interp(order, [0, 1.6, 2.4, 3.4, 6.6, 7.6, 8.4, 9, 11, 12, 13, 15], [.05, .10, .35, .0, .0, .45, 1.5, 1.6, 1.4, 1., .7, .5]) * wild)[:, None]; lu *= 1 + .10 * loose * np.interp(u, [0, .12, .5], [0, .7, 1]) - .015 + .035 * np.interp(u, [0, .2], [0, 1]); lu *= 1 - .045 * smooth(.55, 1., u) * np.interp(order, [1.2, 2, 8, 9], [0, 1, 1, 0])[:, None]; lv *= np.interp(order, [2.6, 3.6, 6.4, 7.4], [1.012, .985, .985, 1.012])[:, None] + .05 * loose
    say = lambda p: ' '.join(f'{v:.5f}' for v in p); pins = range(NU); J = [(i, 0) for i in pins] + [(NU - 1 - a, b) for a in range(3) for b in range(1, 4)]
    P.astype('<f4').tofile(f'{tmp}/x'); np.concatenate([lu.ravel(), lv.ravel()]).astype('<f4').tofile(f'{tmp}/rest'); open(f'{tmp}/body', 'wb').write(DIM.astype('<i4').tobytes() + LO.astype('<f4').tobytes() + np.float32(CELL).tobytes() + B.d.tobytes()); open(f'{tmp}/job', 'w').write('\n'.join([f'size {NU} {NV} .0075', f'from {tmp}/x', f'rest {tmp}/rest', 'time 3.4', 'bend .3', 'cling 9', 'rub .12 .6 1.6'] + [f'hand {i} {j} 0 99 0 {say(P[i, j])}' for i, j in J]))
    subprocess.run([f'{tmp}/drape', f'{tmp}/body', f'{tmp}/job', f'{tmp}/out'], check=True); Q = np.fromfile(f'{tmp}/out', '<f4').reshape(NU, NV, 3).astype(float); taut = (.6 * smooth(2.6, 3.6, order) * smooth(7.4, 6.4, order))[:, None, None] * smooth(.62, .40, u)[0][None, :, None]; return Q * (1 - taut) + P * taut, order      # over the head it is drawn taut

def rest(P, order, B):
    """the hem comes to lie on shoulders and back: cut round, as the plan is, it would stand off them like a plate"""
    w = smooth(.55, .95, np.linspace(0, 1, NV))[None]; lie = np.where(order > 8.4, .013, .006)[:, None]
    far = binary_dilation((B.dist(P) > .055) & (P[..., 2] < 1.46) & (order > 14)[:, None] & (w > .5), iterations=2)      # a corner that has turned up goes back to its neighbours
    for _ in range(80 * bool(far.any())): Q = np.pad(P, ((1, 1), (1, 1), (0, 0)), 'reflect', reflect_type='odd'); P = np.where(far[..., None], .25 * (Q[2:, 1:-1] + Q[:-2, 1:-1] + Q[1:-1, 2:] + Q[1:-1, :-2]), P); P = np.where(far[..., None], P - B.grad(P) * np.clip(B.dist(P) - .014, 0, .01)[..., None], P)
    for _ in range(6): h = B.dist(P); go = np.clip(h - lie, 0, .06) * w * smooth(1.53, 1.49, P[..., 2]) * .35; go = gaussian_filter(go, (6, 2.5)); P = P - B.grad(P) * go[..., None]
    return P
def beneath(P, order):
    """what the last turn covers keeps below it: places of the reckoning lie farther apart than the cloth is thick, and here and there it came through"""
    for _ in range(3):
        N = facing(P); N *= np.sign((N * (P - [-.03, 0, 1.50])).sum(2).mean()); top = order > 8.6; o, n = P[top].reshape(-1, 3), N[top].reshape(-1, 3); q = P[order < 8.1]; i = cKDTree(o).query(q, workers=-1)[1]; h = ((q - o[i]) * n[i]).sum(2); aside = np.linalg.norm(q - o[i] - n[i] * h[..., None], axis=2); push = np.maximum(h + .005, 0) * np.where(np.arange(NV)[None] < 6, smooth(.007, .003, aside), smooth(.018, .008, aside)) * (h < .06); push = np.maximum(gaussian_filter(push, 2.2), push); push = gaussian_filter(push, 1.); push *= 1 - smooth(1.500, 1.530, q[..., 2]) * smooth(11, 4, np.arange(NV))[None]; P[order < 8.1] = q - n[i] * push[..., None]
    return P
def facing(P): return unit(np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)))
def finer(P, k): a = np.arange(0, NU - 1 + 1e-6, 1 / k); b = np.arange(0, NV - 1 + 1e-6, 1 / k); A, C = np.meshgrid(a, b, indexing='ij'); return np.stack([map_coordinates(P[..., c], [A, C], order=1) for c in range(3)], -1)
def seen(P, N, B):
    """from how much of the sky each place of the sheet is seen, by itself and by head and shirt; and whether from anywhere at all, either side"""
    g = np.argwhere(np.abs(B.d) < CELL * .6)[:, ::-1] * CELL + LO; g = (g[None] + (np.stack(np.meshgrid([-1, 1], [-1, 1], [-1, 1]), -1).reshape(-1, 1, 3) * CELL * .27)).reshape(-1, 3); X = np.concatenate([finer(P, 3).reshape(-1, 3), g]); k = np.arange(120) + .5; z = 1 - 1.5 * k / 120; f = np.pi * (1 + 5 ** .5) * k; D = np.stack([np.sqrt(1 - z * z) * np.cos(f), np.sqrt(1 - z * z) * np.sin(f), z], 1); open_, all_, any_ = np.zeros(P.shape[:2]), np.zeros(P.shape[:2]), np.zeros(P.shape[:2], bool); px = .0035
    for d in D:
        a = unit(np.cross(d, [.3, .2, .9])); b = np.cross(d, a); at = lambda q: (np.round(q @ a / px).astype(int) + 400) * 1400 + np.round((q - [0, 0, 1.45]) @ b / px).astype(int) + 400; deep = np.full(1400 * 1400, -9.); np.maximum.at(deep, at(X), X @ d); c = np.abs(N @ d); free = P @ d + .0035 + .004 * (1 - c) > deep[at(P.reshape(-1, 3))].reshape(P.shape[:2]); any_ |= free & (c > .2); w = np.maximum(N @ d, 0) * (1 if d[2] > 0 else .35); open_ += w * free; all_ += w
    return np.clip(open_ / np.maximum(all_, 1e-6), 0, 1), any_

def sheet(P, N, sky, vis, L, B, order):
    """the same with L places along and down; its edge at the face is turned in, two millimetres thick"""
    a, b = np.linspace(0, NU - 1, L[0]), np.linspace(0, NV - 1, L[1]); A, C = np.meshgrid(a, b, indexing='ij'); at = lambda x: map_coordinates(x, [A, C], order=1); q = np.stack([at(P[..., c]) for c in range(3)], -1); n = unit(np.stack([at(N[..., c]) for c in range(3)], -1)); ao = at(gaussian_filter(np.maximum(sky, gaussian_filter(sky, 3.) * .9), 1.5)); v = at(binary_dilation(vis, iterations=max(2, int(np.ceil(NU / L[0])))).astype(float)) > 0
    into = unit(q[:, 1] - q[:, 0]); e, h, m = q[:, 0], n[:, 0], 0; under = np.zeros(q.shape[:2])
    if L[1] > 14:      # five rows before it: a narrow band of what is worn below, as far as the edge goes round the face; then the edge, turned in, two millimetres thick
        o_ = np.interp(a, np.arange(NU), order); show = (smooth(10.6, 9.8, o_) * smooth(1.9, 2.7, o_))[:, None]; band = e + into * .006 - h * .0022; rim = B.on(e - into * .009, np.full(len(e), .0011)); rows = [band + (rim - band) * show, band, e + into * .007 - h * .0020, e - h * .0016 + into * .0008, e - h * .0006 - into * .0006]; m = 5
        q = np.concatenate([np.stack(rows, 1), q], 1); n = np.concatenate([np.stack([h, h, -h, unit(-h * .6 - into), unit(h * .5 - into)], 1), n], 1); c = ao[:, 0]; ao = np.concatenate([np.stack([c * .95, c * .30, c * .25, c * .5, c * .9], 1), ao], 1); v = np.concatenate([np.repeat(v[:, :1], m, 1), v], 1); under = np.zeros(q.shape[:2]); under[:, :2] = 1
    V_ = np.r_[[0.] * m, b / (NV - 1)]
    d = np.zeros(q.shape[:2], VT); d['p'] = q; d['n'] = packn(n.reshape(-1, 3)).reshape(q.shape[:2]); d['uv'][..., 0] = np.round(a / (NU - 1) * 65535)[:, None]; d['uv'][..., 1] = np.round(V_ * 65535)[None]; z = q[..., 2]
    f = smooth(1.545, 1.44, z) * .97; w1 = np.round(255 * f * (.45 - .35 * smooth(1.49, 1.44, z))).astype(int); w2 = np.round(255 * f).astype(int) - w1; w3 = np.round(w2 * .55 * smooth(.14, .23, np.abs(q[..., 1]))).astype(int); w2 = w2 - w3; d['b'][..., 3] = np.where(q[..., 1] > 0, ID['upperarm_l'], ID['upperarm_r']) * (w3 > 0); d['w'][..., 3] = w3; d['b'][..., 0] = ID['head']; d['b'][..., 1] = ID['neck_01']; d['b'][..., 2] = ID['spine_03']; d['w'][..., 0] = 255 - w1 - w2 - w3; d['w'][..., 1] = w1; d['w'][..., 2] = w2
    d['x'][..., 0] = 7; d['x'][..., 1] = np.round(np.clip(.12 + .95 * ao, 0, 1) * 255); d['x'][..., 2] = np.round(255 * smooth(1.56, 1.51, z)); d['x'][..., 3] = np.round(255 * under)      # how much it lies on shoulders and chest; the band below
    j = np.arange(q.shape[0] * q.shape[1]).reshape(q.shape[:2]); keep = v[:-1, :-1] | v[1:, :-1] | v[:-1, 1:] | v[1:, 1:]; keep[:, 1:2] &= m == 0; I = np.stack([j[:-1, :-1], j[1:, :-1], j[1:, 1:], j[:-1, :-1], j[1:, 1:], j[:-1, 1:]], 2)[keep].reshape(-1, 3); used, I = np.unique(I, return_inverse=True); return d.reshape(-1)[used], I.reshape(-1, 3)

RANGES = (157, 40), (98, 26), (36, 11)
def write(at, n, shirt, tmp):
    B = Body(at, n, shirt[0]); raw = [struct.pack('<4sI', b'SCRF', 3)]; many = []
    for way in range(3):
        B.of(shirt[way // 2]); P, order = hang(B, way, tmp, [sum(map(ord, n)), way]); S = P = beneath(rest(P, order, B), order)
        S = S.copy(); low = smooth(.70, .95, np.linspace(0, 1, NV))[None, :, None] * .5
        for _ in range(14): S[1:-1] = S[1:-1] * (1 - low) + low * .5 * (S[2:] + S[:-2])      # small ripples along the hem
        for _ in range(3): S[1:-1, 1:-1] = .6 * S[1:-1, 1:-1] + .1 * (S[2:, 1:-1] + S[:-2, 1:-1] + S[1:-1, 2:] + S[1:-1, :-2])      # the grain of the reckoning, not of the cloth
        N = facing(S); N *= np.sign((N * (S - [-.03, 0, 1.55])).sum(2).mean()); sky, vis = seen(S, N, B); vis = binary_closing(np.pad(vis, 9, 'edge'), iterations=7)[9:-9, 9:-9]; vis[order < 1.1] = False; np.save(f'{tmp}/{n}{way}.npy', S)
        for L in RANGES: d, I = sheet(S, N, sky, vis, L, B, order); many.append(len(d)); raw += [struct.pack('<II', len(d), I.size), d.tobytes(), I.astype('<u4').tobytes()]
    raw = b''.join(raw); a = np.frombuffer(raw + bytes(-len(raw) % 36), np.uint8).reshape(-1, 36); q = a.copy(); q[1:] -= a[:-1]; path = f'{at}/{n}_scarf.bin'; open(path, 'wb').write(struct.pack('<II', a.size, 36) + zlib.compress(q.T.tobytes(), 9)); print(n, os.path.getsize(path) // 1024, 'KB', many, flush=True)
if __name__ == '__main__':
    tmp = os.environ.get('DRAPE') or tempfile.mkdtemp(); subprocess.run(['g++', '-O3', '-march=native', '-ffast-math', '-o', f'{tmp}/drape', f'{HERE}/drape.cpp'], check=True); shirt = shirts(SHIRTS), shirts(COATS)
    for n in sys.argv[2:]: write(sys.argv[1], n, shirt, tmp)
