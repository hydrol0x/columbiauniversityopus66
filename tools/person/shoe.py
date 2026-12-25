"""A plain low trainer of our own, without any mark: a cup sole, a leather upper with toe cap, eyestays, tongue, laces and a heel tab, made round the left foot; the right one is its mirror image.
usage: blender -b -P shoe.py -- base.npz OUTDIR      writes OUTDIR/shoes.npz, shoes_c.png, shoes_n.png"""
import bpy, bmesh, sys, os, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import pose, raster, pack; from skeleton import *; from sew import *
A = sys.argv[sys.argv.index('--') + 1:]; d = pose.bound(A[0]); OUT = A[1]; W = d['W']; V = d['vp']; J = d['joints']; G = list(d['groups']); SOLE = .022; line = lambda x, at, w: np.exp(-((x - at) / w) ** 2)
body = np.unique(np.concatenate([[int(q[0]) for q in e if q[0] >= 0] for e, g in zip(d['f'], d['g']) if G[g] == 'body'])); a, b = J[ID['foot_l']], J[ID['ball_l']]; ax = (b - a) * [1, 1, 0]; ax /= np.linalg.norm(ax); ay = np.array([-ax[1], ax[0], 0]); M = np.stack([ax, ay, [0, 0, 1.]]); org = np.array([a[0], a[1], 0])
P = V[body]; P = P[(P[:, 1] > 0) & (P[:, 2] < .30)]; P = (P - org) @ M.T; x0, x1 = P[P[:, 2] < .05][:, 0].min(), P[P[:, 2] < .05][:, 0].max(); L = x1 - x0; print('foot %.3f long, %.3f wide' % (L, np.ptp(P[P[:, 2] < .04][:, 1])))
def hull(p):
    b = bmesh.new(); [b.verts.new(q) for q in p]; bmesh.ops.convex_hull(b, input=b.verts); bmesh.ops.delete(b, geom=[x for x in b.verts if not x.link_faces], context='VERTS'); b.verts.index_update(); v = np.array([x.co[:] for x in b.verts]); f = [[x.index for x in q.verts] for q in b.faces]; b.free(); return v, f
# ---- upper: hulls of slices of the foot, so that it is as taut as a shoe over its last
parts = []; cut = np.linspace(x0, x1, 12)
for k in range(len(cut) - 2):
    s = P[(P[:, 0] >= cut[k] - .004) & (P[:, 0] <= cut[k + 2] + .004) & (P[:, 2] < (.150 if k < 5 else .12))]
    if len(s) > 8: parts.append(hull(s))
parts.append(hull(P[(P[:, 0] > x1 - .085) & (P[:, 2] < .055)] + [.004, 0, .004])); v, f = [], []; n = 0
for p, q in parts: v.append(p); f += [[i + n for i in e] for e in q]; n += len(p)
o = new(np.concatenate(v), f)
for t, k in (('REMESH', dict(mode='VOXEL', voxel_size=.005)), ('SMOOTH', dict(factor=.5, iterations=10)), ('DISPLACE', dict(strength=.0075, mid_level=0)), ('REMESH', dict(mode='VOXEL', voxel_size=.0032)), ('SMOOTH', dict(factor=.5, iterations=10))): m = o.modifiers.new(t, t); [setattr(m, i, j) for i, j in k.items()]
bpy.context.view_layer.update(); m = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = m; bm = bmesh.new(); bm.from_mesh(m)
def slice_(co, no): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=.0004, plane_co=co, plane_no=no, clear_outer=True)
top = lambda x: .073 + .030 * np.clip((x - (x0 + .02)) / .13, 0, 1) ** 1.2 + .022 * np.exp(-((x - x0) / .022) ** 2)      # the opening: low at the sides of the ankle, higher at the heel and at the tongue
bmesh.ops.delete(bm, geom=[q for q in bm.verts if q.co.z > top(q.co.x) + .004 and q.co.x < x0 + .165], context='VERTS')
for q in bm.verts:
    if q.is_boundary: q.co.z = top(q.co.x)
for _ in range(6):
    for q in [q for q in bm.verts if q.is_boundary and q.co.z > .03]: nb = [e.other_vert(q) for e in q.link_edges if e.is_boundary]; q.co = q.co * .5 + sum((x.co for x in nb), Vector()) * (.5 / max(1, len(nb))); q.co.z = top(q.co.x)
slice_((0, 0, -.004), (0, 0, -1)); bm.verts.index_update()
# the edge of the opening turns in: a padded collar
E_ = [e for e in bm.edges if e.is_boundary and e.verts[0].co.z > .03]; c = np.mean([q.co[:] for e in E_ for q in e.verts], 0)
for dz, din in ((.0025, .0025), (-.002, .0055), (-.014, .0045), (-.03, .003)):
    r = bmesh.ops.extrude_edge_only(bm, edges=E_); nv = [x for x in r['geom'] if isinstance(x, bmesh.types.BMVert)]; E_ = [x for x in r['geom'] if isinstance(x, bmesh.types.BMEdge)]
    for q in nv: i = Vector((np.clip(q.co.x, x0 + .035, x0 + .09), 0, 0)) - Vector((q.co.x, q.co.y, 0)); q.co += i.normalized() * din + Vector((0, 0, dz))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(m); bm.free(); up = pts = get(m, 'co', 3, len(m.vertices)); uf = [list(q.vertices) for q in m.polygons]
# ---- sole: the outline of the upper, a little wider
s = up[up[:, 2] < .02]; xs = np.linspace(s[:, 0].min(), s[:, 0].max(), 40); lo = np.array([s[np.abs(s[:, 0] - x) < .006][:, 1].min() for x in xs]); hi = np.array([s[np.abs(s[:, 0] - x) < .006][:, 1].max() for x in xs]); k = np.ones(5) / 5
smooth = lambda q: np.convolve(np.pad(q, 2, mode='edge'), k, 'valid'); lo, hi = smooth(lo), smooth(hi); ring = np.concatenate([np.stack([xs, lo], 1), np.stack([xs, hi], 1)[::-1]]); keep = np.r_[True, np.linalg.norm(np.diff(ring, axis=0), axis=1) > 1e-4]; ring = ring[keep]
seg = np.linalg.norm(np.roll(ring, -1, 0) - ring, axis=1); t = np.r_[0, np.cumsum(seg)]; q = np.linspace(0, t[-1], 72, endpoint=False); ring = np.stack([np.interp(q, t, np.r_[ring[:, i], ring[0, i]]) for i in (0, 1)], 1)
for _ in range(4): ring = ring * .5 + .25 * (np.roll(ring, 1, 0) + np.roll(ring, -1, 0))
nr = np.roll(ring, -1, 0) - np.roll(ring, 1, 0); nr = np.stack([nr[:, 1], -nr[:, 0]], 1); nr /= np.linalg.norm(nr, axis=1, keepdims=True); cx = ring.mean(0); nr *= np.sign(((ring - cx) * nr).sum(1))[:, None]
prof = [(-SOLE, -.022), (-SOLE, -.004), (-SOLE + .0025, .0010), (-.014, .0036), (-.004, .0046), (.006, .0044), (.0105, .0030), (.0115, .0010), (.0100, -.0030), (.0040, -.0130)]; toe = lambda x: .012 * np.clip((x - (x1 - .075)) / .08, 0, 1.2) ** 2; heel = lambda x: .004 * np.clip((x0 + .02 - x) / .03, 0, 1) ** 2
sv, sf = [], []; n = len(ring)
for z, w in prof: p2 = ring + nr * w; sv.append(np.column_stack([p2, z + (toe(ring[:, 0]) + heel(ring[:, 0])) * np.clip((.012 - z) / .034, 0, 1)]))
for r in range(len(prof) - 1): sf += [[r * n + j, r * n + (j + 1) % n, r * n + n + (j + 1) % n, r * n + n + j] for j in range(n)]
sv = np.concatenate(sv); mid = len(sv); sv = np.vstack([sv, [[cx[0], cx[1], -SOLE]]]); sf += [[mid, (j + 1) % n, j] for j in range(n)]
# ---- tongue and laces lie on the instep
tree = BVHTree.FromPolygons(up.tolist(), uf); lift = lambda x, y, h: (lambda r: None if r[0] is None else np.array(r[0]) + np.array(r[1]) * h * np.sign(r[1][2] + 1e-9))(tree.ray_cast(Vector((float(x), float(y), .2)), Vector((0, 0, -1)))); lv, lf = [], []
def cord(p, r=.0021, flat=.62, m=6):
    global lv, lf
    p = np.array(p); base = sum(len(x) for x in lv); T = np.gradient(p, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    for a_, t_ in zip(p, T): u = np.cross(t_, [.25, 0, 1.]); u /= np.linalg.norm(u); w = np.cross(u, t_); q = np.arange(m) * 2 * np.pi / m; lv.append(a_ + r * 1.35 * np.cos(q)[:, None] * u + r * flat * np.sin(q)[:, None] * w)
    for i in range(len(p) - 1): lf += [[base + i * m + j, base + i * m + (j + 1) % m, base + i * m + m + (j + 1) % m, base + i * m + m + j] for j in range(m)]
rows = np.linspace(x0 + L * .46, x0 + L * .70, 6); eye = lambda x: .020 + .004 * (rows[-1] - x) / (rows[-1] - rows[0]) * 1.5; mids = [np.mean([up[(np.abs(up[:, 0] - x) < .006) & (up[:, 2] > .035)][:, 1].min(), up[(np.abs(up[:, 0] - x) < .006) & (up[:, 2] > .035)][:, 1].max()]) for x in rows]
for x, y in zip(rows, mids): p = [lift(x + .002 * np.sin(t * 3), y + eye(x) * t, .0022 + .0016 * (1 - t * t)) for t in np.linspace(-1, 1, 9)]; p = [q for q in p if q is not None]; cord(p)
for x, x2, y, y2 in zip(rows[:-1], rows[1:], mids[:-1], mids[1:]):
    for s_ in (1, -1): p = [lift(x + (x2 - x) * t, (y + (y2 - y) * t) + eye(x) * s_ * (1 - 2 * t), .0006) for t in np.linspace(.04, .96, 7)]; cord([q for q in p if q is not None], .0019)
kx, ky = rows[0] + .002, mids[0]; print('instep', [None if lift(x, y, 0) is None else round(float(lift(x, y, 0)[2]), 3) for x, y in zip(rows, mids)], np.round(mids, 3), np.round(rows, 3), x0)
for s_ in (1, -1):
    loop = []; [loop.append(lift(kx + .012 * np.sin(t * np.pi) * .9 - .004 * t, ky + s_ * (.004 + .034 * np.sin(t * np.pi / 2 * 1.0) if t < 1 else .038), .0045)) for t in np.linspace(0, 1, 7)]; q = [x for x in loop if x is not None]; back = [x + [-.012 * np.sin(k / max(1, len(q) - 1) * np.pi / 2 + .2), 0, .001] for k, x in enumerate(q)][::-1]; cord(q + back, .0019); end = [lift(kx + .004 + .030 * t, ky + s_ * (.003 + .024 * t), .0035) for t in np.linspace(0, 1, 7)]; cord([x for x in end if x is not None], .0019)
kn = lift(kx, ky, .004); cord([kn + [0, -.005, 0], kn + [0, 0, .0015], kn + [0, .005, 0]], .0036, .9)
lv = np.concatenate(lv)
# ---- together: kinds 0 upper, 1 sole, 2 laces
v = np.concatenate([up, sv, lv]); f = uf + [[i + len(up) for i in q] for q in sf] + [[i + len(up) + len(sv) for i in q] for q in lf]; kind = np.r_[np.zeros(len(uf), int), np.ones(len(sf), int), np.full(len(lf), 2)]; o = new(v, f); m = o.data
cen = np.array([v[q].mean(0) for q in f]); nf = np.zeros(len(f) * 3); m.polygons.foreach_get('normal', nf); nf = nf.reshape(-1, 3); inner = (kind == 0) & (((cen - np.array([x0 + .06, 0, .05])) * nf).sum(1) < 0) & (cen[:, 2] > .035) & (cen[:, 0] < x0 + .17)
yy = np.interp(cen[:, 0], rows, mids); side = np.where(kind == 0, np.where(inner, 2, 0) + 0 * (cen[:, 1] > yy), np.where(kind == 1, np.where(nf[:, 2] < -.8, 3, 4), 5)); back = (kind == 0) & ~inner & (cen[:, 0] < x0 + .03); side = np.where(back & (cen[:, 1] > np.mean(mids) * 0), 1, side); side = np.where((kind == 1) & (side == 4) & (cen[:, 1] > cx[1]), 6, side); uvl = unwrap(o, side)
lp = tris(m); vi = np.zeros(len(m.loops), int); m.loops.foreach_get('vertex_index', vi); uv = np.stack([uvl[:, 0], 1 - uvl[:, 1]], 1); hn = pack.normals(v, vi[lp]); ao = open_(v, hn, [BVHTree.FromPolygons(v.tolist(), f)], 40, .12); lk = np.zeros(len(m.loops), int); lk = np.concatenate([[kind[i] + 3 * inner[i]] * len(q) for i, q in enumerate(f)])
img, hit = raster.draw(uv, lp, np.concatenate([hn[vi], ao[vi][:, None], v[vi], lk[:, None]], 1), N); K = np.round(img[..., 7]).astype(int); X, Y, Z = img[..., 4], img[..., 5], img[..., 6]; nm = img[..., :3] / np.maximum(np.linalg.norm(img[..., :3], axis=-1, keepdims=True), 1e-9); mm = np.linalg.norm(v[vi[lp[:, 1]]] - v[vi[lp[:, 0]]], axis=1).sum() / np.linalg.norm(uv[lp[:, 1]] - uv[lp[:, 0]], axis=1).sum() / N
n1, n2, n3 = noise(N, 8, 1), noise(N, 60, 2), noise(N, 260, 3); up_ = K == 0; so = K == 1; la = K == 2; ins = K >= 3; c = np.full((N, N, 3), .78); H = np.zeros((N, N)); rough = np.full((N, N), .55); ym = np.interp(X, rows, mids); dy = np.abs(Y - ym); t = (X - x0) / L
stay = np.maximum(dy - .038 - .012 * np.clip((.62 - t) / .2, 0, 1), np.maximum(X - (rows[-1] + .014), (x0 + L * .36) - X)); gap = np.maximum(dy - .0115, np.maximum(X - (rows[-1] + .004), -1)); cap = t - .79 + .9 * dy ** 1.3; heelp = t - .16 - .35 * np.clip(Z - .03, 0, 1); st = np.zeros((N, N))
for q, s_ in ((stay, 1), (cap * L, 1), (heelp * L, -1)): H += up_ * .0009 * np.clip(-q / .0008, 0, 1); st = np.maximum(st, up_ * line(q, -.0028, .0005)); st = np.maximum(st, up_ * line(q, -.0052, .0005))
H -= up_ * .0024 * np.clip(-gap / .001, 0, 1); H += up_ * (.00012 * n2 + .00006 * n3); crease = up_ * np.exp(-((t - .72) / .035) ** 2) * np.sin((t + .012 * n1) * 2 * np.pi / .017) * .0005; H += crease; H -= .0004 * st
for x, y in zip(rows, mids): r = np.hypot(X - x, dy - eye(x)); H -= up_ * .0015 * np.clip(1 - r / .0022, 0, 1); c[up_ & (r < .0019)] = .05
c[up_ & (heelp < 0)] *= np.array([.30, .33, .40]); dots = up_ * (stay > .004) * (heelp > .02) * (cap < -.02) * (Z > .035) * (Z < .058); gx_, gz_ = (X / .0075) % 1 - .5, (Z / .0075) % 1 - .5; ho = dots * (np.hypot(gx_, gz_) < .16) * (np.abs(t - .52) < .07); H -= .0011 * ho; c = c * (1 - .75 * ho[..., None])
H -= so * (.0012 * line(Z, .0035, .0010) + .0006 * line(Z, .0068, .0005)); fox = so * (Z < -.003) * (Z > -.0145) * (nm[..., 2] > -.5); H += fox * .0002 * n3; bot = so & (nm[..., 2] < -.6); H -= bot * .0022 * (np.sin(X * 2 * np.pi / .009 + 2.2 * np.sin(Y * 2 * np.pi / .026)) > .25); c[bot] = (.50, .47, .42); rough[so] = .62; rough[bot] = .85; c[la] = .84; rough[la] = .9; H += la * .0002 * np.sin(X * 2 * np.pi / .0016) * np.sin(Y * 2 * np.pi / .0016); c[ins] = .60; rough[ins] = .95; H += ins * .00015 * n3
dirt = np.clip(.42 * so * np.clip((-Z + .002) / .02, 0, 1) * (1 + .5 * n1) + .26 * up_ * np.clip((.032 - Z) / .022, 0, 1) * (1 + .6 * n1) + .12 * up_ * np.exp(-((t - .72) / .06) ** 2) + .16 * up_ * np.clip((t - .84) / .12, 0, 1) + .09 * np.clip(n1 + .3 * n2, 0, 2) * (up_ | so) + .05 * (up_ | la) - .02, 0, .8) + .35 * np.clip(-H / .0014, 0, 1) * (up_ | so); c = c * (1 - dirt[..., None]) + np.array([.20, .165, .125]) * dirt[..., None]; c *= (1 + .02 * n2)[..., None]; rough += .12 * dirt + .04 * n2
def right(lods):
    out = []
    for q in lods: m2 = dict(q); m2['v'] = q['v'] * [1, -1, 1]; m2['tri'] = q['tri'][:, ::-1]; n = len(q['v']); w2 = q['w'][:, [ID[b[:-2] + dict(_l='_r', _r='_l')[b[-2:]]] if b[-2:] in ('_l', '_r') else ID[b] for b in BONES]]; out.append(dict(v=np.vstack([q['v'], m2['v']]), uv=np.vstack([q['uv']] * 2), tri=np.vstack([q['tri'], m2['tri'] + n]), w=np.vstack([q['w'], w2])))
    return out
w = np.zeros((len(v), len(BONES))); bend = np.clip((v[:, 0] - (np.linalg.norm((b - a)[:2]) - .012)) / .024, 0, 1); w[:, ID['ball_l']] = bend; w[:, ID['foot_l']] = 1 - bend; an = np.clip((v[:, 2] - .075) / .05, 0, .35) * (kind.max() * 0 + 1) * (v[:, 0] < .06); w *= 1 - an[:, None]; w[:, ID['calf_l']] = an
lods = ranges(o, v, hn, w, (3000, 900, 260)); Lw = lods[0]; Nl = pack.normals(Lw['v'], Lw['tri']); tn, ok = raster.bake(Lw['v'], Nl, Lw['uv'], Lw['tri'], nm, hit, N); gy, gx = np.gradient(H, mm); tn[..., 0] -= gx * tn[..., 2]; tn[..., 1] += gy * tn[..., 2]; tn /= np.linalg.norm(tn, axis=-1, keepdims=True)
save(OUT + '/shoes_c.png', np.clip(raster.spread(np.dstack([np.clip(c, 0, 1) ** (1 / 2.2), np.clip(.15 + .95 * img[..., 3], 0, 1)]), hit), 0, 1)); save(OUT + '/shoes_n.png', np.clip(raster.spread(np.dstack([tn[..., 0] * .5 + .5, tn[..., 1] * .5 + .5, np.clip(rough, 0, 1)]), ok), 0, 1))
for q in lods: q['v'] = q['v'] @ M + org
lods = right(lods); np.savez_compressed(OUT + '/shoes.npz', n=3, **{k + str(i): x[k] for i, x in enumerate(lods) for k in x if k != 'n'}); print('shoes', [len(x['tri']) for x in lods], '%.2f mm a texel, %.0f %% used' % (mm * 1000, hit.mean() * 100))
