#!/usr/bin/env python3
"""Mends the clothes of the crowd (assets/person/cast.bin and clips_people.bin). Run it once, on what assemble_cast.py and mend.py have written: a second run would go on smoothing cast.bin.
Under a jacket the arm in its sleeve and most of the shirt are never seen, but come through the cloth when an elbow bends. Every body gets two more parts, handsunder and topunder: what is left of hands_summer and top_summer
without the triangles that the jacket covers, up to a few centimetres inside its edges. The engine draws them instead whenever somebody has a jacket on.
The cloth of long trousers went from the bones of the thigh to those of the shank within a few centimetres and knotted in the hollow of a bent knee: here that takes the length of a hand, up and down.
Besides: deep creases in the trunk of tops, coats and jackets, which stood open as dark slits, are drawn flatter (flat); collars lie in front of the necks of the crowd's own heads, which came through them (collar); jackets
lie at least 4.5 mm above the shirt (lift); armholes of sleeveless tops are cut anew, even, out of the whole shirt (armholes), and the bare shoulder loses scraps that lay the wrong way round and what the top covers (outward).
Thighs of three clips of people on steps were turned half round about their own length, which wrung the trousers at hip and knee: they are turned back (thighs). motion.py, where it came from, is mended too.
usage: under.py [look]      look: writes nothing; tells how much of skin and shirt comes through the jacket over all poses, before and after"""
import os, sys, struct, zlib, numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from bodies import ROOT, CORNER, NAMES, body, normals
from skeleton import ID, PARENT
from mend import welded, cloud, step, put, facing, turn
EDGE = dict(topunder=.045, handsunder=.055)      # metres inside the edge of the jacket up to which the layer beneath stays
def rim(p, t):
    """points a few millimetres apart on the open edges of a mesh; hem() turns the cloth in there, so these lie a little inside"""
    s = welded(p)[t]; e = np.sort(np.concatenate([s[:, [0, 1]], s[:, [1, 2]], s[:, [2, 0]]]), 1); at = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]); _, i, n = np.unique(e, axis=0, return_index=True, return_counts=True); a = at[i[n == 1]]; f = np.linspace(0, 1, 5)[None, :, None]; return (p[a[:, 0]][:, None] * (1 - f) + p[a[:, 1]][:, None] * f).reshape(-1, 3)
def covered(d, jacket, inside):
    """for every corner: does the jacket lie over it, further than that from its edge"""
    p = d['p'].astype(float); jd, jt = jacket; jp = jd['p'].astype(float); q, n, _, _ = cloud(jp, jt, 160000); far, i = cKDTree(q).query(p, k=12); out = ((q[i] - p[:, None]) * normals(d)[:, None]).sum(2); side = np.sqrt(np.maximum(far ** 2 - out ** 2, 0)); over = ((out > -.012) & (out < .060) & (side < .016)).any(1); return over & (cKDTree(rim(jp, jt)).query(p)[0] > inside)
def left(d, t, gone):
    t = t[~gone[t].all(1)]; use = np.unique(t); to = np.zeros(len(d), int); to[use] = np.arange(len(use)); return d[use].copy(), to[t]
def knees(J, d):
    """weights by the place along the leg: half way at the knee, wholly thigh or shank a hand's breadth from it"""
    p = d['p'].astype(float); b, w = d['b'].copy(), d['w'].astype(float); many = 0
    for s in '_l', '_r':
        th, ca, tw = ID['thigh' + s], ID['calf' + s], [k for n, k in ID.items() if n in ('thigh_twist' + s, 'calf_twist' + s)]; K = J[ca]; h = p[:, 2] - K[2]; of = np.where((b == th) | (b == ca), w, 0).sum(1); m = (of > 1) & (np.abs(h) < .16); k = step(.115, -.115, h)
        a = np.nonzero(m)[0]; other = np.where((b[a] == th) | (b[a] == ca), 0, w[a]); o = np.argsort(-other, 1)[:, :2]; r = np.arange(len(a))[:, None]; b[a] = np.concatenate([np.full((len(a), 1), th), np.full((len(a), 1), ca), b[a][r, o]], 1); w[a] = np.concatenate([(of[a] * (1 - k[a]))[:, None], (of[a] * k[a])[:, None], other[r, o]], 1); many += len(a)
    w = w / w.sum(1, keepdims=True) * 255; q = np.floor(w); rest = (255 - q.sum(1)).astype(int); order = np.argsort(q - w, 1)
    for e in range(4): q[np.arange(len(q)), order[:, e]] += rest > e
    d = d.copy(); d['b'], d['w'] = b, q.astype(np.uint8); return d, many
def pieces(J, up, P):
    """-> the parts as they shall be written: name -> (layer, kind, [(corners, triangles)...])"""
    out = {n: (p['layer'], p['kind'], [(d.copy(), t) for d, t in p['r']]) for n, p in P.items() if n not in EDGE}; told = []
    for n, src in (('topunder', 'top_summer'), ('handsunder', 'hands_summer')):
        if 'jacket' not in P: continue
        r = [left(d, t, covered(d, P['jacket']['r'][0], EDGE[n])) for d, t in P[src]['r']]; [follow(d, P['jacket']['r'][0], len(J)) for d, _ in r]; out[n] = (P[src]['layer'], P[src]['kind'], r); told.append('%s keeps %d of %d triangles' % (src, len(r[0][1]), len(P[src]['r'][0][1])))
    return out, told
def dense(d, bones): w = np.zeros((len(d), bones)); np.add.at(w, (np.arange(len(d))[:, None], d['b']), d['w'] / 255.); return w
def sparse(d, w):
    """the four strongest bones of every corner back into its bytes, 255 in all"""
    b = np.argsort(-w, 1)[:, :4]; v = np.take_along_axis(w, b, 1); v = v / v.sum(1, keepdims=True) * 255; q = np.floor(v); rest = np.round(255 - q.sum(1)).astype(int); order = np.argsort(q - v, 1)
    for e in range(4): q[np.arange(len(q)), order[:, e]] += rest > e
    d['b'], d['w'] = np.where(q > 0, b, 0).astype(np.uint8), q.astype(np.uint8)
def links(p, t): s = welded(p); e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]); e = s[np.concatenate([e, e[:, ::-1]])]; e = np.unique(e[e[:, 0] != e[:, 1]], axis=0); return s, e
def spread(f, e, turns, much=.6):
    """evens out a value over the mesh: e the links between the places"""
    f = f.copy(); c = np.maximum(np.bincount(e[:, 0], minlength=len(f)), 1).reshape(-1, *[1] * (f.ndim - 1))
    for _ in range(turns): m = np.zeros_like(f); np.add.at(m, e[:, 0], f[e[:, 1]]); f += (m / c - f) * much
    return f
def necks():
    """places on the necks of the heads that people of the crowd wear (assets/person/face), women and men: they are a little fuller than the necks the collars were made for"""
    from gnm_check import read; out = {'w': [], 'm': []}
    for l in open(ROOT + '/face/crowd.txt'):
        if l.strip() and l[0] != '#': n, sex, _ = l.split()[:3]; v, t, solid, _ = read('%s/face/%s.bin' % (ROOT, n))[3][0]; t = t[:solid]; p = v['p'].astype(float); q, m, _, _ = cloud(p, t[(v['x'][t][:, :, 0] == 0).all(1) & (p[t][:, :, 2] < 1.57).all(1)], 40000); out[sex[0]].append((cKDTree(q), m))
    return out
def collar(P, name, heads, most=.022):
    """the neck of the head came through the front of the collar, which looked torn: the cloth goes out there until it lies no deeper than 4 mm in the skin (which face.vert draws 12 mm farther back under a collar)"""
    many = 0
    for d, t in P[name]['r']:
        p = d['p'].astype(float); s, e = links(p, t); was = facing(p, t, s); n = s.max() + 1; V = np.zeros((n, 3)); V[s] = p; at = np.nonzero(V[:, 2] > 1.38)[0]; deep = np.zeros(n); way = np.zeros((n, 3))
        for tree, m in heads:
            far, i = tree.query(V[at], k=6); h = ((V[at][:, None] - tree.data[i]) * m[i]).sum(2).mean(1); need = np.where(far[:, 0] < .03, np.clip(-.004 - h, 0, most), 0); more = need > deep[at]; deep[at[more]] = need[more]; way[at[more]] = m[i][more].mean(1)
        if not (deep > .001).any(): continue
        many += int((deep > .001).sum()); hit = np.nonzero(deep > 0)[0]; near = cKDTree(V[hit]); far, i = near.query(V, k=np.arange(1, min(8, len(hit)) + 1)); k = step(.045, .006, far); far0 = (deep[hit][i] * k).max(1); w = k + 1e-6; dirs = (way[hit][i] * w[..., None]).sum(1); dirs /= np.maximum(np.linalg.norm(dirs, axis=1, keepdims=True), 1e-9); move = spread(dirs * far0[:, None], e, 4); d['p'][:] = (V + move)[s]; turn(d, was, facing(d['p'].astype(float), t, s))
    return many
def flat(J, r, much=(.60, .85, .85)):
    """creases of the trunk so deep that the cloth lies over itself opened to black slits when somebody bent: they are drawn flat (as unfold() in more.py, which only takes those that are turned over at rest)"""
    A = [k for n, k in ID.items() if n.startswith(('upperarm', 'lowerarm', 'hand'))]; o = np.array([J[0][0], 0]); z1 = J[ID['spine_03']][2]; many = 0
    for (d, t), much_ in zip(r, much):
        p = d['p'].astype(float); s, e = links(p, t); was = facing(p, t, s); n = s.max() + 1; V = np.zeros((n, 3)); V[s] = p; T = s[t]; arm = np.zeros(n); arm[s] = dense(d, len(J))[:, A].sum(1); q = np.sort(np.concatenate([T[:, :2], T[:, 1:], T[:, [2, 0]]]), 1); u, c = np.unique(q[q[:, 0] != q[:, 1]], axis=0, return_counts=True); rim_ = np.zeros(n, bool); rim_[u[c == 1].ravel()] = True; hem = cKDTree(V[rim_]).query(V)[0] if rim_.any() else np.full(n, 1.)
        for turn_ in range(6):
            N = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); a = np.linalg.norm(N, axis=1); c = V[T].mean(1)[:, :2] - o; side = np.hypot(N[:, 0], N[:, 1]); bad = ((N[:, :2] * c).sum(1) < much_ * side * np.hypot(c[:, 0], c[:, 1])) & (side > .5 * a) & (a > 1e-10) & (V[T][:, :, 2].max(1) < z1) & (arm[T].max(1) < .1)
            if not bad.any(): break
            many += int(bad.sum()) if not turn_ else 0; w = np.zeros(n); w[T[bad].ravel()] = 1
            for _ in range(3): x = w.copy(); np.maximum.at(x, e[:, 0], w[e[:, 1]] * .8); w = x
            w *= step(.030, .070, hem) * step(.15, .05, arm); c = np.maximum(np.bincount(e[:, 0], minlength=n), 1)[:, None]
            for _ in range(15): m = np.zeros((n, 2)); np.add.at(m, e[:, 0], V[e[:, 1], :2]); V[:, :2] += (m / c - V[:, :2]) * (.6 * w)[:, None]      # not up or down: stripes and seams stay level
        d['p'][:] = V[s]; turn(d, was, facing(d['p'].astype(float), t, s))
    return many
def outward(r):
    """the bare shoulder: corners without a normal of their own, or with a wrong one, showed black and get that of the skin round them; scraps that lay the wrong way round on the skin go"""
    out = []
    for d, t in r:
        p = d['p'].astype(float); s, e = links(p, t); f = facing(p, t, s); N = normals(d); at = (np.abs(p[:, 1]) < .24) & (p[:, 2] > 1.15); m = np.zeros((s.max() + 1, 3)); np.add.at(m, s, N); m /= np.maximum(np.linalg.norm(m, axis=1, keepdims=True), 1e-9); bad = np.zeros(len(m), bool); bad[s] = at & (((f * m[s]).sum(1) < .6) | (np.linalg.norm(N, axis=1) < .5)); m[bad] = 0
        for _ in range(12): x = np.zeros_like(m); np.add.at(x, e[:, 0], m[e[:, 1]]); x /= np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-9); m[bad] = x[bad]
        q = np.round(m[s] * 511).astype(int) & 1023; new = (q[:, 0] | q[:, 1] << 10 | q[:, 2] << 20 | (d['n'] >> 30).astype(int) << 30).astype('<u4'); d['n'][:] = np.where(bad[s], new, d['n'])
        n = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]); out.append((d, t[~(((n * m[s][t].sum(1)).sum(1) <= 0) & at[t].all(1))]))
    (d, t), rest = out[0], out[1:]; q, m, _, _ = cloud(d['p'].astype(float), t, 120000); tree = cKDTree(q)      # the coarser ones, joined out of cells, had pieces inside out: they are turned as the finest one lies there
    for k, (d, t) in enumerate(rest, 1):
        p = d['p'].astype(float); far, i = tree.query(p, k=30); M = m[i].mean(1); M /= np.maximum(np.linalg.norm(M, axis=1, keepdims=True), 1e-9); at = (np.abs(p[:, 1]) < .24) & (p[:, 2] > 1.15) & (far[:, 0] < .02); n = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]); f = at[t].all(1) & ((n * M[t].sum(1)).sum(1) < 0); t = np.where(f[:, None], t[:, ::-1], t); wrong = at & ((normals(d) * M).sum(1) < .5)
        q = np.round(M * 511).astype(int) & 1023; d['n'][:] = np.where(wrong, (q[:, 0] | q[:, 1] << 10 | q[:, 2] << 20 | (d['n'] >> 30).astype(int) << 30).astype('<u4'), d['n']); out[k] = d, t
    return out
def lift(P, over=.0045, most=.014):
    """the open jacket lay in the shirt on the shoulders and round the neck: it goes out until it lies over it, and its collars with it"""
    shirt, st = P['top_summer']['r'][0]; q, n, _, _ = cloud(shirt['p'].astype(float), st, 160000); tree = cKDTree(q); field = None; many = 0
    for d, t in P['jacket']['r']:
        p = d['p'].astype(float); s, e = links(p, t); was = facing(p, t, s); far, i = tree.query(p, k=8); h = ((p[:, None] - q[i]) * n[i]).sum(2); side = np.sqrt(np.maximum(far ** 2 - h ** 2, 0)); ok = (side < .010) & (np.abs(h) < .03) & ((n[i] * was[:, None]).sum(2) > .5); need = np.where(ok, np.clip(over - h, 0, most), 0).max(1); many += (need > .0005).sum()
        g = np.zeros(s.max() + 1); np.maximum.at(g, s, need); g0 = g; g = spread(g, e, 6); g = np.maximum(g, g0); g = spread(g, e, 2); N = np.zeros((len(g), 3)); N[s] = was; N = spread(N, e, 4); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); move = (N * g[:, None])[s]
        if field is None: field = cKDTree(p), move
        d['p'][:] = p + move; turn(d, was, facing(d['p'].astype(float), t, s))
    for name in ('jcollarfold', 'jcollarup'):
        for d, t in P[name]['r'] if name in P else (): far, i = field[0].query(d['p'].astype(float), k=6); w = 1 / (far + .004); d['p'][:] += ((field[1][i] * w[..., None]).sum(1) / w.sum(1, keepdims=True)).astype(np.float32)
    return many
def follow(d, jacket, bones):
    """what lies under the jacket moves as the jacket does there: the weights of the nearest place of the jacket, up to its edges"""
    jd, jt = jacket; p = d['p'].astype(float); jp = jd['p'].astype(float); q, n, k, b = cloud(jp, jt, 160000); far, i = cKDTree(q).query(p, k=12); out = ((q[i] - p[:, None]) * normals(d)[:, None]).sum(2); side = np.sqrt(np.maximum(far ** 2 - out ** 2, 0)); W = dense(jd, bones); own = dense(d, bones); arm = np.array([[n.startswith(('upperarm', 'lowerarm', 'hand')) and n.endswith(s) for s in ('_l', '_r')] for n in sorted(ID, key=ID.get)], float); JW = np.einsum('nke,nkeb->nkb', b[i], W[jt[k[i]]]); ok = (out > -.012) & (out < .060) & (side < .016) & (np.abs(JW @ arm - (own @ arm)[:, None]).max(2) < .4); use = np.where(ok, 1 / (far + .003), 0); c = use.sum(1); edge = cKDTree(rim(jp, jt)).query(p)[0]
    new = np.einsum('nk,nkb->nb', use, JW) / np.maximum(c, 1e-9)[:, None]; m = np.where(c > 0, step(.002, .022, edge), 0)[:, None]; sparse(d, own * (1 - m) + new * m)
def armholes(J, P):
    """the top without sleeves, cut anew out of the T-shirt: the line of the armhole is an even one, the cloth lies on the shoulder there, moves with it and has a little thickness. The old one was cut where the weights of the arm said so, in teeth, and stood off"""
    bones = len(J); A = [k for n, k in ID.items() if n.startswith(('upperarm', 'lowerarm', 'hand'))]; skin, kt = P['handsvest']['r'][0]; sp = skin['p'].astype(float); Q, N, k_, b_ = cloud(sp, kt, 160000); far_ = np.abs(Q[:, 1]) < .30; Q, N, k_, b_ = Q[far_], N[far_], k_[far_], b_[far_]; tree = cKDTree(Q); SW = dense(skin, bones); r = []
    for lod, (d, t) in enumerate(P['top_summer']['r']):
        p = d['p'].astype(float); w = dense(d, bones); s, e = links(p, t); n = s.max() + 1; F = w[:, A].sum(1) - .62
        for side, g in (('_l', 1), ('_r', -1)): a, b = J[ID['upperarm' + side]], J[ID['lowerarm' + side]]; u = (b - a) / np.linalg.norm(b - a); F = np.maximum(F, 6 * np.minimum((p - a) @ u + .012, p[:, 1] * g - .93 * a[1] * g - .10 * np.maximum(a[2] + .01 - p[:, 2], 0)))
        F[p[:, 2] < J[ID['lowerarm_l']][2] - .10] = -1; f = np.zeros(n); f[s] = np.clip(F, -.5, .5); size = np.median(np.linalg.norm(p[t[:, 0]] - p[t[:, 1]], axis=1)); f = spread(f, e, int(np.clip((.030 / size) ** 2 * 3, 2, 60))); g = np.zeros(n); np.maximum.at(g, e[:, 0], np.abs(f[e[:, 0]] - f[e[:, 1]])); f[np.abs(f) < .25 * g] = -1e-9; F = f[s]      # a place close to the line lies on it: no slivers
        cols = np.c_[p, d['uv'].astype(float), normals(d), w]; extra = []; X = np.arange(len(d)); ex = []; T = []; new = {}; m = len(d); rims = []
        def cut(i, j):
            if (i, j) not in new: f_ = F[i] / (F[i] - F[j]); new[i, j] = m + len(new); extra.append(cols[i] * (1 - f_) + cols[j] * f_); ex.append(i)
            return new[i, j]
        for q in t:
            k = [z for z in range(3) if F[q[z]] <= 0]
            if len(k) == 3: T.append(q)
            elif len(k) == 1: i = k[0]; a, b, c = q[i], q[(i + 1) % 3], q[(i + 2) % 3]; x, y = cut(a, b), cut(a, c); T.append([a, x, y]); rims.append((x, y))
            elif len(k) == 2: i = 3 - sum(k); a, b, c = q[i], q[(i + 1) % 3], q[(i + 2) % 3]; x, y = cut(b, a), cut(c, a); T += [[x, b, c], [x, c, y]]; rims.append((y, x))
        C = np.concatenate([cols, np.array(extra)]); X = np.concatenate([X, np.array(ex, int)]); T = np.array(T); rims = np.array(rims); v = C[:, :3]; s, e = links(v, T); ok = (s[T[:, 0]] != s[T[:, 1]]) & (s[T[:, 1]] != s[T[:, 2]]) & (s[T[:, 0]] != s[T[:, 2]]); T = T[ok]; rims = rims[s[rims[:, 0]] != s[rims[:, 1]]]; part = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (s.max() + 1,) * 2), directed=False)[1][s]; most = np.bincount(part[T[:, 0]]).argmax(); T = T[part[T[:, 0]] == most]; rims = rims[part[rims[:, 0]] == most]; s, e = links(v, T); n = s.max() + 1; V = np.zeros((n, 3)); V[s] = v; on = np.zeros(n, bool); on[s[rims].ravel()] = True; re = s[rims]; re = np.unique(np.concatenate([re, re[:, ::-1]]), axis=0); re = re[re[:, 0] != re[:, 1]]
        # the edge itself is made even, and the cloth near it goes along
        E = spread(V, re, (14, 7, 3)[lod], .5); near = cKDTree(V[on]); o = np.nonzero(on)[0]; far, i = near.query(V); V = V + (E - V)[o[i]] * step(.035, .0, far)[:, None]
        # on the shoulder it lies on the skin; below, beside the arm, it may stand off
        far, i = near.query(V); g, j = tree.query(V, k=6); h = ((V[:, None] - Q[j]) * N[j]).sum(2).mean(1); M = N[j].mean(1); M /= np.maximum(np.linalg.norm(M, axis=1, keepdims=True), 1e-9); top = step(J[ID['upperarm_l']][2] - .10, J[ID['upperarm_l']][2] - .02, V[:, 2]); lie = (.003, .006, .008)[lod]; want = np.where(h > lie, lie + (h - lie) * (1 - top), lie); m_ = step(.055, .005, far) * (g[:, 0] < .05); mv = (want - h) * m_; mv = np.where(on, mv, spread(mv, e, 2)); V = V + M * mv[:, None]
        v = V[s]; near = cKDTree(V[on]); far = near.query(v)[0]; g, j = tree.query(v); W = np.einsum('ke,keb->kb', b_[j], SW[kt[k_[j]]]); m_ = (step(.060, .008, far) * step(.05, .02, g))[:, None] * step(J[ID['upperarm_l']][2] - .16, J[ID['upperarm_l']][2] - .06, v[:, 2])[:, None]; W = C[:, 8:] * (1 - m_) + W * m_
        shape = facing(v, T, s); nn = C[:, 5:8]; nn = np.where((far < .06)[:, None], shape, nn)
        # the edge turned in, so that it has a thickness
        if lod < 1:
            soft = np.zeros((n, 3)); soft[s] = shape; soft = spread(soft, re, 8); soft = soft[s]; soft /= np.maximum(np.linalg.norm(soft, axis=1, keepdims=True), 1e-9); ids, back = np.unique(rims, return_inverse=True); back = back.reshape(-1, 2) + len(v); mid = np.zeros((n, 3)); [np.add.at(mid, s[T[:, z]], v[T].mean(1) - v[T[:, z]]) for z in range(3)]; mid = spread(mid, re, 10); I = mid[s[ids]]; I -= (I * soft[ids]).sum(1, keepdims=True) * soft[ids]; I /= np.maximum(np.linalg.norm(I, axis=1, keepdims=True), 1e-9); v = np.concatenate([v, v[ids] + I * .009 - soft[ids] * .0030]); nn = np.concatenate([nn, -shape[ids]]); W = np.concatenate([W, W[ids]]); C = np.concatenate([C, C[ids]]); X = np.concatenate([X, X[ids]]); T = np.concatenate([T, np.c_[rims[:, 1], rims[:, 0], back[:, 0]], np.c_[rims[:, 1], back[:, 0], back[:, 1]]])
        use, T = np.unique(T, return_inverse=True); T = T.reshape(-1, 3); z = np.zeros(len(use), CORNER); z['p'] = v[use]; z['uv'] = np.clip(np.round(C[use, 3:5]), 0, 65535); z['x'] = d['x'][X[use]]; nn = nn[use] / np.maximum(np.linalg.norm(nn[use], axis=1, keepdims=True), 1e-9); q = np.round(nn * 511).astype(int) & 1023; z['n'] = (q[:, 0] | q[:, 1] << 10 | q[:, 2] << 20 | (d['n'][X[use]] >> 30).astype(int) << 30).astype('<u4'); sparse(z, W[use]); r.append((z, T))
    return r
def thighs(path, H):
    """who sat on the steps with the knees high had the thighs turned back to front in the clip, and the trousers were wrung at hip and knee: they are turned round their own length again (motion.py makes them right now)"""
    a = bytearray(open(path, 'rb').read()); n, bones = struct.unpack_from('<HH', a, 4); o = 8; done = []; mul = lambda a, b: np.stack([a[..., 3] * b[..., 0] + a[..., 0] * b[..., 3] + a[..., 1] * b[..., 2] - a[..., 2] * b[..., 1], a[..., 3] * b[..., 1] - a[..., 0] * b[..., 2] + a[..., 1] * b[..., 3] + a[..., 2] * b[..., 0], a[..., 3] * b[..., 2] + a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0] + a[..., 2] * b[..., 3], a[..., 3] * b[..., 3] - a[..., 0] * b[..., 0] - a[..., 1] * b[..., 1] - a[..., 2] * b[..., 2]], -1); turned = lambda q, v: mul(mul(q, np.broadcast_to(np.append(v, 0), q.shape)), q * [-1, -1, -1, 1])[..., :3]
    for _ in range(n):
        l = a[o]; name = a[o + 1:o + 1 + l].decode(); o += 1 + l; k, = struct.unpack_from('<H', a, o + 1); o += 19 + 12 * k; q = np.frombuffer(a, '<i2', k * bones * 4, o).reshape(k, bones, 4) / 32767.; new = q.copy()
        for s in '_l', '_r':
            i, c, f = (ID[b + s] for b in ('thigh', 'calf', 'foot')); u = H[c] - H[i]; u = u / np.linalg.norm(u); shank = turned(q[:, c], H[f] - H[c]); shank /= np.linalg.norm(shank, axis=1, keepdims=True); wrong = -shank[:, 0] < -.25      # in the space of the thigh: with a bent knee the shank goes to the back, never to the front
            if wrong.mean() > .5: R = np.append(u, 0.); new[:, i] = mul(q[:, i], np.broadcast_to(R, (k, 4))); new[:, c] = mul(np.broadcast_to(R * [-1, -1, -1, 1], (k, 4)), q[:, c]); done.append(name + s)
        if name + '_l' in done or name + '_r' in done: a[o:o + k * bones * 8] = np.round(np.clip(new, -1, 1) * 32767).astype('<i2').tobytes()
        o += k * bones * 8
    if done: put(path, bytes(a))
    return done
def pack(J, up, parts):
    raw = [struct.pack('<HH', len(parts), len(J))] + [struct.pack('<3fh', *J[k], up[k]) for k in range(len(J))]
    for n, (layer, kind, r) in parts.items(): raw += [bytes([len(n)]), n.encode(), bytes([layer, kind, len(r)])] + [struct.pack('<II', len(d), t.size) for d, t in r]; raw += [x for d, t in r for x in (d.tobytes(), t.astype('<u4').tobytes())]
    return b''.join(raw)
def bend(J, d, G, hip):
    """corners as the bones take them. G: world rotations, hip: where the pelvis is"""
    P = J.copy(); P[0] = hip
    for b, p in enumerate(PARENT):
        if p >= 0: P[b] = P[p] + G[p] @ (J[b] - J[p])
    v = d['p'].astype(float); w = d['w'] / 255.; o = np.zeros_like(v)
    for e in range(4): b = d['b'][:, e]; o += w[:, e:e + 1] * (np.einsum('nij,nj->ni', G[b], v - J[b]) + P[b])
    return o
def shows(J, under, over, G, hip):
    """share of the layer beneath that stands out of the jacket in this pose, and by how much at most (mm)"""
    (ud, ut), (jd, jt) = under, over; q, n, _, _ = cloud(bend(J, jd, G, hip), jt, 40000); p, pn, _, _ = cloud(bend(J, ud, G, hip), ut, 9000); far, i = cKDTree(q).query(p, k=6); side = pn * 1.; h = ((p[:, None] - q[i]) * n[i]).sum(2); lat = np.sqrt(np.maximum(far ** 2 - h ** 2, 0)); m = (lat < .006) & ((n[i] * side[:, None]).sum(2) > .3) & (h > .0005) & (h < .05); out = m.any(1); return out.mean() * len(ut), (1000 * np.where(m, h, 0).max() if out.any() else 0)
if __name__ == '__main__':
    look = sys.argv[1:] == ['look']; d = open(ROOT + '/cast.bin', 'rb').read(); size, st = struct.unpack_from('<II', d); raw = np.cumsum(np.frombuffer(zlib.decompress(d[8:]), np.uint8).reshape(st, -1).T, axis=0, dtype=np.uint8).tobytes(); people, pics = struct.unpack_from('<HH', raw, 4); o = 8
    for _ in range(pics): o += 1 + raw[o]
    new = [raw[:o]]; clips = []; heads = necks()
    if look:
        import poses; clips = [(c['name'], *poses.world(c)) for f in ('clips.bin', 'clips_people.bin') for c in poses.read(ROOT + '/' + f) if not c['name'].startswith('raw')]
    for k in range(people):
        l, = struct.unpack_from('<I', raw, o); head, (J, up, P) = raw[o + 4:o + 8], body(raw, o + 8); o += 4 + l; P = {n: dict(p, r=[(d.copy(), t) for d, t in p['r']]) for n, p in P.items()}; sex = heads['w' if 0 < k + 1 < 5 else 'm']; f_ = sum(flat(J, P[n]['r']) for n in ('top_summer', 'top_autumn', 'coatup', 'jacket')); c_ = sum(collar(P, n, sex) for n in ('top_summer', 'top_autumn')); m_ = lift(P); P['handsvest']['r'] = outward(P['handsvest']['r']); P['topvest']['r'] = armholes(J, P); P['handsvest']['r'] = [left(d, t, covered(d, c, i) & (d['p'][:, 2] > J[ID['upperarm_l']][2] - .07)) for (d, t), c, i in zip(P['handsvest']['r'], P['topvest']['r'], (.022, .012, .012))]; parts, told = pieces(J, up, P); n_ = 0
        for n in ('legs', 'legswide', 'legsfit'):
            if n in parts: a = [knees(J, x) for x, _ in parts[n][2]]; n_ += a[0][1]; parts[n] = (*parts[n][:2], [(x, t) for (x, _), (_, t) in zip(a, parts[n][2])])
        print('%-7s' % NAMES[k + 1], '; '.join(told), '; knees: %d corners; jacket lifted at %d; collar moved at %d; creases drawn flat at %d; topvest %s triangles' % (n_, m_, c_, f_, [len(t) for _, t in P['topvest']['r']])); b = head + pack(J, up, parts); new += [struct.pack('<I', len(b)), b]
        for src, n in (('hands_summer', 'handsunder'), ('top_summer', 'topunder')) if look else ():
            was, now = [], []
            for name, G, hip in clips:
                for q in range(0, len(G), max(1, len(G) // 3)): was.append((*shows(J, parts[src][2][0], parts['jacket'][2][0], G[q], hip[q]), name)); now.append((*shows(J, parts[n][2][0], parts['jacket'][2][0], G[q], hip[q]), name))
            for what, a in (('before', was), ('now', now)): m = max(a); print('   %-12s %-6s out of the jacket in %d of %d poses, worst: %d triangles, %.0f mm (%s)' % (src, what, sum(x[0] > .5 for x in a), len(a), m[0], m[1], m[2]))
    if not look: print('thighs turned round:', thighs(ROOT + '/clips_people.bin', body(open(ROOT + '/body.bin', 'rb').read(), 4)[0])); raw = b''.join(new); raw += bytes(-len(raw) % st); q = np.frombuffer(raw, np.uint8).reshape(-1, st); q = np.diff(q, axis=0, prepend=np.zeros((1, st), np.uint8)); put(ROOT + '/cast.bin', struct.pack('<II', len(raw), st) + zlib.compress(q.T.tobytes(), 9))
