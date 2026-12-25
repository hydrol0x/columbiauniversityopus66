"""What is worn besides: hood, knitted cap, backpack with straps for each season. Made of simple solids melted into one skin, painted by measures.
usage: blender -b -P extras.py -- base.npz CLOTHDIR OUTDIR name...      names: cap topb_autumn bag_summer bag_autumn bag_winter"""
import bpy, bmesh, sys, os, faulthandler, numpy as np; faulthandler.dump_traceback_later(100, repeat=True)      # (tells where it is if it takes long)
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import pose, raster, pack; from skeleton import *; from sew import *
A = sys.argv[sys.argv.index('--') + 1:]; d = pose.bound(A[0]); CL, OUT = A[1], A[2]; J = d['joints']; V = d['vp']; W = d['W']; G = list(d['groups']); BF = [[int(q[0]) for q in e if q[0] >= 0] for e, g in zip(d['f'], d['g']) if G[g] == 'body']; used = np.unique(np.concatenate(BF)); line = lambda x, at, w: np.exp(-((x - at) / w) ** 2); step_ = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); D2 = np.array([1, -1, 1.])
def ball(c, r, n=24):
    v, f = [], []
    for i in range(n // 2 + 1):
        for j in range(n): a, b = np.pi * i / (n // 2), 2 * np.pi * j / n; v.append(np.array(c) + np.array(r) * [np.sin(a) * np.cos(b), np.sin(a) * np.sin(b), np.cos(a)])
    for i in range(n // 2): f += [[i * n + j, i * n + (j + 1) % n, i * n + n + (j + 1) % n, i * n + n + j][::-1] for j in range(n)]
    return np.array(v), f
def block(c, s, tilt=0):
    v = np.array([[x, y, z] for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)]) * s; v = v @ pose.axis([0, 1, 0], tilt).T + c; return v, [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]
def tube(p, r, m=12):
    p = np.array(p, float); r = np.broadcast_to(r, len(p)); T = np.gradient(p, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); v, f = [], []
    for q, t, k in zip(p, T, r): u = np.cross(t, [.31, .2, .93]); u /= np.linalg.norm(u); w = np.cross(t, u); a = np.arange(m) * 2 * np.pi / m; v.append(q + k * (np.cos(a)[:, None] * u + np.sin(a)[:, None] * w))
    for i in range(len(p) - 1): f += [[i * m + j, i * m + (j + 1) % m, i * m + m + (j + 1) % m, i * m + m + j] for j in range(m)]
    f += [list(range(m))[::-1], [len(p) * m - m + j for j in range(m)]]; return np.concatenate(v), f
def folds(p, size, seed, squash=(1, 1, 1)):
    """creases of soft cloth at points p: ridges where a slow noise passes zero, 0 between them and 1 on them; squash > 1 across the way they run"""
    g = np.random.default_rng(seed); q = p * np.array(squash) * 2 * np.pi / size; wave = lambda q, k: sum(np.sin(q @ (u / np.linalg.norm(u)) * f + o) for u, f, o in ((g.normal(size=3), g.uniform(.6, 1.4), g.uniform(0, 7)) for _ in range(k))) / np.sqrt(k / 2)
    q = q + .9 * np.stack([wave(q * .5, 5) for _ in range(3)], 1); return np.exp(-(wave(q, 7) / .34) ** 2)
def pack_(c, half, top=.80, n=40, m=56):
    """a day pack: round shoulders, a little narrower at the top, fullest below the middle; half: half depth, width, height"""
    v, f = [], []
    for i in range(n + 1):
        t = i / n; z = -np.cos(np.pi * t); r = np.sqrt(max(0, 1 - abs(z) ** (3.2 if z > 0 else 4.5))); wide = 1 - (1 - top) * step_(z, -.5, 1.); deep = 1 - .30 * step_(z, -.3, 1.) - .06 * step_(-z, .5, 1.)
        for j in range(m): a = 2 * np.pi * j / m; ca, sa = np.cos(a), np.sin(a); e = 2 / 2.9; v.append([c[0] + half[0] * deep * r * np.sign(ca) * abs(ca) ** e, c[1] + half[1] * wide * r * np.sign(sa) * abs(sa) ** e, c[2] + half[2] * z])
    for i in range(n): f += [[i * m + j, i * m + (j + 1) % m, i * m + m + (j + 1) % m, i * m + m + j] for j in range(m)]
    return np.array(v), f
def melt(parts, voxel, swell, soft):
    v, f, n = [], [], 0
    for p, q in parts: v.append(p); f += [[i + n for i in e] for e in q]; n += len(p)
    o = new(np.concatenate(v), f); steps = [('REMESH', dict(mode='VOXEL', voxel_size=voxel)), ('SMOOTH', dict(factor=.5, iterations=soft)), ('DISPLACE', dict(strength=swell, mid_level=0)), ('REMESH', dict(mode='VOXEL', voxel_size=voxel)), ('SMOOTH', dict(factor=.5, iterations=max(2, soft // 2)))]
    for t, k in steps: m = o.modifiers.new(t, t); [setattr(m, i, j) for i, j in k.items()]
    bpy.context.view_layer.update(); m = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = m; return o
def hull(p):
    b = bmesh.new(); [b.verts.new(q) for q in p]; bmesh.ops.convex_hull(b, input=b.verts); bmesh.ops.delete(b, geom=[x for x in b.verts if not x.link_faces], context='VERTS'); b.verts.index_update(); v = np.array([x.co[:] for x in b.verts]); f = [[x.index for x in q.verts] for q in b.faces]; b.free(); return v, f
def finish(o, name, w, side, measures, paint, sizes, trees, far=.3, size=None, keep=None):
    m = o.data; v = get(m, 'co', 3, len(m.vertices)); uvl = unwrap(o, side, size); lp = tris(m); vi = np.zeros(len(m.loops), int); m.loops.foreach_get('vertex_index', vi); uv = np.stack([uvl[:, 0], 1 - uvl[:, 1]], 1); f = [list(q.vertices) for q in m.polygons]; hn = pack.normals(v, vi[lp]); ao = open_(v, hn, [BVHTree.FromPolygons(v.tolist(), f)] + trees, 40, far)
    img, hit = raster.draw(uv, lp, np.concatenate([hn, ao[:, None], v, measures], 1)[vi], N); mm = np.linalg.norm(v[vi[lp[:, 1]]] - v[vi[lp[:, 0]]], axis=1).sum() / np.linalg.norm(uv[lp[:, 1]] - uv[lp[:, 0]], axis=1).sum() / N; nm = img[..., :3] / np.maximum(np.linalg.norm(img[..., :3], axis=-1, keepdims=True), 1e-9)
    c, rough, H = paint(img[..., 4], img[..., 5], img[..., 6], nm, img[..., 7:]); lods = ranges(o, v, hn, w, sizes, keep); L = lods[0]; tn, ok = raster.bake(L['v'], pack.normals(L['v'], L['tri']), L['uv'], L['tri'], nm, hit, N); gy, gx = np.gradient(H, mm); tn[..., 0] -= gx * tn[..., 2]; tn[..., 1] += gy * tn[..., 2]; tn /= np.linalg.norm(tn, axis=-1, keepdims=True)
    save(OUT + '/%s_c.png' % name, np.clip(raster.spread(np.dstack([np.clip(c, 0, 1) ** (1 / 2.2), np.clip(.15 + .95 * img[..., 3], 0, 1)]), hit), 0, 1)); save(OUT + '/%s_n.png' % name, np.clip(raster.spread(np.dstack([tn[..., 0] * .5 + .5, tn[..., 1] * .5 + .5, np.clip(rough, 0, 1)]), ok), 0, 1)); np.savez_compressed(OUT + '/%s.npz' % name, n=len(lods), **{k + str(i): x[k] for i, x in enumerate(lods) for k in x if k != 'n'}); print(name, [len(x['tri']) for x in lods], '%.2f mm a texel, %.0f %% used' % (mm * 1000, hit.mean() * 100))
def cloth(n): c = np.load('%s/%s.npz' % (CL, n)); return c['v'], [[int(x) for x in q if x >= 0] for q in c['f']], c['w']
one = lambda n, b: np.eye(len(BONES))[np.full(n, ID[b])]; bodytree = BVHTree.FromPolygons(V.tolist(), BF)
def front(m, x): nf = np.zeros(len(m.polygons) * 3); m.polygons.foreach_get('center', nf); return (nf.reshape(-1, 3)[:, 0] > x).astype(int)
for name in A[3:]:
    if name == 'cap':
        h = V[used][(W[used][:, ID['head']] > .6)]; zt = h[:, 2].max(); eye = J[ID['eye_l']]; cx = (h[h[:, 2] > eye[2] + .03][:, 0].max() + h[h[:, 2] > eye[2] + .03][:, 0].min()) / 2; rim = lambda x: eye[2] + .040 + .26 * np.clip(x - cx, -.2, .2) - .012 * np.clip((cx - x) / .09, 0, 1); s = h[(h[:, 2] > rim(h[:, 0]) - .012)]; s = s[(np.abs(s[:, 1]) < .082)]
        o = melt([hull(s), ball([cx - .012, 0, zt - .025], [.070, .062, .045])], .0055, .0065, 8); bm = bmesh.new(); bm.from_mesh(o.data); n = Vector((-.26, 0, 1)).normalized(); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=.0004, plane_co=(cx, 0, float(rim(cx))), plane_no=n, clear_inner=True); E_ = [e for e in bm.edges if e.is_boundary]
        for k in range(3): r = bmesh.ops.extrude_edge_only(bm, edges=E_); nv = [x for x in r['geom'] if isinstance(x, bmesh.types.BMVert)]; E_ = [x for x in r['geom'] if isinstance(x, bmesh.types.BMEdge)]; [setattr(q, 'co', q.co + (Vector((cx, 0, q.co.z)) - q.co).normalized() * .0035 + n * (.004 * k)) for q in nv]
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > .012], cuts=1); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); v = get(o.data, 'co', 3, len(o.data.vertices)); up = (v - [cx, 0, rim(cx)]) @ np.array(n); out = v - [cx, 0, 0]; out[:, 2] = 0; out /= np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-6); v += out * (.0050 * np.clip((.052 - up) / .004, 0, 1) * (up > .0005))[:, None]; o.data.vertices.foreach_set('co', v.ravel()); ang = np.arctan2(v[:, 1], v[:, 0] - cx)
        def paint(X, Y, Z, nm, g): n3 = noise(N, 280, 3); n1 = noise(N, 10, 1); a = np.arctan2(Y, X - cx) * .09; up = g[..., 0]; r = np.sin(a * 2 * np.pi / .0052); st = np.sin(up * 2 * np.pi / .0046 + np.abs(r) * 1.4); H = .00042 * r + .00016 * st + .00008 * n3 - .0012 * line(up, .0525, .0024); c = np.full((N, N, 3), .70) * (1 + .10 * np.clip(r, -1, 1) + .05 * st + .05 * n3 + .03 * n1)[..., None]; return c, np.full((N, N), .95), H
        w = one(len(v), 'head'); w[:, ID['head']] = .7; w[:, ID['hair']] = .3 * 0; w[:, ID['head']] = 1; m = o.data; c = np.zeros(len(m.polygons) * 3); m.polygons.foreach_get('center', c); c = c.reshape(-1, 3); nz = np.zeros_like(c).ravel(); m.polygons.foreach_get('normal', nz); nz = nz.reshape(-1, 3); inner = ((c - [cx, 0, 0]) * nz * [1, 1, 0]).sum(1) < 0; finish(o, name, w, np.where(inner, 4, (c[:, 0] > cx - .02).astype(int)), up[:, None], paint, (2200, 700, 200), [bodytree], .15)
    if name == 'topb_autumn':
        hv, hf, _ = cloth('hoodie'); nk = J[ID['neck_01']]; a = np.linspace(-np.pi, np.pi, 25); ring = [[nk[0] - .008 + .088 * np.cos(t) + .012, .090 * np.sin(t), nk[2] - .030 - .036 * np.cos(t)] for t in a]; ring = [q for q in ring]
        parts = [tube(ring, .0235), ball([nk[0] - .108, 0, nk[2] - .055], [.040, .118, .085]), ball([nk[0] - .098, 0, nk[2] - .005], [.036, .098, .034]), tube([[nk[0] - .075, -.075, nk[2] + .008], [nk[0] - .112, -.035, nk[2] + .020], [nk[0] - .118, 0, nk[2] + .022], [nk[0] - .112, .035, nk[2] + .020], [nk[0] - .075, .075, nk[2] + .008]], .018)]
        o = melt(parts, .0062, .003, 5); v = get(o.data, 'co', 3, len(o.data.vertices)); hn = pack.normals(v, (lambda t, i: i[t])(tris(o.data), (lambda i: (o.data.loops.foreach_get('vertex_index', i), i)[1])(np.zeros(len(o.data.loops), int)))); back = np.clip((nk[0] - .05 - v[:, 0]) / .03, 0, 1); fold = np.sin(np.arctan2(v[:, 1], v[:, 2] - nk[2] - .06) * 13 + 2.4 * np.sin(v[:, 2] * 40)) ; pit = np.exp(-((v[:, 0] - nk[0] + .092) / .020) ** 2 - (v[:, 1] / .066) ** 2) * (v[:, 2] > nk[2] - .02); v = v + hn * (back * .0034 * fold)[:, None] - np.array([0, 0, 1]) * (.034 * pit)[:, None]; o.data.vertices.foreach_set('co', v.ravel()); hf_ = [list(q.vertices) for q in o.data.polygons]; HT = BVHTree.FromPolygons(hv.tolist(), hf); RT = BVHTree.FromPolygons(v.tolist(), hf_); n0 = len(v); bpy.data.objects.remove(o)
        for s_, ln in ((1, .175), (-1, .160)):      # the cord of the hood, out of two eyelets, hanging down in front
            pts = []
            for t in np.linspace(0, 1, 11):
                y = s_ * (.034 + .006 * np.sin(t * 5 + s_)); z = nk[2] - .062 - ln * t; h = [q[0][0] for q in (T_.ray_cast(Vector((.6, y, z)), Vector((-1, 0, 0))) for T_ in (HT, RT)) if q[0] is not None]; pts.append([max(h) + .0022 - .006 * (t < .05), y, z])
            pts = np.array(pts); pts[1:-1, 0] = np.maximum(pts[1:-1, 0], (pts[2:, 0] + pts[:-2, 0]) / 2); c_, g_ = tube(pts, [.0026] * 9 + [.0034, .0030], 6); hf_ += [[i + len(v) for i in q] for q in g_]; v = np.concatenate([v, c_])
        o = new(v, hf_); cord = (np.arange(len(v)) >= n0).astype(float)
        def paint(X, Y, Z, nm, g): n2, n3, n1 = noise(N, 60, 2), noise(N, 300, 3), noise(N, 9, 1); return np.where(g[..., :1] > .5, 1.25, .80) * np.ones((N, N, 3)) * (1 + .018 * n2 + .02 * n3)[..., None], np.full((N, N), .93), .00012 * n3 + .0003 * n1
        w = one(len(v), 'spine_03'); t = np.clip((v[:, 2] - nk[2] + .01) / .06, 0, .5) * 1.; w[:, ID['spine_03']] -= t; w[:, ID['neck_01']] = t; w[n0:] = one(len(v) - n0, 'spine_03'); finish(o, name, w, np.where(cord[[q.vertices[0] for q in o.data.polygons]] > .5, 2, front(o.data, nk[0] - .05)), cord[:, None], paint, (2900, 800, 220), [bodytree, BVHTree.FromPolygons(hv.tolist(), hf)])
    if name.startswith('bag'):
        cl = dict(bag_summer='tee', bag_autumn='hoodie', bag_winter='puffer')[name]; hv, hf, hw = cloth(cl); done_ = '%s/%s.npz' % (OUT, cl)
        if os.path.exists(done_): c_ = np.load(done_); hv, hf, hw = c_['v0'], c_['tri0'].tolist(), c_['w0']; hw = hw if hw.shape[1] == len(BONES) else cloth(cl)[2][[int(np.argmin(((cloth_v - q) ** 2).sum(1))) for cloth_v in [cloth(cl)[0]] for q in hv]]      # as tailor.py left it, not as it was draped: the straps lie on that
        arm = hw[:, [ID[b + s] for s in ('_l', '_r') for b in ('upperarm', 'upperarm_twist', 'lowerarm', 'lowerarm_twist', 'hand')]].sum(1); hf = [q for q in hf if arm[q].max() < .6]; T = BVHTree.FromPolygons(hv.tolist(), hf);      # (straps do not lie on sleeves)
        hit_ = lambda p, dr: T.ray_cast(Vector(p), Vector(dr).normalized()); zc = 1.205; xb = min(hit_((-.6, y, z), (1, 0, 0))[0][0] for y in (-.05, 0, .05) for z in (1.10, 1.2, 1.30)) ; q = .012
        parts = [pack_([xb - .083, 0, zc], [.080, .148, .232]), pack_([xb - .150, 0, zc - .092], [.050, .122, .122], .92), pack_([xb - .148, 0, zc + .085], [.030, .098, .060], .85)]
        core = melt(parts, .0055, .003, 7); v = get(core.data, 'co', 3, len(core.data.vertices)); lp = tris(core.data); vi = np.zeros(len(core.data.loops), int); core.data.loops.foreach_get('vertex_index', vi); hn = pack.normals(v, vi[lp]); q_ = v - [xb - .083, 0, zc]; free = step_(-q_[:, 0], -.045, .0)      # the side against the back is held by its padding
        big, mid, fine_ = folds(v, .30, 3, (1, .75, 1.5)), folds(v, .13, 8, (1, .8, 1.35)), folds(v, .055, 11); low_ = step_(-q_[:, 2], -.06, .20); sag = np.exp(-((q_[:, 2] + .035) / .022) ** 2) * step_(np.abs(q_[:, 1]), .15, .05)      # it hangs from the shoulders: most folds lie across the lower half
        v = v + hn * (free * ((.0075 * big - .003) * (.45 + .55 * low_) + (.0036 * mid - .0012) * (.6 + .6 * low_) + .0011 * fine_ - .004 * sag))[:, None]
        f = [list(p.vertices) for p in core.data.polygons]; bpy.data.objects.remove(core); w = one(len(v), 'bag'); lab = np.zeros(len(v)); low = np.zeros(len(v), bool); along = np.zeros(len(v)); across = np.zeros(len(v))
        def ribbon(path, nrm, wide, thick, ws, tag):
            global v, f, w, lab, along, across, low
            path = np.array(path); nrm = np.array(nrm); t = np.gradient(path, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); s = np.cross(t, nrm); q_ = np.linalg.norm(s, axis=1); s /= np.maximum(q_, 1e-6)[:, None]
            for i in list(range(len(s) // 2, len(s))) + list(range(len(s) // 2, -1, -1)):      # where it runs straight in or out it keeps the way it lay before: no twist
                j = i - 1 if i > len(s) // 2 else i + 1
                if i != len(s) // 2 and (q_[i] < .5 or s[i] @ s[j] < .3): s[i] = s[j] - t[i] * (s[j] @ t[i]); s[i] /= np.linalg.norm(s[i])
            nrm = np.cross(s, t); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]; prof = [(-1, .1), (-.92, .85), (-.4, 1), (.4, 1), (.92, .85), (1, .1), (.9, 0), (-.9, 0)]; b0 = len(v); P_ = len(prof); wide = np.broadcast_to(wide, len(path)); v = np.concatenate([v] + [np.array([path[i] + s[i] * a * wide[i] / 2 + nrm[i] * h * thick for a, h in prof]) for i in range(len(path))]); f = f + [[b0 + i * P_ + j, b0 + i * P_ + (j + 1) % P_, b0 + i * P_ + P_ + (j + 1) % P_, b0 + i * P_ + P_ + j] for i in range(len(path) - 1) for j in range(P_)]; w = np.vstack([w, np.repeat(ws, P_, 0)]); lab = np.r_[lab, np.full(len(path) * P_, tag)]; low = np.r_[low, np.tile(np.arange(P_) > 5, len(path))]; along = np.r_[along, np.repeat(L, P_)]; across = np.r_[across, np.tile([a for a, _ in prof], len(path))]
        CT = BVHTree.FromPolygons(v.tolist(), f)
        def zipped(rays, runners, wide=.021):      # a tape with its teeth, sewn on where the rays meet the bag; runners: (where along it, which way its tab hangs)
            P_, Q_ = zip(*[(np.array(h[0]), np.array(h[1])) for h in (CT.ray_cast(Vector(a), Vector(b).normalized()) for a, b in rays) if h[0] is not None]); P_, Q_ = np.array(P_), np.array(Q_)
            for _ in range(6): P_[1:-1] = P_[1:-1] * .4 + .3 * (P_[2:] + P_[:-2]); Q_[1:-1] = Q_[1:-1] * .4 + .3 * (Q_[2:] + Q_[:-2])
            Q_ /= np.linalg.norm(Q_, axis=1, keepdims=True); T_ = np.gradient(P_, axis=0); T_ /= np.linalg.norm(T_, axis=1, keepdims=True); S_ = np.cross(T_, Q_); up_ = np.zeros(len(P_))
            for i in range(len(P_)):      # it lies on the highest of what is under it
                for a in (-.5, -.25, 0, .25, .5):
                    for b in (-.004, 0, .004): h = CT.ray_cast(Vector(P_[i] + S_[i] * a * wide + T_[i] * b + Q_[i] * .05), Vector(-Q_[i])); up_[i] = max(up_[i], .05 - h[3]) if h[3] is not None else up_[i]
            up_ = np.maximum(up_, np.convolve(np.pad(up_, 1, 'edge'), [.25, .5, .25], 'valid')); P_ = P_ + Q_ * (up_ + .0024)[:, None]; ribbon(P_, Q_, wide, .0021, one(len(P_), 'bag'), 3); T_ = np.gradient(P_, axis=0); T_ /= np.linalg.norm(T_, axis=1, keepdims=True)
            for at, way in runners:
                i = int(at * (len(P_) - 1)); q, n_, t_ = P_[i], Q_[i], T_[i]; ribbon([q + t_ * a + n_ * .0016 for a in (-.0065, -.002, .003, .0065)], [n_] * 4, np.array([.008, .0115, .0115, .009]), .0046, one(4, 'bag'), 4)
                tab, tn_ = [q + n_ * .0064], [n_]; dn = np.array([0, way, -1.]); dn /= np.linalg.norm(dn)
                for a in (.006, .016, .027, .034): x_ = q + dn * a; h = CT.ray_cast(Vector(x_ + n_ * .08), Vector(-n_)); tab.append((np.array(h[0]) if h[0] is not None else x_) + n_ * (.0056 if a < .01 else .0040)); tn_.append(n_)
                ribbon(tab, tn_, np.array([.0036, .0036, .0060, .0072, .0050]), .0024, one(5, 'bag'), 4)
        zipped([([xb - .118 - .010 * np.cos(a) + .030 * abs(np.sin(a)), .6 * np.sin(a), zc + .06 + .6 * np.cos(a)], [0, -np.sin(a), -np.cos(a)]) for a in np.radians(np.linspace(-104, 104, 22))], ((.60, .3), (.66, -.2)))
        zipped([([-.8, y, zc + .010 - .16 * max(0, abs(y) - .082)], [1, 0, 0]) for y in np.linspace(-.112, .112, 11)], ((.16, .1),), .018)
        for s_ in (1, -1):
            pts, nr = [], []
            for t in np.linspace(0, 1, 30):      # over the shoulder: rays from outside towards the axis of the chest
                a = np.pi * (.98 - 1.28 * t); y = s_ * (.082 + .020 * np.sin(np.pi * min(1, t * 1.3)) + .055 * np.clip((t - .62) / .38, 0, 1) ** 1.5); c = np.array([-.012, y, 1.30 - .10 * np.clip((t - .5) * 2, 0, 1)]); dr = np.array([np.cos(a), 0, np.sin(a)]); h = hit_(c + dr * .5, -dr)
                if h[0] is not None: pts.append(np.array(h[0])); nr.append(np.array(h[1]) if np.dot(h[1], dr) > 0 else -np.array(h[1]))
            pts, nr = np.array(pts), np.array(nr)
            for _ in range(5): pts[1:-1] = pts[1:-1] * .5 + .25 * (pts[2:] + pts[:-2]); nr[1:-1] = nr[1:-1] * .5 + .25 * (nr[2:] + nr[:-2])
            nr /= np.linalg.norm(nr, axis=1, keepdims=True); pts = pts + nr * .003; k = len(pts); ws = np.zeros((k, len(BONES))); u = np.linspace(0, 1, k); sp = 'clavicle' + ('_l' if s_ > 0 else '_r'); on = np.exp(-((u - .30) / .16) ** 2) * .45; bg = np.clip(1 - u / .10, 0, 1); ws[:, ID[sp]] = on * (1 - bg); ws[:, ID['bag']] = bg; ws[:, ID['spine_03']] = (1 - on) * (1 - bg) * np.clip(1.35 - u * .7, 0, 1); ws[:, ID['spine_02']] = (1 - on) * (1 - bg) - ws[:, ID['spine_03']]; ribbon(pts, nr, np.linspace(.062, .052, k) * np.r_[np.ones(k - 4), .97, .86, .66, .44], .013, ws, 1)
            e, en = pts[-1], nr[-1]; tail = np.array([xb - .062, s_ * .108, zc - .168]); web, wn = [], []; M_ = 26
            for t in np.linspace(0, 1, M_):      # the webbing goes on from there round the side to the foot of the bag, tight over the folds of the cloth
                p = e + (tail - e) * t; c = np.array([-.02, 0, p[2]]); dr = p - c; dr[2] = 0; dr /= np.linalg.norm(dr); h = [hit_(c + dr * .5 + [0, 0, dz], -dr)[0] for dz in (-.012, 0, .012)]; far_ = [np.dot(np.array(q) - c, dr) for q in h if q is not None]; web.append(c + dr * (max(far_) + .010) if far_ and t < .93 else p); wn.append(dr)
            web, wn = np.array(web), np.array(wn)
            for _ in range(30): web[1:-1] = np.where((lambda a, b: np.hypot(a[:, 0] + .02, a[:, 1]) > np.hypot(b[:, 0] + .02, b[:, 1]))((web[2:] + web[:-2]) / 2, web[1:-1])[:, None], (web[2:] + web[:-2]) / 2, web[1:-1])
            web[0] = e + en * .004; ws = np.array([hw[np.argmin(((hv - q) ** 2).sum(1) + 9 * (arm > .3))] for q in web]); u = np.clip((np.linspace(0, 1, M_) - .86) / .12, 0, 1)[:, None]; u0 = np.clip(1 - np.linspace(0, 1, M_) / .12, 0, 1)[:, None]; k0 = np.zeros((1, len(BONES))); k0[0, ID['spine_02']] = 1; ws = (ws * (1 - u0) + k0 * u0) * (1 - u) + one(1, 'bag') * u; ribbon(web, wn, .017, .0026, ws, 2)
        ga = np.linspace(-.12, 1.12, 15) * np.pi; gr = np.array([[xb - .045, -.044 * np.cos(a), zc + .218 + .034 * np.sin(a)] for a in ga]); ribbon(gr, np.array([[0, -np.cos(a), np.sin(a)] for a in ga]), .022, .004, one(15, 'bag'), 2); o = new(v, f); bmx = bmesh.new(); bmx.from_mesh(o.data); bmesh.ops.triangulate(bmx, faces=bmx.faces); bmx.to_mesh(o.data); bmx.free(); m = o.data; c = np.zeros(len(m.polygons) * 3); m.polygons.foreach_get('center', c); c = c.reshape(-1, 3); fl = lab[[p.vertices[0] for p in m.polygons]]; nz = np.zeros(len(m.polygons) * 3); m.polygons.foreach_get('normal', nz); nz = nz.reshape(-1, 3); q3 = (c - [xb - .080, 0, zc]) / [.064, .140, .214]; q3[:, 0] *= np.where(c[:, 0] < xb - .13, 1.35, 1); ax3 = np.abs(q3).argmax(1); vl = low[np.array([p.vertices[:] for p in m.polygons])].any(1); side = np.where(fl == 0, np.where(ax3 == 0, np.where(q3[:, 0] < 0, 0, 1), np.where(ax3 == 1, np.where(q3[:, 1] > 0, 2, 3), np.where(q3[:, 2] > 0, 4, 9))), np.where(fl > 2, 4 + 2 * fl + vl, np.where(vl, 6 + fl, 4 + fl))).astype(int); adj = []; bmx = bmesh.new(); bmx.from_mesh(m); adj = np.array([[q.index for q in e.link_faces] for e in bmx.edges if len(e.link_faces) == 2]); bmx.free(); l2 = side.copy()
        for _ in range(12): s2 = np.zeros((len(l2), 14)); np.add.at(s2, (adj[:, 0], l2[adj[:, 1]]), 1); np.add.at(s2, (adj[:, 1], l2[adj[:, 0]]), 1); s2[np.arange(len(l2)), l2] += .5; l2 = np.where(fl == 0, s2.argmax(1), side)
        def paint(X, Y, Z, nm, g):
            n1, n2, n3 = noise(N, 9, 1), noise(N, 50, 2), noise(N, 300, 3); k = np.round(g[..., 0]); H = .00006 * n3 + .00020 * n2; wv = np.sin(Z * 2 * np.pi / .0021) * np.sin((Y + X) * 2 * np.pi / .0021); H += .00005 * wv; worn = np.clip(nm[..., 2] * .5 + .3 * n1, 0, 1); c = np.full((N, N, 3), .72) * (1 + .04 * n2 + .05 * n3 + .05 * n1 + .05 * wv + .16 * worn)[..., None]; rough = np.full((N, N), .64) + .03 * n1 + .10 * worn; al, ac = g[..., 1], g[..., 2]; H += (k == 2) * .0004 * np.sin(al * 2 * np.pi / .0022); pad = (k == 1); st = line(np.abs(ac), .82, .03) * (np.sin(al * 2 * np.pi / .004) > -.2) * pad; H -= .0006 * line(np.abs(ac), .82, .07) * pad; c = c * (1 + .5 * st)[..., None]; c[k == 2] *= .55
            body_ = k < .5; bk = nm[..., 0] < -.25; pz = Z - zc
            z3, z4 = k == 3, k == 4; teeth = z3 * (np.abs(ac) < .24); tw = np.sin(al * 2 * np.pi / .0019 + 1.6 * np.sign(ac)); c = np.where(z3[..., None], c * .50 * (1 - .35 * line(np.abs(ac), .78, .05) + .45 * line(np.abs(ac), .78, .03) * (np.sin(al * 2 * np.pi / .0035) > 0))[..., None], c); c = np.where(teeth[..., None], (.78 + .42 * tw - .5 * line(ac, 0, .05))[..., None], c); rough = np.where(teeth, .36, np.where(z4, .30 + .04 * n1, rough)); H += teeth * (.0004 + .00035 * tw); c = np.where(z4[..., None], np.clip(1.25 + .1 * n1 - .5 * line(np.abs(ac), 1, .3), .2, 1.5)[..., None], c)
            r = ((np.abs(Y / .121) ** 2.9 + np.abs((pz + .092) / .121) ** 2.9) ** (1 / 2.9) - 1) * .121; H -= .0016 * line(r, 0, .0022) * bk * body_; H += .0008 * line(r, -.006, .002) * bk * body_; bt = body_ * (pz < -.165); rough = rough + .06 * n1 * .5; return c * (1 - .12 * bt)[..., None], rough, H
        finish(o, name, w, l2, np.stack([lab, along, across], 1), paint, (5600, 1500, 380), [T], size=np.where(fl > 2, 2.2, np.where(vl | ((fl == 0) & (l2 == 1)), .6, 1.)), keep=(lab > 2) * 1.25)
