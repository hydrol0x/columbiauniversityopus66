"""The file the engine reads: assets/person/body.bin. Parts (head, hands, trousers ...) of 32-byte corners, each at up to three ranges, bound to the 44 bones.
'BODY' u16 parts u16 bones; bones: 3 f32 place, i16 parent; parts: name, u8 layer, u8 kind, u8 ranges, per range u32 corners u32 indices, then all corners and all indices (u32).
corner: 3 f32 place, normal 10:10:10:2, 2 u16 uv, 4 u8 bones, 4 u8 weights, u8 layer u8 kind u8 shade u8 tint"""
import os, struct, numpy as np
from skeleton import *
KIND = dict(plain=0, skin=1, hair=2, eye=3, denim=4, knit=5, shell=6, rubber=7, leather=8, flesh=9)
TINT = dict(head=0, hands=0, hair=1, brows=1, top=2, legs=3, shoes=4, bag=5, umbrella=5, cap=6, eyes=7, bare=0, tights=3, skirt=8, coat=2, jacket=8, scarf=6, tote=5, peak=6, helmet=6, sling=5, bikeframe=5, caseshell=5, towel=5)      # which colour of PersonDraw a part takes; by the beginning of its name, else none
def tint(name): return next((t for k, t in TINT.items() if name.startswith(k)), 7)
def packn(n):
    q = np.round(np.clip(n, -1, 1) * 511).astype(int) & 1023; return (q[:, 0] | q[:, 1] << 10 | q[:, 2] << 20).astype('<u4')
def normals(v, tri, smooth=None):
    """by area over corners at the same place"""
    f = np.cross(v[tri[:, 1]] - v[tri[:, 0]], v[tri[:, 2]] - v[tri[:, 0]]); key = np.round(v * 2e5).astype(np.int64); _, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel(); N = np.zeros((inv.max() + 1, 3))
    for k in range(3): np.add.at(N, inv[tri[:, k]], f)
    n = N[inv]; return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
def corners(v, vt, faces, w):
    """polygons of (point, uv) -> one corner for each pair"""
    seen, tri = {}, []
    for f in faces:
        q = [seen.setdefault((a, b), len(seen)) for a, b in f]
        for k in range(1, len(q) - 1): tri.append((q[0], q[k], q[k + 1]))
    I = np.array(list(seen)); return v[I[:, 0]], vt[I[:, 1]], np.array(tri), w[I[:, 0]], I[:, 0]
class Lod:
    def __init__(s, v, uv, tri, w, n=None, shade=None): s.v, s.uv, s.tri, s.w = v, uv, tri, w; s.n = normals(v, tri) if n is None else n; s.shade = np.full(len(v), 255) if shade is None else np.clip(shade * 255, 0, 255)
def places(v, eps=1e-4):
    """for every corner the number of its place, and how many corners lie there"""
    from scipy.spatial import cKDTree; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    q = cKDTree(v).query_pairs(eps, output_type='ndarray'); n, k = connected_components(coo_matrix((np.ones(len(q)), (q[:, 0], q[:, 1])), shape=(len(v), len(v))), directed=False); return k, np.bincount(k, minlength=n)
def together(k, c, x):
    """one value for all corners of a place: their mean"""
    m = np.zeros((len(c), x.shape[1])); np.add.at(m, k, x); return (m / c[:, None])[k]
def sleeves(v, w, J):
    """how a sleeve shares itself between forearm, twist bone and hand depends on the place along the arm alone, as in the skin under it: corners side by side in a cuff that follow different bones tear it when the wrist turns"""
    w = np.array(w, float)
    for s in ('_l', '_r'):
        a, b = J[ID['lowerarm' + s]], J[ID['hand' + s]]; T = ((v - a) @ (b - a)) / ((b - a) @ (b - a)); I = [ID[x + s] for x in ('lowerarm', 'lowerarm_twist', 'hand')]; S = w[:, I].sum(1); at = [.2, .3, .4, .5, .6, .75, .85, .95, 1.05, 1.15]
        q = np.stack([np.interp(T, at, y) for y in ([.92, .80, .65, .47, .33, .14, .02, 0, 0, 0], [.08, .20, .35, .53, .67, .86, .91, .80, .38, .02], [0, 0, 0, 0, 0, 0, .07, .20, .62, .98])], 1); k = (np.clip((T - .15) / .2, 0, 1) * (S > .02))[:, None]; w[:, I] = w[:, I] * (1 - k) + q * S[:, None] * k
    return w
def evencuff(l, J):
    """the edge of a long sleeve lies in one plane: no corner of the coarser mesh sticks out over the hand"""
    for s, g in (('_l', 1), ('_r', -1)):
        a, b = J[ID['lowerarm' + s]], J[ID['hand' + s]]; u = (b - a) / np.linalg.norm(b - a); L = np.linalg.norm(b - a); t = (l.v - a) @ u; r = np.linalg.norm(l.v - a - np.outer(t, u), axis=1); m = (np.asarray(l.w)[:, [ID[x + s] for x in ('lowerarm', 'lowerarm_twist', 'hand')]].sum(1) > .6) & (r < .09) & (t > .6 * L)
        if m.sum() < 12: continue
        e1 = np.cross(u, [1., 0, 0]); e1 /= np.linalg.norm(e1); e2 = np.cross(u, e1); mid = l.v[m & (t > t[m].max() - .06)].mean(0); w_ = l.v - mid; an = np.arctan2(w_ @ e2, w_ @ e1); X = np.stack([np.ones(len(an)), np.cos(an), np.sin(an), np.cos(2 * an), np.sin(2 * an)], 1); n = 24; at = ((an / (2 * np.pi) + .5) * n).astype(int) % n; top = np.array([k_[np.argmax(t[k_])] for k_ in (np.nonzero(m & (at == q))[0] for q in range(n)) if len(k_)])      # the lowest corner in each direction, and an even line through them
        if len(top) < 12: continue
        wt = np.ones(len(top))
        for _ in range(12): q = np.linalg.lstsq(X[top] * wt[:, None], t[top] * wt, rcond=None)[0]; d_ = t[top] - X[top] @ q; wt = 1 / np.sqrt(np.maximum(np.abs(d_), .0005))
        d_ = t - X @ q; over = np.where(m & (d_ > .0015), d_ - .0015, 0); l.v = l.v - np.outer(over if over.max() < .03 else 0 * over, u)
def shortsleeve(v, w, J):
    """the lower half of a short sleeve and the arm in it move as one: below the armpit both follow the upper arm and its twist bone alone, by the place along the arm"""
    w = np.array(w, float); S = lambda a, b, x: (lambda k: k * k * (3 - 2 * k))(np.clip((x - a) / (b - a), 0, 1))
    for s, g in (('_l', 1), ('_r', -1)):
        a, b = J[ID['upperarm' + s]], J[ID['lowerarm' + s]]; u = (b - a) / np.linalg.norm(b - a); t = (v - a) @ u; r = np.linalg.norm(v - a - np.outer(t, u), axis=1); tw = np.interp(t, [.04, .08, .12, .16, .20], [.08, .29, .52, .66, .72])
        arm = w[:, [ID[x + s] for x in ('upperarm', 'upperarm_twist', 'lowerarm')]].sum(1); k = S(.04, .085, t) * (1 - S(.17, .20, t)) * S(.45, .75, arm) * (v[:, 1] * g > .12) * (r < .10); q = np.zeros_like(w); q[:, ID['upperarm' + s]] = 1 - tw; q[:, ID['upperarm_twist' + s]] = tw; w = w * (1 - k[:, None]) + q * k[:, None]
    return w
def bared(l, J, keep=.122):
    """the arm in a short sleeve: what lies deeper in the sleeve than its hem is left out, else it comes through the cloth when the elbow goes far back"""
    t = np.full(len(l.v), 9.)
    for s, g in (('_l', 1), ('_r', -1)):
        a, b = J[ID['upperarm' + s]], J[ID['lowerarm' + s]]; u = (b - a) / np.linalg.norm(b - a); m = l.v[:, 1] * g > 0; t[m] = ((l.v - a) @ u)[m]
    l.tri = l.tri[(t[l.tri] > keep).any(1)]
def order(tri, nv):
    """corners in the order in which they are used"""
    m = np.full(nv, -1); k = 0
    for i in tri.ravel():
        if m[i] < 0: m[i] = k; k += 1
    inv = np.argsort(np.where(m < 0, 1 << 30, m), kind='stable')[:k]; return m[tri], inv
def write(path, joints, parts, sole=.022):
    with open(path + '.new', 'wb') as f:      # work trees share these files (hard links): never write into the old one
        f.write(struct.pack('<4sHH', b'BODY', len(parts), len(BONES)))
        for b in range(len(BONES)): f.write(struct.pack('<3fh', *(joints[b] + [0, 0, sole]), PARENT[b]))
        for name, layer, kind, lods in parts:
            out = []; f.write(struct.pack('<B', len(name)) + name.encode() + struct.pack('<BBB', layer, KIND[kind], len(lods)))
            for l in lods:
                if name.startswith('top'): l.w = sleeves(l.v, l.w, joints)
                l.w = together(*places(l.v), l.w)      # corners of two pieces sewn together follow the same bones, or the seam gapes when the arm hangs
                tri, inv = order(l.tri, len(l.v)); bi, bw = four(l.w[inv]); d = np.zeros(len(inv), np.dtype([('p', '<3f4'), ('n', '<u4'), ('uv', '<2u2'), ('b', '4u1'), ('w', '4u1'), ('x', '4u1')])); d['p'] = l.v[inv] + [0, 0, sole]; d['n'] = packn(l.n[inv]); d['uv'] = np.round(np.clip(l.uv[inv], 0, 1) * 65535); d['b'], d['w'] = bi, bw; d['x'][:, 0] = layer; d['x'][:, 1] = KIND[kind]; d['x'][:, 2] = l.shade[inv]; d['x'][:, 3] = tint(name); out.append((d, tri)); f.write(struct.pack('<II', len(d), tri.size))
            for d, tri in out: f.write(d.tobytes()); f.write(tri.astype('<u4').tobytes())
            print('%-10s layer %d %-7s %s triangles' % (name, layer, kind, [len(t) for _, t in out]))
    os.replace(path + '.new', path)
def beneath(l, bag, joints, skin=None, deep=.020):
    """cloth under the straps of the bag is pressed until it lies two millimetres beneath them, and is darker beside them; else it comes through their edges. l, bag: Lods"""
    from scipy.spatial import cKDTree
    k = bag.w[:, ID['bag']] < .75; t = bag.tri[k[bag.tri].all(1)]; t = t[bag.v[t][:, :, 2].min(1) > 1.12]
    if not len(t): return 0
    a = np.array([(i, j, 6 - i - j) for i in range(7) for j in range(7 - i)]) / 6.; q = np.einsum('ki,nij->nkj', a, bag.v[t]).reshape(-1, 3); mid = np.array([joints[ID['spine_03']][0], 0, 1.18]); out = l.v - mid; out[:, 2] = np.maximum(out[:, 2], 0); out /= np.linalg.norm(out, axis=1, keepdims=True); n = normals(l.v, l.tri); n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); T = cKDTree(q); push = np.zeros(len(l.v)); near = np.zeros(len(l.v)); outer = (n * out).sum(1) > .15; d0 = T.query(l.v)[0]
    for i in np.nonzero(outer & (d0 < .035))[0]:
        r = q[T.query_ball_point(l.v[i], .035)] - l.v[i]; h = r @ n[i]; side = np.linalg.norm(r - h[:, None] * n[i], axis=1); m = side < .009
        if m.any(): push[i] = np.clip(.002 - h[m].min(), 0, deep)
        near[i] = np.clip(1.4 - side.min() / .012, 0, 1) if h[np.argmin(side)] > -.03 else 0
    if skin is not None: e, j = cKDTree(skin.v).query(l.v); push = np.where(e < .05, np.minimum(push, np.clip(((l.v - skin.v[j]) * skin.n[j]).sum(1) - .004, 0, deep)), push)      # not into the shoulder
    vec = -n * push[:, None]; o = np.nonzero(outer)[0]; e, j = cKDTree(l.v[o]).query(l.v); inner = ~outer & (e < .012); vec[inner] = vec[o[j[inner]]]; near[inner] = near[o[j[inner]]]; pl = places(l.v); l.v = l.v + together(*pl, vec); s = l.shade if l.shade is not None else np.ones(len(l.v)); l.shade = s * (1 - .38 * near); l.n = normals(l.v, l.tri); return int((push > 0).sum())
def above(bag, l, joints):
    """and where the shoulder lets the cloth go no deeper the strap is lifted, both sides of it alike. bag, l: Lods"""
    from scipy.spatial import cKDTree
    k = np.nonzero((bag.w[:, ID['bag']] < .75) & (bag.v[:, 2] > .9))[0]
    if not len(k): return 0
    n = normals(l.v, l.tri); n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); mid = np.array([joints[ID['spine_03']][0], 0, 1.18]); out = l.v - mid; out[:, 2] = np.maximum(out[:, 2], 0); o = (n * out).sum(1) > .15 * np.linalg.norm(out, axis=1); t = l.tri[o[l.tri].all(1)]; a = np.array([(i, j, 5 - i - j) for i in range(6) for j in range(6 - i)]) / 5.; q = np.einsum('ki,nij->nkj', a, l.v[t]).reshape(-1, 3); m = np.einsum('ki,nij->nkj', a, n[t]).reshape(-1, 3); m /= np.linalg.norm(m, axis=1, keepdims=True); v = bag.v[k]; e, j = cKDTree(q).query(v); h = ((v - q[j]) * m[j]).sum(1); need = np.where((e < .045) & (h < .002), .002 - h, 0); T = cKDTree(v); near = T.query_ball_point(v, .022); most = np.array([need[x].max() for x in near]); lift = np.array([(most[x] * np.exp(-((v[x] - p) ** 2).sum(1) / .014 ** 2)).sum() / np.exp(-((v[x] - p) ** 2).sum(1) / .014 ** 2).sum() for x, p in zip(near, v)]); bag.v = bag.v.copy(); d = np.zeros_like(bag.v); d[k] = m[j] * np.minimum(lift, .035)[:, None]; bag.v = bag.v + together(*places(bag.v), d); bag.n = normals(bag.v, bag.tri); return round(float(lift.max()) * 1000, 1)
def webbing(bag, l, joints, steps):
    """the bands from the lower ends of the straps back to the bag, laid anew as flat ribbons 22 mm wide on the cloth: melted and thinned out with the rest they were threads that sank into it. bag, l: Lods"""
    from scipy.spatial import cKDTree; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    k, c = places(bag.v); T = k[bag.tri]; n_ = len(c); g = connected_components(coo_matrix((np.ones(len(T) * 2), (np.r_[T[:, 0], T[:, 1]], np.r_[T[:, 1], T[:, 2]])), (n_, n_)), directed=False)[1][k]; webs, straps = [], []
    for a in np.unique(g):
        q = bag.v[g == a]
        if np.ptp(q[:, 1]) > .14 or np.abs(q[:, 1]).min() < .05 or q[:, 0].max() < 0: continue
        (webs if q[:, 2].max() < 1.18 else straps).append(a)
    n = normals(l.v, l.tri); n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); arm = l.w[:, [i for i, b in enumerate(BONES) if 'arm' in b or 'hand' in b]].sum(1); t = l.tri[(arm[l.tri] < .35).all(1)]; a = np.array([(i, j, 5 - i - j) for i in range(6) for j in range(6 - i)]) / 5.; q = np.einsum('ki,nij->nkj', a, l.v[t]).reshape(-1, 3); m = np.einsum('ki,nij->nkj', a, n[t]).reshape(-1, 3); m /= np.linalg.norm(m, axis=1, keepdims=True); o = (m * (q - [0, 0, 1.1]) * [1, 1, 0]).sum(1) > 0; q, m = q[o], m[o]; C = cKDTree(q); made = 0; drop = np.zeros(len(bag.v), bool); V, U, F, N_, W_, base = [], [], [], [], [], len(bag.v)
    for a in webs:
        i = np.nonzero(g == a)[0]; w = bag.v[i]; side = np.sign(w[:, 1].mean()); mine = [s for s in straps if np.sign(bag.v[g == s][:, 1].mean()) == side]
        if not mine: continue
        s = bag.v[g == mine[0]]; s = s[s[:, 0] > 0]; low = s[s[:, 2] < s[:, 2].min() + .03]; p0 = low.mean(0) + [0, 0, .012]; p1 = w[w[:, 0] < w[:, 0].min() + .02].mean(0); poly = np.polyfit(w[:, 0], w[:, 1], 3); r = np.linspace(0, 1, steps + 1); line = np.outer(1 - r, p0) + np.outer(r, p1); line[1:-1, 1] = np.polyval(poly, line[1:-1, 0])
        for _ in range(4):      # onto the cloth where it would sink in, then smooth
            e, j = C.query(line); h = ((line - q[j]) * m[j]).sum(1); up = np.where((h < .005) & (e < .06), .005 - h, 0); up[-1] = 0; line = line + m[j] * up[:, None]; line[1:-1] = line[1:-1] * .5 + .25 * (line[:-2] + line[2:])
        e, j = C.query(line); h = ((line - q[j]) * m[j]).sum(1); up = np.where((h < .003) & (e < .06), .003 - h, 0); up[-1] = 0; line = line + m[j] * up[:, None]
        d = np.gradient(line, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); f = m[j] * (h < .03)[:, None] + np.array([0, side, 0]) * .3; f -= d * (f * d).sum(1)[:, None]; f /= np.linalg.norm(f, axis=1, keepdims=True); b = np.cross(d, f); tri = bag.tri[(g[bag.tri] == a).all(1)]; big = tri[np.argmax(np.linalg.norm(np.cross(bag.v[tri[:, 1]] - bag.v[tri[:, 0]], bag.v[tri[:, 2]] - bag.v[tri[:, 0]]), axis=1))]; uv = bag.uv[big].mean(0); wt = bag.w[i][cKDTree(w).query(line)[1]]; drop[i] = True
        for x, y, z in ((1, 0, .0010), (-1, 0, .0010)):      # outer and inner side
            p = np.stack([line + b * .011 + f * x * z, line - b * .011 + f * x * z], 1).reshape(-1, 3); o_ = base + sum(map(len, V)); quad = np.array([[2 * i_, 2 * i_ + 1, 2 * i_ + 3] for i_ in range(steps)] + [[2 * i_, 2 * i_ + 3, 2 * i_ + 2] for i_ in range(steps)]); fn = np.cross(p[quad[0][1]] - p[quad[0][0]], p[quad[0][2]] - p[quad[0][0]]) @ (f[0] * x); V.append(p); F.append((quad if fn > 0 else quad[:, ::-1]) + o_); N_.append(np.repeat(f * x, 2, 0)); U.append(np.tile(uv, (len(p), 1))); W_.append(np.repeat(wt, 2, 0))
        made += 1
    if made: keep = ~drop[bag.tri].any(1); bag.v = np.concatenate([bag.v] + V); bag.uv = np.concatenate([bag.uv] + U); bag.w = np.concatenate([bag.w] + W_); bag.n = np.concatenate([bag.n] + N_); bag.shade = np.concatenate([bag.shade, np.full(sum(map(len, V)), 230.)]); bag.tri = np.concatenate([bag.tri[keep]] + F)
    return made
