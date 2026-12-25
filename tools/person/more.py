"""More to wear for the crowd, made by measuring round the body instead of draping cloth: shorts, bare legs, tights, skirts (with a top of the same colour a dress), plain coats, open jackets, scarfs, a cloth bag in the hand, a cap with a peak.
more(d, jeans, skin_uv) -> [(name, kind, picture, lods)]: d of pose.bound, jeans the finished trousers, skin_uv a place of bare skin in the picture of the hands; picture: 'things', 'legs' or 'rest'"""
import numpy as np
import pack; from skeleton import *; from things import Mesh, uv; from scipy.spatial import cKDTree
def ease(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def round_(P, c, a):
    """how far the convex outline of the points (from above) reaches from c in the directions a"""
    q = np.linspace(0, 2 * np.pi, 72, endpoint=False); h = ((P[:, :2] - c) @ np.stack([np.cos(q), np.sin(q)])).max(0); k = np.cos(a[:, None] - q[None]); return np.where(k > .05, h[None] / np.maximum(k, .05), 9).min(1)
def tube(P, zs, centre, n, grow, turns=0.):
    """rings round the points P at the heights zs, from above down; grow(k, a, r) -> radius"""
    a = np.arange(n) * 2 * np.pi / n + turns; v, R = [], []
    for k, z in enumerate(zs):
        c = centre(z); q = None
        for wide in (.022, .035, .05, .07):      # until the points stand all round the middle
            s = P[np.abs(P[:, 2] - z) < wide]; q = round_(s, c, a) if len(s) > 5 else None
            if q is not None and q.min() > .45 * np.median(q) > .01: break
        else: q = None if q is None else np.clip(q, .7 * abs(np.median(q)), None)
        R.append(grow(k, a, None if q is None else np.minimum(q, 1.35 * np.median(q))))
    R = np.array(R); G = [R]
    for _ in range(3 if len(zs) > 20 else 1 if len(zs) > 10 else 0): Q = G[-1]; G.append(np.concatenate([Q[:1], (Q[:-2] + 2 * Q[1:-1] + Q[2:]) / 4, Q[-1:]]))      # no ring stands out from its neighbours
    for z, r in zip(zs, G[-1]): c = centre(z); v.append(np.stack([c[0] + r * np.cos(a), c[1] + r * np.sin(a), np.full(n, z)], 1))
    t = [q for k in range(len(zs) - 1) for i in range(n) for q in ((k * n + i, k * n + n + i, k * n + n + (i + 1) % n), (k * n + i, k * n + n + (i + 1) % n, k * n + (i + 1) % n))]; return np.concatenate(v), np.array(t)
def cut(l, z):
    """what of a mesh lies above the height z, cut straight"""
    return keep(l, l.v[:, 2] - z)
def keep(l, g):
    """what of a mesh has g, a number for each point, above nothing"""
    V, U, W, T, new = [l.v], [l.uv], [l.w], [], {}; n = len(l.v); up = g >= 0
    def at(i, j):
        nonlocal n
        k = (min(i, j), max(i, j))
        if k not in new: f = g[k[0]] / (g[k[0]] - g[k[1]]); [L.append((x[k[0]] * (1 - f) + x[k[1]] * f)[None]) for L, x in ((V, l.v), (U, l.uv), (W, l.w))]; new[k] = n; n += 1
        return new[k]
    for t in l.tri:
        p = []
        for i, j in zip(t, np.roll(t, -1)): p += [i] if up[i] else []; p += [at(i, j)] if up[i] != up[j] else []
        T += [(p[0], p[k], p[k + 1]) for k in range(1, len(p) - 1)]
    return pack.Lod(np.concatenate(V), np.concatenate(U), np.array(T), np.concatenate(W))
def sling(d, top):
    """a bag at the left hip, a little behind it, its strap over the right shoulder: laid round the finished top of that season"""
    J = d['joints']; l = top[0]; arm = [ID[b + s] for s in ('_l', '_r') for b in ('upperarm', 'upperarm_twist', 'lowerarm', 'lowerarm_twist', 'hand')]; w = np.asarray(l.w); sh = J[ID['upperarm_r']]; m = (w[:, arm].sum(1) < .35) | ((np.abs(l.v[:, 1]) < sh[1] * .86) & (l.v[:, 2] > sh[2] - .02)); P, Q = l.v[m], w[m]; tree = cKDTree(P); hip = J[ID['thigh_l']]
    a, b = np.array([J[ID['spine_03']][0], sh[1] * .52, sh[2] + .05]), np.array([J[ID['pelvis']][0], .155, hip[2] + .05]); c = (a + b) / 2; e = (b - a) / np.linalg.norm(b - a); X = np.array([1., 0, 0]); nrm = np.cross(X, e); r = []
    for n in (40, 20, 10):
        t = np.arange(n) * 2 * np.pi / n; s = (P - c); s = s[np.abs(s @ nrm) < .045]; s = np.stack([s @ X, s @ e, np.zeros(len(s))], 1); R = round_(s, np.zeros(2), t); u = dense(l)[0] - c; u = u[np.abs(u @ nrm) < .024]; far = np.hypot(u @ X, u @ e); an = np.arctan2(u @ e, u @ X); R = np.maximum(R, [far[np.abs((an - x + np.pi) % (2 * np.pi) - np.pi) < 4.4 / n].max(initial=0) - .009 for x in t])
        for _ in range(3): R = np.maximum(R, (np.roll(R, 1) + np.roll(R, -1)) / 2)      # drawn straight over every hollow
        D = np.cos(t)[:, None] * X + np.sin(t)[:, None] * e; q = Mesh(); C = c + D * (R + .015)[:, None]; side = nrm * .019
        q.add(np.concatenate([C - side, C + side, C - side - D * .005, C + side - D * .005]), [w_ for i in range(n) for j in [(i + 1) % n] for w_ in ((i, j, n + j), (i, n + j, n + i), (i, 2 * n + i, 2 * n + j), (i, 2 * n + j, j), (n + i, n + j, 3 * n + j), (n + i, 3 * n + j, 3 * n + i))], 'cloth'); k = len(q.v[0]); v0 = q.v[0]; sgn = np.einsum('ij,ij->', np.cross(v0[1] - v0[0], v0[n + 1] - v0[0])[None], D[:1]); q.t[0] = q.t[0][:, ::-1] if sgn < 0 else q.t[0]
        low = P[(np.abs(P[:, 2] - b[2] + .06) < .10) & (np.abs(P[:, 0] - b[0] + .07) < .10)]; y = low[:, 1].max() + .038; o = np.array([b[0] - .075, y, b[2] - .085]); q.slab(o, np.array([1., 0, 0]), np.array([0, 0, 1.]), np.array([0, -1., 0]), (.29, .20, .066), ('cloth', 'cloth', 'cloth'), .035, 4 if n > 20 else 2)
        if n > 10: q.slab(o + [0, .034, .035], np.array([1., 0, 0]), np.array([0, 0, 1.]), np.array([0, -1., 0]), (.292, .135, .008), ('cloth', 'cloth', 'cloth'), .03, 4 if n > 20 else 2)      # its flap
        v, u, f = q.out(); g, i = tree.query(v, 8); z = 1 / (g + .01); B = (Q[i] * (z / z.sum(1, keepdims=True))[..., None]).sum(1); B[k:] = 0; B[k:, ID['pelvis']] = .7; B[k:, ID['spine_01']] = .3; r.append(pack.Lod(v, u, f, B))
    return r
def above_all(v, tri, w, under, gap, may, rounds=14):
    """the whole surface v, tri moved out until no spot of the mesh under it, taken in points a centimetre apart, is nearer to it than gap: between its points a coarse surface cuts through what a finer one goes round. Gives also how far the worst spot still comes through"""
    un = pack.normals(under.v, under.tri); un = un / np.maximum(np.linalg.norm(un, axis=1, keepdims=True), 1e-9); a = np.array([(i, j, 5 - i - j) for i in range(6) for j in range(6 - i)]) / 5.; P = np.einsum('ki,nij->nkj', a, under.v[under.tri]).reshape(-1, 3); N = np.einsum('ki,nij->nkj', a, un[under.tri]).reshape(-1, 3); _, k = np.unique(np.round(P / .007).astype(int), axis=0, return_index=True); P, N = P[k], N[k]; k = ((P[:, :2] - [np.median(P[:, 0]), 0]) * N[:, :2]).sum(1) > .2 * np.hypot(P[:, 0] - np.median(P[:, 0]), P[:, 1]); P, N = P[k], N[k]      # not the turned-in side of a hem
    b = np.array([(i, j, 7 - i - j) for i in range(8) for j in range(8 - i)]) / 7.; v = v.copy(); part, cnt = pack.places(v); worst = 0
    for _ in range(rounds):
        Q = np.einsum('ki,nij->nkj', b, v[tri]).reshape(-1, 3); m = np.einsum('ki,ni->nk', b, may[tri].astype(float).mean(1, keepdims=True) * np.ones(3)).reshape(-1); e, j = cKDTree(Q).query(P, distance_upper_bound=.05); ok = np.isfinite(e); j = np.where(ok, j, 0); h = ((Q[j] - P) * N).sum(1); need = np.where(ok & (m[j] > .5), np.clip(gap - h, 0, .02), 0); worst = need.max()
        if worst < .001: break
        t = tri[j // len(b)]; c = b[j % len(b)]; mv = np.zeros(len(v)); [np.maximum.at(mv, t[:, i], need * (c[:, i] > .05)) for i in range(3)]; dv = np.zeros((len(v), 3)); [np.add.at(dv, t[:, i], N * need[:, None]) for i in range(3)]; dv /= np.maximum(np.linalg.norm(dv, axis=1, keepdims=True), 1e-9); v = pack.together(part, cnt, v + dv * (mv * may)[:, None])
    return v, worst
def clear(v, under, gap, may, rounds=4):
    """the points v, where may is 1, moved out until they lie gap above a mesh worn under them"""
    n = pack.normals(under.v, under.tri); tree = cKDTree(under.v); v = v.copy()
    for _ in range(rounds):
        g, i = tree.query(v, 4); d = np.einsum('kij,kij->ki', v[:, None] - under.v[i], n[i]); near = g[:, :1] < .06; k = np.clip(gap - d.min(1), 0, .012) * near[:, 0] * may; k = np.maximum(k, k[cKDTree(v).query(v, min(14, len(v)))[1]].mean(1)) * may; v += n[i[:, 0]] * k[:, None]
    return v
def shorter(d, top, trousers, hem):
    """a top whose hem ends hem above the hip joint, as most do in the films (they were made a hand longer): what is below the waist is drawn together upwards and kept clear of the trousers"""
    J = d['joints']; arm = [ID[b + s] for s in ('_l', '_r') for b in ('upperarm', 'upperarm_twist', 'lowerarm', 'lowerarm_twist', 'hand')]; w0 = np.asarray(top[0].w)[:, arm].sum(1) < .3; old = top[0].v[w0, 2].min(); zw = J[ID['thigh_l']][2] + .165; k = min(1, (zw - J[ID['thigh_l']][2] - hem) / (zw - old)); c = np.array([J[ID['pelvis']][0], 0.]); m = 48; an = np.arange(m) * 2 * np.pi / m; T = trousers[0].v; zs = np.linspace(J[ID['thigh_l']][2] + hem - .02, T[:, 2].max() - .02, 9); R = np.array([round_(T[np.abs(T[:, 2] - z) < .02], c, an) for z in zs]); R = np.concatenate([R[:1], (R[:-2] + 2 * R[1:-1] + R[2:]) / 4, R[-1:]]) + .008
    def out(v):      # not inside the outline of the trousers; that has no fly and no pockets which would show through
        a = np.arctan2(v[:, 1], v[:, 0] - c[0]) / (2 * np.pi) * m % m; i = a.astype(int) % m; f = a - np.floor(a); y = np.clip((v[:, 2] - zs[0]) / (zs[1] - zs[0]), 0, len(zs) - 1.001); j = y.astype(int); g = y - j; at = lambda j: R[j, i] * (1 - f) + R[j, (i + 1) % m] * f; r = at(j) * (1 - g) + at(j + 1) * g; own = np.hypot(v[:, 0] - c[0], v[:, 1]); fade = ease((zw - v[:, 2]) / .05); k = 1 + (np.maximum(r / np.maximum(own, 1e-6), 1) - 1) * fade
        return np.stack([c[0] + (v[:, 0] - c[0]) * k, v[:, 1] * k, v[:, 2]], 1)
    for l in top:
        body = np.asarray(l.w)[:, arm].sum(1) < .3; low = body & (l.v[:, 2] < zw); l.v = l.v.copy(); l.v[low, 2] = zw - (zw - l.v[low, 2]) * k; v0_ = l.v.copy(); l.v[low] = out(l.v[low]); welded(l, v0_); w_ = np.array(l.w, float); t_ = .5 * ease((J[ID['thigh_l']][2] + .10 - l.v[:, 2]) / .08) * body
        for s_ in ('_l', '_r'): i_ = ID['thigh' + s_]; w_[:, ID['pelvis']] += w_[:, i_] * t_; w_[:, i_] *= 1 - t_      # the hem swings less than the thighs
        l.w = w_; l.n = pack.normals(l.v, l.tri)
    return top
def bare(ls):
    """without the hems of sew.py: every change of the mesh would push their inner side through the outer one; hem() makes them again at the end"""
    r = []
    for l in ls:
        s = np.asarray(l.shade); s = s / 255. if s.max() > 1.5 else s; q = pack.Lod(l.v.copy(), l.uv, l.tri[(s[l.tri] > .8).all(1)], np.array(l.w, float), n=l.n); k, c = pack.places(q.v); w = np.zeros((len(c), q.w.shape[1])); np.add.at(w, k, q.w); w /= c[:, None]; T = k[q.tri]; e = np.r_[T[:, :2], T[:, 1:], T[:, [2, 0]]]
        for _ in range(4):      # a point at the hip that took after the hand beside it would be torn out by that
            m = np.zeros_like(w); n = np.zeros(len(w)); [(np.add.at(m, e[:, i], w[e[:, 1 - i]]), np.add.at(n, e[:, i], 1)) for i in (0, 1)]; m /= np.maximum(n, 1)[:, None]; odd = (np.abs(w[:, ARMS].sum(1) - m[:, ARMS].sum(1)) > .22) & (n > 0); w[odd] = m[odd]
        q.w = w[k]; r.append(q)
    return r
def skinned(d):
    """points and normals of the skin alone, and a tree of them"""
    f = d['f'][d['g'] == list(d['groups']).index('body')][..., 0]; T = np.concatenate([f[:, :3], f[f[:, 3] >= 0][:, [0, 2, 3]]]); B = np.unique(T); return d['vp'][B], pack.normals(d['vp'], T)[B], cKDTree(d['vp'][B])
def fitting(d, l, short, thick):
    """a top lies on the shoulder and falls from there; the sleeve is wide where the arm bends and not above, and its cuff ends at the wrist"""
    J = d['joints']; S, N, tree = skinned(d); v, w = l.v.copy(), np.asarray(l.w); k, c = pack.places(v); T = k[l.tri]; e = np.r_[T[:, :2], T[:, 1:], T[:, [2, 0]]]; arm = w[:, ARMS].sum(1); g, i = tree.query(v, 6); y = 1 / (g + .004); y /= y.sum(1, keepdims=True); n = (N[i] * y[..., None]).sum(1); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); h = (np.einsum('kij,kij->ki', v[:, None] - S[i], N[i]) * y).sum(1); less = np.zeros(len(v))
    for s, g_ in (('_l', 1), ('_r', -1)):
        a, b = J[ID['upperarm' + s]], J[ID['lowerarm' + s]]; L = np.linalg.norm(b - a); t = (v - a) @ (b - a) / L; side = v[:, 1] * g_ > .05; on = np.maximum(ease((arm - .35) / .3), ease((v[:, 2] - a[2] + .035) / .05)) * side * ease((np.abs(v[:, 1]) - .055) / .05)
        cap = np.interp(t, [.0, .05, .12, .20, L], [.004, .006, .010, .015, .021]) if not short else np.interp(t, [.0, .05, .12, .20], [.004, .006, .011, .015]); less = np.maximum(less, np.clip(h - cap - thick, 0, .04) * on * ease((L + .02 - t) / .05))
        if not short: c_ = J[ID['hand' + s]]; L2 = np.linalg.norm(c_ - b); u = (v - b) @ (c_ - b) / L2 ** 2; cap = np.interp(u, [0, .35, .8, 1.], [.020, .021, .017, .012]); less = np.maximum(less, np.clip(h - cap - thick, 0, .04) * ease((arm - .5) / .3) * side * ease((u + .15) / .2))
    O = np.zeros((len(c), 3)); np.add.at(O, k, -n * less[:, None]); O /= c[:, None]
    for _ in range(3): M, C = np.zeros_like(O), np.zeros(len(O)); [(np.add.at(M, e[:, j], O[e[:, 1 - j]]), np.add.at(C, e[:, j], 1)) for j in (0, 1)]; O = np.where((C > 0)[:, None], .5 * O + .5 * M / np.maximum(C, 1)[:, None], O)
    v = v + O[k]
    if not short:
        for s in ('_l', '_r'):
            a, b = J[ID['lowerarm' + s]], J[ID['hand' + s]]; L = np.linalg.norm(b - a); D = (b - a) / L; f = w[:, [ID[x + s] for x in ('lowerarm', 'lowerarm_twist', 'hand')]].sum(1); t = (v - a) @ D; m = (f > .5) & (t > .5 * L); far = np.percentile(t[m], 99.5); to = L + .012; x = np.where(m, np.clip(t - .5 * L, 0, None), 0); v -= np.outer(x * max(0, 1 - (to - .5 * L) / (far - .5 * L)), D); p = v - a - np.outer((v - a) @ D, D); v -= p * (.16 * m * ease((t - far + .07) / .03))[:, None]      # and is narrower
    return pack.Lod(pack.together(k, c, v), l.uv, l.tri, l.w, shade=None if l.shade is None else np.asarray(l.shade) / 255.)
def calm(d, lods, short, loose=True):
    """loose cloth over the chest hangs from its highest places and does not follow every hollow between them; the collar of the neck lies even, and so do short sleeves"""
    from scipy.ndimage import gaussian_filter, maximum_filter
    Sb, Nb, skin = skinned(d); lods = [fitting(d, l, short, 0 if loose else .014) for l in lods]; J = d['joints']; nk = J[ID['neck_01']]; r = []; ys = np.arange(-.20, .201, .01); zs = np.arange(1.00, 1.46, .01); X = None
    for l in lods:
        v, w = l.v.copy(), np.asarray(l.w); arm = w[:, ARMS].sum(1); k, c = pack.places(v); T = k[l.tri]; T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]; e = np.r_[T[:, :2], T[:, 1:], T[:, [2, 0]]]; n = len(c); q = np.sort(e, 1); u, cnt = np.unique(q, axis=0, return_counts=True); rim = np.zeros(n, bool); rim[u[cnt == 1].ravel()] = True
        if X is None:      # the front of the chest as a map of heights
            P, N_, _ = dense(l); m = (N_[:, 0] > .15) & (P[:, 0] > J[ID['spine_03']][0] - .02); X = np.full((len(ys), len(zs)), np.nan); i, j = np.round((P[m, 1] + .2) / .01).astype(int), np.round((P[m, 2] - 1.) / .01).astype(int); ok = (i >= 0) & (i < len(ys)) & (j >= 0) & (j < len(zs)); X = np.full(X.shape, -9.); np.maximum.at(X, (i[ok], j[ok]), P[m, 0][ok]); has = (X > -8) * 1.; Y = maximum_filter(np.where(X > -8, X, -9), (15, 9)); Y = np.where(Y > -8, Y, 0); W_ = (Y != 0) * 1.; X = gaussian_filter(Y * W_, 2.8) / np.maximum(gaussian_filter(W_, 2.8), 1e-3)
        i, j = np.clip((v[:, 1] + .2) / .01, 0, len(ys) - 1.01), np.clip((v[:, 2] - 1.) / .01, 0, len(zs) - 1.01); a, b = i.astype(int), j.astype(int); f, g = i - a, j - b; x = X[a, b] * (1 - f) * (1 - g) + X[a + 1, b] * f * (1 - g) + X[a, b + 1] * (1 - f) * g + X[a + 1, b + 1] * f * g; z = v[:, 2] - nk[2]
        may = ease((v[:, 0] - J[ID['spine_03']][0] - .03) / .05) * ease((.135 - np.abs(v[:, 1])) / .05) * ease((-.075 - z) / .05) * ease((z + .43) / .10) * (arm < .2) * loose; v[:, 0] += np.clip(x - v[:, 0], -.004, .030) * may; P = np.zeros((n, 3)); P[k] = v; A = np.zeros(n); A[k] = arm; z = P[:, 2] - nk[2]
        band = (A < .3) * (np.hypot(P[:, 1], P[:, 0] - nk[0] - .01) < .15) * ease((z + .085) / .03); m = np.maximum(band, (A > .45) * ease((A - .45) / .3) * short); m[rim] *= band[rim] > 0; both = rim[e[:, 0]] == rim[e[:, 1]]; E = [e[~rim[e[:, 0]]], e[~rim[e[:, 1]]][:, ::-1], u[cnt == 1], u[cnt == 1][:, ::-1]]; E = np.concatenate(E)      # an edge only follows its neighbours along the edge
        if len(lods[0].v) > 2 * len(l.v): m = m * .4
        for s_ in (.55, -.50) * 7:
            M = np.zeros((n, 3)); C = np.zeros(n); np.add.at(M, E[:, 0], P[E[:, 1]]); np.add.at(C, E[:, 0], 1); P += (M / np.maximum(C, 1)[:, None] - P) * (s_ * m * (C > 0))[:, None]
        if short:      # the arm does not come through its sleeves
            for s_ in ('_l', '_r'): a_, b_ = J[ID['upperarm' + s_]], J[ID['lowerarm' + s_]]; L = np.linalg.norm(b_ - a_); D = (b_ - a_) / L; t_ = (P - a_) @ D; near = P - a_ - np.outer(t_, D); side = (A > .4) * (np.sign(P[:, 1]) == np.sign(a_[1])); g_, i_ = skin.query(P); h_ = ((P - Sb[i_]) * Nb[i_]).sum(1); far_ = .009 if len(l.v) * 2 > len(lods[0].v) else .013 if len(l.v) * 8 > len(lods[0].v) else .017; P += Nb[i_] * (np.where(g_ < .05, np.clip(far_ - h_, 0, .03), 0) * side * ease((t_ - .05) / .05))[:, None]
        q = pack.Lod(P[k], l.uv, l.tri, l.w); q.shade = l.shade; r.append(q)
    return r
def fall(d, lods, much=.62):
    """trouser legs fall from the knee in a few soft folds and end open on the shoe, not gathered"""
    from scipy.ndimage import gaussian_filter
    J = d['joints']; r = []; Sb, Nb, skin = skinned(d); knee = J[ID['calf_l']][2]; zs = np.arange(.0, knee + .16, .015); m_ = 32; grid, foot = {}, {}
    for l in lods:
        v = l.v.copy()
        for s in (1, -1):
            side = '_l' if s > 0 else '_r'; K, F = J[ID['calf' + side]], J[ID['foot' + side]]; ax = lambda z: np.stack([np.interp(z, [F[2], K[2]], [F[i], K[i]]) for i in (0, 1)], 1); i = np.nonzero((v[:, 1] * s > 0) & (v[:, 2] < knee + .12))[0]; rel = v[i, :2] - ax(v[i, 2]); an = np.arctan2(rel[:, 1], rel[:, 0]); R = np.hypot(rel[:, 0], rel[:, 1])
            if s not in grid:
                P = dense(l, False)[0]; P = P[(P[:, 1] * s > 0) & (P[:, 2] < knee + .15)]; q = P[:, :2] - ax(P[:, 2]); a = ((np.arctan2(q[:, 1], q[:, 0]) / (2 * np.pi) + .5) * m_).astype(int) % m_; b = np.clip((P[:, 2] / .015).astype(int), 0, len(zs) - 1); H, N_ = np.zeros((m_, len(zs))), np.zeros((m_, len(zs))); np.add.at(H, (a, b), np.hypot(q[:, 0], q[:, 1])); np.add.at(N_, (a, b), 1); G = gaussian_filter(H, (2.2, 2.), mode=['wrap', 'nearest']) / np.maximum(gaussian_filter(N_, (2.2, 2.), mode=['wrap', 'nearest']), 1e-6); lo = int(.13 / .015)
                for j in range(lo): G[:, j] = np.maximum(G[:, j], G[:, lo] * (1 + .10 * (lo - j) / lo))
                grid[s] = G
            G = grid[s]; f = (an / (2 * np.pi) + .5) * m_ - .5; f0 = np.floor(f).astype(int); g = f - f0; h = np.clip(v[i, 2] / .015 - .5, 0, len(zs) - 1.01); h0 = h.astype(int); k = h - h0; at = lambda x, y: G[x % m_, y]; T = (at(f0, h0) * (1 - g) + at(f0 + 1, h0) * g) * (1 - k) + (at(f0, h0 + 1) * (1 - g) + at(f0 + 1, h0 + 1) * g) * k
            w = ease((knee + .11 - v[i, 2]) / .12) * np.maximum(much, ease((.13 - v[i, 2]) / .05) * .92); R1 = R + (T - R) * w; z = v[i, 2]; ph = an + (.6 if s > 0 else 2.2); stack = ease((.27 - z) / .08) * ease((z - .035) / .03); wave = np.sin((z + .012 * np.sin(ph) + .006 * np.sin(2 * ph + 1)) * 2 * np.pi / (.060 + .10 * z)); R1 = R1 + stack * (.0085 * wave * (.7 + .3 * np.sin(2 * ph)) + .004); v[i, :2] = ax(z) + rel * (R1 / np.maximum(R, 1e-6))[:, None]
            if s not in foot: foot[s] = z.min()
            v[i, 2] = z - (foot[s] - .014 - .034 * ease((np.cos(an) + .15) / 1.1)) * ease((.42 - z) / .36)      # long enough to lie on the shoe in front and nearly on the ground behind, pushed together in a few folds above it
        k, c = pack.places(l.v); v = pack.together(k, c, v); P = np.zeros((len(c), 3)); P[k] = v; T = k[l.tri]; e = np.r_[T[:, :2], T[:, 1:], T[:, [2, 0]]]; hz = J[ID['thigh_l']][2]; m = ease((.085 - np.abs(P[:, 1])) / .04) * ease((P[:, 2] - hz + .23) / .06) * ease((P[:, 2].max() - .035 - P[:, 2]) / .05) * ease((P[:, 0] - J[ID['pelvis']][0] + .06) / .05)      # no deep crease at the fly and between the legs
        for _ in range(30 if len(l.v) > 2500 else 8): M, C = np.zeros_like(P), np.zeros(len(P)); [(np.add.at(M, e[:, i], P[e[:, 1 - i]]), np.add.at(C, e[:, i], 1)) for i in (0, 1)]; P += (M / np.maximum(C, 1)[:, None] - P) * (.6 * m * (C > 0))[:, None]
        g, i = skin.query(P); h = ((P - Sb[i]) * Nb[i]).sum(1); P += Nb[i] * (np.where(g < .05, np.clip(.007 - h, 0, .03), 0) * ease(m * 3))[:, None]
        for _ in range(4): M, C = np.zeros_like(P), np.zeros(len(P)); [(np.add.at(M, e[:, i], P[e[:, 1 - i]]), np.add.at(C, e[:, i], 1)) for i in (0, 1)]; P += (M / np.maximum(C, 1)[:, None] - P) * (.5 * ease(m * 3) * (C > 0))[:, None]
        q = pack.Lod(P[k], l.uv, l.tri, l.w); q.shade = l.shade; r.append(q)
    return r
def welded(l, v0):
    """points that lay together before lie together still, or the seam gapes"""
    l.v = pack.together(*pack.places(v0), l.v); return l
def hem(l, deep=.014, thick=.0035, slit=.16, open_=1e9):
    """small slits are closed; round every longer edge the cloth goes a little way back inside, so that it has a thickness"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    k, c = pack.places(l.v); n = len(c); t = l.tri; T = k[t]; ok = (T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2]); t, T = t[ok], T[ok]; a, b = np.r_[t[:, 0], t[:, 1], t[:, 2]], np.r_[t[:, 1], t[:, 2], t[:, 0]]; A, B = k[a], k[b]; key = np.minimum(A, B) * n + np.maximum(A, B); u, inv, cnt = np.unique(key, return_inverse=True, return_counts=True); rim = np.nonzero(cnt[inv.ravel()] == 1)[0]
    P = np.zeros((n, 3)); P[k] = l.v; g = connected_components(coo_matrix((np.ones(len(rim)), (A[rim], B[rim])), (n, n)), directed=False)[1]; size = np.bincount(g[A[rim]], np.linalg.norm(P[A[rim]] - P[B[rim]], axis=1), minlength=g.max() + 1); shut = 0
    for i in np.unique(g[A[rim]]):
        if size[i] < slit: m = g == i; P[m] = P[m].mean(0); shut += 1
    v = P[k]; rim = rim[size[g[A[rim]]] >= slit]; s = np.ones(len(v)) if l.shade is None or np.max(l.shade) > 1.5 else np.asarray(l.shade); r = pack.Lod(v, l.uv, t, l.w); r.n = pack.normals(v, t)
    if not len(rim): return r
    inward = np.zeros((n, 3)); mid = P[T].mean(1)
    for j in range(3): np.add.at(inward, T[:, j], mid - P[T[:, j]])
    nw = np.zeros((n, 3)); nw[k] = r.n; e0, e1 = A[rim], B[rim]; on = np.unique(np.r_[e0, e1]); one = lambda x: x / np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-9); inward = one(inward)
    for _ in range(12):
        for x in (inward, nw): y = np.zeros_like(x); np.add.at(y, e0, x[e1]); np.add.at(y, e1, x[e0]); x[on] = one(x[on] + y[on])
    x, y = nw, one(inward - nw * (inward * nw).sum(1, keepdims=True)); ids, back = np.unique(np.r_[a[rim], b[rim]], return_inverse=True); back = back.ravel(); m = len(v); h = len(ids); K = k[ids]
    v2 = np.concatenate([v, v[ids] - x[K] * thick * .6 - y[K] * .0012, v[ids] - x[K] * (thick + .005) + y[K] * deep]); C, Nn, Wn = dense(r, False); tree = cKDTree(C)
    for _ in range(4):      # the inner side stays behind the outer one where the cloth is curved
        e, i_ = tree.query(v2[m + h:]); s_ = ((v2[m + h:] - C[i_]) * Nn[i_]).sum(1); v2[m + h:] -= Nn[i_] * np.where(e < .03, np.clip(s_ + .0025, 0, .01), 0)[:, None]
    e, i_ = tree.query(v2[m + h:], 60); w0 = np.asarray(l.w)[ids]; same = np.abs(Wn[i_][..., ARMS].sum(2) - w0[:, None, ARMS].sum(2)) < .12; e = np.where(same, e, 9.); j_ = e.argmin(1); r_ = np.arange(h); W2 = np.where((e[r_, j_] < .02)[:, None], Wn[i_[r_, j_]], w0)      # and moves with what it lies behind
    q0, q1 = m + back[:len(rim)], m + back[len(rim):]; i, j = a[rim], b[rim]
    q = pack.Lod(v2, np.concatenate([l.uv, l.uv[ids], l.uv[ids]]), np.concatenate([t, np.stack([j, i, q0], 1), np.stack([j, q0, q1], 1), np.stack([q1, q0, q0 + h], 1), np.stack([q1, q0 + h, q1 + h], 1)]), np.concatenate([l.w, l.w[ids], W2])); q.shade = np.concatenate([s, np.full(h, .7), np.full(h, .3)]) * 255; print('   hem of', len(rim), 'edges,', shut, 'slits closed'); return q
ARMS = [ID[b + s] for s in ('_l', '_r') for b in ('upperarm', 'upperarm_twist', 'lowerarm', 'lowerarm_twist', 'hand')]
def dense(l, body=True, n=5):
    """points close together all over a mesh, their normals and weights; body: without the sleeves"""
    t = l.tri; w = np.asarray(l.w); t = t[(w[:, ARMS].sum(1)[t] < .45).all(1)] if body else t; a = np.array([(i, j, n - i - j) for i in range(n + 1) for j in range(n + 1 - i)]) / n; m = pack.normals(l.v, l.tri); f = lambda x: np.einsum('ki,nij->nkj', a, x[t]).reshape(-1, x.shape[1]); q = f(m); return f(l.v), q / np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-9), f(w)
def straps(d, bag, top):
    """the straps of a backpack made anew on the cloth of somebody: padded over the shoulder and down the chest, a band from there round the side to the foot of the bag"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    J = d['joints']; sz = J[ID['upperarm_l']][2]; C, Nn, Wn = dense(top[0]); tree = cKDTree(C); out = []; tail = None
    for l, (n, prof) in zip(bag, ((46, [(-1, .25), (-.90, .72), (-.74, .72), (-.62, 1.15), (.62, 1.15), (.74, .72), (.90, .72), (1, .25), (.8, 0), (-.8, 0)]), (20, [(-1, .1), (-.6, 1), (.6, 1), (1, .1)]), (8, [(-1, .5), (1, .5)]))):
        k, c = pack.places(l.v); T = k[l.tri]; g = connected_components(coo_matrix((np.ones(len(T) * 2), (np.r_[T[:, 0], T[:, 1]], np.r_[T[:, 1], T[:, 2]])), (len(c), len(c))), directed=False)[1][k]; old = np.zeros(len(l.v), bool); tails = {}
        for i in np.unique(g):
            q = l.v[g == i]
            if np.asarray(l.w)[g == i][:, ID['bag']].min() > .75 and q[:, 0].max() < J[ID['spine_03']][0]: continue
            old |= g == i
            if q[:, 2].max() < sz - .18: tails[np.sign(q[:, 1].mean())] = q[q[:, 0] < q[:, 0].min() + .02].mean(0)
        l.v = l.v - np.array([0, 0, .038]); hang = np.asarray(l.w)[:, ID['bag']] > .75; zt, zb = l.v[hang, 2].max(), l.v[hang, 2].min(); e = np.clip((zt - l.v[:, 2]) / (zt - zb), 0, 1); mx = l.v[hang, 0].max(); l.v[:, 0] = np.where(hang, mx + (l.v[:, 0] - mx) * (.94 + .20 * np.sin(np.clip(e * 1.25, 0, 1) * np.pi * .72)), l.v[:, 0]); l.v[:, 2] -= hang * .012 * e      # it hangs low, its load sunk to the bottom
        tails = {s_: q_ - [0, 0, .044] for s_, q_ in tails.items()}; tail = tails if len(tails) == 2 else tail; body = l.v[~old & (np.asarray(l.w)[:, ID['bag']] > .75)]; tri = l.tri[~old[l.tri].any(1)]; big = tri[np.argmax(np.linalg.norm(np.cross(l.v[tri[:, 1]] - l.v[tri[:, 0]], l.v[tri[:, 2]] - l.v[tri[:, 0]]), axis=1))]; u0 = l.uv[big].mean(0); V, U, F, W_, S = [l.v], [l.uv], [tri], [np.asarray(l.w)], [np.full(len(l.v), 255.) if l.shade is None else l.shade]; at = len(l.v)
        for s in (1, -1):
            end = tail[s] if tail else np.array([body[:, 0].max() - .06, s * .108, sz - .34]); rays = []
            for t in np.linspace(0, 1, 26): a = np.pi * (.93 - .93 * t); rays.append((np.array([-.012, s * (.074 + .022 * t), sz - .08]), np.array([np.cos(a), 0, np.sin(a)])))
            for t in np.linspace(.08, 1, 12): rays.append((np.array([-.012, s * (.096 + .010 * t), sz - .08 - .115 * t]), np.array([1., 0, 0])))
            for t in np.linspace(.06, .96, 24): a = np.radians(50 + 106 * t); rays.append((np.array([-.015, 0, sz - .215 - .125 * t]), np.array([np.cos(a), s * np.sin(a), 0])))
            P, Q = [], []
            for o, r in rays:
                e = C - o; h = e @ r; near = (np.linalg.norm(e - h[:, None] * r, axis=1) < .016) & (h > .03)
                if near.sum() > 2: i = np.nonzero(near)[0]; i = i[np.argmax(h[i])]; P.append(o + r * h[i]); Q.append(Nn[i] if Nn[i] @ r > 0 else r)
                elif r[2] == 0 and len(P): P.append(None); Q.append(r)
            ok = [i for i, p in enumerate(P) if p is not None]; P, Q = np.array([P[i] for i in ok] + [end]), np.array([Q[i] for i in ok] + [Q[ok[-1]]])
            for _ in range(24): m = (P[2:] + P[:-2]) / 2; P[1:-1] = P[1:-1] * .5 + .5 * m; Q[1:-1] = Q[1:-1] * .5 + .25 * (Q[2:] + Q[:-2])
            L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; x = np.linspace(0, L[-1], n); P, Q = [np.stack([np.interp(x, L, y[:, i]) for i in range(3)], 1) for y in (P, Q)]; Q /= np.linalg.norm(Q, axis=1, keepdims=True)
            pad = ease((.43 - x) / .07); wide = .019 + .032 * pad; thick = .0025 + .0095 * pad; T_ = np.gradient(P, axis=0); T_ /= np.linalg.norm(T_, axis=1, keepdims=True); B = np.cross(T_, Q); B /= np.linalg.norm(B, axis=1, keepdims=True); Q = np.cross(B, T_); lift = np.zeros(n)
            for _ in range(5):      # clear of the cloth over its whole width
                need = np.zeros(n)
                for y in (-.9, -.45, 0, .45, .9): p = P + Q * lift[:, None] + B * (y * wide / 2)[:, None]; e, j = tree.query(p); need = np.maximum(need, np.where(e < .05, .0030 - ((p - C[j]) * Nn[j]).sum(1), 0))
                need[-1] = 0; lift += need
            lift[1:-1] = np.maximum(lift[1:-1], .5 * lift[1:-1] + .25 * (lift[2:] + lift[:-2])); lift = np.minimum(lift, .05); P = P + Q * lift[:, None]; m = len(prof); v = np.concatenate([P[i] + np.array([B[i] * y * wide[i] / 2 + Q[i] * z * thick[i] for y, z in prof]) for i in range(n)]); rows = m if m > 2 else 1
            f = [w_ for i in range(n - 1) for j in range(rows) for a, b in [(i * m + j, i * m + (j + 1) % m)] for w_ in ((a, b, b + m), (a, b + m, a + m))]; f = np.array(f); fn = np.cross(v[f[4][1]] - v[f[4][0]], v[f[4][2]] - v[f[4][0]]); f = f if m == 2 or fn @ Q[0] * (1 if prof[2][1] > .5 else 1) > 0 else f[:, ::-1]
            e, j = tree.query(P, 6); y = 1 / (e + .01); w = (Wn[j] * (y / y.sum(1, keepdims=True))[..., None]).sum(1); w[:, ARMS] *= .15; w /= w.sum(1, keepdims=True); b = np.maximum(ease((.05 - x) / .05), ease((x - x[-1] + .06) / .06))[:, None]; w = w * (1 - b); w[:, ID['bag']] += b[:, 0]
            V.append(v); U.append(np.tile(u0, (len(v), 1))); F.append(f + at); W_.append(np.repeat(w, m, 0)); S.append(np.tile([140. if z < .3 else 255. if z > 1.1 else 105. if len(prof) > 8 and abs(y) < .8 else 215. for y, z in prof], n) * (1 if len(prof) < 9 else np.repeat(np.where(np.arange(n) % 2, 1., .93), m))); at += len(v)
            if len(prof) > 4 or n == 20:      # the buckle that holds the band, and a loop higher up
                for x_, half, tall, high in ((.43, .021, .013, .0075), (.31, .027, .0045, .0135)):
                    i = int(np.argmin(np.abs(x - x_))); o = P[i] + Q[i] * .001; X, Y, Z = B[i] * half, T_[i] * tall, Q[i] * high; box = np.array([o + X * a + Y * b + Z * c * (.75 if abs(a) > .9 else 1) for c in (0, 1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); fb = np.array([(4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)]); nb = np.cross(box[fb[0][1]] - box[fb[0][0]], box[fb[0][2]] - box[fb[0][0]]); fb = fb if nb @ Q[i] > 0 else fb[:, ::-1]; corner = box[fb].reshape(-1, 3); V.append(corner); U.append(np.tile(u0, (30, 1))); F.append(np.arange(30).reshape(-1, 3) + at); W_.append(np.repeat(w[i][None], 30, 0)); S.append(np.full(30, 95.)); at += 30
                    if x_ == .43 and n > 30:      # the loose end of the band below it
                        h_ = 6; e_ = np.arange(h_)[:, None] / (h_ - 1); m0 = P[i] + Q[i] * .010 + e_ * [[.004, s * .016, -.115]] + Q[i] * .010 * np.sin(e_ * 5); v = np.concatenate([m0 - B[i] * .0085, m0 + B[i] * .0085]); t_ = np.array([q_ for j in range(h_ - 1) for q_ in ((j, j + 1, h_ + j + 1), (j, h_ + j + 1, h_ + j))]); t_ = np.concatenate([t_, t_[:, ::-1] + 2 * h_]); V.append(np.concatenate([v, v - Q[i] * .0008])); U.append(np.tile(u0, (4 * h_, 1))); F.append(t_ + at); W_.append(np.repeat(w[i][None], 4 * h_, 0)); S.append(np.full(4 * h_, 190.)); at += 4 * h_
        if n > 10:      # a bottle in the pocket at the side, and the net that holds it
            yb = np.percentile(np.abs(body[body[:, 2] < body[:, 2].min() + .2][:, 1]), 97); o = np.array([np.median(body[:, 0]), yb + .020, body[:, 2].min() + .035]); g_ = 12 if n > 30 else 5
            for zs_, rs_, sh in (((0, .004, .165, .185, .190, .222, .224), (.02, .031, .031, .016, .017, .017, .004), 150.), ((-.012, -.004, .095, .100), (.022, .038, .040, .034), 215.)):
                a = np.arange(g_) * 2 * np.pi / g_; v = np.concatenate([np.stack([o[0] + r_ * np.cos(a), o[1] + r_ * np.sin(a) - (.010 if sh > 200 else 0), np.full(g_, o[2] + z_)], 1) for z_, r_ in zip(zs_, rs_)]); f = np.array([w_ for i in range(len(zs_) - 1) for j in range(g_) for w_ in ((i * g_ + j, i * g_ + (j + 1) % g_, i * g_ + g_ + (j + 1) % g_), (i * g_ + j, i * g_ + g_ + (j + 1) % g_, i * g_ + g_ + j))]); w_b = np.zeros((len(v), len(BONES))); w_b[:, ID['bag']] = 1; V.append(v); U.append(np.tile(u0, (len(v), 1))); F.append(f + at); W_.append(w_b); S.append(np.full(len(v), sh)); at += len(v)
        q = pack.Lod(np.concatenate(V), np.concatenate(U), np.concatenate(F), np.concatenate(W_)); q.shade = np.concatenate(S); out.append(q)
    return out
def collar(d, top, fold, gap):
    """sewn to the edge of the neck of that top: a low one that stands, or (fold) one laid over, with a point on each side; gap: how far it is open in front, radians to each side"""
    J = d['joints']; nk = J[ID['neck_01']]; P, Nn, Wn = dense(top[0]); l = top[0]; rim = l.v[(np.asarray(l.w)[:, ARMS].sum(1) < .3) & (np.abs(l.v[:, 1]) < .12) & (l.v[:, 2] > nk[2] - .12)]; c = np.array([nk[0] + .012, 0.]); th = np.arctan2(rim[:, 1], rim[:, 0] - c[0]); rr = np.hypot(rim[:, 0] - c[0], rim[:, 1]); q = np.linspace(-np.pi, np.pi, 40, endpoint=False); base = []
    for a in q:      # the innermost points in every direction are the edge
        m = np.abs((th - a + np.pi) % (2 * np.pi) - np.pi) < .16; i = np.nonzero(m)[0]; i = i[np.argsort(rr[i])[:4]] if len(i) else i; base.append((rr[i].mean(), rim[i, 2].mean()) if len(i) else (np.nan, np.nan))
    base = np.array(base); ok = np.isfinite(base[:, 0]); X = lambda a: np.stack([np.ones(len(a)), np.cos(a), np.cos(2 * a), np.sin(a) * .0, np.cos(3 * a)], 1)[:, [0, 1, 2, 4]]; co = np.linalg.lstsq(X(q[ok]), base[ok], rcond=None)[0]; skin = d['vp'][(d['W'][:, ID['neck_01']] + d['W'][:, ID['head']]) > .5]; tree = cKDTree(P); r = []
    m = (np.asarray(l.w)[:, ARMS].sum(1) < .05) & (l.v[:, 0] < nk[0] - .02) & (l.v[:, 2] < nk[2] - .10) & (l.v[:, 2] > nk[2] - .32) & (np.abs(l.v[:, 1]) < .10); M = np.linalg.lstsq(np.stack([l.v[m, 1], l.v[m, 2], np.ones(m.sum())], 1), l.uv[m], rcond=None)[0]      # its cloth is a piece of that of the back
    for n, few in ((44, 0), (22, 1), (12, 2)):
        a = np.linspace(gap, 2 * np.pi - gap, n); R, Z = (X(a) @ co).T; f = np.exp(-((a - gap) / .55) ** 2) + np.exp(-((2 * np.pi - gap - a) / .55) ** 2)      # towards the front ends
        if fold: rows = [(-.004, -.008, 0), (.000, .012, 0), (.004, .029, 0), (.011, .034, 0), (.018, .029, .0), (.027, .012, .5), (.036, -.012, 1.), (.0345, -.014, 1.), (.024, .008, .5)]; rows = [rows[i] for i in ((range(9)) if few == 0 else (0, 2, 3, 6, 7) if few == 1 else (0, 3, 6))]
        else: rows = [(.007, -.006, 0), (.0085, .010, 0), (.0070, .030, 0), (.0045, .043, 0), (.0005, .046, 0), (-.0035, .042, 0), (-.0030, .010, 0), (-.001, -.008, 0)]; rows = [rows[i] for i in (range(8) if few == 0 else (0, 2, 4, 5, 7) if few == 1 else (0, 3, 6))]
        V = []
        for o, h, far in rows: V.append(np.stack([c[0] + (R + o + far * .012 * f) * np.cos(a * (1 - 0) ), (R + o + far * .012 * f) * np.sin(a), Z + h - far * f * .026 - (.012 * f if not fold else 0)], 1))
        k = len(rows); V = np.stack(V, 1).reshape(-1, 3); t = [w_ for i in range(n - 1) for j in range(k - 1) for w_ in ((i * k + j, i * k + k + j, i * k + k + j + 1), (i * k + j, i * k + k + j + 1, i * k + j + 1))] + [(i, i + 1 + j, i + j) for i in (0,) for j in range(1, k - 1)] + [((n - 1) * k, (n - 1) * k + j, (n - 1) * k + j + 1) for j in range(1, k - 1)]; t = np.array(t); lay = np.tile([1. if (z < .03 and x > .02) else 0. for x, z, _ in rows], n)
        fn = np.cross(V[t[:, 1]] - V[t[:, 0]], V[t[:, 2]] - V[t[:, 0]]); mid = V[t].mean(1); top_ = np.argmax(mid[:, 2]); t = t[:, ::-1] if fn[top_][2] < 0 else t
        for _ in range(8): e, j = tree.query(V); h = ((V - P[j]) * Nn[j]).sum(1); need = np.where(e < .05, np.clip(.0045 - h, 0, .02), 0) * lay; V = V + Nn[j] * need[:, None]
        e, j = tree.query(V, 6); y = 1 / (e + .01); W = (Wn[j] * (y / y.sum(1, keepdims=True))[..., None]).sum(1); W[:, ARMS] *= .2; W /= W.sum(1, keepdims=True); s = np.repeat(np.arange(n), k) / n * .40 - .20; hh = np.tile([z for _, z, _ in rows], n); s_ = (s + .1) % .2 - .1; q = pack.Lod(V, np.clip(np.stack([s_ * .9, nk[2] - .2 + hh, np.ones(len(V))], 1) @ M, .002, .998), t, W); q.shade = np.tile([150. if (o < .003) else 245. for o, _, _ in rows], n); r.append(q)
    return r
def hood(d, lods, top):
    """the hood of the sweatshirt: laid on this top, open in front in a V, fuller behind"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    J = d['joints']; nk = J[ID['neck_01']]; out = []; P, Nn, _ = dense(top[0]); tree = cKDTree(P)
    for l in lods:
        v = l.v.copy(); k, c = pack.places(v); T = k[l.tri]; g = connected_components(coo_matrix((np.ones(len(T) * 2), (np.r_[T[:, 0], T[:, 1]], np.r_[T[:, 1], T[:, 2]])), (len(c), len(c))), directed=False)[1][k]; lo, hi = [np.array([f(v[g == i, 1]) for i in range(g.max() + 1)])[g] for f in (lambda a: a.min() if len(a) else 0, lambda a: a.max() if len(a) else 0)]; cord = hi - lo < .03; back = ease((nk[0] - .02 - v[:, 0]) / .06); fr = ease((v[:, 0] - nk[0] - .01) / .05); y = np.abs(v[:, 1])
        v[:, 2] -= fr * (.012 + .016 * np.exp(-(y / .045) ** 2)) * ~cord; v[:, 0] -= back * .012; c = np.array([nk[0] - .09, 0, nk[2] - .03]); v += (v - c) * (back * .13)[:, None]; mid = np.array([nk[0] + .09, 0, nk[2] - .075])
        pinch = fr * np.exp(-(y / .012) ** 2) * ~cord; v[:, 0] -= .003 * pinch
        for _ in range(6): e, j = tree.query(v); h = ((v - P[j]) * Nn[j]).sum(1); lowest = np.where(cord, .0045, -.010); v += Nn[j] * np.where(e < .05, np.clip(lowest - h, 0, .02), 0)[:, None]
        q = pack.Lod(pack.together(*pack.places(l.v), v), l.uv, l.tri, l.w, shade=None if l.shade is None else np.asarray(l.shade) / (255. if np.max(l.shade) > 1.5 else 1)); out.append(q)
    return out
def fitted(d, lods, off=.0035):
    """leggings out of the wide trousers: every point goes to the skin of the leg it belongs to"""
    J = d['joints']; legs_ = [ID[b + s] for s in ('_l', '_r') for b in ('thigh', 'calf', 'foot', 'ball')]; m = d['W'][:, legs_ + [ID['pelvis'], ID['spine_01']]].sum(1) > .6; B = np.unique(d['f'][d['g'] == list(d['groups']).index('body')][..., 0]); on = np.zeros(len(m), bool); on[B[B >= 0]] = True; m &= on; f = d['f'][d['g'] == list(d['groups']).index('body')][..., 0]; T = np.concatenate([f[:, :3], f[f[:, 3] >= 0][:, [0, 2, 3]]]); N = pack.normals(d['vp'], T); V, N, trees = d['vp'][m], N[m], []; out = []; hz = J[ID['thigh_l']][2]
    for l in lods:
        v = l.v.copy(); k, c = pack.places(l.v)
        for s in (1, -1):
            q = np.nonzero(v[:, 1] * s >= 0)[0]; i = np.nonzero(V[:, 1] * s > -.004)[0]; ax = np.array([np.interp(v[q, 2], [J[ID[b + '_l']][2] for b in ('foot', 'calf', 'thigh')], [J[ID[b + '_l']][j] for b in ('foot', 'calf', 'thigh')]) for j in (0, 1)]).T; ax[:, 1] *= s; z = v[q, 2]; e = ease((hz + .02 - z) / .12); u = v[q].copy(); u[:, :2] = ax + (u[:, :2] - ax) * (1 - .42 * e)[:, None]; g, j = cKDTree(V[i]).query(u, 5); y = 1 / (g + .004); y /= y.sum(1, keepdims=True); v[q] = ((V[i][j] + N[i][j] * off) * y[..., None]).sum(1); v[q, 2] = .5 * v[q, 2] + .5 * z
        v = pack.together(k, c, v); T_ = k[l.tri]; e = np.r_[T_[:, :2], T_[:, 1:], T_[:, [2, 0]]]; P = np.zeros((len(c), 3)); P[k] = v
        for _ in range(3): M = np.zeros_like(P); n = np.zeros(len(P)); [(np.add.at(M, e[:, i], P[e[:, 1 - i]]), np.add.at(n, e[:, i], 1)) for i in (0, 1)]; P = np.where((n > 0)[:, None], .5 * P + .5 * M / np.maximum(n, 1)[:, None], P)
        q = pack.Lod(P[k] , l.uv, l.tri, l.w); q.v = q.v + q.n * .002; out.append(q)
    return out
def slim(d, lods, at=((.10, 1.), (-.12, .93), (-.42, .80), (-.80, .74)), up=.018):
    """straight trousers out of the wide ones: drawn together round each leg, by the height against the hip joint, and a little shorter"""
    J = d['joints']; out = []; hz = J[ID['thigh_l']][2]; h, k = np.array(at[::-1]).T
    for l in lods:
        v = l.v.copy(); f = np.interp(v[:, 2] - hz, h, k)
        for s, g in (('_l', 1), ('_r', -1)):
            a, b, c = J[ID['thigh' + s]], J[ID['calf' + s]], J[ID['foot' + s]]; m = v[:, 1] * g > 0; z = v[m, 2]; ax = np.stack([np.interp(z, [c[2], b[2], a[2]], [c[i], b[i], a[i]]) for i in (0, 1)], 1); ax[:, 0] -= .012 * np.clip((b[2] - z) / .3, 0, 1); q = ax + (v[m, :2] - ax) * f[m, None]; w = ease((hz - .02 - z) / .10)[:, None]; v[m, :2] = v[m, :2] * (1 - w) + q * w
        v[:, 2] += up * np.clip((J[ID['calf_l']][2] - v[:, 2]) / .4, 0, 1); q = welded(pack.Lod(v, l.uv, l.tri, l.w), l.v); q.n = pack.normals(q.v, q.tri); out.append(q)
    return out
def hung(a, folds, e):
    """hanging folds round the body, -1 to 1: no two of the same width, round in front and narrow behind, wandering a little on their way down"""
    b = a + .16 * np.sin(2 * a + 1) + .10 * np.sin(5 * a) + .10 * e * np.sin(3 * a + 2); x = np.sin(b * folds); return (1 - 2 * (np.abs(x - 1) / 2) ** 1.5) * (.72 + .28 * np.sin(4 * a + 1.3))
def pleated(v, c0, folds, z0, end):
    """less light reaches the bottom of such folds"""
    e = np.clip((z0 - v[:, 2]) / (z0 - end), 0, 1); f = hung(np.arctan2(v[:, 1], v[:, 0] - c0[0]), folds, e); return 255 * (1 - .42 * e ** .6 * np.clip(.35 - f, 0, 1.35) / 1.35)
def around(d, v, trousers, gap, may):
    """v moved out, where may is 1, until they lie gap outside of the outline of the trousers"""
    from scipy.ndimage import gaussian_filter, maximum_filter
    c = np.array([d['joints'][ID['pelvis']][0] - .005, 0.]); P = dense(trousers[0], False)[0]; z0, h_, m_ = d['joints'][ID['thigh_l']][2] - .12, .012, 48; z1 = P[:, 2].max(); n = int((z1 - z0) / h_) + 1; P = P[P[:, 2] > z0]; q = P[:, :2] - c; a = ((np.arctan2(q[:, 1], q[:, 0]) / (2 * np.pi) + .5) * m_).astype(int) % m_; b = ((P[:, 2] - z0) / h_).astype(int); G = np.zeros((m_, n)); np.maximum.at(G, (a, b), np.hypot(q[:, 0], q[:, 1])); G = gaussian_filter(maximum_filter(G, (3, 3), mode=['wrap', 'nearest']), (.8, .8), mode=['wrap', 'nearest'])
    q = v[:, :2] - c; R = np.hypot(q[:, 0], q[:, 1]); f = (np.arctan2(q[:, 1], q[:, 0]) / (2 * np.pi) + .5) * m_ - .5; f0 = np.floor(f).astype(int); g = f - f0; h = np.clip((v[:, 2] - z0) / h_ - .5, 0, n - 1.01); h0 = h.astype(int); k = h - h0; T = (G[f0 % m_, h0] * (1 - g) + G[(f0 + 1) % m_, h0] * g) * (1 - k) + (G[f0 % m_, h0 + 1] * (1 - g) + G[(f0 + 1) % m_, h0 + 1] * g) * k
    v = v.copy(); v[:, :2] = c + q * (1 + np.clip(T + gap - R, 0, .04) * may * ease((z1 + .03 - v[:, 2]) / .05) / np.maximum(R, 1e-6))[:, None]; return v
def unfold(d, l):
    """a crumple of the body of a shirt that lies over itself is drawn flat"""
    k, c = pack.places(l.v); T = k[l.tri]; T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]; n = len(c); P = np.zeros((n, 3)); P[k] = l.v; A = np.zeros(n); A[k] = np.asarray(l.w)[:, ARMS].sum(1); e = np.r_[T[:, :2], T[:, 1:], T[:, [2, 0]]]; u, m = np.unique(np.sort(e, 1), axis=0, return_counts=True); rim = np.zeros(n, bool); rim[u[m == 1].ravel()] = True; e = np.r_[u, u[:, ::-1]]; o = np.array([d['joints'][ID['pelvis']][0], 0.]); z1 = d['joints'][ID['spine_03']][2]
    for _ in range(5):
        N = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); a = np.linalg.norm(N, axis=1); q = P[T].mean(1); q = q[:, :2] - o; bad = ((N[:, :2] * q).sum(1) < .06 * a * np.hypot(q[:, 0], q[:, 1])) & (a > 1e-10) & (P[T][:, :, 2].max(1) < z1) & (A[T].max(1) < .1)
        if not bad.any(): break
        w = np.zeros(n); w[T[bad].ravel()] = 1
        for _ in range(4): x = w.copy(); np.maximum.at(x, e[:, 0], w[e[:, 1]] * .85); w = x
        w[rim | (A > .15)] = 0
        for _ in range(25): M, C = np.zeros_like(P), np.zeros(n); np.add.at(M, e[:, 0], P[e[:, 1]]); np.add.at(C, e[:, 0], 1); P += (M / np.maximum(C, 1)[:, None] - P) * (.6 * w)[:, None]
    q = pack.Lod(P[k], l.uv, l.tri, l.w); q.shade = l.shade; return q
def hang(d, lods, trousers, much=.8):
    """a thin shirt falls straight from the chest and the shoulder blades: no bulges across it over the belly"""
    from scipy.ndimage import gaussian_filter
    J = d['joints']; c = np.array([J[ID['pelvis']][0] - .005, 0.]); top = J[ID['spine_03']][2] - .02; h_ = .015; m_ = 48; G = None; r = []
    for l in lods:
        l = unfold(d, l); v = l.v.copy(); arm = np.asarray(l.w)[:, ARMS].sum(1)
        if G is None:
            z0 = v[:, 2].min(); n = int((top + .12 - z0) / h_); P = dense(l, False)[0]; A = np.hypot(P[:, 0] - c[0], P[:, 1]); ok = P[:, 2] < top + .12; own = np.asarray(l.w)[cKDTree(l.v).query(P[ok])[1]][:, ARMS].sum(1) < .15; P = P[ok][own]; q = P[:, :2] - c; a = ((np.arctan2(q[:, 1], q[:, 0]) / (2 * np.pi) + .5) * m_).astype(int) % m_; b = np.clip(((P[:, 2] - z0) / h_).astype(int), 0, n - 1); H, C = np.zeros((m_, n)), np.zeros((m_, n)); np.add.at(H, (a, b), np.hypot(q[:, 0], q[:, 1])); np.add.at(C, (a, b), 1); G = gaussian_filter(H, (1.6, 1.6), mode=['wrap', 'nearest']) / np.maximum(gaussian_filter(C, (1.6, 1.6), mode=['wrap', 'nearest']), 1e-6); F = G.copy(); at = int((top - z0) / h_)
            for j in range(min(at, n - 1) - 1, -1, -1): F[:, j] = np.maximum(F[:, j], F[:, j + 1] - .0022)
            F = gaussian_filter(F, (1.5, 2.5), mode=['wrap', 'nearest'])
        q = v[:, :2] - c; R = np.hypot(q[:, 0], q[:, 1]); f = (np.arctan2(q[:, 1], q[:, 0]) / (2 * np.pi) + .5) * m_ - .5; f0 = np.floor(f).astype(int); g = f - f0; h = np.clip((v[:, 2] - z0) / h_ - .5, 0, n - 1.01); h0 = h.astype(int); k = h - h0; look = lambda X: (X[f0 % m_, h0] * (1 - g) + X[(f0 + 1) % m_, h0] * g) * (1 - k) + (X[f0 % m_, h0 + 1] * (1 - g) + X[(f0 + 1) % m_, h0 + 1] * g) * k
        w = much * ease((top - v[:, 2]) / .10) * (1 - ease(arm * 5)); v[:, :2] = c + q * (1 + (look(F) + .45 * (R - look(G)) - R) * w / np.maximum(R, 1e-6))[:, None]; v = around(d, v, trousers, .008 if len(l.v) * 2 > len(lods[0].v) else .014, 1 - ease(arm * 5)); q = pack.Lod(pack.together(*pack.places(l.v), v), l.uv, l.tri, l.w); q.shade = l.shade; r.append(q)
    return r
def banded(d, lods, trousers):
    """a ribbed band draws the hem of a sweatshirt in, and the cloth hangs a little over it"""
    J = d['joints']; r = []; low = None
    for l in lods:
        v = l.v.copy(); w = np.asarray(l.w); body = 1 - ease(w[:, ARMS].sum(1) * 2.5); low = np.percentile(v[body > .6, 2], .5) if low is None else low; u = v[:, 2] - low; c = np.array([J[ID['pelvis']][0] - .005, 0.]); k = ease((.052 - u) / .014); over = np.exp(-((u - .085) / .034) ** 2) * (u > .02)
        f = 1 - .070 * k * body + .040 * over * body * (.75 + .25 * np.sin(np.arctan2(v[:, 1], v[:, 0] - c[0]) * 3 + 1)); v[:, :2] = c + (v[:, :2] - c) * f[:, None]; v[:, 2] -= .020 * np.exp(-((u - .070) / .028) ** 2) * body * (u > .03); v = around(d, v, trousers, .007 if len(l.v) * 2 > len(lods[0].v) else .013, body); q = pack.Lod(pack.together(*pack.places(l.v), v), l.uv, l.tri, l.w); q.shade = l.shade; r.append(q)
    return r
def sleeveless(d, lods):
    """a T-shirt cut off at the armhole, its edge lying on the skin; triangles are cut where the line crosses them"""
    J = d['joints']; S, N, tree = skinned(d); r = []
    for l in lods:
        v, w, uv = l.v, np.asarray(l.w, float), l.uv; F = w[:, ARMS].sum(1) - .62
        for s, g in (('_l', 1), ('_r', -1)):
            a, b = J[ID['upperarm' + s]], J[ID['lowerarm' + s]]; u = (b - a) / np.linalg.norm(b - a); y = v[:, 1] * g; F = np.maximum(F, 6 * np.minimum((v - a) @ u + .012, y - .93 * a[1] * g - .10 * np.maximum(a[2] + .01 - v[:, 2], 0)))
        F[v[:, 2] < J[ID['lowerarm_l']][2] - .10] = -1; X = [np.c_[v, uv, w, F]]; n = len(v); T = []; new = {}
        def cut(i, j):
            if (i, j) not in new: t = F[i] / (F[i] - F[j]); new[i, j] = n + len(new); X.append((X[0][i] * (1 - t) + X[0][j] * t)[None])
            return new[i, j]
        for t in l.tri:
            k = [q for q in range(3) if F[t[q]] <= 0]
            if len(k) == 3: T.append(t)
            elif len(k) == 1: i = k[0]; a, b, c = t[i], t[(i + 1) % 3], t[(i + 2) % 3]; T.append([a, cut(a, b), cut(a, c)])
            elif len(k) == 2: i = 3 - sum(k); a, b, c = t[i], t[(i + 1) % 3], t[(i + 2) % 3]; p, q = cut(b, a), cut(c, a); T += [[p, b, c], [p, c, q]]
        X = np.concatenate(X); T = np.array(T); use, T = np.unique(T, return_inverse=True); X = X[use]; T = T.reshape(-1, 3); v, f = X[:, :3].copy(), X[:, -1]; w = X[:, 5:-1]; w = w / w.sum(1, keepdims=True)
        near = ease((f + .45) / .40) * ease((v[:, 2] - J[ID['upperarm_l']][2] + .17) / .05); g, i = tree.query(v); h = ((v - S[i]) * N[i]).sum(1); v -= N[i] * ((h - .0045) * near * (g < .06))[:, None]; q = pack.Lod(pack.together(*pack.places(X[:, :3]), v), X[:, 3:5], T, w); r.append(q)
    return r
def shouldered(d, arms, top, vest):
    """the bare arm with the skin round the armpit, which a sleeve would hide"""
    J = d['joints']; f = d['f'][d['g'] == list(d['groups']).index('body')][..., 0]; T = np.concatenate([f[:, :3], f[f[:, 3] >= 0][:, [0, 2, 3]]]); P = d['vp']; N = pack.normals(P, T); c = P[T].mean(1); a, b = J[ID['upperarm_l']], J[ID['lowerarm_l']]; L = np.linalg.norm(b - a); y = np.abs(c[:, 1]); T = T[(y > .72 * a[1]) & (y < 1.2 * a[1]) & (c[:, 2] < a[2] + .04) & (c[:, 2] > a[2] - .36 * L)]; use, T = np.unique(T, return_inverse=True); T = T.reshape(-1, 3); v0 = P[use] - N[use] * .0015; T0 = T; r = []
    for i, l in enumerate(arms):
        if i < 2:      # coarser than the body it is taken from: points in one cell become one
            _, at, m = np.unique(np.floor(v0 / (.022, .034)[i]).astype(int), axis=0, return_inverse=True, return_counts=True); at = at.ravel(); v = np.stack([np.bincount(at, v0[:, q]) for q in range(3)], 1) / m[:, None]; T = at[T0]; T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]; w = np.asarray(top[0].w)[cKDTree(top[0].v).query(v)[1]]; o = v[T].reshape(-1, 3); at = cKDTree(l.v).query(v[T].mean(1))[1]; q = pack.Lod(np.concatenate([l.v, v]), np.concatenate([l.uv, l.uv[cKDTree(l.v).query(v)[1]] * 0 + l.uv[np.bincount(at).argmax()]]), np.concatenate([l.tri, T + len(l.v)]), np.concatenate([np.asarray(l.w), w])); q.shade = None if l.shade is None else np.concatenate([np.asarray(l.shade), np.full(len(v), np.median(l.shade))]); l = q
        V = vest[min(i, 1)]; k, n_ = pack.places(V.v); t = k[V.tri]; u, m = np.unique(np.sort(np.r_[t[:, :2], t[:, 1:], t[:, [2, 0]]], 1), axis=0, return_counts=True); Q = np.zeros((len(n_), 3)); Q[k] = V.v; rim = cKDTree(Q[u[m == 1].ravel()]); c = l.v[l.tri]; g, at = cKDTree(V.v).query(c.reshape(-1, 3)); deep = ((c.reshape(-1, 3) - V.v[at]) * pack.normals(V.v, V.tri)[at]).sum(1) < -.001; deep &= (g < .03) & (rim.query(c.reshape(-1, 3))[0] > .022); q = pack.Lod(l.v, l.uv, l.tri[~deep.reshape(-1, 3).all(1)], l.w, n=l.n if len(l.n) == len(l.v) else None); q.shade = l.shade; r.append(q)      # what the cloth covers is left out
    return r
def across(d, l, w):
    """the normals of a top, those of its sleeves square to the arm: a cuff moved out along them keeps an even edge"""
    J = d['joints']; n = pack.normals(l.v, l.tri)
    for s in ('_l', '_r'):
        a, b, c = (J[ID[x + s]] for x in ('upperarm', 'lowerarm', 'hand')); q = np.zeros(w.shape[1]); q[[ID[x + s] for x in ('lowerarm', 'lowerarm_twist', 'hand')]] = 1; k = np.clip(w @ q, 0, 1)[:, None]; t = (l.v - b) @ (c - b); D = (c - b) / np.linalg.norm(c - b); r = l.v - b - np.outer((l.v - b) @ D, D); r /= np.maximum(np.linalg.norm(r, axis=1, keepdims=True), 1e-9); n = n * (1 - k) + r * k
    return n
def coat(d, top, bag):
    """a plain coat to the knee over the pullover, in two pieces that meet at the waist: the pullover itself a little wider, and from there down one piece round the hem of what is under it, with a line where it is buttoned
    -> lods of the upper, of the lower piece"""
    J = d['joints']; l = top[0]; w = np.asarray(l.w); arm = [ID[b + s] for s in ('_l', '_r') for b in ('upperarm', 'upperarm_twist', 'lowerarm', 'lowerarm_twist', 'hand')]; m = w[:, arm].sum(1) < .3; P, Q = l.v[m], w[m]; tree = cKDTree(P); hip = J[ID['thigh_l']][2]; knee = J[ID['calf_l']][2]; z0, end = hip + .175, knee + .05; hem = P[:, 2].min() + .03; c0 = np.array([J[ID['pelvis']][0] - .005, 0]); r, ups = [], []; strap = cKDTree(bag[0].v)
    for n, m_ in ((56, 15), (28, 8), (14, 4)):
        zs = np.concatenate([[z0 + .004], np.linspace(z0, end, m_)]); most = [None]
        def grow(k, a, q):
            q = most[0] if q is None or zs[k] < hem else q if most[0] is None else np.maximum(q, most[0] * .97); most[0] = q; e = np.clip((z0 - zs[k]) / (z0 - end), 0, 1); f = hung(a + .3, 6, e); return q + (-.003 if k == 0 else .003) + .032 * e ** 1.3 + (.019 * e ** .8 * f if n > 20 else 0)
        v, t = tube(P, zs, lambda z: c0, n, grow); q = Mesh().add(v, t, 'cloth'); R = v.reshape(len(zs), n, 3); ups.append((R[0, :, 0] - c0[0], R[0, :, 1])); e_ = R[0] - [c0[0], 0, 0]; g_ = np.hypot(e_[:, 0], e_[:, 1])[:, None]; rows_ = [(.034, .008), (.030, .015), (-.018, .016), (-.024, .006)] if n > 20 else [(.032, .013), (-.022, .014)]; bv = np.concatenate([np.stack([c0[0] + e_[:, 0] * (g_[:, 0] + o_) / g_[:, 0], e_[:, 1] * (g_[:, 0] + o_) / g_[:, 0], np.full(n, z0 + z_)], 1) for z_, o_ in rows_]); q.add(bv, [w_ for i in range(len(rows_) - 1) for j in range(n) for w_ in ((i * n + j, i * n + n + j, i * n + n + (j + 1) % n), (i * n + j, i * n + n + (j + 1) % n, i * n + (j + 1) % n))], 'cloth')      # a belt of the same cloth over the seam
        if n > 20: x = R[1:, 0]; s = np.array([0, .0022, 0]); o = np.array([.0022, 0, 0]); k = len(x); q.add(np.concatenate([x + o - s, x + o + s]), [w_ for i in range(k - 1) for w_ in ((i, i + 1, k + i + 1), (i, k + i + 1, k + i))], 'black')
        v, u, f = q.out(); g, i = tree.query(v, 6); y = 1 / (g + .006); B = (Q[i] * (y / y.sum(1, keepdims=True))[..., None]).sum(1); k = ease((hip + .03 - v[:, 2]) / .16)[:, None]; s = ease(.5 + v[:, 1] / .16); b = .5 * ease((knee - v[:, 2] + .06) / .20); L = np.zeros_like(B)
        for x_, h in (('_l', s), ('_r', 1 - s)): L[:, ID['thigh' + x_]] = h * (1 - b); L[:, ID['calf' + x_]] = h * b
        q = pack.Lod(v, u, f, B * (1 - k) + L * k); q.shade = np.where(v[:, 2] < z0 - .03, pleated(np.stack([v[:, 0], v[:, 1], v[:, 2]], 1) , c0, 6, z0, end), 255.) if n > 20 else q.shade; r.append(q)
    out = []
    for l, (x, y) in zip(top, ups):      # above the waist
        w = np.asarray(l.w); n = across(d, l, w); lie = ease((strap.query(l.v)[0] - .012) / .045); v = l.v + n * (.003 + .009 * lie)[:, None]; body = w[:, arm].sum(1) < .3; a = np.arctan2(v[:, 1], v[:, 0] - c0[0]); q = np.arctan2(y, x); o = np.argsort(q); R = np.interp(a, q[o], np.hypot(x, y)[o], period=2 * np.pi); k = np.where(body, ease((z0 + .13 - l.v[:, 2]) / .13), 0) ; own = np.hypot(v[:, 1], v[:, 0] - c0[0]); to = own + (R + .007 - own) * k; f = to / np.maximum(own, 1e-6); v[:, 0] = c0[0] + (v[:, 0] - c0[0]) * f; v[:, 1] *= f; v = pack.together(*pack.places(l.v), v); out.append(keep(pack.Lod(v, l.uv, l.tri, w), np.where(body, l.v[:, 2] - z0 + .022, 1.)))
    return out, r
def jacket(d, top, bag, shirt):
    """the pullover of autumn cut open in front and a little wider: a jacket worn open over the shirt, its two edges turned in and hanging away from the body"""
    J = d['joints']; arm = [ID[b + s] for s in ('_l', '_r') for b in ('upperarm', 'upperarm_twist', 'lowerarm', 'lowerarm_twist', 'hand')]; r = []; hem = top[0].v[:, 2].min(); mid = J[ID['spine_02']][0] + .02
    def half(z): return np.interp(z, [hem, hem + .10, 1.12, 1.30, 1.42, 1.50], [.088, .080, .062, .052, .050, .062])
    strap = cKDTree(bag[0].v)      # under the straps of the backpack, which are made for the pullover, it lies as close as that does
    for l in top:
        w = np.asarray(l.w); n = across(d, l, w); body = 1 - ease(w[:, arm].sum(1) * 2.5); front = ease((l.v[:, 0] - mid) / .05) * body; h = half(l.v[:, 2]); y = np.abs(l.v[:, 1])
        lie = ease((strap.query(l.v)[0] - .012) / .045); v = l.v + n * ((.005 + .007 * body) * lie)[:, None]; near = np.exp(-((y - h) / .045) ** 2) * front * ease((1.44 - l.v[:, 2]) / .15); v[:, 0] += .016 * near * lie; v = clear(v, shirt[0], .005, body * (body > .6) * ease((J[ID['neck_01']][2] - .035 - l.v[:, 2]) / .05)); u = shirt[min(len(r), len(shirt) - 1)]; v, bad = above_all(v, l.tri, w, u, (.006, .008, .012, .016)[min(len(r), 3)], body * (body > .6) * ease((J[ID['neck_01']][2] - .035 - l.v[:, 2]) / .05) * ~((l.v[:, 0] > mid) & (y < h - .02))); print('jacket', len(r), 'shirt nearer than wanted by %.1f mm' % (bad * 1e3)); o = v - l.v; v = l.v + o * np.minimum(1, .028 / np.maximum(np.linalg.norm(o, axis=1), 1e-9))[:, None]; v = np.where(w[:, arm].sum(1, keepdims=True) > .5, l.v + (v - l.v) * np.minimum(1, .010 / np.maximum(np.linalg.norm(v - l.v, axis=1, keepdims=True), 1e-9)), v)
        k_, c_ = pack.places(l.v); v = pack.together(k_, c_, v); o = v - l.v; low = ease((hem + .11 - l.v[:, 2]) / .05) * (body > .5); T = k_[l.tri]; e = np.r_[T[:, :2], T[:, 1:], T[:, [2, 0]]]; O = np.zeros((len(c_), 3)); O[k_] = o      # its lower edge is moved out evenly and not up or down
        for _ in range(12): M, C = np.zeros_like(O), np.zeros(len(O)); [(np.add.at(M, e[:, i], O[e[:, 1 - i]]), np.add.at(C, e[:, i], 1)) for i in (0, 1)]; O = np.where((C > 0)[:, None], M / np.maximum(C, 1)[:, None], O)
        all_ = np.maximum(low, .85 * (body > .5))[:, None]; O = O[k_] * [1, 1, 0]; v = l.v + o * (1 - all_) + O * all_
        v = pack.together(*pack.places(l.v), v); q = keep(pack.Lod(v, l.uv, l.tri, w), np.where((l.v[:, 0] > mid) & (body > .5), y - h, 1.))
        r.append(q)      # hem() turns its edges in
    return r
def scarf(d, top, over):
    """wound once round the neck over that top, one end hanging down in front"""
    J = d['joints']; P = top[0].v; Q = np.asarray(top[0].w); tree = cKDTree(P); nk = J[ID['neck_01']]; s0 = P[(np.abs(P[:, 1]) < .035) & (P[:, 0] > nk[0])]; r = []
    ring = P[(np.abs(P[:, 2] - nk[2]) < .03) & (np.abs(P[:, 1]) < .11)]; base = nk[2] + .012; c = np.array([nk[0] + .014, 0.]); rad = lambda a: np.sqrt((.074 * np.cos(a)) ** 2 + (.074 * np.sin(a)) ** 2) + .004
    for n, m, rows in ((48, 24, 14), (22, 9, 7), (12, 5, 4)):
        a = np.arange(n) * 2 * np.pi / n; b = np.arange(m) * 2 * np.pi / m; A, B = np.meshgrid(a, b, indexing='ij'); f = .45 - np.abs(np.sin(2.5 * B + A * .5 + .5 * np.sin(3 * A))) * .75 + np.sin(2 * B - 3 * A) * .25; t = 1 + .42 * f + .12 * np.sin(4 * A + 1)      # it lies in folds along its length
       
        R = rad(A) + .017 + .023 * t * np.cos(B); z = base - .028 * np.cos(A) * 1.0 - .012 * np.abs(np.sin(A)) * 0 + .030 * t * np.sin(B) + .010 * np.sin(2 * A + .5); q = Mesh(); v = np.stack([c[0] + R * np.cos(A), c[1] + R * np.sin(A), z], -1).reshape(-1, 3)
        q.add(v, [w_ for i in range(n) for j in range(m) for i2, j2 in [((i + 1) % n, (j + 1) % m)] for w_ in ((i * m + j, i2 * m + j, i2 * m + j2), (i * m + j, i2 * m + j2, i * m + j2))], 'cloth')
        zs = np.linspace(base - .045, base - .43, rows); ys = np.linspace(-.05, .05, 6 if n > 20 else 3); V = []
        for z_ in zs:
            k = (base - z_) / .43
            for y in ys: yy = .045 + .02 * k + y * (.75 + .35 * k); near = P[(np.abs(P[:, 2] - z_) < .03) & (np.abs(P[:, 1] - yy) < .03)]; V.append([(near[:, 0].max() if len(near) else c[0] + .12) + .024 + .006 * np.sin(y * 110 + 5 * k), yy, z_])
        V = np.array(V); w = len(ys); X = V.reshape(rows, w, 3); far = np.maximum.accumulate(X[..., 0], 0); X[..., 0] = .7 * far + .3 * X[..., 0]; X[:] = clear(X.reshape(-1, 3), over, .016, 1.).reshape(X.shape);      # from the farthest place of the chest it hangs straight down
        V = np.concatenate([X.reshape(-1, 3), X.reshape(-1, 3) - [.009, 0, 0]]); k = rows * w; T = []
        for i in range(rows - 1):
            for j in range(w - 1): u = i * w + j; T += [(u, u + w, u + w + 1), (u, u + w + 1, u + 1), (k + u, k + u + w + 1, k + u + w), (k + u, k + u + 1, k + u + w + 1)]
            for u, s_ in ((i * w, 1), (i * w + w - 1, -1)): T += [(u, k + u, k + u + w)[::s_], (u, k + u + w, u + w)[::s_]]
        T += [t for j in range(w - 1) for u in [(rows - 1) * w + j] for t in ((u, k + u, k + u + 1), (u, k + u + 1, u + 1))]; q.add(V, T, 'cloth'); v, u, f_ = q.out(); W = np.zeros((len(v), len(BONES))); h = ease((v[:, 2] - base + .02) / .06) * .45; W[:, ID['neck_01']] = h; low = ease((base - .20 - v[:, 2]) / .2) * .5; W[:, ID['spine_03']] = (1 - h) * (1 - low); W[:, ID['spine_02']] = (1 - h) * low; g, i = tree.query(v, 8); y = 1 / (g + .01); B = (Q[i] * (y / y.sum(1, keepdims=True))[..., None]).sum(1); k = ease((base - .03 - v[:, 2]) / .08)[:, None]; r.append(pack.Lod(v, u, f_, W * (1 - k) + B * k))
    return r
def more(d, jeans, skin_uv):
    B = np.unique(d['f'][d['g'] == list(d['groups']).index('body')][..., 0]); B = B[B >= 0]; V, W, J = d['vp'][B], d['W'][B], d['joints'];      # the skin alone, without the helper shells of the base mesh
    near = cKDTree(V); r = []; at = lambda n: J[ID[n]]; hip = at('thigh_l')[2]; knee = at('calf_l')[2]; ankle = at('foot_l')[2]; legs = [ID[b + s] for s in ('_l', '_r') for b in ('thigh', 'calf', 'foot', 'ball')]; low = V[W[:, legs + [ID['pelvis'], ID['spine_01']]].sum(1) > .6]
    def bones(v): q, i = near.query(v, 6); k = 1 / (q + .004); return (W[i] * (k / k.sum(1, keepdims=True))[..., None]).sum(1)
    def legs(w, sides=('_l', '_r')): k = np.zeros(w.shape[1]); k[[ID['pelvis']] + [ID[b + s] for b in ('thigh', 'calf', 'foot', 'ball') for s in sides]] = 1; w = w * k; return w / np.maximum(w.sum(1, keepdims=True), 1e-9)      # never a hand that hangs beside them
    # shorts: the trousers above the knee, a little wider below
    ls = []
    for l in jeans:
        s = cut(l, knee + .075); k = np.clip((hip - .08 - s.v[:, 2]) / (hip - knee - .15), 0, 1)
        for side in ('_l', '_r'): a, b = at('thigh' + side), at('calf' + side); m = (s.v[:, 1] > 0) == (a[1] > 0); c = a + (b - a) * ((s.v[:, 2] - a[2]) / (b[2] - a[2]))[:, None]; s.v[m, :2] += ((s.v - c)[:, :2] * (.16 * k)[:, None])[m]
        ls.append(pack.Lod(s.v, s.uv, s.tri, s.w))
    r.append(('legsshort', 'denim', 'legs', ls))
    for name, kind, pic, out, foot in (('bare', 'flesh', 'rest', .000, .06), ('tights', 'plain', 'things', .003, .03)):      # both legs, ring by ring
        ls = []
        for n, m in ((22, 26), (11, 12), (6, 7)):
            vs, ts, k0 = [], [], 0
            for s in ('_l', '_r'):
                ids = [ID[b + s] for b in ('thigh', 'calf', 'foot', 'ball')]; P = V[W[:, ids].sum(1) > .55]; H = np.array([at(b + s) for b in ('foot', 'calf', 'thigh')]); c = lambda z: np.array([np.interp(z, H[:, 2], H[:, i]) for i in (0, 1)]); v, t = tube(P, np.linspace(hip - .24, ankle + foot, m), c, n, lambda k, a, r: (r if r is not None else np.full(n, .05)) + out); vs.append(v); ts.append(t + k0); k0 += len(v)
            v, t = np.concatenate(vs), np.concatenate(ts); ls.append(pack.Lod(v, np.tile(skin_uv, (len(v), 1)) if pic == 'rest' else uv('cloth', len(v)), t, np.concatenate([legs(bones(q), (s,)) for q, s in zip(vs, ('_l', '_r'))])))
        r.append((name, kind, pic, ls))
    def hang(name, top, end, off, flare, folds, n0):      # hangs from the hips; over the thighs it goes with them, below the knee half with the shin
        c0 = np.array([at('pelvis')[0] - .005, 0]); ls = []
        for n, m in ((n0, 16), (n0 // 2, 8), (14, 4)):
            zs = np.linspace(top, end, m); most = [None]
            hem = hip - .045      # above the hem of what is worn over it a skirt lies close, or it comes through
            def grow(k, a, q):
                if zs[k] > hem and q is not None: return q + .005
                q = most[0] if q is None else q if most[0] is None else np.maximum(q, most[0]); most[0] = q; e = max(0, min(top, hem) - zs[k]) / (min(top, hem) - end); f = 0 if n < 20 else hung(a, folds, e); return q + .002 + (off - .002) * min(1, e * 3.5) + flare * e ** 1.2 + .021 * e ** .8 * f
            v, t = tube(low, zs, lambda z: c0, n, grow); w = np.zeros((len(v), len(BONES))); k = ease((hip - .015 - v[:, 2]) / .17); s = ease(.5 + v[:, 1] / .16); b = .55 * ease((knee - v[:, 2]) / .22); w[:, ID['pelvis']] = 1 - k
            for q, x in (('_l', s), ('_r', 1 - s)): w[:, ID['thigh' + q]] = k * x * (1 - b); w[:, ID['calf' + q]] = k * x * b
            q = pack.Lod(v, uv('cloth', len(v)), t, w); q.shade = pleated(v, c0, folds, hem, end) if n > 20 else q.shade; q.v = v - np.outer(ease((end + .12 - v[:, 2]) / .12) * .010 * np.sin(np.arctan2(v[:, 1], v[:, 0] - c0[0]) * 3 + .8), [0, 0, 1]); ls.append(q)
        r.append((name, 'knit', 'things', ls))
    hang('skirt', hip + .07, knee + .045, .010, .045, 9, 64); hang('skirtlong', hip + .07, ankle + .24, .010, .075, 8, 64);
    # a cloth bag, carried by its handles in the left hand
    h, f = at('hand_l'), at('finger_01_l'); g = h + (f - h) * 1.10 + np.array([.01, -.012, -.028]); ls = []
    for n, m in ((8, 7), (4, 4), (3, 2)):
        q = Mesh(); a = np.linspace(0, 2 * np.pi, 4 * n, endpoint=False); v = []; X = np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .45; Y = np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .8
        for k in range(m): e = k / (m - 1); v.append(np.stack([g[0] + .165 * X * (1 - .06 * np.sin(np.pi * e)), g[1] + .004 + (.012 + .040 * ease(e * 1.4) * (1 - .25 * e ** 6)) * Y, g[2] - .215 - .335 * e - .012 * (1 - e) * (1 - X * X)], 1))
        N = 4 * n; t = [w for k in range(m - 1) for i in range(N) for w in ((k * N + i, k * N + N + i, k * N + N + (i + 1) % N), (k * N + i, k * N + N + (i + 1) % N, k * N + (i + 1) % N))] + [((m - 1) * N, (m - 1) * N + i + 1, (m - 1) * N + i) for i in range(1, N - 1)]; q.add(np.concatenate(v), t, 'cloth')
        for s in (-.010, .014):      # handles: flat bands from the rim to the fingers
            u = np.linspace(-1, 1, max(3, 2 * m - 1)); P = np.stack([g[0] + .085 * np.sign(u) * np.abs(u) ** .8, np.full(len(u), g[1] + s) - s * .6 * (1 - np.abs(u)), g[2] - .225 * np.abs(u) ** 1.15], 1); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; B = np.cross(T, [0, 1, 0]) * .011 + np.array([0, .008, 0]) * (1 if s > 0 else -1); k = len(u); q.add(np.concatenate([P - B, P + B]), [w for i in range(k - 1) for w in ((i, i + 1, k + i + 1), (i, k + i + 1, k + i))], 'cloth')
        v, u, t = q.out(); w = np.zeros((len(v), len(BONES))); w[:, ID['bag']] = 1; ls.append(pack.Lod(v, u, t, w))
    r.append(('tote', 'knit', 'things', ls))
    # a cap with a peak: measured round the skull over the hair that is pressed under a cap
    z0 = (d['eye'][:, 2].mean() if np.ndim(d['eye']) == 2 else J[ID['eye_l']][2]) + .048; P = V[W[:, ID['head']] > .5]; top = P[:, 2].max() + .014; s = P[np.abs(P[:, 2] - z0) < .02]; c = np.array([(s[:, 0].min() + s[:, 0].max()) / 2, 0]); ls = []
    for n, m in ((28, 9), (14, 5), (8, 3)):
        a = np.arange(n) * 2 * np.pi / n; R = (round_(s, c, a) + .012) * (1 + .03 * np.cos(a)); v = []
        for k in range(m): e = k / m; v.append(np.stack([c[0] + R * np.cos(a) * np.cos(e * np.pi / 2) ** .80, c[1] + R * np.sin(a) * np.cos(e * np.pi / 2) ** .80, z0 - (.010 + .024 * (1 - np.cos(a)) * .5) * (1 - e) + (top - z0) * np.sin(e * np.pi / 2)], 1))
        v = np.concatenate(v + [np.array([[c[0], c[1], top]])]); t = [w for k in range(m - 1) for i in range(n) for w in ((k * n + i, k * n + (i + 1) % n, k * n + n + (i + 1) % n), (k * n + i, k * n + n + (i + 1) % n, k * n + n + i))] + [((m - 1) * n + i, (m - 1) * n + (i + 1) % n, m * n) for i in range(n)]; q = Mesh().add(v, t, 'cloth')
        k = max(5, n // 2); b = np.linspace(-.92, .92, k); R1 = np.interp(b % (2 * np.pi), np.append(a, 2 * np.pi), np.append(R, R[0])) - .004; L = .080 * np.clip(1 - (np.abs(b) / .92) ** 3.5, 0, 1); E = lambda x, dz: np.stack([c[0] + (R1 + L * x) * np.cos(b * (1 - .18 * x)), c[1] + (R1 + L * x) * np.sin(b * (1 - .18 * x)), z0 - .001 + dz - .010 - (.016 * x * x + .034 * np.sin(b) ** 2 * x + .010 * x) * L / .080 + .024 * (1 - np.cos(b)) * -.5], 1); fan = [w for i in range(k - 1) for w in ((i, k + i, k + i + 1), (i, k + i + 1, i + 1))]
        for j in range(3): q.add(np.concatenate([E(j / 3, .002), E((j + 1) / 3, .002)]), fan, 'cloth'); q.add(np.concatenate([E(j / 3, -.002), E((j + 1) / 3, -.002)]), [w[::-1] for w in fan], 'cloth')
        v, u, t = q.out(); w = np.zeros((len(v), len(BONES))); w[:, ID['head']] = 1; ls.append(pack.Lod(v, u, t, w))
    r.append(('peak', 'knit', 'things', ls)); ls = []
    # a bicycle helmet: a shell round the same skull, longer behind than before, lower at the nape, with dark slots along it
    for n, m in ((32, 9), (16, 5), (8, 3)):
        a = np.arange(n) * 2 * np.pi / n; back = .5 - .5 * np.cos(a); R = (round_(s, c, a) + .021) * (1 + .05 * back) + .010 * np.abs(np.cos(a)) ** 3; hi = top + .020; low = z0 - .004 - .034 * back ** 1.5 + .010 * np.sin(a) ** 2; ring_ = lambda f, y: np.interp(f % (2 * np.pi), np.append(a, 2 * np.pi), np.append(y, y[0]))
        at_ = lambda f, e, o=0.: np.stack([c[0] - .006 * np.sin(e * np.pi / 2) + (ring_(f, R) + o) * np.cos(f) * np.cos(e * np.pi / 2) ** .62, c[1] + (ring_(f, R) + o) * np.sin(f) * np.cos(e * np.pi / 2) ** .62, ring_(f, low) * (1 - np.sin(e * np.pi / 2)) + (hi + o) * np.sin(e * np.pi / 2)], 1)
        v = [at_(a, np.full(n, k / m)) for k in range(m)]; inn = at_(a, np.zeros(n), -.024); v = np.concatenate(v + [np.array([[c[0] - .006, c[1], hi]])]); t = [w for k in range(m - 1) for i in range(n) for w in ((k * n + i, k * n + (i + 1) % n, k * n + n + (i + 1) % n), (k * n + i, k * n + n + (i + 1) % n, k * n + n + i))] + [((m - 1) * n + i, (m - 1) * n + (i + 1) % n, m * n) for i in range(n)]; q = Mesh().add(v, t, 'cloth')
        q.add(np.concatenate([v[:n], inn]), [w for i in range(n) for w in ((i, n + (i + 1) % n, (i + 1) % n), (i, n + i, n + (i + 1) % n))], 'black')      # the rim from below
        if n > 8:
            for f0, e0, e1, wd in [(sg * f, e0, e1, wd) for sg in (1, -1) for f, e0, e1, wd in ((.20, .22, .62, .055), (.62, .20, .60, .075), (1.25, .30, .62, .09), (1.95, .28, .62, .09), (2.60, .22, .62, .075))]: h_ = 5 if n > 16 else 3; e = np.linspace(e0, e1, h_); b = wd * np.sin(np.linspace(.35, np.pi - .35, h_)); q.add(np.concatenate([at_(f0 - b, e, .0025), at_(f0 + b, e, .0025)]), [w for i in range(h_ - 1) for w in ((i, h_ + i, h_ + i + 1), (i, h_ + i + 1, i + 1))], 'foam')
        v, u, t = q.out(); w = np.zeros((len(v), len(BONES))); w[:, ID['head']] = 1; ls.append(pack.Lod(v, u, t, w))
    r.append(('helmet', 'shell', 'things', ls)); return r
