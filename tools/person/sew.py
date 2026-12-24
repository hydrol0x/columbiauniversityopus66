"""Common tools of tailor.py and shoe.py (inside Blender): meshes, flattening, openness, noise, ranges, pictures."""
import bpy, bmesh, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
import raster, pack
N = 1024; rng = np.random.default_rng(4); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def new(v, f): m = bpy.data.meshes.new('m'); m.from_pydata(v.tolist(), [], f); m.update(); o = bpy.data.objects.new('m', m); sc.collection.objects.link(o); return o
def get(m, what, k, n, t=float): a = np.zeros(n * k, t); (m.vertices if what in ('co', 'normal') else m.loops).foreach_get(what, a); return a.reshape(-1, k)
def tris(m): m.calc_loop_triangles(); a = np.zeros(len(m.loop_triangles) * 3, int); m.loop_triangles.foreach_get('loops', a); return a.reshape(-1, 3)
def majority(l, adj, n):
    for _ in range(n): s = np.zeros((len(l), 2)); np.add.at(s, (adj[:, 0], l[adj[:, 1]]), 1); np.add.at(s, (adj[:, 1], l[adj[:, 0]]), 1); s[np.arange(len(l)), l] += .5; l = s.argmax(1)
    return l
def unwrap(o, side, size=None):
    """seams where front and back meet, then flattened as it was sewn"""
    m = o.data; b = bmesh.new(); b.from_mesh(m); b.faces.ensure_lookup_table()
    for e in b.edges: e.seam = len(e.link_faces) == 2 and side[e.link_faces[0].index] != side[e.link_faces[1].index]
    b.to_mesh(m); b.free(); bpy.context.view_layer.objects.active = o; o.select_set(True); m.uv_layers.new(name='uv'); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.unwrap(method='ANGLE_BASED', margin=.004); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True, margin=.008); bpy.ops.object.mode_set(mode='OBJECT'); uv = np.zeros(len(m.loops) * 2); m.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
    if size is not None: uv = laid_out(m, uv, size); m.uv_layers[0].data.foreach_set('uv', uv.ravel())
    return uv
def laid_out(m, uv, size, N=384, gap=1.6):
    """the pieces of a pattern laid closely on the sheet, large ones first, each where it comes lowest: long bent straps leave blender's own packing three quarters empty; size: how large each face is wanted"""
    fi = np.concatenate([[k] * len(p.loop_indices) for k, p in enumerate(m.polygons)]); vi = np.zeros(len(uv), int); m.loops.foreach_get('vertex_index', vi); own = np.arange(len(m.polygons)); _, key = np.unique(np.concatenate([vi[:, None], np.round(uv * 8192).astype(int)], 1), axis=0, return_inverse=True); key = key.ravel()
    while True:      # faces that share a corner in the flat are one piece
        c = np.full(key.max() + 1, 1 << 30); np.minimum.at(c, key, own[fi]); n = own.copy(); np.minimum.at(n, fi, c[key])
        if (n == own).all(): break
        own = n
    t = tris(m); it = own[fi[t[:, 0]]]; il = own[fi]; P = {}
    for i in np.unique(own):
        q = uv[il == i]; best = None; big = float(size[i])
        for a in np.radians(np.arange(0, 90, 5)):
            R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]); e = np.ptp(q @ R.T, axis=0)
            if best is None or e.prod() < best[0]: best = e.prod(), R
        q = uv @ best[1].T * big; P[i] = q - q[il == i].min(0), np.ptp(q[il == i], axis=0)
    order = sorted(P, key=lambda i: -P[i][1].prod()); lo, hi, done = 0., 4., None
    def mask(i, s, turn):
        q = P[i][0] * s; q = np.stack([P[i][1][1] * s - q[:, 1], q[:, 0]], 1) if turn else q; w = np.ceil(np.ptp(q[il == i], axis=0) * N).astype(int) + 4
        if w.max() > N: return None
        a = np.zeros((w[1], w[0]), bool); k = t[it == i]; g = np.linspace(0, 1, max(4, int(np.sqrt(max(np.abs(np.cross(q[k[:, 1]] - q[k[:, 0]], q[k[:, 2]] - q[k[:, 0]])).max(), 1e-9)) * N * 1.6) + 4)); b, c = np.meshgrid(g, g); on = b + c <= 1.0001
        x = q[k[:, 0], None] * N + b[on][None, :, None] * (q[k[:, 1]] - q[k[:, 0]])[:, None] * N + c[on][None, :, None] * (q[k[:, 2]] - q[k[:, 0]])[:, None] * N + 2
        for dx in (-gap / 2, gap / 2):
            for dy in (-gap / 2, gap / 2): a[np.clip((x[..., 1] + dy).astype(int), 0, w[1] - 1), np.clip((x[..., 0] + dx).astype(int), 0, w[0] - 1)] = True
        return a, q
    for _ in range(9):
        s = (lo + hi) / 2 if done or hi < 4 else 1.; F = np.zeros((N, N)); at = {}
        for i in order:
            best = None
            for turn in (0, 1):
                r_ = mask(i, s, turn)
                if r_ is None: continue
                a, q = r_; h, w = a.shape; K = np.zeros((N, N)); K[:h, :w] = a; free = np.fft.irfft2(np.fft.rfft2(F) * np.conj(np.fft.rfft2(K)), (N, N))[:N - h + 1, :N - w + 1] < .5
                if free.any(): y, x = np.unravel_index(np.argmax(free), free.shape); best = (y + h, y, x, a, q) if best is None or y + h < best[0] else best
            if best is None: at = None; break
            _, y, x, a, q = best; F[y:y + a.shape[0], x:x + a.shape[1]] += a; at[i] = q + (np.array([x, y]) + 2) / N
        if at: done = s, at; lo = s
        else: hi = s
    out = uv.copy()
    for i, q in done[1].items(): out[il == i] = q[il == i]
    print('   laid out %.2f times as large' % done[0]); return np.clip(out, 0, 1)
def near(p, q):
    t = KDTree(len(q)); [t.insert(Vector(x), i) for i, x in enumerate(q)]; t.balance(); return np.array([t.find(Vector(x))[1] for x in p])
def open_(v, n, trees, rays=40, far=.35):
    """how much of the half sphere over each point is open, near things only"""
    u = rng.random((rays, 2)); r, a = np.sqrt(u[:, 0]), 2 * np.pi * u[:, 1]; D = np.stack([r * np.cos(a), r * np.sin(a), np.sqrt(1 - u[:, 0])], 1); out = np.zeros(len(v))
    for k in range(len(v)):
        z = n[k]; x = np.cross(z, [0, 0, 1] if abs(z[2]) < .9 else [1, 0, 0]); x /= np.linalg.norm(x); y = np.cross(z, x); o = Vector(v[k] + z * .003); s = 0
        for q in D: w = Vector(q[0] * x + q[1] * y + q[2] * z); h = [t.ray_cast(o, w, far)[3] for t in trees]; h = min([i for i in h if i is not None], default=far); s += h / far
        out[k] = s / rays
    return out
def noise(n, s, seed):
    """soft noise that repeats, about 0 and 1 wide"""
    f = np.fft.fft2(np.random.default_rng(seed).normal(size=(n, n))); k = np.hypot(*np.meshgrid(np.fft.fftfreq(n) * n, np.fft.fftfreq(n) * n)); x = np.fft.ifft2(f * np.exp(-(k / s) ** 2)).real; return (x - x.mean()) / x.std()
def loops_of(m):
    """rings of open edges, each as points"""
    b = bmesh.new(); b.from_mesh(m); e = [x for x in b.edges if x.is_boundary]; left = set(e); out = []
    while left:
        st = [left.pop()]; c = set(st)
        while st:
            for v in st.pop().verts:
                for x in v.link_edges:
                    if x in left: left.remove(x); st.append(x); c.add(x)
        out.append(sorted({v.index for x in c for v in x.verts}))
    b.free(); return [x for x in out if len(x) > 12]
def away(m, rest, ids):
    """metres along the cloth from the points ids"""
    e = np.zeros(len(m.edges) * 2, int); m.edges.foreach_get('vertices', e); e = e.reshape(-1, 2); l = np.linalg.norm(rest[e[:, 0]] - rest[e[:, 1]], axis=1); D = np.full(len(rest), 9.); D[ids] = 0
    for _ in range(140): o = D.copy(); np.minimum.at(D, e[:, 0], o[e[:, 1]] + l); np.minimum.at(D, e[:, 1], o[e[:, 0]] + l)
    return D
def unfold(v, tri, rounds=80, least=.1, limit=.02):
    """cloth that lies folded over on itself is drawn flat: corners of triangles that look away from their surroundings go to the middle of their neighbours"""
    _, at = np.unique(np.round(v * 2e5).astype(np.int64), axis=0, return_inverse=True); at = at.ravel(); k = at.max() + 1; one = np.zeros(k, int); one[at] = np.arange(len(v)); p0 = v[one].copy(); p = p0.copy(); t = at[tri]
    t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]; e = np.unique(np.sort(np.concatenate([t[:, :2], t[:, 1:], t[:, ::2]]), axis=1), axis=0); e2 = np.sort(np.concatenate([t[:, :2], t[:, 1:], t[:, ::2]]), axis=1); _, c = np.unique(e2, axis=0, return_counts=True); rim = np.zeros(k, bool); rim[e[c == 1].ravel()] = True; cnt = np.maximum(np.bincount(e.ravel(), minlength=k), 1)[:, None]
    def mean(x): s = np.zeros_like(x); np.add.at(s, e[:, 0], x[e[:, 1]]); np.add.at(s, e[:, 1], x[e[:, 0]]); return s / cnt
    first = None
    for r in range(rounds):
        f = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]); n = np.zeros((k, 3))
        for j in range(3): np.add.at(n, t[:, j], f)
        for _ in range(3): n = .5 * n + .5 * mean(n)
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12); f /= np.maximum(np.linalg.norm(f, axis=1, keepdims=True), 1e-12); bad = (f * n[t].sum(1)).sum(1) / 3 < least; first = bad.sum() if first is None else first
        if not bad.any(): break
        go = np.zeros((k, 1)); go[t[bad].ravel()] = 1; go = np.maximum(go, .5 * (mean(go) > 0)); go[rim] = 0; p = p + .7 * go * (mean(p) - p); d = p - p0; p = p0 + d * np.minimum(1, limit / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9))
    print('   folded over: %d triangles, %d after %d rounds; moved %.1f cm at most' % (first, bad.sum(), r + 1, 100 * np.linalg.norm(p[at] - v, axis=1).max())); return p[at]
def ranges(o, v, hn, w, sizes, keep=None, mirror=0):
    """the mesh in fewer and fewer triangles; uv from o, places v, weights w; keep: 1 where more of them stay; mirror: 1 if left and right share the pattern"""
    m = o.data; lp = tris(m); vi = np.zeros(len(m.loops), int); m.loops.foreach_get('vertex_index', vi)
    ou = np.zeros(len(m.loops) * 2); m.uv_layers[0].data.foreach_get('uv', ou); half = lambda y: .5 * np.sign(y) * (np.abs(y) > .03) * mirror; ou = np.concatenate([ou.reshape(-1, 2), half(v[vi][:, 1:2])], 1)      # weights are looked up in the flat pattern: a cuff that lies against the hip stays a cuff
    lods = []
    for want in sizes:
        q = o.copy(); q.data = m.copy(); sc.collection.objects.link(q); q.data.vertices.foreach_set('co', v.ravel()); mod = q.modifiers.new('d', 'DECIMATE'); mod.ratio = min(1, want / len(lp)); mod.use_collapse_triangulate = True
        if keep is not None and want == max(sizes):      # (in the simpler ones the rest would starve)
            vg = q.vertex_groups.new(name='less')
            for i, x in enumerate(keep): vg.add([i], float(1 - .8 * x), 'REPLACE')
            mod.vertex_group = 'less'; mod.vertex_group_factor = 3
        bpy.context.view_layer.update(); ev = q.evaluated_get(bpy.context.evaluated_depsgraph_get()); lm = bpy.data.meshes.new_from_object(ev); t = tris(lm); li = np.zeros(len(lm.loops), int); lm.loops.foreach_get('vertex_index', li); u = np.zeros(len(lm.loops) * 2); lm.uv_layers[0].data.foreach_get('uv', u); u = u.reshape(-1, 2); u = np.stack([u[:, 0], 1 - u[:, 1]], 1); lv = get(lm, 'co', 3, len(lm.vertices)); nn = vi[near(np.concatenate([u * [1, -1] + [0, 1], half(lv[li][:, 1:2])], 1), ou)]; key = np.concatenate([li[:, None], np.round(u * 4096).astype(int)], 1); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); L = dict(v=lv[li[first]], uv=u[first], tri=inv[t], w=w[nn[first]]); good = (L['tri'][:, 0] != L['tri'][:, 1]) & (L['tri'][:, 1] != L['tri'][:, 2]) & (L['tri'][:, 0] != L['tri'][:, 2]); L['tri'] = L['tri'][good]; L['n'] = hn[nn[li[first]]]; L['v'] = unfold(L['v'], L['tri']); L['n'] = pack.normals(L['v'], L['tri']); lods.append(L); bpy.data.objects.remove(q)
    return lods
def calm(p, f, inner=5, edge=30):
    """takes the crumbs out of draped cloth and leaves its folds; open edges become even lines (Taubin, so nothing shrinks)"""
    e = np.array(sorted({tuple(sorted((q[i], q[i - 1]))) for q in f for i in range(len(q))})); cnt = {}
    for q in f:
        for i in range(len(q)): k = tuple(sorted((q[i], q[i - 1]))); cnt[k] = cnt.get(k, 0) + 1
    rim = np.array([cnt[tuple(k)] == 1 for k in e]); on = np.zeros(len(p), bool); on[e[rim].ravel()] = True; p = p.copy()
    def pull(q, ed, amount, who): s = np.zeros_like(q); n = np.zeros(len(q)); np.add.at(s, ed[:, 0], q[ed[:, 1]]); np.add.at(s, ed[:, 1], q[ed[:, 0]]); np.add.at(n, ed.ravel(), 1); ok = who & (n > 0); q[ok] += amount * (s[ok] / n[ok, None] - q[ok]); return q
    for k in range(max(inner, edge)):
        for amount in (.5, -.52):
            if k < edge: p = pull(p, e[rim], amount, on)
            if k < inner: p = pull(p, e, amount, ~on)
    for _ in range(3): p = pull(p, e, .5, near_rim(e, on, len(p)) & ~on)
    return p
def near_rim(e, on, n, steps=2):
    x = on.copy()
    for _ in range(steps): y = x.copy(); y[e[:, 0]] |= x[e[:, 1]]; y[e[:, 1]] |= x[e[:, 0]]; x = y
    return x
def hemmed(L, openings=None, deep=.014, thick=.0035):
    """the cloth goes round its open edges and a little way back inside, so that it has a thickness there"""
    v, t = L['v'], L['tri']; _, at = np.unique(np.round(v * 2e5).astype(np.int64), axis=0, return_inverse=True); at = at.ravel(); seen = {}
    for q in t:
        for i in range(3): a, b = q[i], q[(i + 1) % 3]; k = (min(at[a], at[b]), max(at[a], at[b])); seen.setdefault(k, []).append((a, b))
    rim = [x[0] for x in seen.values() if len(x) == 1]
    if openings is not None and rim:      # elsewhere the two sides of a seam have come apart in the simpler mesh: closed, not hemmed
        ids = np.unique(np.array(rim)); d = np.array([np.linalg.norm(openings - v[a], axis=1).min() for a in ids]); real = dict(zip(ids.tolist(), d < .030)); loose = [a for a in ids if not real[a]]; v = v.copy(); spots = {at[a]: v[a].copy() for a in loose}
        for k, p in spots.items():
            o = [(np.linalg.norm(q - p), j) for j, q in spots.items() if j != k]
            if o and min(o)[0] < .010: v[at == k] = (p + spots[min(o)[1]]) / 2
        rim = [x for x in rim if real[x[0]] and real[x[1]]]; print('   hem', len(rim), 'edges;', len(spots), 'points of open seams closed')
    if rim:      # a slit left by a few folded triangles is no edge of the cloth: a hem on it would stand off like a flap
        g_ = np.arange(at.max() + 1)
        for _ in range(400):
            old_ = g_.copy()
            for x, y in rim: g_[at[x]] = g_[at[y]] = min(g_[at[x]], g_[at[y]])
            if (old_ == g_).all(): break
        n_ = np.bincount([g_[at[x]] for x, _ in rim], minlength=len(g_)); few = [x for x in rim if n_[g_[at[x[0]]]] < 10]; rim = [x for x in rim if n_[g_[at[x[0]]]] >= 10]; print('   slits left without a hem:', len(few), 'edges')
    n = pack.normals(v, t); inward = np.zeros((at.max() + 1, 3))
    for q in t:
        c = v[q].mean(0)
        for a in q: inward[at[a]] += c - v[a]
    ed = np.array([[at[a], at[b]] for a, b in rim]).reshape(-1, 2); nw = np.zeros_like(inward); nw[at] = n; inward /= np.maximum(np.linalg.norm(inward, axis=1, keepdims=True), 1e-9)
    for _ in range(14):      # even along the edge: small triangles look in all directions
        for x in (inward, nw):
            s_ = np.zeros_like(x); np.add.at(s_, ed[:, 0], x[ed[:, 1]]); np.add.at(s_, ed[:, 1], x[ed[:, 0]]); on = np.unique(ed); x[on] = x[on] + s_[on]; x[on] /= np.maximum(np.linalg.norm(x[on], axis=1, keepdims=True), 1e-9)
    on = np.unique(ed); pl = np.zeros((len(nw), 3)); pl[at] = v      # and none against its neighbours: there the hem would stand off like a flap
    for x in (nw, inward):
        y = x.copy()
        for k in on: m_ = np.median(y[on][np.linalg.norm(pl[on] - pl[k], axis=1) < .030], axis=0); m_ /= max(np.linalg.norm(m_), 1e-9); x[k] = m_ if y[k] @ m_ < .75 else y[k]
    n = nw[at]
    new_, out = {}, []; V, U, W_, S = [v], [L['uv']], [L['w']], []
    def put(a):
        if a not in new_: i = inward[at[a]] - n[a] * (inward[at[a]] @ n[a]); i /= max(np.linalg.norm(i), 1e-9); new_[a] = len(v) + 2 * len(new_); V.append(np.array([v[a] - n[a] * thick * .6 - i * .0012, v[a] - n[a] * (thick + .006) + i * deep])); U.append(np.repeat(L['uv'][a][None], 2, 0)); W_.append(np.repeat(L['w'][a][None], 2, 0)); S.extend([.7, .3])
        return new_[a]
    for a, b in rim: x, y = put(a), put(b); out += [[b, a, x], [b, x, y], [y, x, x + 1], [y, x + 1, y + 1]]
    if not out: return L
    s = L.get('shade', np.ones(len(v))); R = dict(L); R.update(v=np.concatenate(V), uv=np.concatenate(U), w=np.concatenate(W_), tri=np.concatenate([t, np.array(out)]), shade=np.concatenate([s, S])); R['n'] = pack.normals(R['v'], R['tri']); return R
def save(p, a): im = bpy.data.images.new('i', N, N, alpha=a.shape[2] == 4); x = np.ones((N, N, 4), np.float32); x[..., :a.shape[2]] = a; im.colorspace_settings.name = 'Non-Color'; im.alpha_mode = 'CHANNEL_PACKED'; im.pixels.foreach_set(x[::-1].ravel()); im.filepath_raw = p; im.file_format = 'PNG'; im.save()
